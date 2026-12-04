import asyncio
from playwright.async_api import async_playwright
U='file:///home/claude/wafadah/index.html'
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg=await b.new_page(viewport={'width':390,'height':844});errs=[]
        pg.on('pageerror',lambda e:errs.append(str(e)))
        pg.on('popup',lambda x:asyncio.ensure_future(x.close()))
        await pg.route('**/*',lambda r:r.abort() if not r.request.url.startswith('file') else r.continue_())
        await pg.goto(U);await pg.wait_for_timeout(300);await pg.evaluate("localStorage.clear()");await pg.reload();await pg.wait_for_timeout(300)
        await pg.evaluate("document.querySelector('[data-sandbox]').click()");await pg.wait_for_timeout(400)
        # dashboard: fields present
        await pg.evaluate("location.hash='dash-info'");await pg.wait_for_timeout(300)
        print('fields',await pg.evaluate("[!!document.querySelector('[data-b=delFee]'),!!document.querySelector('[data-b=minOrder]')]"))
        await pg.fill('[data-b=delFee]','10');await pg.fill('[data-b=minOrder]','100');await pg.fill('[data-b=freeDel]','200')
        await pg.evaluate("location.hash='dash-loyalty'");await pg.wait_for_timeout(300)
        await pg.evaluate("document.querySelector('[data-d=cp-new]').click()");await pg.wait_for_timeout(300)
        await pg.fill('[data-cp=c][data-k="0"]','eid15');await pg.keyboard.press('Tab');await pg.wait_for_timeout(300);await pg.fill('[data-cp=v][data-k="0"]','15');await pg.wait_for_timeout(200)
        await pg.screenshot(path='ux/cpn_dash.png',full_page=True)
        print('cpns',await pg.evaluate("JSON.stringify(__wf.S.biz.cpns)"),await pg.evaluate("[__wf.S.biz.delFee,__wf.S.biz.minOrder]"))
        await pg.evaluate("location.hash='menu'");await pg.wait_for_timeout(600)
        # add first item (34-ish)
        async def add():
            await pg.evaluate("[...document.querySelectorAll('#fullM .mi')].find(x=>x.offsetParent&&/برجر|برقر/.test(x.innerText)||x.offsetParent).click()");await pg.wait_for_timeout(300)
            await pg.evaluate("document.querySelector('#fullM .mn-sheet [data-a=add]').click()");await pg.wait_for_timeout(300)
        await add()
        await pg.evaluate("document.querySelector('#fullM .mn-bar').click()");await pg.wait_for_timeout(300)
        await pg.evaluate("[...document.querySelectorAll('#fullM [data-a=ot]')].find(b=>/توصيل/.test(b.textContent)).click()");await pg.wait_for_timeout(300)
        t=await pg.evaluate("document.querySelector('#fullM .mn-sheet').innerText")
        print('MIN warn' ,'الحد الأدنى' in t, 'fee' ,'رسوم التوصيل' in t)
        await pg.screenshot(path='ux/cpn_min.png')
        # increase qty
        await pg.evaluate("document.querySelector('#fullM [data-a=\"c+\"]').click()");await pg.wait_for_timeout(200)
        await pg.evaluate("document.querySelector('#fullM [data-a=\"c+\"]').click()");await pg.wait_for_timeout(200)
        await pg.fill('#fullM [data-f=cpn]','eid15');await pg.evaluate("document.querySelector('#fullM [data-a=cpn]').click()");await pg.wait_for_timeout(300)
        t=await pg.evaluate("document.querySelector('#fullM .mn-sheet').innerText")
        print(t.replace('\n',' | ')[-400:])
        await pg.screenshot(path='ux/cpn_ok.png')
        await pg.fill('#fullM [data-f=cpn]','bad');await pg.evaluate("document.querySelector('#fullM [data-a=cpn]').click()");await pg.wait_for_timeout(200)
        print('bad toast',await pg.evaluate("document.querySelector('#toast').textContent"))
        await pg.fill('#fullM [data-f=cpn]','EID15');await pg.evaluate("document.querySelector('#fullM [data-a=cpn]').click()");await pg.wait_for_timeout(200)
        await pg.evaluate("document.querySelector('#fullM [data-a=send]').click()");await pg.wait_for_timeout(500)
        print('order',await pg.evaluate("JSON.stringify(__wf.S.orders[0])"))
        print('ERRS',errs)
asyncio.run(main())
