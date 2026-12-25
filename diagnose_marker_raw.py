import json
import os

import nodriver as uc

CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
PROFILE = os.path.join(os.environ.get('TEMP', '.'), 'opencode', 'chrome_diag_profile')

SAMPLE = ('@@1@@ تفریق بسسبب حرمت مصادرت\n'
          '@@2@@ بیعانہ کی رقم ضبط کرنا\n'
          '@@3@@ آواز دار گھڑی مسجد میں')

JS_Y = r"""
(async () => {
  const e = [...document.querySelectorAll('[contenteditable="true"]')][0];
  if (!e) return 'NO_EDITOR';
  e.focus();
  document.execCommand('selectAll', false, null);
  document.execCommand('delete', false, null);
  await new Promise(r => setTimeout(r, 300));
  document.execCommand('insertText', false, window.__q);
  e.dispatchEvent(new Event('input', {bubbles: true}));
  let last = null;
  for (let i = 0; i < 30; i++) {
    await new Promise(r => setTimeout(r, 500));
    const t = ((document.querySelector('pre#translation') || {}).innerText || '').trim();
    if (t && t === last) break;
    last = t;
  }
  return ((document.querySelector('pre#translation') || {}).innerText || 'EMPTY');
})()
"""

JS_B = r"""
(async () => {
  const e = document.querySelector('#tta_input_ta');
  if (!e) return 'NO_INPUT';
  e.focus();
  document.execCommand('selectAll', false, null);
  document.execCommand('delete', false, null);
  await new Promise(r => setTimeout(r, 300));
  document.execCommand('insertText', false, window.__q);
  e.dispatchEvent(new Event('input', {bubbles: true}));
  let last = null;
  for (let i = 0; i < 30; i++) {
    await new Promise(r => setTimeout(r, 500));
    const o = document.querySelector('#tta_output_ta');
    const t = o ? (o.innerText || '').trim() : '';
    if (t && t !== '...' && t === last) break;
    last = t;
  }
  const o = document.querySelector('#tta_output_ta');
  return o ? (o.innerText || 'EMPTY') : 'NO_OUTPUT';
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
    print('YANDEX RAW OUTPUT:', repr(str(await tab.evaluate(JS_Y, True, True)))[:600])

    tab2 = await browser.get('https://www.bing.com/translator/?from=ur&to=en', new_tab=True)
    await tab2.sleep(6)
    await tab2.evaluate(f"window.__q = {q}", False, True)
    print('BING RAW OUTPUT:', repr(str(await tab2.evaluate(JS_B, True, True)))[:600])
    try:
        browser.stop()
    except Exception:
        pass


uc.loop().run_until_complete(main())
