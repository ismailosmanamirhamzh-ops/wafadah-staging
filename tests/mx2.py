import asyncio
from playwright.async_api import async_playwright
U='file:///home/claude/wafadah/index.html'
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        for w in (390,1366):
            pg=await b.new_page(viewport={'width':w,'height':860});errs=[]
            pg.on('pageerror',lambda e:errs.append(str(e)))
            pg.on('popup',lambda x:asyncio.ensure_future(x.close()))
            await pg.route('**/*',lambda r:r.abort() if not r.request.url.startswith('file') else r.continue_())
            await pg.goto(U);await pg.wait_for_timeout(300);await pg.evaluate("localStorage.clear()");await pg.reload();await pg.wait_for_timeout(300)
            await pg.evaluate("document.querySelector('[data-sandbox]').click()");await pg.wait_for_timeout(400)
            await pg.evaluate("location.hash='dash-info'");await pg.wait_for_timeout(400)
            await pg.screenshot(path=f'ux/s_{w}_settings.png',full_page=True)
            # set via state for speed
            await pg.evaluate("""(()=>{const S=__wf.S;S.biz.zones=[{n:'العزيزية',f:10},{n:'الشوقية',f:15}];S.biz.later=true;S.biz.delTime='40 - 60 دقيقة';S.biz.about='بدأنا من مطبخ البيت';S.biz.waFab=true;S.biz.season='ramadan';S.biz.xacc='wafadah';S.biz.cur='AED';
              const it=S.items[0];it.sizes=[{n:'صغير',p:20},{n:'كبير',p:30}];it.ch={t:'اختر الصوص',m:1,l:['حار','ثوم']};it.alg=['الحليب','القمح والغلوتين'];it.caf='';it.salt=true;S.promo.on=true;S.promo.until=new Date(Date.now()+864e5*2).toISOString().slice(0,16);})()""")
            await pg.evaluate("location.hash='menu'");await pg.wait_for_timeout(700)
            t=await pg.evaluate("document.querySelector('#fullM .mn').innerText")
            print(w,'menu has: season',('رمضان كريم' in t),'about',('من نحن' in t),'AED','د.إ' in t,'countdown','باقي' in t,'wa',await pg.evaluate("!!document.querySelector('#fullM .mn-wa')"))
            await pg.screenshot(path=f'ux/s_{w}_menu.png')
            await pg.evaluate("document.querySelector('#fullM .mi[data-id=\"'+__wf.S.items[0].id+'\"]').click()");await pg.wait_for_timeout(400)
            st=await pg.evaluate("document.querySelector('#fullM .mn-sheet').innerText")
            print(w,'sheet sizes','اختر الحجم' in st,'choices','اختر الصوص' in st,'alg','مسببات الحساسية' in st,'salt','أملاح' in st)
            await pg.screenshot(path=f'ux/s_{w}_sheet.png')
            await pg.evaluate("document.querySelector('#fullM [data-sz][value=\"1\"]').click()");await pg.wait_for_timeout(200)
            print(w,'tot after big',await pg.evaluate("document.querySelector('#fullM [data-tot]').textContent"))
            await pg.evaluate("document.querySelector('#fullM .mn-sheet [data-a=add]').click()");await pg.wait_for_timeout(300)
            print(w,'blocked w/o choice',await pg.evaluate("document.querySelector('#toast').textContent"))
            await pg.evaluate("document.querySelector('#fullM [data-ch][value=\"1\"]').click()");await pg.evaluate("document.querySelector('#fullM .mn-sheet [data-a=add]').click()");await pg.wait_for_timeout(300)
            await pg.evaluate("document.querySelector('#fullM .mn-bar').click()");await pg.wait_for_timeout(300)
            await pg.evaluate("[...document.querySelectorAll('#fullM [data-a=ot]')].find(b=>/توصيل/.test(b.textContent)).click()");await pg.wait_for_timeout(300)
            await pg.screenshot(path=f'ux/s_{w}_cart.png')
            await pg.evaluate("document.querySelector('#fullM [data-a=send]').click()");await pg.wait_for_timeout(200)
            print(w,'zone required',await pg.evaluate("document.querySelector('#toast').textContent"))
            await pg.select_option('#fullM [data-f=zone]','1');await pg.wait_for_timeout(300)
            ct=await pg.evaluate("document.querySelector('#fullM .mn-sheet').innerText");print(w,'cart',ct.replace('\n',' | ')[-260:])
            await pg.select_option('#fullM [data-f=when]',index=2);await pg.wait_for_timeout(200)
            await pg.evaluate("document.querySelector('#fullM [data-a=send]').click()");await pg.wait_for_timeout(300)
            print(w,'order',await pg.evaluate("JSON.stringify({t:__wf.S.orders[0].type,w:__wf.S.orders[0].who,l:__wf.S.orders[0].lines,total:__wf.S.orders[0].total})"))
            # pause
            await pg.evaluate("location.hash='dash-info'");await pg.wait_for_timeout(300)
            await pg.evaluate("document.querySelector('[data-d=pause][data-v=\"1\"]').click()");await pg.wait_for_timeout(300)
            await pg.evaluate("location.hash='menu'");await pg.wait_for_timeout(500)
            print(w,'paused',await pg.evaluate("document.querySelector('#fullM .mn-st').textContent"))
            # orders print
            await pg.evaluate("location.hash='dash-orders'");await pg.wait_for_timeout(400)
            print(w,'print btn',await pg.evaluate("!!document.querySelector('[data-d=oprint]')"))
            await pg.screenshot(path=f'ux/s_{w}_orders.png')
            # item editor extras
            await pg.evaluate("location.hash='dash-content'");await pg.wait_for_timeout(300)
            await pg.evaluate("document.querySelector('[data-d=item-edit]').click()");await pg.wait_for_timeout(500)
            print(w,'editor extras',await pg.evaluate("[!!document.querySelector('#f-z'),!!document.querySelector('#f-cl'),document.querySelectorAll('#itf .alg').length,!!document.querySelector('#f-sl')]"))
            await pg.screenshot(path=f'ux/s_{w}_editor.png',full_page=True)
            print(w,'ERRS',errs)
asyncio.run(main())
