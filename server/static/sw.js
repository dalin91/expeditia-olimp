// Păstrează o copie a jocului pentru când serverul nu e la îndemână. Progresul (/api/) nu se pune niciodată în cache.
const V = 'olimp-v3';
const ASSETS = ['./', 'index.html', 'content.json', 'english.json', 'manifest.webmanifest', 'fonts/fonts.css', 'icons/apple-touch-icon.png', 'icons/icon-192.png'];
self.addEventListener('install', e => { e.waitUntil(caches.open(V).then(c => c.addAll(ASSETS)).then(() => self.skipWaiting())); });
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => /^olimp-v\d+$/.test(k) && k !== V).map(k => caches.delete(k)))).then(() => self.clients.claim()));
});
self.addEventListener('fetch', e => {
  const u = new URL(e.request.url);
  if (e.request.method !== 'GET' || u.origin !== location.origin || u.pathname.startsWith('/api/')) return;
  const fetched=fetch(e.request), cache=caches.open(V);
  e.waitUntil(fetched.then(r => {
    if (!r.ok||r.status===206||/\bno-store\b/i.test(r.headers.get('Cache-Control')||'')) return;
    const clone=r.clone();
    return cache.then(c => c.put(e.request,clone));
  }).catch(()=>{}));
  e.respondWith(fetched.catch(async()=>{
    const c=await cache.catch(()=>null);
    const cached=c&&await c.match(e.request);
    if(cached)return cached;
    if(e.request.mode==='navigate'&&(u.pathname==='/'||u.pathname==='/index.html')){
      const shell=c&&await c.match('index.html');if(shell)return shell;
    }
    return Response.error();
  }));
});
