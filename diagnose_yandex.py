import json
import os

import nodriver as uc

CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
PROFILE = os.path.join(os.environ.get('TEMP', '.'), 'opencode', 'chrome_trans_profile')

SAMPLE = 'تفریق بسسبب حرمت مصادرت\nبیعانہ کی رقم ضبط کرنا\nآواز دار گھڑی مسجد میں'

YANDEX_JS = r"""
(async () => {
  const out = {url: location.href};
  let ta = null;
  for (let i = 0; i < 20; i++) {
    ta = document.querySelector('#textarea') || document.querySelector('textarea');
    if (ta) break;
    await new Promise(r => setTimeout(r, 1000));
  }
  if (!ta) { out.error = 'no textarea'; return JSON.stringify(out); }
  const setter = Object.getOwnPropertyDescriptor(window.HTMLTextAreaElement.prototype, 'value').set;
  setter.call(ta, window.__q);
  ta.dispatchEvent(new Event('input', {bubbles: true}));
  await new Promise(r => setTimeout(r, 6000));
  const cands = document.querySelectorAll('#translation, [data-test-attribute="translation-output"], div#dstArea span, textarea#output');
  out.results = [...cands].slice(0, 6).map(e => ({
    tag: e.tagName, id: e.id, cls: String(e.className).slice(0, 40),
    text: (e.value || e.textContent || '').slice(0, 200)}));
  out.spans = [...document.querySelectorAll('span:not(:empty)')]
    .map(s => (s.textContent || '').trim())
    .filter(t => t.length > 10 && /[a-z]/i.test(t) && !/yandex|translate/i.test(t))
    .slice(0, 5);
  return JSON.stringify(out);
})()
"""


async def main():
    browser = await uc.start(
        headless=False, browser_executable_path=CHROME,
        browser_args=[f'--user-data-dir={PROFILE}', '--window-size=1200,800',
                      '--no-first-run', '--lang=en'])
    tab = await browser.get('https://translate.yandex.com/en/?source_lang=ur&target_lang=en')
    await tab.sleep(5)
    await tab.evaluate(f"window.__q = {json.dumps(SAMPLE)}", False, True)
    diag = await tab.evaluate(YANDEX_JS, True, True)
    print('YANDEX DIAG:', json.dumps(json.loads(diag), indent=1, ensure_ascii=False)[:2500])
    await tab.sleep(2)
    try:
        browser.stop()
    except Exception:
        pass


uc.loop().run_until_complete(main())
