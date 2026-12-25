#!/usr/bin/env python3
"""
High-Accuracy Sentence-Level Urdu -> English Bilingual Builder for data.AM
--------------------------------------------------------------------------
Uses full-sentence Google Translate batching (4,400 chars per POST) with
automatic resumable checkpointing (pdf_gtrans_cache.jsonl).

Usage:
    pip install requests
    python finish_translation.py --input data.AM --output data_bilingual.AM

Already includes 82,687 pre-translated sentences (covering 100,544 of 221,900 lines)
in pdf_gtrans_cache.jsonl so it resumes from there automatically.
If Google Translate temporarily rate-limits (HTTP 429), simply re-run the same
command later or switch networks/Colab — zero progress is ever lost.
"""

import os
import re
import json
import html
import time
import random
import argparse
import threading
import requests
from concurrent.futures import ThreadPoolExecutor, as_completed, TimeoutError as FuturesTimeout

anchor_re = re.compile(r'^[\ufeff]*<a href=["\']([^"\']+)["\']>(.*)</a>$')
urdu_re = re.compile(r'[\u0600-\u06FF\u0750-\u077F\uFB50-\uFDFF\uFE70-\uFEFF]')

EXACT_GLOSSARY = {
    'فہرست': 'Table of Contents',
    'فہرست مضامین': 'Table of Contents',
    'مقدمہ': 'Introduction',
    'تعارف': 'Introduction',
    'تمہید': 'Preface',
    'پیش لفظ': 'Foreword',
    'عرض ناشر': 'Publisher Note',
    'سنت': 'Sunnah',
    'دیت': 'Diyat (Blood Money)',
    'قصاص': 'Qisas (Retribution)',
    'وضو': 'Wudu (Ablution)',
    'غسل': 'Ghusl (Ritual Bath)',
    'تیمم': 'Tayammum (Dry Ablution)',
    'نماز': 'Prayer (Namaz)',
    'روزہ': 'Fasting (Roza)',
    'زکوۃ': 'Zakat',
    'زکوٰۃ': 'Zakat',
    'زکات': 'Zakat',
    'حج': 'Hajj',
    'عمرہ': 'Umrah',
    'قربانی': 'Qurbani (Sacrifice)',
    'نکاح': 'Marriage (Nikah)',
    'طلاق': 'Divorce (Talaq)',
    'عدت': 'Iddah (Waiting Period)',
    'میراث': 'Inheritance (Miras)',
    'وصیت': 'Will (Wasiyyah)',
    'وقف': 'Waqf (Endowment)',
    'صدقہ': 'Charity (Sadaqah)',
    'جنازہ': 'Funeral (Janazah)',
}

_tls = threading.local()
_stop = threading.Event()
_rl_hits = 0
_rl_lock = threading.Lock()


def get_session():
    if not hasattr(_tls, 's'):
        s = requests.Session()
        s.headers.update({'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'})
        _tls.s = s
    return _tls.s


def escape_html_text(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def load_cache(cache_path):
    cache = dict(EXACT_GLOSSARY)
    if os.path.exists(cache_path):
        with open(cache_path, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    k, v = json.loads(line)
                    cache[k] = v
                except Exception:
                    pass
    return cache


def gtrans_batch(texts, delay=0.5, depth=0):
    global _rl_hits
    if _stop.is_set():
        return None
    cleaned = [re.sub(r'[\r\n\v\f\u0085\u2028\u2029]+', ' ', t).strip() for t in texts]
    joined = '\n'.join(cleaned)
    url = 'https://translate.googleapis.com/translate_a/single'
    params = {'client': 'gtx', 'sl': 'ur', 'tl': 'en', 'dt': 't'}

    for attempt in range(5):
        if _stop.is_set():
            return None
        try:
            r = get_session().post(url, params=params, data={'q': joined}, timeout=25)
            if r.status_code == 429:
                with _rl_lock:
                    _rl_hits += 1
                    hits = _rl_hits
                if hits >= 8:
                    _stop.set()
                    return None
                wait = 4.0 * (attempt + 1) + random.uniform(0.5, 2.0)
                print(f"  [429] Rate limited, backing off {wait:.1f}s...", flush=True)
                time.sleep(wait)
                continue
            r.raise_for_status()
            data = r.json()
            full = ''.join(seg[0] for seg in data[0] if seg[0])
            parts = full.split('\n')
            if len(parts) == len(cleaned):
                time.sleep(delay + random.uniform(0.05, 0.2))
                return [p.strip() for p in parts]
            if len(cleaned) > 1 and depth < 3:
                mid = len(cleaned) // 2
                left = gtrans_batch(cleaned[:mid], delay, depth + 1)
                right = gtrans_batch(cleaned[mid:], delay, depth + 1)
                if left is None or right is None:
                    return None
                return left + right
            if len(cleaned) <= 12:
                out = []
                for item in cleaned:
                    r1 = get_session().post(url, params=params, data={'q': item}, timeout=15)
                    if r1.status_code == 200:
                        d1 = r1.json()
                        out.append(''.join(seg[0] for seg in d1[0] if seg[0]).replace('\n', ' ').strip())
                    else:
                        return None
                return out
            return None
        except Exception:
            time.sleep(2.0 * (attempt + 1))
    return None


def main():
    parser = argparse.ArgumentParser(description='Finish full-sentence Urdu -> English translation for data.AM')
    parser.add_argument('--input', default='data.AM', help='Input data.AM path')
    parser.add_argument('--output', default='data_final.AM', help='Output bilingual data.AM path')
    parser.add_argument('--cache', default='pdf_gtrans_cache.jsonl', help='Resumable JSONL cache path')
    parser.add_argument('--workers', type=int, default=2, help='Concurrent workers (2-3 recommended to avoid 429)')
    parser.add_argument('--delay', type=float, default=0.5, help='Delay (seconds) after each batch per worker')
    args = parser.parse_args()

    cache = load_cache(args.cache)
    print(f"Loaded {len(cache):,} cached sentence translations from {args.cache}", flush=True)

    unique_strings = set()
    total_lines = 0
    with open(args.input, 'r', encoding='utf-8') as f:
        for line in f:
            total_lines += 1
            m = anchor_re.match(line.rstrip('\r\n'))
            if not m:
                continue
            text = m.group(2).split(' | ', 1)[0]
            topic, book_part = text.rsplit(' : ', 1) if ' : ' in text else (text, '')
            t_clean = html.unescape(topic).strip()
            if t_clean and len(urdu_re.findall(t_clean)) >= 2 and t_clean not in cache:
                unique_strings.add(t_clean)
            book = re.sub(r'\s*صفحہ\s*:?\s*\d+.*$', '', html.unescape(book_part)).strip()
            if book and len(urdu_re.findall(book)) >= 2 and book not in cache:
                unique_strings.add(book)

    todo = sorted(unique_strings, key=len)
    print(f"Total lines: {total_lines:,} | Remaining unique sentences: {len(todo):,}", flush=True)

    if todo:
        batches = []
        cur_b, cur_len = [], 0
        for s in todo:
            if cur_b and (cur_len + len(s) + 1 > 4400 or len(cur_b) >= 200):
                batches.append(cur_b)
                cur_b, cur_len = [s], len(s)
            else:
                cur_b.append(s)
                cur_len += len(s) + 1
        if cur_b:
            batches.append(cur_b)

        print(f"Translating {len(batches):,} batches (~4,400 chars each) with {args.workers} workers...", flush=True)
        done_b = 0
        done_i = 0
        t0 = time.time()
        lock = threading.Lock()

        with open(args.cache, 'a', encoding='utf-8') as cf:
            with ThreadPoolExecutor(max_workers=args.workers) as ex:
                idx = 0
                in_flight = {}
                while idx < len(batches) and len(in_flight) < args.workers * 2:
                    in_flight[ex.submit(gtrans_batch, batches[idx], args.delay)] = batches[idx]
                    idx += 1

                while in_flight:
                    try:
                        for fut in as_completed(list(in_flight.keys()), timeout=90):
                            batch = in_flight.pop(fut)
                            res = fut.result()
                            if res is not None:
                                with lock:
                                    for src, tr_text in zip(batch, res):
                                        cache[src] = tr_text
                                        cf.write(json.dumps([src, tr_text], ensure_ascii=False) + '\n')
                                    cf.flush()
                                done_b += 1
                                done_i += len(batch)
                                if done_b % 25 == 0 or done_b == len(batches):
                                    dt = time.time() - t0
                                    print(f"  Batch {done_b}/{len(batches)} | +{done_i:,} sentences ({done_i/max(dt,0.01):.1f}/s)", flush=True)
                            if not _stop.is_set() and idx < len(batches):
                                in_flight[ex.submit(gtrans_batch, batches[idx], args.delay)] = batches[idx]
                                idx += 1
                            break
                    except FuturesTimeout:
                        print("\nStalled: Google throttling is holding connections open (this IP).", flush=True)
                        print("All progress is saved in the cache — re-run the same command to resume.", flush=True)
                        cf.flush()
                        os._exit(1)

        rem = sum(1 for s in todo if s not in cache)
        if rem > 0:
            print(f"\nPaused (rate limit). Saved all progress! {rem:,} sentences remaining — re-run the same command to resume.", flush=True)
            return

    print(f"\nAll sentences translated! Writing {args.output}...", flush=True)
    written = 0
    with open(args.input, 'r', encoding='utf-8') as fin, open(args.output, 'w', encoding='utf-8') as fout:
        for line in fin:
            raw = line.rstrip('\r\n')
            bom = '\ufeff' if raw.startswith('\ufeff') else ''
            body = raw[len(bom):]
            single_quote = "href='" in body
            m = anchor_re.match(body)
            if not m:
                fout.write(raw + '\n')
                written += 1
                continue
            url, raw_text = m.groups()
            text = raw_text.split(' | ', 1)[0]
            topic, book_part = text.rsplit(' : ', 1) if ' : ' in text else (text, '')
            t_clean = html.unescape(topic).strip()
            book = re.sub(r'\s*صفحہ\s*:?\s*\d+.*$', '', html.unescape(book_part)).strip()

            en_topic = cache.get(t_clean, '').strip()
            en_book = cache.get(book, '').strip()
            if en_topic and en_book:
                en_part = f"{en_topic} : {en_book}"
            else:
                en_part = en_topic or en_book

            new_text = f"{text} | {escape_html_text(en_part)}" if en_part else text
            q = "'" if single_quote else '"'
            fout.write(f'{bom}<a href={q}{url}{q}>{new_text}</a>\n')
            written += 1

    print(f"DONE! Wrote {written:,} bilingual entries to {args.output}", flush=True)


if __name__ == '__main__':
    main()
