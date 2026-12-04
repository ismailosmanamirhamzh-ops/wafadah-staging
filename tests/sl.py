import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg=await b.new_page(viewport={'width':390,'height':844})
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route('**/*',lambda r:r.abort() if not r.request.url.startswith('file') else r.continue_())
        await pg.goto(''+__import__('pathlib').Path(__file__).resolve().parent.parent.joinpath('index.html').as_uri()+'');await pg.wait_for_timeout(400)
        await pg.evaluate("localStorage.clear()");await pg.reload();await pg.wait_for_timeout(300)
        await pg.evaluate("location.hash='login'");await pg.wait_for_timeout(300)
        await pg.evaluate("document.querySelector('[data-lm=up]').click();for(const [s,v] of [['#lgName','س'],['#lgEmail','x@x.sa'],['#lgPw','Pass12345']]){const e=document.querySelector(s);if(e)e.value=v};document.querySelector('#lgF').requestSubmit()");await pg.wait_for_timeout(500)
        await pg.evaluate("document.querySelector('[data-su-t=restaurant]').click();document.querySelector('[data-su=next]').click()");await pg.wait_for_timeout(200)
        out=[]
        for n in ['مطعم ديرة الشواء','كوفي الريم','عيادة النور لطب الأسنان','Burger House','صالون 7 نجوم','مطعم']:
            await pg.fill('#su-name','');await pg.type('#su-name',n);await pg.wait_for_timeout(100)
            out.append((n,await pg.input_value('#su-slug'),await pg.inner_text('#slugSt')))
        for o in out:print(o)
        await pg.screenshot(path='slug.png')
        # logged-in user visiting #start should go to dash
        await pg.evaluate("document.querySelector('[data-su=next]').click()");await pg.wait_for_timeout(200)
        await pg.evaluate("document.querySelector('[data-su=next]').click()");await pg.wait_for_timeout(500)
        print('after create',await pg.evaluate('location.hash'),await pg.evaluate('__wf.S.biz.slug'))
        await pg.evaluate("location.hash='start'");await pg.wait_for_timeout(400)
        print('visit #start while logged in ->',await pg.evaluate('location.hash'))
        await pg.evaluate("location.hash='home'");await pg.wait_for_timeout(400)
        print('home nav:',await pg.evaluate("[...document.querySelectorAll('[data-auth]')].map(a=>a.textContent+a.getAttribute('href')).join(',')"),'have hidden:',await pg.evaluate("document.querySelector('[data-anon]').hidden"))
        print('ERR',errs)
        await b.close()
asyncio.run(main())
