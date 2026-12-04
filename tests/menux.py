import asyncio
from playwright.async_api import async_playwright
U='file:///home/claude/wafadah/index.html'
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        for w in (390,1366):
            pg=await b.new_page(viewport={'width':w,'height':860});errs=[]
            pg.on('pageerror',lambda e:errs.append(str(e)))
            await pg.route('**/*',lambda r:r.abort() if not r.request.url.startswith('file') else r.continue_())
            await pg.goto(U);await pg.wait_for_timeout(300);await pg.evaluate("localStorage.clear()");await pg.reload();await pg.wait_for_timeout(300)
            await pg.evaluate("document.querySelector('[data-sandbox]').click()");await pg.wait_for_timeout(400)
            print(w,'nav',await pg.evaluate("[...document.querySelectorAll('#sb a')].map(a=>a.innerText.trim()).join(' | ')"))
            await pg.evaluate("location.hash='dash-reports'");await pg.wait_for_timeout(400)
            for v in ['today','7','month','prev','custom','30']:
                await pg.evaluate(f"document.querySelector('[data-d=rp][data-v=\"{v}\"]').click()");await pg.wait_for_timeout(200)
            print(w,'kp',await pg.evaluate("[...document.querySelectorAll('.kp .pnl')].map(x=>x.innerText.replace(/\\n/g,' '))"))
            await pg.screenshot(path=f'ux/mx_{w}_reports.png',full_page=True)
            async with pg.expect_download() as dl:
                await pg.evaluate("document.querySelector('[data-d=rp-csv]').click()")
            d=await dl.value;print(w,'csv',d.suggested_filename)
            await pg.evaluate("location.hash='dash-apps'");await pg.wait_for_timeout(400)
            await pg.fill('[data-app=ga]','G-ABC123XYZ');await pg.fill('[data-app=fb]','12345');await pg.keyboard.press('Tab');await pg.wait_for_timeout(300)
            print(w,'apps',await pg.evaluate("JSON.stringify(__wf.S.biz.apps)"),await pg.evaluate("[...document.querySelectorAll('.app .tag')].map(t=>t.textContent).join(',')"))
            await pg.screenshot(path=f'ux/mx_{w}_apps.png',full_page=True)
            print(w,'ERRS',errs)
asyncio.run(main())
