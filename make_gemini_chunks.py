#!/usr/bin/env python3
"""
Generate Gemini-web translation task files from the untranslated remainder.

- Reads data.AM + pdf_gtrans_cache.jsonl, finds remaining unique Urdu sentences
- Writes gemini_tasks/task_NN.jsonl  ({"id": n, "ur": "..." } per line)
- Writes gemini_tasks/PROMPT.txt     (paste/keep this as the instruction)
- Writes gemini_tasks/manifest.jsonl (id -> urdu, used by the merger)

Usage:  python make_gemini_chunks.py [--per-chunk 800]
"""

import os
import re
import sys
import json
import html
import argparse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from finish_translation import anchor_re, urdu_re, load_cache  # noqa: E402

OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'gemini_tasks')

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
    ap.add_argument('--input', default='data.AM')
    ap.add_argument('--cache', default='pdf_gtrans_cache.jsonl')
    ap.add_argument('--per-chunk', type=int, default=800)
    args = ap.parse_args()

    cache = load_cache(args.cache)
    todo = set()
    with open(args.input, 'r', encoding='utf-8') as f:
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
    todo = sorted(todo, key=len)
    print(f"Remaining unique sentences: {len(todo):,}")

    os.makedirs(OUT_DIR, exist_ok=True)
    # clear old task files
    for fn in os.listdir(OUT_DIR):
        if fn.startswith('task_') and fn.endswith('.jsonl'):
            os.remove(os.path.join(OUT_DIR, fn))

    manifest_path = os.path.join(OUT_DIR, 'manifest.jsonl')
    n_files = 0
    idx = 0
    with open(manifest_path, 'w', encoding='utf-8') as mf:
        for ci in range(0, len(todo), args.per_chunk):
            chunk = todo[ci:ci + args.per_chunk]
            n_files += 1
            path = os.path.join(OUT_DIR, f'task_{n_files:03d}.jsonl')
            with open(path, 'w', encoding='utf-8') as tf:
                for urdu in chunk:
                    idx += 1
                    mf.write(json.dumps({'id': idx, 'ur': urdu}, ensure_ascii=False) + '\n')
                    tf.write(json.dumps({'id': idx, 'ur': urdu}, ensure_ascii=False) + '\n')

    with open(os.path.join(OUT_DIR, 'PROMPT.txt'), 'w', encoding='utf-8') as pf:
        pf.write(PROMPT)
    print(f"Wrote {n_files} task files ({args.per_chunk} sentences each) -> {OUT_DIR}")
    print(f"Prompt: {os.path.join(OUT_DIR, 'PROMPT.txt')}")
    print("ids run from 1 to", idx)


if __name__ == '__main__':
    main()
