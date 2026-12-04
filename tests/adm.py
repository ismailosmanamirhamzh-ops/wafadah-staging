import asyncio,time
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        for w in (390,1366):
            pg=await b.new_page(viewport={'width':w,'height':900})
            errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
            await pg.route('**/*',lambda r:r.abort() if not r.request.url.startswith('file') else r.continue_())
            await pg.goto(''+__import__('pathlib').Path(__file__).resolve().parent.parent.joinpath('index.html').as_uri()+'');await pg.wait_for_timeout(400)
            await pg.evaluate("document.querySelector('[data-sandbox]').click()");await pg.wait_for_timeout(300)
            now=int(time.time()*1000);D=86400000
            data={'reqs':[{'id':'r1','kind':'sub','plan':'pro','bill':'y','name':'مطعم الريم','email':'a@b.sa','slug':'alrim','st':'new','at':now-3600e3},{'id':'r2','kind':'domain','domain':'menu.alrim.sa','name':'مطعم الريم','email':'a@b.sa','slug':'alrim','st':'new','at':now-7200e3}],
                  'subs':{'u1':{'plan':'trial','until':now+3*D},'u2':{'plan':'pro','until':now+300*D},'u3':{'plan':'basic','until':now+20*D},'u4':{'plan':'trial','until':now-D},'u5':{'plan':'gold','until':now+200*D}},
                  'stores':[{'uid':'u1','name':'مطعم الريم','slug':'alrim','type':'restaurant','whats':'966500000001','items':12,'created':now-11*D},{'uid':'u2','name':'كوفي سما','slug':'sama','type':'cafe','whats':'966500000002','items':20,'created':now-40*D},{'uid':'u3','name':'صالون النخبة','slug':'nokhba','type':'salon','whats':'','items':8,'created':now-5*D},{'uid':'u4','name':'متجر عود','slug':'oud','type':'store','whats':'9665','items':3,'created':now-15*D},{'uid':'u5','name':'عيادة النور','slug':'alnoor','type':'clinic','whats':'9665','items':15,'created':now-2*D}]}
            import json
            await pg.evaluate(f"window.__wfAdminTest=true;__wf.admFake({json.dumps(data)});location.hash='dash-admin'");await pg.wait_for_timeout(600)
            await pg.screenshot(path=f'adm{w}.png',full_page=True)
            print(w,(await pg.inner_text('#mainD'))[:300].replace('\n',' | '),errs)
            await pg.close()
        await b.close()
asyncio.run(main())
