import asyncio,json
from playwright.async_api import async_playwright
U=''+__import__('pathlib').Path(__file__).resolve().parent.parent.joinpath('index.html').as_uri()+''
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        for w in (390,1366):
            pg=await b.new_page(viewport={'width':w,'height':900})
            errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
            await pg.route('**/*',lambda r:r.abort() if not r.request.url.startswith('file') else r.continue_())
            await pg.goto(U);await pg.wait_for_timeout(400)
            await pg.evaluate("localStorage.clear()");await pg.reload();await pg.wait_for_timeout(300)
            await pg.evaluate("document.querySelector('[data-sandbox]').click()");await pg.wait_for_timeout(300)
            # hours
            await pg.evaluate("location.hash='dash-info'");await pg.wait_for_timeout(300)
            await pg.evaluate("const c=document.querySelector('[data-sch=auto]');c.checked=true;c.dispatchEvent(new Event('change',{bubbles:true}))");await pg.wait_for_timeout(300)
            rows=await pg.evaluate("document.querySelectorAll('.schr').length")
            await pg.screenshot(path=f'N_info_{w}.png',full_page=True)
            # set all days closed except none -> closed state
            await pg.evaluate("__wf.S.biz.sched.days.forEach(d=>d.off=true)");await pg.wait_for_timeout(300)
            await pg.evaluate("location.hash='menu'");await pg.wait_for_timeout(500)
            st=await pg.evaluate("[...document.querySelectorAll('#fullM .mn-info span')].map(x=>x.textContent).slice(0,3).join('|')")
            await pg.evaluate("[...document.querySelectorAll('#fullM .mi')][0].click()");await pg.wait_for_timeout(300)
            nom=await pg.evaluate("(document.querySelector('#fullM .mn-sheet .nom')||{}).textContent||''")
            await pg.evaluate("location.hash='dash-info'");await pg.wait_for_timeout(300)
            await pg.evaluate("__wf.S.biz.sched.days.forEach(d=>{d.off=false;d.o='00:00';d.c='23:59'})");await pg.wait_for_timeout(300)
            await pg.evaluate("location.hash='menu'");await pg.wait_for_timeout(500)
            st2=await pg.evaluate("[...document.querySelectorAll('#fullM .mn-info span')].map(x=>x.textContent).slice(0,3).join('|')")
            print(w,'hours rows',rows,'| closed:',st,'| sheet:',nom[:60],'| open:',st2)
            # stats most viewed
            await pg.evaluate("location.hash='dash-stats'");await pg.wait_for_timeout(400)
            t=await pg.inner_text('#mainD');print(w,'stats has most viewed:', 'الأكثر مشاهدة' in t, 'الأقسام الأكثر تصفحاً' in t)
            await pg.screenshot(path=f'N_stats_{w}.png',full_page=True)
            # staff
            await pg.evaluate("location.hash='dash-staff'");await pg.wait_for_timeout(300)
            await pg.fill('#stE','worker@gmail.com');await pg.select_option('#stR','orders')
            await pg.evaluate("document.querySelector('#stF').requestSubmit()");await pg.wait_for_timeout(300)
            t=await pg.inner_text('#mainD');print(w,'staff added:','worker@gmail.com' in t)
            await pg.screenshot(path=f'N_staff_{w}.png',full_page=True)
            await pg.evaluate("document.querySelector('[data-d=st-del]').click()");await pg.wait_for_timeout(200);await pg.evaluate("document.querySelector('#cOk').click()");await pg.wait_for_timeout(300)
            t=await pg.inner_text('#mainD');print(w,'staff removed:','worker@gmail.com' not in t)
            nav=await pg.evaluate("[...document.querySelectorAll('.sb a')].map(a=>a.textContent.trim()).join(',')");print(w,'nav:',nav)
            print(w,'ERR',errs)
            await pg.close()
        await b.close()
asyncio.run(main())
