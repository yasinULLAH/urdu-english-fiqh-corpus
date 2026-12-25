import asyncio
import json
import os
import re

import nodriver as uc

CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
PROFILE = os.path.join(os.environ.get('TEMP', '.'), 'opencode', 'chrome_trans_profile')

JS_DIAG = r"""
(async () => {
  const out = {url: location.href, title: document.title};
  if (/consent\.google|consent\.youtube/.test(location.href)) {
    const btn = [...document.querySelectorAll('button, form button, [role=button]')]
      .find(b => /accept all|i agree|reject all/i.test(b.textContent || ''));
    if (btn) { btn.click(); await new Promise(r => setTimeout(r, 5000)); }
    out.url = location.href; out.title = document.title;
  }
  out.textareas = [...document.querySelectorAll('textarea')].map(t => ({
    aria: t.getAttribute('aria-label'), id: t.id, cls: String(t.className).slice(0, 60)}));
  const ta = document.querySelector('textarea[aria-label="Source text"]')
          || document.querySelector('textarea');
  if (!ta) { out.error = 'no textarea'; return JSON.stringify(out); }
  const setter = Object.getOwnPropertyDescriptor(window.HTMLTextAreaElement.prototype, 'value').set;
  setter.call(ta, 'وضو فرض کیا گیا ہے');
  ta.dispatchEvent(new Event('input', {bubbles: true}));
  await new Promise(r => setTimeout(r, 5000));
  out.sourceAfter = ta.value.slice(0, 80);
  out.results = [...document.querySelectorAll(
      '[aria-live="polite"], [aria-label="Translation"], div[lang="en"], span[class*="ryNqvb"], div[class*="result" i], [data-test*="result" i]')]
    .slice(0, 12).map(e => ({
      tag: e.tagName, aria: e.getAttribute('aria-live') || e.getAttribute('aria-label'),
      lang: e.getAttribute('lang'), cls: String(e.className).slice(0, 50),
      text: (e.textContent || '').slice(0, 100)}));
  return JSON.stringify(out);
})()
"""


async def main():
    browser = await uc.start(
        headless=False, browser_executable_path=CHROME,
        browser_args=[f'--user-data-dir={PROFILE}', '--window-size=1200,800',
                      '--no-first-run', '--lang=en'])
    tab = await browser.get('https://translate.google.com/?sl=ur&tl=en&op=translate')
    await tab.sleep(5)
    diag = await tab.evaluate(JS_DIAG, True, True)
    print('DIAG:', diag)
    src = await tab.evaluate('document.documentElement.outerHTML', False, True)
    keys = re.findall(r'AIzaSy[A-Za-z0-9_-]{30,}', src or '')
    print('API keys found:', [k[:15] + '...' for k in set(keys)][:5])
    for marker in ['translate-pa', 'batchexecute', 'translateHtml']:
        print(f'"{marker}" in page:', bool(re.search(marker, src or '')))
    await tab.sleep(2)
    try:
        browser.stop()
    except Exception:
        pass


uc.loop().run_until_complete(main())
