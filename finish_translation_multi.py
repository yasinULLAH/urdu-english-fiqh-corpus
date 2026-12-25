#!/usr/bin/env python3
"""
Multi-Engine Urdu -> English finisher for data.AM
-------------------------------------------------
Runs THREE independent real-Chrome instances in parallel, one per engine:
  1. Google  (translate.google.com UI  - proven fast lane)
  2. Yandex  (translate.yandex.com UI)
  3. Bing    (www.bing.com/translator UI)

Each engine gets its own browser process + profile (no CDP contention),
its own slice of the remaining sentences, and appends to the SAME
pdf_gtrans_cache.jsonl cache (dedup automatic, zero progress lost).

Alignment uses @@N@@ markers (survives engines that strip newlines),
with newline-split and per-sentence fallbacks.

Usage:
    python finish_translation_multi.py                # all three engines
    python finish_translation_multi.py --limit 12     # smoke test
    python finish_translation_multi.py --engines google,yandex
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
import nodriver.cdp.input_ as cdp_input

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from finish_translation import anchor_re, urdu_re, load_cache  # noqa: E402

CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
BASE_PROFILE = os.path.join(os.environ.get('TEMP', '.'), 'opencode')

_norm = lambda x: re.sub(r'\s+', ' ', x).strip()
MARK = '@@{}@@'

ENGINE_URLS = {
    'google': 'https://translate.google.com/?sl=ur&tl=en&op=translate',
    'yandex': 'https://translate.yandex.com/en/?source_lang=ur&target_lang=en',
    'bing':   'https://www.bing.com/translator/?from=ur&to=en',
}
ENGINE_LIMITS = {'google': (4400, 180), 'yandex': (1200, 8), 'bing': (3000, 120)}
# yandex: markers get mangled -> small per-sentence batches, no markers
ENGINE_USE_MARKERS = {'google': True, 'yandex': False, 'bing': True}

# ---------------- per-engine JS ----------------

JS_SETQ = "window.__q = {q}; window.__prev = {prev}; 'ok'"

# GOOGLE (textarea + ryNqvb spans) - proven
JS_G_TYPE = r"""
(() => {
  const ta = document.querySelector('textarea[aria-label="Source text"]') || document.querySelector('textarea');
  if (!ta) return 'NO_TA';
  const setter = Object.getOwnPropertyDescriptor(window.HTMLTextAreaElement.prototype, 'value').set;
  setter.call(ta, window.__q);
  ta.dispatchEvent(new Event('input', {bubbles: true}));
  return 'OK';
})()
"""
JS_G_READ = r"""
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

# Per-engine TYPE scripts (proven paths; window.__q holds the text)
JS_TYPE_ENGINE = {
    'google': r"""
(() => {
  const ta = document.querySelector('textarea[aria-label="Source text"]') || document.querySelector('textarea');
  if (!ta) return 'NO_TA';
  const setter = Object.getOwnPropertyDescriptor(window.HTMLTextAreaElement.prototype, 'value').set;
  setter.call(ta, window.__q);
  ta.dispatchEvent(new Event('input', {bubbles: true}));
  return 'OK';
})()
""",
    'yandex': r"""
(() => {
  const e = [...document.querySelectorAll('[contenteditable="true"]')][0];
  if (!e) return 'NO_TA';
  e.focus();
  document.execCommand('selectAll', false, null);
  document.execCommand('insertText', false, window.__q);
  e.dispatchEvent(new Event('input', {bubbles: true}));
  return 'OK';
})()
""",
    'bing': r"""
(() => {
  const e = document.querySelector('#tta_input_ta');
  if (!e) return 'NO_TA';
  e.focus();
  document.execCommand('selectAll', false, null);
  document.execCommand('insertText', false, window.__q);
  e.dispatchEvent(new Event('input', {bubbles: true}));
  return 'OK';
})()
""",
}

JS_CLEAR_ENGINE = {
    'google': r"""
(() => {
  const ta = document.querySelector('textarea[aria-label="Source text"]') || document.querySelector('textarea');
  if (!ta) return 'NO_TA';
  const setter = Object.getOwnPropertyDescriptor(window.HTMLTextAreaElement.prototype, 'value').set;
  setter.call(ta, '');
  ta.dispatchEvent(new Event('input', {bubbles: true}));
  return 'OK';
})()
""",
    'yandex': r"""
(() => {
  const e = [...document.querySelectorAll('[contenteditable="true"]')][0];
  if (!e) return 'NO_TA';
  e.focus();
  document.execCommand('selectAll', false, null);
  document.execCommand('delete', false, null);
  return 'OK';
})()
""",
    'bing': r"""
(() => {
  const e = document.querySelector('#tta_input_ta');
  if (!e) return 'NO_TA';
  e.focus();
  document.execCommand('selectAll', false, null);
  document.execCommand('delete', false, null);
  return 'OK';
})()
""",
}
JS_Y_READ = r"""
(async () => {
  const prev = window.__prev || '\u0001';
  const get = () => (document.querySelector('pre#translation') || {innerText: ''}).innerText || '';
  let lastSeen = null;
  for (let i = 0; i < 50; i++) {
    await new Promise(r => setTimeout(r, 450));
    const t = get().trim();
    if (!t) continue;
    if (t !== prev && t === lastSeen) return JSON.stringify([t]);
    lastSeen = t;
  }
  const t = get().trim();
  return JSON.stringify(t ? [t] : []);
})()
"""

# BING (div#tta_input_ta + div#tta_output_ta)
JS_B_READ = r"""
(async () => {
  const prev = window.__prev || '\u0001';
  const get = () => { const o = document.querySelector('#tta_output_ta'); return o ? (o.innerText || '') : ''; };
  let lastSeen = null;
  for (let i = 0; i < 50; i++) {
    await new Promise(r => setTimeout(r, 450));
    const t = get().trim();
    if (!t || t === '...') continue;
    if (t !== prev && t === lastSeen) return JSON.stringify([t]);
    lastSeen = t;
  }
  const t = get().trim();
  return JSON.stringify((t && t !== '...') ? [t] : []);
})()
"""

JS_WAIT_TA = {
    'google': r"""
(async () => {
  for (let i = 0; i < 30; i++) {
    if (document.querySelector('textarea[aria-label="Source text"], textarea')) return 'OK';
    await new Promise(r => setTimeout(r, 1000));
  }
  return 'NO_TA';
})()
""",
    'yandex': r"""
(async () => {
  for (let i = 0; i < 30; i++) {
    if (document.querySelectorAll('[contenteditable="true"]').length) return 'OK';
    await new Promise(r => setTimeout(r, 1000));
  }
  return 'NO_TA';
})()
""",
    'bing': r"""
(async () => {
  for (let i = 0; i < 30; i++) {
    if (document.querySelector('#tta_input_ta')) return 'OK';
    await new Promise(r => setTimeout(r, 1000));
  }
  return 'NO_TA';
})()
""",
}

ENGINE_JS = {
    'google': JS_G_READ,
    'yandex': JS_Y_READ,
    'bing':   JS_B_READ,
}


def split_marker_output(text, n):
    """Split a marker-prefixed translation back into n parts. None if markers missing/broken."""
    if '@@' not in text:
        return None
    parts = re.split(r'@@\s*(\d{1,4})\s*@@', text)
    # parts: [pre, idx1, txt1, idx2, txt2, ...]
    got = {}
    for i in range(1, len(parts) - 1, 2):
        try:
            got[int(parts[i])] = parts[i + 1].strip()
        except (ValueError, IndexError):
            return None
    if len(got) != n or sorted(got) != list(range(1, n + 1)):
        return None
    return [got[i] for i in range(1, n + 1)]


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


def make_batches(todo, max_chars, max_sents):
    batches, cur, cur_len = [], [], 0
    for s in todo:
        if cur and (cur_len + len(s) + 8 > max_chars or len(cur) >= max_sents):
            batches.append(cur)
            cur, cur_len = [s], len(s)
        else:
            cur.append(s)
            cur_len += len(s) + 8
    if cur:
        batches.append(cur)
    return batches


class EngineWorker:
    def __init__(self, name, tab, browser):
        self.name = name
        self.base = re.sub(r'\d+$', '', name)
        self.tab = tab
        self.browser = browser
        self.url = ENGINE_URLS[self.base]
        self.last_joined = ''
        self.js_read = ENGINE_JS[self.base]
        self.use_markers = ENGINE_USE_MARKERS[self.base]

    async def eval(self, js, await_promise=False, timeout=30):
        return await asyncio.wait_for(self.tab.evaluate(js, await_promise, True), timeout=timeout)

    async def ready(self):
        return await self.eval(JS_WAIT_TA[self.base], True, 45) == 'OK'

    async def warmup(self):
        for attempt in range(4):
            try:
                if await self.ui_call('السلام علیکم') is not None:
                    return True
            except asyncio.TimeoutError:
                pass
            await asyncio.sleep(2)
            if attempt >= 1:
                try:
                    await self.tab.close()
                except Exception:
                    pass
                try:
                    self.tab = await self.browser.get(self.url, new_tab=True)
                    await asyncio.sleep(4)
                    await self.ready()
                    self.last_joined = ''
                except Exception:
                    pass
        return False

    async def type_and_submit(self, text):
        """Set window.__q, clear the editor, type via proven per-engine JS."""
        await self.eval(JS_SETQ.replace('{q}', json.dumps(text, ensure_ascii=False))
                               .replace('{prev}', json.dumps(self.last_joined, ensure_ascii=False)),
                        False, 20)
        r = await self.eval(JS_CLEAR_ENGINE[self.base], False, 20)
        if r != 'OK':
            return False
        r = await self.eval(JS_TYPE_ENGINE[self.base], False, 25)
        if r != 'OK':
            return False
        # keyboard fallback for engines whose editor ignored execCommand
        if self.name in ('yandex', 'bing'):
            await asyncio.sleep(0.5)
        return True

    async def ui_call(self, text):
        """Returns list of raw output strings (spans/blob) or None."""
        try:
            if not await self.type_and_submit(text):
                return None
            spans = json.loads(await self.eval(self.js_read, True, 75))
            if not spans and self.name in ('yandex', 'bing'):
                # real keyboard events fallback
                await self.eval(JS_CLEAR_ENGINE[self.name], False, 20)
                await asyncio.sleep(0.3)
                await asyncio.wait_for(self.tab.send(cdp_input.insert_text(text=text)), timeout=30)
                spans = json.loads(await self.eval(self.js_read, True, 75))
        except asyncio.TimeoutError:
            raise
        except Exception:
            return None
        joined = '\u0001'.join(spans)
        if not spans or joined == self.last_joined:
            return None
        self.last_joined = joined
        return spans

    async def healthy(self):
        """Quick CDP liveness probe."""
        try:
            return await asyncio.wait_for(self.tab.evaluate("'1'", False, True), timeout=10) == '1'
        except Exception:
            return False

    async def ui_call(self, text):
        """Returns list of raw output strings (spans/blob) or None."""
        try:
            if not await self.type_and_submit(text):
                return None
            spans = json.loads(await self.eval(self.js_read, True, 75))
        except asyncio.TimeoutError:
            raise
        except Exception:
            return None
        joined = '\u0001'.join(spans)
        if not spans or joined == self.last_joined:
            return None
        self.last_joined = joined
        return spans

    async def translate_batch(self, batch, depth=0):
        n = len(batch)

        if not self.use_markers:
            # yandex: straight per-sentence (markers/newlines unreliable)
            out = []
            for item in batch:
                try:
                    sp = await self.ui_call(item)
                except asyncio.TimeoutError:
                    raise
                if not sp:
                    return None
                out.append(' '.join(sp).replace('\n', ' ').strip())
                await asyncio.sleep(0.35)
            return out

        marked = '\n'.join(f'{MARK.format(i + 1)} {s}' for i, s in enumerate(batch))
        try:
            spans = await self.ui_call(marked)
        except asyncio.TimeoutError:
            raise
        if spans:
            blob = ' '.join(spans)
            got = split_marker_output(blob, n)
            if got:
                return got
            # fallback: strip markers, newline split
            clean = re.sub(r'@@\s*\d{1,4}\s*@@', ' ', blob)
            parts = [p.strip() for p in clean.split('\n') if p.strip()]
            if len(parts) == n:
                return parts
        # fallback: no markers — plain join
        if not spans:
            try:
                spans = await self.ui_call('\n'.join(batch))
            except asyncio.TimeoutError:
                raise
            if spans:
                parts = [p.strip() for p in '\n'.join(spans).split('\n') if p.strip()]
                if len(parts) == n:
                    return parts

        if n > 1 and depth < 4:
            mid = n // 2
            left = await self.translate_batch(batch[:mid], depth + 1)
            right = await self.translate_batch(batch[mid:], depth + 1)
            if left and right:
                return left + right
            return None
        if n <= 10:
            out = []
            for item in batch:
                try:
                    sp = await self.ui_call(item)
                except asyncio.TimeoutError:
                    raise
                if not sp:
                    return None
                out.append(' '.join(sp).replace('\n', ' ').strip())
                await asyncio.sleep(0.3)
            return out
        return None


async def rebuild_browser(worker, stats):
    """Relaunch the whole browser process for this engine."""
    try:
        worker.browser.stop()
    except Exception:
        pass
    await asyncio.sleep(2)
    prof = os.path.join(BASE_PROFILE, f'chrome_prof_{worker.name}')
    os.makedirs(prof, exist_ok=True)
    worker.browser = await uc.start(
        headless=False, browser_executable_path=CHROME,
        browser_args=[f'--user-data-dir={prof}', '--window-size=1100,700',
                      '--no-first-run', '--lang=en'])
    worker.tab = await worker.browser.get(worker.url)
    await asyncio.sleep(4)
    ok = await worker.ready()
    worker.last_joined = ''
    print(f"  [{worker.name}] browser rebuilt: {ok}", flush=True)
    return ok


async def engine_loop(worker, batches, cf, cache, stats):
    name = worker.name
    if not await worker.ready():
        print(f"[{name}] source box never appeared — engine disabled this run.", flush=True)
        stats['engines_down'].add(name)
        return
    if not await worker.warmup():
        print(f"[{name}] warmup translation failed — engine disabled this run.", flush=True)
        stats['engines_down'].add(name)
        return
    print(f"[{name}] warmup OK — {len(batches):,} batches assigned.", flush=True)

    t0 = time.time()
    engine_done = 0
    for bi, batch in enumerate(batches, 1):
        if not await worker.healthy():
            print(f"  [{name}] browser dead — rebuilding...", flush=True)
            try:
                if not await rebuild_browser(worker, stats):
                    stats['engines_down'].add(name)
                    return
            except Exception as e:
                print(f"  [{name}] rebuild failed: {type(e).__name__}", flush=True)
                stats['engines_down'].add(name)
                return
        res = None
        need_heal = False
        for attempt in range(3):
            try:
                res = await worker.translate_batch(batch)
            except asyncio.TimeoutError:
                print(f"  [{name}] batch {bi} timeout", flush=True)
                need_heal = True
                res = None
            except Exception as e:
                print(f"  [{name}] batch {bi} error: {type(e).__name__}", flush=True)
                res = None
            if res is not None and all(r.strip() for r in res):
                break
            stats['streak'][name] = stats['streak'].get(name, 0) + 1
            if stats['streak'][name] >= 15:
                print(f"\n[{name}] 15 consecutive failures — engine paused for this run.", flush=True)
                stats['engines_down'].add(name)
                return
            if need_heal or attempt >= 1:
                need_heal = False
                try:
                    await worker.tab.close()
                except Exception:
                    pass
                try:
                    worker.tab = await worker.browser.get(worker.url, new_tab=True)
                    await asyncio.sleep(4)
                    ok = await worker.ready()
                    worker.last_joined = ''
                    print(f"  [{name}] tab healed: {ok}", flush=True)
                    if not ok:
                        stats['engines_down'].add(name)
                        return
                except Exception as e:
                    print(f"  [{name}] heal failed: {type(e).__name__}", flush=True)
            await asyncio.sleep((2, 8, 20)[min(attempt, 2)] + random.uniform(0, 2))

        if res is None or not all(r.strip() for r in res):
            print(f"  [{name}] batch {bi}: skipped this run.", flush=True)
            continue

        stats['streak'][name] = 0
        engine_done += 1
        stats['per_engine'][name] = stats['per_engine'].get(name, 0) + 1
        with stats['lock']:
            for src, tr in zip(batch, res):
                cache[src] = tr
                cf.write(json.dumps([src, tr], ensure_ascii=False) + '\n')
            cf.flush()
            stats['done'] += 1
            stats['sents'] += len(batch)
            if engine_done == 1:
                print(f"  [{name}] FIRST BATCH OK (+{len(batch)} sentences)", flush=True)
            if stats['done'] % 15 == 0 or stats['done'] == stats['total']:
                dt = time.time() - stats['t0']
                eta = (stats['total'] - stats['done']) * dt / max(stats['done'], 1)
                pe = ' '.join(f"{k}:{v}" for k, v in sorted(stats['per_engine'].items()))
                print(f"  TOTAL Batch {stats['done']}/{stats['total']} ({pe}) | +{stats['sents']:,} sentences "
                      f"({stats['sents']/max(dt,0.01):.1f}/s) | ETA {eta/60:.0f} min", flush=True)
        await asyncio.sleep(random.uniform(0.5, 1.1))


async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--input', default='data.AM')
    ap.add_argument('--output', default='data_bilingual.AM')
    ap.add_argument('--cache', default='pdf_gtrans_cache.jsonl')
    ap.add_argument('--limit', type=int, default=0)
    ap.add_argument('--engines', default='google,yandex,bing',
                    help='Comma list; duplicates allowed, e.g. google,google,google,bing')
    args = ap.parse_args()

    engines = []
    seen = set()
    for e in args.engines.split(','):
        e = e.strip()
        if not e or re.sub(r'\d+$', '', e) not in ENGINE_URLS:
            continue
        label, n = e, 2
        while label in seen:
            label = f'{e}{n}'
            n += 1
        seen.add(label)
        engines.append(label)  # duplicates -> google, google2, google3...
    if not engines:
        engines = ['google', 'yandex', 'bing']
    cache = load_cache(args.cache)
    print(f"Loaded {len(cache):,} cached translations", flush=True)
    total, todo = scan_todo(args, cache)
    print(f"Total lines: {total:,} | Remaining unique sentences: {len(todo):,}", flush=True)
    if not todo:
        print("Nothing to translate — writing output...", flush=True)
        write_output(args)
        return

    # interleave: assign every k-th batch to each engine (single global batch set)
    all_batches = make_batches(todo, 4400, 180)
    assigned = {name: [] for name in engines}
    for i, b in enumerate(all_batches):
        assigned[engines[i % len(engines)]].append(b)

    print(f"{len(all_batches):,} batches total across engines: {', '.join(engines)}", flush=True)

    import threading
    stats = {'done': 0, 'sents': 0, 'total': len(all_batches), 't0': time.time(),
             'streak': {}, 'engines_down': set(), 'per_engine': {}, 'lock': threading.Lock()}

    tabs = []
    try:
        for name in engines:
            base = re.sub(r'\d+$', '', name)          # engine type (google/yandex/bing)
            prof = os.path.join(BASE_PROFILE, f'chrome_prof_{name}')
            os.makedirs(prof, exist_ok=True)
            b = await uc.start(
                headless=False, browser_executable_path=CHROME,
                browser_args=[f'--user-data-dir={prof}', '--window-size=1100,700',
                              '--no-first-run', '--lang=en'])
            t = await b.get(ENGINE_URLS[base])
            tabs.append((name, b, t))
            await asyncio.sleep(5)  # stagger launches
        await asyncio.sleep(3)
        print(f"{len(tabs)} engine browser(s) started.", flush=True)

        finished = True
        with open(args.cache, 'a', encoding='utf-8') as cf:
            tasks = []
            for name, b, t in tabs:
                w = EngineWorker(name, t, b)
                tasks.append(asyncio.create_task(engine_loop(w, assigned[name], cf, cache, stats)))
            await asyncio.gather(*tasks)
            finished = len(stats['engines_down']) == 0

        for _, b, _ in tabs:
            try:
                b.stop()
            except Exception:
                pass

        if finished and not args.limit:
            print("\nAll batches translated! Writing output...", flush=True)
            write_output(args)
        else:
            rem = sum(1 for s in todo if s not in cache)
            print(f"\nPaused with {rem:,} sentences remaining — progress saved, "
                  f"re-run to resume. (Engines down: {sorted(stats['engines_down']) or 'none'})", flush=True)
    finally:
        for name, b, _ in tabs:
            try:
                b.stop()
            except Exception:
                pass


def write_output(args):
    subprocess.run([sys.executable,
                    os.path.join(os.path.dirname(os.path.abspath(__file__)), 'finish_translation.py'),
                    '--input', args.input, '--output', args.output, '--cache', args.cache],
                   cwd=os.path.dirname(os.path.abspath(__file__)) or '.')


if __name__ == '__main__':
    uc.loop().run_until_complete(main())
