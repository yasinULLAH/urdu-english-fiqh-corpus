import json
import os

import nodriver as uc

CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
PROFILE = os.path.join(os.environ.get('TEMP', '.'), 'opencode', 'chrome_diag_profile')

SAMPLE = 'تفریق بسسبب حرمت مصادرت\nبیعانہ کی رقم ضبط کرنا'

JS_Y_PERF = r"""
(async () => {
  const src = document.querySelectorAll('[contenteditable="true"]')[0];
  src.focus();
  document.execCommand('selectAll', false, null);
  document.execCommand('insertText', false, window.__q);
  src.dispatchEvent(new Event('input', {bubbles: true}));
  await new Promise(r => setTimeout(r, 6000));
  const urls = performance.getEntriesByType('resource')
    .map(e => e.name)
    .filter(n => /tr\.json|translate|api/i.test(n));
  return JSON.stringify({urls: urls.slice(-8),
                         cookies: document.cookie.slice(0, 200)});
})()
"""

JS_BING = r"""
(async () => {
  const out = {};
  out.editors = [...document.querySelectorAll('textarea, [contenteditable="true"], [role="textbox"]')]
    .slice(0, 8).map(e => ({tag: e.tagName, id: e.id, aria: e.getAttribute('aria-label'),
                            cls: String(e.className).slice(0, 40)}));
  const src = document.querySelector('#EdgeInput textarea, #InputTextArea, [contenteditable="true"], textarea');
  if (!src) { out.error = 'no input'; return JSON.stringify(out); }
  out.used = {tag: src.tagName, id: src.id};
  if (src.tagName === 'TEXTAREA') {
    const setter = Object.getOwnPropertyDescriptor(window.HTMLTextAreaElement.prototype, 'value').set;
    setter.call(src, window.__q);
    src.dispatchEvent(new Event('input', {bubbles: true}));
  } else {
    src.focus();
    document.execCommand('selectAll', false, null);
    document.execCommand('insertText', false, window.__q);
    src.dispatchEvent(new Event('input', {bubbles: true}));
  }
  await new Promise(r => setTimeout(r, 7000));
  out.outputs = [...document.querySelectorAll(
      '#txtArea, [id*="output" i], [aria-label*="ranslation"], [class*="output" i], [class*="ranslat" i] div, [class*="ranslat" i] span')]
    .slice(0, 10).map(e => ({tag: e.tagName, id: e.id, cls: String(e.className).slice(0, 40),
                             text: (e.textContent || '').slice(0, 200)}));
  out.netUrls = performance.getEntriesByType('resource').map(e => e.name)
    .filter(n => /translate|ttranslate|api/i.test(n)).slice(-6);
  return JSON.stringify(out);
})()
"""


async def main():
    browser = await uc.start(
        headless=False, browser_executable_path=CHROME,
        browser_args=[f'--user-data-dir={PROFILE}', '--window-size=1200,800',
                      '--no-first-run', '--lang=en'])
    # --- Yandex: capture API URL from performance ---
    tab = await browser.get('https://translate.yandex.com/en/?source_lang=ur&target_lang=en')
    await tab.sleep(6)
    await tab.evaluate(f"window.__q = {json.dumps(SAMPLE, ensure_ascii=False)}", False, True)
    r = await tab.evaluate(JS_Y_PERF, True, True)
    print('YANDEX PERF:', str(r)[:900])

    # --- Bing: discover selectors ---
    tab2 = await browser.get('https://www.bing.com/translator', new_tab=True)
    await tab2.sleep(6)
    await tab2.evaluate(f"window.__q = {json.dumps(SAMPLE, ensure_ascii=False)}", False, True)
    r2 = await tab2.evaluate(JS_BING, True, True)
    print('BING:', str(r2)[:1500])
    try:
        browser.stop()
    except Exception:
        pass


uc.loop().run_until_complete(main())
