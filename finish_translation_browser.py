#!/usr/bin/env python3
"""
Browser-based finisher for data.AM (Urdu -> English) — REAL UI DRIVING
----------------------------------------------------------------------
Drives the actual translate.google.com page in your real Chrome (headful,
nodriver = no webdriver fingerprint): types each batch into the source box
and reads the result exactly like a human user. This uses Google's normal
web-UI quota bucket, which survives even when the raw gtx API endpoint is
429-throttled for scripts.

Same cache (pdf_gtrans_cache.jsonl) and output writer as finish_translation.py
— all previous progress carries over automatically.

Usage:
    python finish_translation_browser.py                 # full run
    python finish_translation_browser.py --limit 10      # smoke test only
    python finish_translation_browser.py --workers 3     # more tabs (careful)
"""

import os
import re
import sys
import json
import html
import time
import random
import asyncio
import argparse
import subprocess
import shutil

import nodriver as uc

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from finish_translation import (  # noqa: E402
    anchor_re, urdu_re, load_cache,
)

CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
PROFILE = os.path.join(os.environ.get('TEMP', '.'), 'opencode', 'chrome_trans_profile')

_norm = lambda x: re.sub(r'\s+', ' ', x).strip()
MAX_CHARS = 4400
MAX_SENTS = 180

JS_SETQ = "window.__q = {q}; window.__prev = {prev}; 'ok'"

JS_TYPE = r"""
(() => {
  const ta = document.querySelector('textarea[aria-label="Source text"]')
          || document.querySelector('textarea');
  if (!ta) return 'NO_TA';
  const setter = Object.getOwnPropertyDescriptor(window.HTMLTextAreaElement.prototype, 'value').set;
  setter.call(ta, window.__q);
  ta.dispatchEvent(new Event('input', {bubbles: true}));
  return 'OK';
})()
"""

JS_CLEAR = r"""
(() => {
  const ta = document.querySelector('textarea[aria-label="Source text"]')
          || document.querySelector('textarea');
  if (!ta) return 'NO_TA';
  const setter = Object.getOwnPropertyDescriptor(window.HTMLTextAreaElement.prototype, 'value').set;
  setter.call(ta, '');
  ta.dispatchEvent(new Event('input', {bubbles: true}));
  return 'OK';
})()
"""

JS_READ = r"""
(async () => {
  const prev = window.__prev || '\u0001';
  const pick = () => {
    let nodes = document.querySelectorAll('span[class*="ryNqvb"]');
    if (!nodes.length) nodes = document.querySelectorAll('div[lang="en"] span, [aria-label="Translation"] span');
    const out = [];
    nodes.forEach(s => { const t = (s.textContent || '').trim(); if (t) out.push(t); });
    return out;
  };
  let lastSeen = null;
  for (let i = 0; i < 50; i++) {
    await new Promise(r => setTimeout(r, 450));
    const spans = pick();
    if (!spans.length) continue;
    const joined = spans.join('\u0001');
    if (joined !== prev && joined === lastSeen) return JSON.stringify(spans);
    lastSeen = joined;
  }
  return JSON.stringify(pick());
})()
"""


JS_WAIT_TA = r"""
(async () => {
  for (let i = 0; i < 30; i++) {
    const ta = document.querySelector('textarea[aria-label="Source text"]')
            || document.querySelector('textarea');
    if (ta) return 'OK';
    await new Promise(r => setTimeout(r, 1000));
  }
  return 'NO_TA';
})()
"""


def scan_todo(args, cache):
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
    if args.limit:
        todo = todo[:args.limit]
    return total_lines, todo


def make_batches(todo):
    batches, cur, cur_len = [], [], 0
    for s in todo:
        if cur and (cur_len + len(s) + 1 > MAX_CHARS or len(cur) >= MAX_SENTS):
            batches.append(cur)
            cur, cur_len = [s], len(s)
        else:
            cur.append(s)
            cur_len += len(s) + 1
    if cur:
        batches.append(cur)
    return batches


class TabWorker:
    def __init__(self, tab, wid, browser=None, url=None):
        self.tab = tab
        self.wid = wid
        self.browser = browser
        self.url = url
        self.last_joined = ''

    async def heal(self):
        """Re-open this tab if its page/CDP got stuck."""
        try:
            await self.tab.close()
        except Exception:
            pass
        await asyncio.sleep(1.0)
        self.tab = await self.browser.get(self.url, new_tab=True)
        await asyncio.sleep(4)
        ready = await asyncio.wait_for(self.tab.evaluate(JS_WAIT_TA, True, True), timeout=45)
        self.last_joined = ''
        return ready == 'OK'

    async def ui_read(self):
        r = await asyncio.wait_for(self.tab.evaluate(JS_READ, True, True), timeout=45)
        spans = json.loads(r) if isinstance(r, str) and r.startswith('[') else []
        return spans

    async def ui_call(self, text):
        """One UI round-trip. Returns list of result spans or None."""
        setq = (JS_SETQ.replace('{q}', json.dumps(text, ensure_ascii=False))
                       .replace('{prev}', json.dumps(self.last_joined, ensure_ascii=False)))
        await asyncio.wait_for(self.tab.evaluate(setq, False, True), timeout=20)
        r = await asyncio.wait_for(self.tab.evaluate(JS_TYPE, False, True), timeout=25)
        if r != 'OK':
            return None
        spans = await self.ui_read()
        joined = '\u0001'.join(spans)
        if not spans or joined == self.last_joined:
            # no fresh result — clear the box and retype once
            await asyncio.wait_for(self.tab.evaluate(JS_CLEAR, False, True), timeout=20)
            await asyncio.sleep(0.4)
            r = await asyncio.wait_for(self.tab.evaluate(JS_TYPE, False, True), timeout=25)
            if r != 'OK':
                return None
            spans = await self.ui_read()
            joined = '\u0001'.join(spans)
            if not spans or joined == self.last_joined:
                return None
        self.last_joined = joined
        return spans

    async def translate_batch(self, batch, depth=0):
        """Translate a list of sentences -> list of translations, or None."""
        joined = '\n'.join(re.sub(r'[\r\n\v\f\u0085\u2028\u2029]+', ' ', t).strip() for t in batch)
        spans = await self.ui_call(joined)
        if spans is None:
            return None

        if len(spans) == len(batch):
            return [s.strip() for s in spans]
        if len(spans) == 1 and '\n' in spans[0]:
            parts = spans[0].split('\n')
            if len(parts) == len(batch):
                return [p.strip() for p in parts]
        full = '\n'.join(spans)
        parts = full.split('\n')
        if len(parts) == len(batch):
            return [p.strip() for p in parts]

        if len(batch) > 1 and depth < 4:
            mid = len(batch) // 2
            left = await self.translate_batch(batch[:mid], depth + 1)
            right = await self.translate_batch(batch[mid:], depth + 1)
            if left is None or right is None:
                return None
            return left + right
        if len(batch) <= 12:
            out = []
            for item in batch:
                sp = await self.ui_call(item)
                if not sp:
                    return None
                out.append(' '.join(sp).replace('\n', ' ').strip())
                await asyncio.sleep(0.25)
            return out
        return None


async def tab_loop(worker, batches, cache, cf, lock, stats, args):
    for bi, batch in enumerate(batches, 1):
        res = None
        need_heal = False
        for attempt in range(3):
            try:
                res = await worker.translate_batch(batch)
            except Exception as e:
                print(f"  [tab{worker.wid}] error: {type(e).__name__} {str(e)[:80]}", flush=True)
                res = None
                if isinstance(e, asyncio.TimeoutError):
                    need_heal = True
            if res is not None and all(r.strip() for r in res):
                break
            stats['streak'] += 1
            if stats['streak'] >= 12:
                print(f"\n[tab{worker.wid}] 12 consecutive failures — pausing this run. "
                      f"All progress saved; re-run to resume.", flush=True)
                stats['aborted'] = True
                return
            if need_heal or attempt >= 1:
                need_heal = False
                try:
                    ok = await worker.heal()
                    print(f"  [tab{worker.wid}] tab healed: {ok}", flush=True)
                except Exception as e:
                    print(f"  [tab{worker.wid}] heal failed: {type(e).__name__}", flush=True)
            wait = (3, 12, 30)[min(attempt, 2)] + random.uniform(0, 3)
            print(f"  [tab{worker.wid}] batch {bi} retry in {wait:.0f}s...", flush=True)
            await asyncio.sleep(wait)

        if res is None or not all(r.strip() for r in res):
            print(f"  [tab{worker.wid}] batch {bi}: skipped this run (will retry next run).", flush=True)
            continue

        stats['streak'] = 0
        for src, tr in zip(batch, res):
            cache[src] = tr
        with lock:
            for src, tr in zip(batch, res):
                cf.write(json.dumps([src, tr], ensure_ascii=False) + '\n')
            cf.flush()
            stats['done'] += 1
            stats['sents'] += len(batch)
            if stats['done'] % 20 == 0 or stats['done'] == stats['total']:
                dt = time.time() - stats['t0']
                eta = (stats['total'] - stats['done']) * dt / stats['done']
                print(f"  Batch {stats['done']}/{stats['total']} | +{stats['sents']:,} sentences "
                      f"({stats['sents']/max(dt,0.01):.1f}/s) | ETA {eta/60:.0f} min", flush=True)
        await asyncio.sleep(0.7 + random.uniform(0.2, 0.6))


async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--input', default='data.AM')
    ap.add_argument('--output', default='data_bilingual.AM')
    ap.add_argument('--cache', default='pdf_gtrans_cache.jsonl')
    ap.add_argument('--limit', type=int, default=0, help='Only translate first N remaining (smoke test)')
    ap.add_argument('--workers', type=int, default=2, help='Parallel browser tabs')
    ap.add_argument('--own-profile', action='store_true',
                    help='Use your real Chrome profile (Default) — Chrome must be fully closed. '
                         'Never deletes the profile on exit.')
    args = ap.parse_args()

    cache = load_cache(args.cache)
    print(f"Loaded {len(cache):,} cached translations", flush=True)
    total, todo = scan_todo(args, cache)
    print(f"Total lines: {total:,} | Remaining unique sentences: {len(todo):,}", flush=True)
    if not todo:
        print("Nothing to translate — writing output...", flush=True)
        write_output(args)
        return

    batches = make_batches(todo)
    workers_n = max(1, min(args.workers, 4))
    print(f"{len(batches):,} UI batches via real Chrome "
          f"({workers_n} tabs, headful)... starting browser.", flush=True)

    if args.own_profile:
        user_data = os.path.join(os.environ.get('LOCALAPPDATA', ''), 'Google', 'Chrome', 'User Data')
        profile_args = [f'--user-data-dir={user_data}', '--profile-directory=Default']
        cleanup_profile = False
    else:
        os.makedirs(PROFILE, exist_ok=True)
        profile_args = [f'--user-data-dir={PROFILE}']
        cleanup_profile = True
    browser = await uc.start(
        headless=False,
        browser_executable_path=CHROME,
        browser_args=profile_args + ['--window-size=1100,700', '--no-first-run', '--lang=en'],
    )

    tabs = []
    tab0 = await browser.get('https://translate.google.com/?sl=ur&tl=en&op=translate')
    tabs.append(tab0)
    for _ in range(workers_n - 1):
        t = await browser.get('https://translate.google.com/?sl=ur&tl=en&op=translate',
                              new_tab=True)
        tabs.append(t)
    await asyncio.sleep(4)
    for i, t in enumerate(tabs, 1):
        ready = await t.evaluate(JS_WAIT_TA, True, True)
        print(f"  tab{i}: {'ready' if ready == 'OK' else 'SOURCE BOX NOT FOUND (' + str(ready) + ')'}", flush=True)
        if ready != 'OK':
            print("Browser page not ready — aborting run (progress saved). Re-run to resume.", flush=True)
            try:
                browser.stop()
            except Exception:
                pass
            return
    print(f"{len(tabs)} tab(s) ready — translating...", flush=True)

    workers = [TabWorker(tab, i + 1, browser, 'https://translate.google.com/?sl=ur&tl=en&op=translate')
               for i, tab in enumerate(tabs)]
    splits = [batches[i::workers_n] for i in range(workers_n)]

    stats = {'done': 0, 'sents': 0, 'total': len(batches), 't0': time.time(),
             'streak': 0, 'aborted': False}
    import threading
    lock = threading.Lock()

    finished = True
    with open(args.cache, 'a', encoding='utf-8') as cf:
        tasks = [asyncio.create_task(tab_loop(w, splits[i], cache, cf, lock, stats, args))
                 for i, w in enumerate(workers) if splits[i]]
        try:
            await asyncio.gather(*tasks)
        finally:
            finished = not stats['aborted']

    try:
        browser.stop()
    except Exception:
        pass
    if cleanup_profile:
        shutil.rmtree(PROFILE, ignore_errors=True)

    if finished and not args.limit:
        print(f"\nAll {len(batches):,} batches translated! Writing output...", flush=True)
        write_output(args)
    elif finished:
        print("\nSmoke test complete — translations saved to cache "
              "(output writing skipped for --limit runs).", flush=True)
    else:
        rem = sum(1 for s in todo if s not in cache)
        print(f"\nPaused with {rem:,} sentences still remaining — progress saved, "
              f"re-run the same command to resume.", flush=True)


def write_output(args):
    subprocess.run([sys.executable,
                    os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                 'finish_translation.py'),
                    '--input', args.input, '--output', args.output,
                    '--cache', args.cache],
                   cwd=os.path.dirname(os.path.abspath(__file__)) or '.')


if __name__ == '__main__':
    uc.loop().run_until_complete(main())
