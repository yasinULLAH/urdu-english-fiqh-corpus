import json
import os

import nodriver as uc

CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
PROFILE = os.path.join(os.environ.get('TEMP', '.'), 'opencode', 'chrome_diag_profile')

SAMPLE = ('@@1@@ تفریق بسسبب حرمت مصادرت\n'
          '@@2@@ بیعانہ کی رقم ضبط کرنا\n'
          '@@3@@ آواز دار گھڑی مسجد میں')

JS_Y_M = r"""
(async () => {
  const src = document.querySelectorAll('[contenteditable="true"]')[0];
  src.focus();
  document.execCommand('selectAll', false, null);
  document.execCommand('insertText', false, '');
  await new Promise(r => setTimeout(r, 300));
  document.execCommand('insertText', false, window.__q);
  src.dispatchEvent(new Event('input', {bubbles: true}));
  for (let i = 0; i < 24; i++) {
    await new Promise(r => setTimeout(r, 500));
    const t = (document.querySelector('pre#translation') || {innerText: ''}).innerText || '';
    if (t.trim() && t.trim() === (window.__lastY || '')) break;
    window.__lastY = t.trim();
  }
  return (document.querySelector('pre#translation') || {innerText: ''}).innerText || '';
})()
"""

JS_B_M = r"""
(async () => {
  const src = document.querySelector('#tta_input_ta');
  if (!src) return 'NO_INPUT';
  src.focus();
  document.execCommand('selectAll', false, null);
  document.execCommand('insertText', false, '');
  await new Promise(r => setTimeout(r, 300));
  document.execCommand('insertText', false, window.__q);
  src.dispatchEvent(new Event('input', {bubbles: true}));
  for (let i = 0; i < 24; i++) {
    await new Promise(r => setTimeout(r, 500));
    const out = document.querySelector('#tta_output_ta');
    const t = out ? (out.innerText || '') : '';
    if (t.trim() && t.trim() === (window.__lastB || '')) break;
    window.__lastB = t.trim();
  }
  const out = document.querySelector('#tta_output_ta');
  return out ? (out.innerText || '') : 'NO_OUTPUT';
})()
"""


async def main():
    browser = await uc.start(
        headless=False, browser_executable_path=CHROME,
        browser_args=[f'--user-data-dir={PROFILE}', '--window-size=1200,800',
                      '--no-first-run', '--lang=en'])
    q = json.dumps(SAMPLE, ensure_ascii=False)

    tab = await browser.get('https://translate.yandex.com/en/?source_lang=ur&target_lang=en')
    await tab.sleep(6)
    await tab.evaluate(f"window.__q = {q}", False, True)
    r = await tab.evaluate(JS_Y_M, True, True)
    print('YANDEX MARKER RESULT:', repr(str(r))[:500])

    tab2 = await browser.get('https://www.bing.com/translator/?from=ur&to=en', new_tab=True)
    await tab2.sleep(6)
    await tab2.evaluate(f"window.__q = {q}", False, True)
    r2 = await tab2.evaluate(JS_B_M, True, True)
    print('BING MARKER RESULT:', repr(str(r2))[:500])
    try:
        browser.stop()
    except Exception:
        pass


uc.loop().run_until_complete(main())
