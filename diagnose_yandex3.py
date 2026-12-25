import json
import os

import nodriver as uc

CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
PROFILE = os.path.join(os.environ.get('TEMP', '.'), 'opencode', 'chrome_diag_profile')

SAMPLE = 'تفریق بسسبب حرمت مصادرت\nبیعانہ کی رقم ضبط کرنا\nآواز دار گھڑی مسجد میں'

JS_Y3 = r"""
(async () => {
  const out = {};
  const editors = [...document.querySelectorAll('[contenteditable="true"], [role="textbox"]')];
  out.editors = editors.slice(0, 6).map(e => ({
    tag: e.tagName, id: e.id, cls: String(e.className).slice(0, 50),
    text: (e.textContent || '').slice(0, 40)}));
  const src = editors[0];
  if (!src) { out.error = 'no editable source'; return JSON.stringify(out); }
  src.focus();
  document.execCommand('selectAll', false, null);
  document.execCommand('insertText', false, window.__q);
  src.dispatchEvent(new Event('input', {bubbles: true}));
  await new Promise(r => setTimeout(r, 7000));
  const outCands = document.querySelectorAll(
    '#translation, [id*="translation" i], [data-test-attribute*="ranslation"], [class*="TranslationCard"], [class*="output" i], [class*="result" i]');
  out.outputs = [...outCands].slice(0, 8).map(e => ({
    tag: e.tagName, id: e.id, cls: String(e.className).slice(0, 50),
    text: (e.textContent || '').slice(0, 250)}));
  out.editables = [...document.querySelectorAll('[contenteditable="true"]')].length;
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
    await tab.evaluate(f"window.__q = {json.dumps(SAMPLE, ensure_ascii=False)}", False, True)
    diag = await tab.evaluate(JS_Y3, True, True)
    print('Y3:', json.dumps(json.loads(diag), indent=1, ensure_ascii=False)[:3000])
    try:
        browser.stop()
    except Exception:
        pass


uc.loop().run_until_complete(main())
