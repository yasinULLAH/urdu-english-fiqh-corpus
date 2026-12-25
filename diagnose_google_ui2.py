import json
import os

import nodriver as uc

CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
PROFILE = os.path.join(os.environ.get('TEMP', '.'), 'opencode', 'chrome_trans_profile')

JS_DIAG2 = r"""
(async () => {
  const out = {url: location.href};
  let ta = null;
  for (let i = 0; i < 15; i++) {
    ta = document.querySelector('textarea[aria-label="Source text"]') || document.querySelector('textarea');
    if (ta) break;
    await new Promise(r => setTimeout(r, 2000));
  }
  out.textareas = [...document.querySelectorAll('textarea')].map(t => ({
    aria: t.getAttribute('aria-label'), id: t.id}));
  if (!ta) { out.error = 'textarea never appeared after 30s'; return JSON.stringify(out); }
  const setter = Object.getOwnPropertyDescriptor(window.HTMLTextAreaElement.prototype, 'value').set;
  setter.call(ta, 'وضو فرض کیا گیا ہے');
  ta.dispatchEvent(new Event('input', {bubbles: true}));
  await new Promise(r => setTimeout(r, 6000));
  out.sourceAfter = (ta.value || '').slice(0, 80);
  out.results = [...document.querySelectorAll(
      '[aria-live="polite"], [aria-label="Translation"], div[lang="en"], span[class*="ryNqvb"], div[class*="result" i]')]
    .slice(0, 12).map(e => ({
      tag: e.tagName, aria: e.getAttribute('aria-live') || e.getAttribute('aria-label'),
      lang: e.getAttribute('lang'), text: (e.textContent || '').slice(0, 100)}));
  out.netCalls = performance.getEntriesByType('resource')
    .map(e => e.name)
    .filter(n => /translate|batchexecute|googleapis|_\/_/i.test(n))
    .slice(-20);
  return JSON.stringify(out);
})()
"""


async def main():
    browser = await uc.start(
        headless=False, browser_executable_path=CHROME,
        browser_args=[f'--user-data-dir={PROFILE}', '--window-size=1200,800',
                      '--no-first-run', '--lang=en'])
    tab = await browser.get('https://translate.google.com/?sl=ur&tl=en&op=translate')
    await tab.sleep(4)
    diag = await tab.evaluate(JS_DIAG2, True, True)
    print('DIAG2:', json.dumps(json.loads(diag), indent=1, ensure_ascii=False)[:3500])
    await tab.sleep(2)
    try:
        browser.stop()
    except Exception:
        pass


uc.loop().run_until_complete(main())
