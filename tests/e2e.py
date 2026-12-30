import asyncio,sys,json,time
from playwright.async_api import async_playwright
URL='http://127.0.0.1:8766/index.html?now=1'
RES=[];ERRS=[]
def ok(name,cond,info=''):
    RES.append((name,bool(cond),info));print(('PASS ' if cond else 'FAIL ')+name+(' — '+str(info) if info and not cond else ''),flush=True)
TYPES=['restaurant','cafe','clinic','hotel','salon','store']
async def V(pg,sel):  # visible element
    return await pg.evaluate_handle(f"[...document.querySelectorAll({json.dumps(sel)})].find(x=>x.getClientRects().length)")
async def click(pg,sel):
    await pg.evaluate(f"(()=>{{const e=[...document.querySelectorAll({json.dumps(sel)})].find(x=>x.getClientRects().length);if(!e)throw new Error('no '+{json.dumps(sel)});e.click()}})()")
async def setv(pg,sel,val,ev='input'):
    await pg.evaluate(f"(()=>{{const e=[...document.querySelectorAll({json.dumps(sel)})].find(x=>x.getClientRects().length)||document.querySelector({json.dumps(sel)});e.value={json.dumps(val)};e.dispatchEvent(new Event('{ev}',{{bubbles:true}}));e.dispatchEvent(new Event('change',{{bubbles:true}}))}})()")
async def go(pg,h,w=450):
    await pg.evaluate(f"location.hash='{h}'");await pg.wait_for_timeout(w)
async def txt(pg,sel='#mainD'):
    return await pg.evaluate(f"(document.querySelector({json.dumps(sel)})||{{}}).innerText||''")
async def run_type(b,typ,w,h):
    ctx=await b.new_context(viewport={'width':w,'height':h})
    pg=await ctx.new_page()
    pg.on('pageerror',lambda e:ERRS.append(f'{typ}@{w}: {e}'))
    await pg.route('**/*',lambda r:r.abort() if not r.request.url.startswith(('file','http://127')) else r.continue_())
    tag=f'[{typ} {w}px]'
    await pg.goto(URL);await pg.wait_for_timeout(500)
    # signup
    await go(pg,'login');await click(pg,'[data-lm=up]')
    em=f'{typ}{w}@test.sa'
    for sel,v in [('#lgName','مختبر'),('#lgEmail',em),('#lgPw','Pass12345')]:
        try: await setv(pg,sel,v)
        except Exception: pass
    await pg.evaluate("document.querySelector('#lgF').requestSubmit()");await pg.wait_for_timeout(700)
    ok(f'{tag} signup goes to onboarding',(await pg.evaluate('location.hash'))=='#start',await pg.evaluate('location.hash'))
    # onboarding
    await click(pg,f'[data-su-t={typ}]');await click(pg,'[data-su=next]')
    await setv(pg,'#su-name',f'نشاط {typ}');await setv(pg,'#su-slug',f'{typ}-shop');await setv(pg,'#su-wa','966500000001')
    await click(pg,'[data-su=next]');await click(pg,'[data-su-th=sand]');await click(pg,'[data-su=next]');await pg.wait_for_timeout(600)
    ok(f'{tag} onboarding creates store',(await pg.evaluate('location.hash'))=='#dash')
    ok(f'{tag} new store starts empty',await pg.evaluate("__wf.S.items.length===0&&__wf.S.secs.length===0"))
    ok(f'{tag} trial is 14 days',await pg.evaluate("__wf.plan()==='trial'&&Math.round((__wf.SUB.until-Date.now())/864e5)===14"))
    # section + item
    await go(pg,'dash-content');await click(pg,'[data-d=sec-new]');await setv(pg,'#sf-n','القسم الأول')
    await pg.evaluate("document.querySelector('#sf').requestSubmit()");await pg.wait_for_timeout(300)
    ok(f'{tag} add section',await pg.evaluate("__wf.S.secs.length===1"))
    await click(pg,'[data-d=item-new]');await pg.wait_for_timeout(200)
    await setv(pg,'#f-n','صنف تجريبي');await setv(pg,'#f-d','وصف الصنف');await setv(pg,'#f-p','50');await setv(pg,'#f-o','60');await setv(pg,'#f-m','300')
    hasx=await pg.evaluate("!!document.querySelector('#f-x')")
    if hasx: await setv(pg,'#f-x','جبن إضافي - 3\nصوص - 0')
    await pg.set_input_files('#itImg','e2e/photo.jpg');await pg.wait_for_timeout(700)
    await pg.evaluate("const c=document.querySelector('#itf .ckb input:not(.alg)');if(c)c.checked=true")
    await pg.evaluate("document.querySelector('#itf').requestSubmit()");await pg.wait_for_timeout(400)
    it=await pg.evaluate("__wf.S.items[0]")
    ok(f'{tag} add item with price/old/meta/badge/image',it and it['price']==50 and it['old']==60 and it['img'].startswith(('data:image/jpeg','data:image/webp')) and len(it['badges'])==1,str(it)[:160] if it else 'none')
    if hasx: ok(f'{tag} item extras saved',it and it.get('opts')==[{'n':'جبن إضافي','p':3},{'n':'صوص','p':0}],str(it.get('opts') if it else None))
    # import
    await click(pg,'[data-d=import]');await setv(pg,'#im-t','صنف ثاني - 20\nصنف ثالث - 15.5')
    await pg.evaluate("document.querySelector('#imf').requestSubmit()");await pg.wait_for_timeout(400)
    ok(f'{tag} paste-list import',await pg.evaluate("__wf.S.items.length===3&&__wf.S.items.some(i=>i.price===15.5)"),await pg.evaluate("__wf.S.items.map(i=>i.name+':'+i.price).join(',')"))
    # edit + toggle
    await click(pg,'[data-d=item-edit]');await setv(pg,'#f-p','55');await pg.evaluate("document.querySelector('#itf').requestSubmit()");await pg.wait_for_timeout(300)
    ok(f'{tag} edit item price',await pg.evaluate("__wf.S.items.some(i=>i.price===55)"))
    # look
    await go(pg,'dash-look');await click(pg,'[data-d=theme][data-v=night]');await click(pg,'[data-d=layout][data-v=grid]')
    ok(f'{tag} theme+layout',await pg.evaluate("__wf.S.look.theme==='night'&&__wf.S.look.layout==='grid'"))
    await pg.set_input_files('input[data-up=logo]','e2e/photo.jpg');await pg.wait_for_timeout(600)
    await pg.set_input_files('input[data-up=cover]','e2e/photo.jpg');await pg.wait_for_timeout(600)
    await pg.set_input_files('input[data-up=slide]','e2e/photo.jpg');await pg.wait_for_timeout(600)
    ok(f'{tag} logo/cover/slide upload',await pg.evaluate("__wf.S.biz.logo.startsWith('data:')&&__wf.S.biz.cover.startsWith('data:')&&__wf.S.biz.slides.length===1"))
    # info
    await go(pg,'dash-info');await setv(pg,'[data-b=tag]','وصف قصير');await setv(pg,'[data-b=city]','جدة');await setv(pg,'[data-b=insta]','@myshop')
    ok(f'{tag} business info saves',await pg.evaluate("__wf.S.biz.city==='جدة'&&__wf.S.biz.insta==='@myshop'"))
    # loyalty/promo
    await go(pg,'dash-loyalty')
    await pg.evaluate("for(const k of ['loy-on','pro-on']){const c=document.querySelector(`[data-d=${k}]`);if(c&&!c.checked){c.checked=true;c.dispatchEvent(new Event('change',{bubbles:true}))}}");await pg.wait_for_timeout(200)
    ok(f'{tag} loyalty+promo on',await pg.evaluate("__wf.S.loyalty.on&&__wf.S.promo.on"))
    # tables
    tb=await pg.evaluate("(()=>{const s=__wf.S;return s.biz.type==='restaurant'||s.biz.type==='cafe'})()")
    await go(pg,'dash-tables')
    if tb:
        await setv(pg,'#tbN','4');await pg.evaluate("document.querySelector('#tbAdd').requestSubmit()");await pg.wait_for_timeout(300)
        ok(f'{tag} tables added',await pg.evaluate("__wf.S.tables.length===4"))
    nav=await pg.evaluate("[...document.querySelectorAll('.sb a')].map(a=>a.getAttribute('href'))")
    ok(f'{tag} tables nav only for dine-in types',('#dash-tables' in nav)==bool(tb),nav)
    # domain request (window.open stub)
    await pg.evaluate("window.open=()=>null")
    await go(pg,'dash-domain');await setv(pg,'#dm','menu.myshop.sa');await click(pg,'[data-d=dm-connect]');await pg.wait_for_timeout(300)
    ok(f'{tag} domain request recorded',await pg.evaluate("__wf.S.domain.host==='menu.myshop.sa'&&__wf.S.domain.state==='dns'"))
    # plan page + subscribe modal
    await go(pg,'dash-plan');t=await txt(pg)
    ok(f'{tag} plan page shows real trial days','باقي 14' in t,t[:120])
    await click(pg,'[data-plan=pro]');await pg.wait_for_timeout(200)
    mt=await pg.evaluate("(document.querySelector('#mbox')||{}).innerText||''")
    ok(f'{tag} subscribe goes through WhatsApp, no bank details','الدفع والتفعيل عبر واتساب' in mt and '0595500027' in mt and 'الاحترافية' in mt and 'SA33' not in mt and await pg.evaluate("!!document.querySelector('#subF #subGo')&&!document.querySelector('.bkq,#rcIn')"),mt[:80])
    await pg.evaluate("closeM()");await pg.wait_for_timeout(200)
    # menu as customer
    await go(pg,'menu',700)
    mtxt=await txt(pg,'#fullM')
    ok(f'{tag} menu shows item & promo & loyalty','صنف تجريبي' in mtxt and 'اجمع' in mtxt,mtxt[:100])
    await setv(pg,'.mn [data-f=q]','ثالث');await pg.wait_for_timeout(200)
    vis=await pg.evaluate("[...document.querySelectorAll('#fullM .mi')].filter(x=>!x.hidden).length")
    ok(f'{tag} search filters',vis==1,vis);await click(pg,'.mn [data-a=qx]')
    book=await pg.evaluate("__wf.S&&({restaurant:0,cafe:0,store:0}[__wf.S.biz.type]===undefined)")
    await pg.evaluate("[...document.querySelectorAll('#fullM .mi')].find(x=>x.dataset.n.includes('تجريبي')).click()");await pg.wait_for_timeout(300)
    if book:
        await pg.evaluate("([...document.querySelectorAll('.mn-sheet [data-a=bk]')].find(x=>x.getClientRects().length)||{click(){}}).click()");await pg.wait_for_timeout(400)
        await pg.evaluate("(()=>{const sh=[...document.querySelectorAll('.mn-sheet')].find(x=>!x.hidden);const t=sh.querySelector('.bkts button:not(:disabled)');if(t)t.click()})()");await pg.wait_for_timeout(200)
        await pg.evaluate("(()=>{const sh=[...document.querySelectorAll('.mn-sheet')].find(x=>!x.hidden);for(const[f,v]of[['nm','سعد'],['ph','0551234567']]){const i=sh.querySelector('[data-f='+f+']');i.value=v;i.dispatchEvent(new Event('input',{bubbles:true}))}sh.querySelector('[data-a=bkgo]').click()})()");await pg.wait_for_timeout(500)
        href=await pg.evaluate("(()=>{const sh=[...document.querySelectorAll('.mn-sheet')].find(x=>!x.hidden);const a=sh&&[...sh.querySelectorAll('a.mn-add')].find(x=>x.getClientRects().length);return a?a.href:(sh?sh.innerText.slice(0,80):'')})()")
        ok(f'{tag} booking confirmed then goes to WhatsApp of store','wa.me/966500000001' in href,href[:80])
        await click(pg,'.mn [data-a=close]')
    else:
        await pg.evaluate("const o=[...document.querySelectorAll('.mn-sheet [data-opt]')].find(x=>x.getClientRects().length);if(o){o.checked=true;o.dispatchEvent(new Event('change',{bubbles:true}))}")
        await click(pg,'.mn [data-a=\"q+\"]');await click(pg,'.mn [data-a=add]');await pg.wait_for_timeout(300)
        bar=await txt(pg,'#fullM .mn-bar')
        ok(f'{tag} cart total with extra (2×(55+3)=116)','116' in bar,bar)
        await click(pg,'#fullM .mn-bar');await pg.wait_for_timeout(300)
        await setv(pg,'.mn-sheet:not([hidden]) [data-f=nm]','عميل');await setv(pg,'.mn-sheet:not([hidden]) [data-f=ph]','0551112222')
        await pg.evaluate("const s=[...document.querySelectorAll('.mn [data-a=send]')].find(x=>x.getClientRects().length);s.addEventListener('click',e=>e.preventDefault());s.click()");await pg.wait_for_timeout(400)
        ok(f'{tag} order saved to dashboard',await pg.evaluate("__wf.S.orders.length===1&&__wf.S.orders[0].ph==='966551112222'&&__wf.S.orders[0].total===116"),await pg.evaluate("JSON.stringify(__wf.S.orders[0]||null).slice(0,160)"))
    # rating
    await click(pg,'#fullM .mn-rate');await click(pg,'.mn [data-a=star][data-k=\"5\"]');await click(pg,'.mn [data-a=rv-send]');await pg.wait_for_timeout(300)
    ok(f'{tag} review saved',await pg.evaluate("(__wf.S.revs||[]).length===1&&__wf.S.rating.a===5"))
    # dashboards
    for pgname,needle in [('dash-orders',None),('dash-customers',None),('dash-reviews','5.0'),('dash-stats','زيارات'),('dash-qr',None),('dash',None)]:
        await go(pg,pgname);t=await txt(pg)
        ok(f'{tag} {pgname} renders',len(t)>40 and (needle is None or needle in t),t[:80])
    if not book:
        await go(pg,'dash-orders');await click(pg,'[data-d=adv]');await pg.wait_for_timeout(200)
        ok(f'{tag} order status advances',await pg.evaluate("__wf.S.orders[0].st==='prep'"),await pg.evaluate("__wf.S.orders[0].st"))
        await go(pg,'dash-customers');t=await txt(pg)
        ok(f'{tag} customer appears','عميل' in t and '966551112222' in t,t[:120])
    # ---- plans ----
    async def gate(label,plan,days,expect_pro,expect_order):
        await pg.evaluate(f"__wf.setSub({json.dumps(plan)},{days})");await go(pg,'dash-loyalty');t=await txt(pg)
        locked=('من مزايا الباقة الاحترافية' in t) or ('لين تجدّد اشتراكك' in t) or ('حتى تجديد اشتراكك' in t)
        ok(f'{tag} plan {label}: dashboard pro features {"open" if expect_pro else "locked"}',locked!=expect_pro,t[:90])
        await go(pg,'menu',600);m=await txt(pg,'#fullM')
        ok(f'{tag} plan {label}: menu loyalty {"shown" if expect_pro else "hidden"}',('اجمع' in m)==expect_pro)
        can=await pg.evaluate("!document.querySelector('#fullM .mn').classList.contains('noord')")
        ok(f'{tag} plan {label}: ordering {"on" if expect_order else "off"}',can==expect_order)
    await gate('basic','basic',365,False,True)
    await gate('pro','pro',30,True,True)
    await gate('gold','gold',365,True,True)
    await gate('expired','pro',-1,False,False)
    await pg.evaluate("__wf.setSub('pro',30)")
    await go(pg,'dash');bn=await txt(pg)
    ok(f'{tag} no warning banner when active','انتهت' not in bn[:200])
    # logout/login
    await go(pg,'dash');await click(pg,'[data-d=logout]');await pg.wait_for_timeout(400)
    await go(pg,'login');await click(pg,'[data-lm=in]');await setv(pg,'#lgEmail',em);await setv(pg,'#lgPw','wrongpass1')
    await pg.evaluate("document.querySelector('#lgF').requestSubmit()");await pg.wait_for_timeout(500)
    ok(f'{tag} wrong password rejected',(await pg.evaluate('location.hash'))=='#login')
    await setv(pg,'#lgPw','Pass12345');await pg.evaluate("document.querySelector('#lgF').requestSubmit()");await pg.wait_for_timeout(600)
    ok(f'{tag} login restores store',(await pg.evaluate('location.hash'))=='#dash' and await pg.evaluate("__wf.S.items.length===3"))
    # layout overflow check on every page
    over=[]
    for p2 in ['dash','dash-stats','dash-orders','dash-content','dash-look','dash-qr','dash-tables','dash-loyalty','dash-customers','dash-reviews','dash-info','dash-domain','dash-plan','menu']:
        await go(pg,p2,350)
        ov=await pg.evaluate("document.documentElement.scrollWidth-document.documentElement.clientWidth")
        if ov>2: over.append((p2,ov))
    ok(f'{tag} no horizontal overflow on any page',not over,over)
    await ctx.close()
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        sizes=[(390,844),(1366,860)]
        for t in TYPES:
            for w,h in sizes:
                try: await run_type(b,t,w,h)
                except Exception as e: ok(f'[{t} {w}px] crashed',False,str(e)[:300])
        await b.close()
    f=[r for r in RES if not r[1]]
    print('\n==== TOTAL',len(RES),'PASS',len(RES)-len(f),'FAIL',len(f),'JS ERRORS',len(ERRS))
    for e in ERRS[:20]: print('JSERR',e)
if __name__=='__main__':asyncio.run(main())
