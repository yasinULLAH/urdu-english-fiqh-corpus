#!/usr/bin/env python3
"""
Merge Gemini-web translation results back into the main cache.

Accepts one or more result files (whatever Gemini returned - pasted or saved):
  - JSONL lines: {"id": 3, "en": "..."}   (preferred)
  - fallback:    "3 ||| english text"  /  "3. english text"  /  "3) english"

Uses gemini_tasks/manifest.jsonl (id -> urdu). Writes [urdu, english] lines
into pdf_gtrans_cache.jsonl (append; dedup automatic). Skips empty/garbage.

Usage: python merge_gemini_results.py gemini_results/*.txt
"""

import os
import re
import sys
import json
import glob

HERE = os.path.dirname(os.path.abspath(__file__))
MANIFEST = os.path.join(HERE, 'gemini_tasks', 'manifest.jsonl')
CACHE = os.path.join(HERE, 'pdf_gtrans_cache.jsonl')


def parse_pairs(text):
    pairs = {}
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        # try JSON object
        if line.startswith('{'):
            try:
                o = json.loads(line)
                if isinstance(o, dict) and 'id' in o and o.get('en'):
                    pairs[int(o['id'])] = str(o['en']).strip()
                    continue
            except Exception:
                pass
        # id ||| text
        m = re.match(r'^\s*["{\[]?\s*(\d{1,7})\s*"?\]?\}?[:=]?\s*(?:\|\||\|\|\||[-•]\s*)?"?(.{2,})$', line)
        m2 = re.match(r'^\s*(\d{1,7})\s*[.)\]:|]+\s*(.+)$', line)
        m3 = re.match(r'^\s*(\d{1,7})\s*\|\|\|\s*(.+)$', line)
        cand = None
        if m3:
            cand = (int(m3.group(1)), m3.group(2).strip())
        elif m:
            cand = (int(m.group(1)), m.group(2).strip().strip('"'))
        elif m2:
            cand = (int(m2.group(1)), m2.group(2).strip().strip('"'))
        if cand and cand[1] and not cand[1].isdigit():
            pairs[cand[0]] = cand[1]
    return pairs


def main():
    files = []
    for pat in sys.argv[1:]:
        files.extend(glob.glob(pat))
    files = sorted(set(files))
    if not files:
        # default: everything in gemini_results/
        files = sorted(glob.glob(os.path.join(HERE, 'gemini_results', '*')))
    if not files:
        print('No result files given. Put Gemini replies in gemini_results/ or pass paths.')
        return

    manifest = {}
    with open(MANIFEST, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            o = json.loads(line)
            manifest[o['id']] = o['ur']

    total_new = 0
    per_file = []
    with open(CACHE, 'a', encoding='utf-8') as cf:
        for fp in files:
            if os.path.isdir(fp):
                continue
            try:
                with open(fp, 'r', encoding='utf-8-sig') as f:
                    text = f.read()
            except Exception as e:
                print(f'SKIP {fp}: {e}')
                continue
            pairs = parse_pairs(text)
            added = 0
            for i, en in pairs.items():
                ur = manifest.get(i)
                if ur and en.strip():
                    cf.write(json.dumps([ur, en.strip()], ensure_ascii=False) + '\n')
                    added += 1
            per_file.append((os.path.basename(fp), len(pairs), added))
            total_new += added
    for name, parsed, added in per_file:
        print(f'{name}: parsed {parsed}, merged {added}')
    print(f'TOTAL merged: {total_new:,} translations -> {CACHE}')


if __name__ == '__main__':
    main()
