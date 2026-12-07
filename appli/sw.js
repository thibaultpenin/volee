// Généré par outils/construire.py : ne pas modifier à la main.
const V='volee-65612941f1',POLICES='volee-polices';
const COEUR=['./','index.html','manifest.webmanifest','icone-180.png','icone-192.png','icone-512.png'];
self.addEventListener('install',e=>{e.waitUntil(caches.open(V).then(c=>c.addAll(COEUR)).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==V&&k!==POLICES).map(k=>caches.delete(k)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',e=>{
  const r=e.request;if(r.method!=='GET')return;
  const u=new URL(r.url);
  if(u.host==='fonts.googleapis.com'||u.host==='fonts.gstatic.com'){
    e.respondWith(caches.open(POLICES).then(async c=>{const m=await c.match(r);if(m)return m;const n=await fetch(r);if(n.ok||n.type==='opaque')c.put(r,n.clone());return n}));return}
  if(u.origin!==location.origin)return;
  if(r.mode==='navigate'){
    const frais=fetch(r).then(n=>{if(n.ok){const cp=n.clone();caches.open(V).then(c=>c.put('index.html',cp))}return n});
    e.respondWith(caches.match('index.html').then(m=>m||frais).catch(()=>frais));
    e.waitUntil(frais.catch(()=>{}));return}
  e.respondWith(caches.match(r).then(m=>m||fetch(r)));
});
