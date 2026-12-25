import json
import os

import nodriver as uc

CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
PROFILE = os.path.join(os.environ.get('TEMP', '.'), 'opencode', 'chrome_diag_profile')

SAMPLE_N = ('1. تفریق بسسبب حرمت مصادرت\n'
            '2. بیعانہ کی رقم ضبط کرنا\n'
            '3. آواز دار گھڑی مسجد میں')
SAMPLE_P = ('تفریق بسسبب حرمت مصادرت۔\n'
            'بیعانہ کی رقم ضبط کرنا۔\n'
            'آواز دار گھڑی مسجد میں۔')

JS_Y4 = r"""
(async () => {
  const out = {};
  const src = document.querySelectorAll('[contenteditable="true"]')[0];
  src.focus();
  document.execCommand('selectAll', false, null);
  document.execCommand('insertText', false, window.__q);
  src.dispatchEvent(new Event('input', {bubbles: true}));
  for (let i = 0; i < 20; i++) {
    await new Promise(r => setTimeout(r, 500));
    const t = (document.querySelector('pre#translation') || {innerText: ''}).innerText || '';
    if (t.trim() && t.trim() === (out.last || '')) break;
    out.last = t.trim();
  }
  const pre = document.querySelector('pre#translation');
  out.innerText = pre ? pre.innerText : '';
  out.textContent = pre ? pre.textContent : '';
  return JSON.stringify(out);
})()
"""


async def main():
    browser = await uc.start(
        headless=False, browser_executable_path=CHROME,
        browser_args=[f'--user-data-dir={PROFILE}', '--window-size=1200,800',
                      '--no-first-run', '--lang=en'])
    tab = await browser.get('https://translate.yandex.com/en/?source_lang=ur&target_lang=en')
    await tab.sleep(6)
    for name, sample in [('NUMBERED', SAMPLE_N), ('PERIODS', SAMPLE_P)]:
        await tab.evaluate(f"window.__q = {json.dumps(sample, ensure_ascii=False)}", False, True)
        r = await tab.evaluate(JS_Y4, True, True)
        d = json.loads(r)
        print(f"--- {name} ---")
        print("innerText repr:", repr(d.get('innerText', ''))[:400])
        print("textContent repr:", repr(d.get('textContent', ''))[:400])
    try:
        browser.stop()
    except Exception:
        pass


uc.loop().run_until_complete(main())
