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
            # real-ish account: signup to see alerts
            await pg.evaluate("location.hash='login'");await pg.wait_for_timeout(200);await pg.evaluate("document.querySelector('[data-lm=up]').click()")
            await pg.fill('#lgName','x');await pg.fill('#lgEmail','a@t.sa');await pg.fill('#lgPw','Pass12345');await pg.evaluate("document.querySelector('#lgF').requestSubmit()");await pg.wait_for_timeout(400)
            await pg.evaluate("document.querySelector('[data-su-t=restaurant]').click()");await pg.select_option('#su-sub','fastfood');await pg.wait_for_timeout(200)
            await pg.evaluate("document.querySelector('[data-su=next]').click()");await pg.fill('#su-name','برجر ستيشن');await pg.evaluate("document.querySelector('[data-su=next]').click()");await pg.evaluate("document.querySelector('[data-su=next]').click()");await pg.wait_for_timeout(500)
            print(w,'sub',await pg.evaluate("__wf.S.biz.sub"))
            print(w,'alerts',await pg.evaluate("(document.querySelector('.alh')||{}).innerText"))
            await pg.evaluate("document.querySelector('[data-d=alo]').click()");await pg.wait_for_timeout(300)
            await pg.evaluate("document.querySelector('[data-d=acm]').click()");await pg.wait_for_timeout(300)
            print(w,'menu',await pg.evaluate("(document.querySelector('.acd')||{}).innerText"))
            await pg.screenshot(path=f'ux/a_{w}.png')
            await pg.evaluate("document.querySelector('[data-d=whatsnew]').click()");await pg.wait_for_timeout(300)
            await pg.screenshot(path=f'ux/a_{w}_news.png')
            await pg.keyboard.press('Escape');await pg.evaluate("document.querySelector('[data-close]')&&document.querySelector('[data-close]').click()")
            for P in ['dash-account','dash-help']:
                await pg.evaluate(f"location.hash='{P}'");await pg.wait_for_timeout(300);await pg.screenshot(path=f'ux/a_{w}_{P}.png',full_page=True)
            await pg.evaluate("location.hash='dash-content'");await pg.wait_for_timeout(300);await pg.evaluate("document.querySelector('[data-d=import]').click()");await pg.wait_for_timeout(300)
            await pg.evaluate("document.querySelector('[data-imt=ai]').click()");await pg.wait_for_timeout(200);await pg.screenshot(path=f'ux/a_{w}_ai.png')
            print(w,'ERRS',errs)
asyncio.run(main())
