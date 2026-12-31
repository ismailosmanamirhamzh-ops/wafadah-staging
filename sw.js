/* وِفادة service worker: instant static + Google Font cache & fresh network-first HTML shell */
const C='wf-shell-v83',A='wf-assets-v83';
const APP=["/assets/app-d4e08a8d.js", "/assets/full-3c3a12c4.css", "/assets/sf-692e3167.js", "/assets/sf-403cc504.css", "/assets/tr-03f3f48e.js"];
self.addEventListener('install',e=>{self.skipWaiting();e.waitUntil(caches.open(A).then(c=>c.addAll(APP)).catch(()=>{}))});
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==C&&k!==A).map(k=>caches.delete(k)))).then(()=>self.clients.claim())));
self.addEventListener('fetch',e=>{
  const r=e.request;if(r.method!=='GET')return;
  const u=new URL(r.url);
  if((u.origin===location.origin&&/^\/(fonts|img|assets|__wf\/i)\//.test(u.pathname))||u.hostname==='fonts.gstatic.com'){
    e.respondWith(caches.open(A).then(c=>c.match(r).then(m=>m||fetch(r).then(res=>{if(res&&(res.ok||res.type==='opaque'))c.put(r,res.clone());return res}))));
    return;
  }
  if(r.mode!=='navigate')return;
  e.respondWith(fetch(r,{cache:'no-cache'}).then(res=>{if(res.ok){const c=res.clone();caches.open(C).then(x=>x.put('shell',c))}return res}).catch(()=>caches.open(C).then(x=>x.match('shell')).then(m=>m||new Response('<!doctype html><meta charset="utf-8"><body dir="rtl" style="font-family:system-ui;padding:40px;text-align:center"><h2>لا يوجد اتصال بالإنترنت</h2><p>تحقّق من الاتصال وحاول مرة أخرى.</p>',{headers:{'Content-Type':'text/html; charset=utf-8'}}))))
});
