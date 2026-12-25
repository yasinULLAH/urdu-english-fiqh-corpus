import json
import os

import nodriver as uc

CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
PROFILE = os.path.join(os.environ.get('TEMP', '.'), 'opencode', 'chrome_diag_profile')

JS_STATE = r"""
(() => JSON.stringify({
  url: location.href,
  title: document.title,
  bodyText: (document.body ? document.body.innerText : '').slice(0, 400),
  textareas: document.querySelectorAll('textarea').length,
  iframes: [...document.querySelectorAll('iframe')].map(f => f.src.slice(0, 80)),
}))()
"""


async def main():
    browser = await uc.start(
        headless=False, browser_executable_path=CHROME,
        browser_args=[f'--user-data-dir={PROFILE}', '--window-size=1200,800',
                      '--no-first-run', '--lang=en'])
    tab = await browser.get('https://translate.yandex.com/en/?source_lang=ur&target_lang=en')
    await tab.sleep(8)
    state = await tab.evaluate(JS_STATE, True, True)
    print('STATE:', json.dumps(json.loads(state), indent=1, ensure_ascii=False)[:2000])
    await tab.sleep(10)
    state2 = await tab.evaluate(JS_STATE, True, True)
    print('STATE2 (+10s):', json.dumps(json.loads(state2), indent=1, ensure_ascii=False)[:2000])
    try:
        browser.stop()
    except Exception:
        pass


uc.loop().run_until_complete(main())
