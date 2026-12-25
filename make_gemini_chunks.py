#!/usr/bin/env python3
"""
Generate Gemini-web translation task files from the untranslated remainder
of the anchor-format corpora in this repository (MaktabaJibreelAllBooksSearch).

- Reads one or more .AM inputs + pdf_gtrans_cache.jsonl, computes the UNION of
  remaining unique Urdu sentences (topics + book titles) across ALL inputs
- Writes gemini_tasks/task_NNN.jsonl  ({"id": n, "ur": "..."} per line)
- Writes gemini_tasks/PROMPT.txt     (paste/keep this as the instruction)
- Writes gemini_tasks/manifest.jsonl (id -> urdu, used by the merger)

Anchor parsing is BOM-safe and accepts both href="..." and href='...'
(the category corpora use single quotes).

Usage:
    python make_gemini_chunks.py                      # all 18 corpora (default)
    python make_gemini_chunks.py --input dataRef.AM   # single corpus
    python make_gemini_chunks.py --input a.AM b.AM    # several corpora

RULE: never re-run while translation batches are in flight - ids are frozen
per manifest generation.
"""

import os
import re
import sys
import json
import html
import argparse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from finish_translation import anchor_re, urdu_re, load_cache  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))

DATA_BASE = r'C:\phpserver\www\MaktabaJibreelAllBooksSearch'

DEFAULT_INPUTS = [
    'data.AM', 'dataRef.AM', 'All.AM', 'deoband.AM', 'jtr.AM',
    'aqaid.AM', 'arabi.AM', 'Aslah.AM', 'dNizami.AM', 'dua.AM',
    'funoon.AM', 'khatmeNabuwat.AM', 'lughat.AM', 'quran.AM',
    'rasail.AM', 'seerat.AM', 'tareekh.AM', 'zuban.AM',
]


def resolve_input(name):
    if os.path.isabs(name):
        return name
    local = os.path.join(HERE, name)
    if os.path.exists(local):
        return local
    external = os.path.join(DATA_BASE, name)
    if os.path.exists(external):
        return external
    return name

PROMPT = """You are an expert translator of classical Islamic fiqh texts from Urdu to English.
Translate EVERY line of the attached JSONL file into clear, accurate English.
Context: classical Islamic jurisprudence (fiqh) - keep terms like Wudu, Ghusl, Qisas, Diyat,
Nikah, Talaq, Iddah, Zakat, Hajj etc. in their standard transliterated form.
Keep proper nouns transliterated. Translate full sentences naturally; do not omit anything.

STRICT OUTPUT FORMAT - reply with ONLY JSONL lines, one per input line, in this exact shape
(same "id" as the input, add only "en"; do NOT echo the Urdu; do NOT add commentary):
{"id": 3, "en": "The translated English text here."}
{"id": 4, "en": "Next translation."}

Preserve the order of ids. Output every single id from the file.
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--input', nargs='*', default=None,
                    help='.AM corpus files (default: all 18 anchor corpora)')
    ap.add_argument('--cache', default='pdf_gtrans_cache.jsonl')
    ap.add_argument('--per-chunk', type=int, default=800)
    ap.add_argument('--outdir', default='gemini_tasks')
    ap.add_argument('--dry-run', action='store_true',
                    help='Only print remaining counts per input; write nothing')
    args = ap.parse_args()

    inputs = args.input if args.input else DEFAULT_INPUTS
    cache = load_cache(os.path.join(HERE, args.cache))

    todo = set()
    for name in inputs:
        path = resolve_input(name)
        before = len(todo)
        with open(path, 'r', encoding='utf-8') as f:
            for line in f:
                m = anchor_re.match(line.rstrip('\r\n'))
                if not m:
                    continue
                text = m.group(2).split(' | ', 1)[0]
                topic, book_part = text.rsplit(' : ', 1) if ' : ' in text else (text, '')
                t_clean = html.unescape(topic).strip()
                if t_clean and len(urdu_re.findall(t_clean)) >= 2 and t_clean not in cache:
                    todo.add(t_clean)
                book = re.sub(r'\s*صفحہ\s*:?\s*\d+.*$', '', html.unescape(book_part)).strip()
                if book and len(urdu_re.findall(book)) >= 2 and book not in cache:
                    todo.add(book)
        print(f'  scanned {name} (+{len(todo) - before} new)', flush=True)

    todo = sorted(todo, key=len)
    print(f'Remaining unique sentences (union of {len(inputs)} corpora): {len(todo):,}')
    if args.dry_run:
        print('(dry run - nothing written)')
        return

    out_dir = os.path.join(HERE, args.outdir)
    os.makedirs(out_dir, exist_ok=True)
    for fn in os.listdir(out_dir):
        if fn.startswith('task_') and fn.endswith('.jsonl'):
            os.remove(os.path.join(out_dir, fn))

    manifest_path = os.path.join(out_dir, 'manifest.jsonl')
    n_files = 0
    idx = 0
    with open(manifest_path, 'w', encoding='utf-8') as mf:
        for ci in range(0, len(todo), args.per_chunk):
            chunk = todo[ci:ci + args.per_chunk]
            n_files += 1
            path = os.path.join(out_dir, f'task_{n_files:03d}.jsonl')
            with open(path, 'w', encoding='utf-8') as tf:
                for urdu in chunk:
                    idx += 1
                    mf.write(json.dumps({'id': idx, 'ur': urdu}, ensure_ascii=False) + '\n')
                    tf.write(json.dumps({'id': idx, 'ur': urdu}, ensure_ascii=False) + '\n')

    with open(os.path.join(out_dir, 'PROMPT.txt'), 'w', encoding='utf-8') as pf:
        pf.write(PROMPT)
    print(f'Wrote {n_files} task files ({args.per_chunk} sentences each) -> {out_dir}')
    print(f'Prompt: {os.path.join(out_dir, "PROMPT.txt")}')
    print('ids run from 1 to', idx)


if __name__ == '__main__':
    main()
