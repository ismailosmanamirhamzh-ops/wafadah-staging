/* وِفادة service worker: offline shell only, never serves stale app code while online */
const C='wf-shell-v20';
self.addEventListener('install',()=>self.skipWaiting());
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==C).map(k=>caches.delete(k)))).then(()=>self.clients.claim())));
self.addEventListener('fetch',e=>{const r=e.request;if(r.method!=='GET'||r.mode!=='navigate')return;
  e.respondWith(fetch(r,{cache:'no-cache'}).then(res=>{if(res.ok){const c=res.clone();caches.open(C).then(x=>x.put('shell',c))}return res}).catch(()=>caches.open(C).then(x=>x.match('shell')).then(m=>m||new Response('<!doctype html><meta charset="utf-8"><body dir="rtl" style="font-family:system-ui;padding:40px;text-align:center"><h2>لا يوجد اتصال بالإنترنت</h2><p>تحقّق من الاتصال وحاول مرة أخرى.</p>',{headers:{'Content-Type':'text/html; charset=utf-8'}}))))});
