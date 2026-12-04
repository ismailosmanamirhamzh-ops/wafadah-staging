import asyncio,os
from playwright.async_api import async_playwright
U='file:///home/claude/wafadah/index.html'
CSV='/home/claude/tests/menu_test.csv'
open(CSV,'w',encoding='utf-8-sig').write('القسم,الاسم,السعر,السعر قبل الخصم,السعرات,الوصف,الاسم بالإنجليزي\nالمشويات,شيش طاووق,32,40,600,"مع ثوم, وبطاطس",Shish tawook\nالمشويات,كباب,35,,700,,\nالعصائر,ليمون نعناع,٩,,90,,\n')
async def main():
    os.makedirs('ux',exist_ok=True)
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        for w in (390,1366):
            pg=await b.new_page(viewport={'width':w,'height':844 if w<500 else 860});errs=[]
            pg.on('pageerror',lambda e:errs.append(str(e)))
            pg.on('popup',lambda x:asyncio.ensure_future(x.close()))
            await pg.route('**/*',lambda r:r.abort() if not r.request.url.startswith('file') else r.continue_())
            await pg.goto(U);await pg.wait_for_timeout(300);await pg.evaluate("localStorage.clear()");await pg.reload();await pg.wait_for_timeout(300)
            # pricing
            await pg.evaluate("document.getElementById('pricing')&&document.getElementById('pricing').scrollIntoView()");await pg.wait_for_timeout(300)
            print(w,'prices',await pg.evaluate("[...document.querySelectorAll('#plansHome .p')].map(x=>x.innerText.replace(/\\n/g,' '))"))
            await pg.screenshot(path=f'ux/f2_{w}_pricing.png')
            await pg.evaluate("document.querySelector('[data-sandbox]').click()");await pg.wait_for_timeout(400)
            # content preview
            await pg.evaluate("location.hash='dash-content'");await pg.wait_for_timeout(500)
            print(w,'pv phone',await pg.evaluate("!!document.querySelector('#pvPhone .mn')"),'fab visible',await pg.evaluate("(()=>{const f=document.querySelector('.pvfab');return !!f&&getComputedStyle(f).display!=='none'})()"))
            if w<500:
                await pg.evaluate("document.querySelector('.pvfab').click()");await pg.wait_for_timeout(400);await pg.screenshot(path=f'ux/f2_{w}_pvopen.png')
                await pg.evaluate("document.querySelector('.pvx').click()");await pg.wait_for_timeout(200)
            # item editor preview
            await pg.evaluate("document.querySelector('[data-d=item-new]').click()");await pg.wait_for_timeout(400)
            await pg.fill('#f-n','برجر الوفادة');await pg.fill('#f-p','39');await pg.fill('#f-o','45');await pg.wait_for_timeout(400)
            print(w,'item pv',await pg.evaluate("(()=>{const c=document.querySelector('#itPv .mi[data-id=__draft]');return c?c.innerText.replace(/\\n/g,' '):null})()"))
            await pg.screenshot(path=f'ux/f2_{w}_itemedit.png')
            await pg.evaluate("document.querySelector('#itf').requestSubmit()");await pg.wait_for_timeout(300)
            # import CSV
            await pg.evaluate("document.querySelector('[data-d=import]').click()");await pg.wait_for_timeout(300)
            await pg.screenshot(path=f'ux/f2_{w}_import.png')
            await pg.set_input_files('#im-f',CSV);await pg.wait_for_timeout(800)
            print(w,'import',await pg.evaluate("__wf.S.items.filter(i=>['شيش طاووق','كباب','ليمون نعناع'].includes(i.name)).map(i=>[i.name,i.price,i.old,i.meta,i.desc,i.name_en||''])"),await pg.evaluate("document.querySelector('#toast').textContent"))
            # order types & noOrder
            await pg.evaluate("location.hash='dash-info'");await pg.wait_for_timeout(400)
            await pg.evaluate("document.querySelector('[data-d=otoff][data-k=\"0\"]').click()");await pg.wait_for_timeout(300)
            print(w,'otOff',await pg.evaluate("JSON.stringify(__wf.S.biz.otOff)"))
            # branches
            await pg.evaluate("document.querySelector('[data-d=br-new]').click()");await pg.wait_for_timeout(300)
            await pg.fill('[data-brf=name][data-k="0"]','فرع العليا');await pg.fill('[data-brf=whats][data-k="0"]','0551112222')
            await pg.screenshot(path=f'ux/f2_{w}_info.png',full_page=True)
            await pg.evaluate("location.hash='menu'");await pg.wait_for_timeout(600)
            await pg.evaluate("document.querySelector('#fullM .brc').click()");await pg.wait_for_timeout(300)
            await pg.screenshot(path=f'ux/f2_{w}_brsheet.png')
            await pg.evaluate("document.querySelector('#fullM [data-a=brpick][data-id]:not([data-id=main])').click()");await pg.wait_for_timeout(400)
            await pg.evaluate("[...document.querySelectorAll('#fullM .mi')].find(x=>x.offsetParent).click()");await pg.wait_for_timeout(300)
            await pg.evaluate("document.querySelector('#fullM .mn-sheet [data-a=add]').click()");await pg.wait_for_timeout(300)
            await pg.evaluate("document.querySelector('#fullM .mn-bar').click()");await pg.wait_for_timeout(300)
            print(w,'ot buttons',await pg.evaluate("[...document.querySelectorAll('#fullM [data-a=ot]')].map(b=>b.textContent)"))
            href=await pg.evaluate("(()=>{const a=document.querySelector('#fullM [data-a=send]');a.click();return a.href})()");await pg.wait_for_timeout(300)
            print(w,'send to',href[:60],'order type',await pg.evaluate("__wf.S.orders[0].type"))
            # display-only
            await pg.evaluate("location.hash='dash-info'");await pg.wait_for_timeout(300)
            await pg.evaluate("document.querySelector('[data-d=ordon]').click()");await pg.wait_for_timeout(300)
            await pg.evaluate("location.hash='menu'");await pg.wait_for_timeout(600)
            await pg.evaluate("[...document.querySelectorAll('#fullM .mi')].find(x=>x.offsetParent).click()");await pg.wait_for_timeout(300)
            print(w,'noorder add btn',await pg.evaluate("!!document.querySelector('#fullM .mn-sheet [data-a=add]')"),'note',await pg.evaluate("!!document.querySelector('#fullM .mn-sheet [data-f=note]')"))
            await pg.screenshot(path=f'ux/f2_{w}_noorder.png')
            print(w,'ERRS',errs)
asyncio.run(main())
