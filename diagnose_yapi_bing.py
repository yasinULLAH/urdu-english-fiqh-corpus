import json
import os
import re

import nodriver as uc

CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
PROFILE = os.path.join(os.environ.get('TEMP', '.'), 'opencode', 'chrome_diag_profile')

SAMPLE = 'تفریق بسسبب حرمت مصادرت\nبیعانہ کی رقم ضبط کرنا\nآواز دار گھڑی مسجد میں'

JS_SID = r"""
(async () => {
  const html = document.documentElement.innerHTML;
  const m = html.match(/sid[\"']?\s*[:=]\s*[\"']([a-zA-Z0-9.\-]{8,40})[\"']/);
  return m ? m[1] : '';
})()
"""

JS_YAPI = r"""
(async () => {
  try {
    const html = document.documentElement.innerHTML;
    const m = html.match(/sid[\"']?\s*[:=]\s*[\"']([a-zA-Z0-9.\-]{8,40})[\"']/);
    const sid = m ? m[1] : '';
    if (!sid) return 'NOSID';
    const r = await fetch('/api/v1/tr.json/translate?srv=tr-text&lang=ur-en&id=' + sid + '-0-0', {
      method: 'POST',
      headers: {'Content-Type': 'application/x-www-form-urlencoded'},
      body: 'text=' + encodeURIComponent(window.__q)
    });
    const t = await r.text();
    return t.slice(0, 500);
  } catch (e) { return 'ERR:' + (e && e.message); }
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
    resp = await tab.evaluate(JS_YAPI, True, True)
    print('API RESP:', str(resp)[:400])

    # Bing reachability test from a fresh automation Chrome
    tab2 = await browser.get('about:blank', new_tab=True)
    try:
        await tab2.get('https://www.bing.com/translator')
        await tab2.sleep(6)
        state = await tab2.evaluate(
            "JSON.stringify({url: location.href, title: document.title, tas: document.querySelectorAll('textarea').length})",
            True, True)
        print('BING:', state[:300])
    except Exception as e:
        print('BING FAILED:', type(e).__name__, str(e)[:120])
    try:
        browser.stop()
    except Exception:
        pass


uc.loop().run_until_complete(main())
