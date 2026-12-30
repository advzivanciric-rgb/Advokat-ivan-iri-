const C='kamata-2';
self.addEventListener('install',e=>e.waitUntil(caches.open(C).then(c=>c.addAll(['./','manifest.webmanifest','icon-192.png','icon-512.png','../fontovi/onest-cyrillic.woff2','../fontovi/onest-latin.woff2','../fontovi/onest-latin-ext.woff2'])).then(()=>self.skipWaiting())));
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x.startsWith('kamata-')&&x!==C).map(x=>caches.delete(x)))).then(()=>self.clients.claim())));
// Стопе и курс са сајта НБС не иду кроз кеш: увек се читају свежи.
self.addEventListener('fetch',e=>{if(e.request.method!=='GET'||new URL(e.request.url).origin!==location.origin)return;e.respondWith(fetch(e.request).then(r=>{if(r.ok){const k=r.clone();e.waitUntil(caches.open(C).then(c=>c.put(e.request,k)))}return r}).catch(()=>caches.match(e.request,{ignoreSearch:true})))});
