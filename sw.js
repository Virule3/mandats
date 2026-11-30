// Service worker : l'appli s'ouvre même sans réseau (dernière version consultée).
const CACHE='mandats-v1';
const SHELL=['./','index.html','manifest.webmanifest','lib/leaflet.js','lib/leaflet.css','lib/leaflet.markercluster.js','lib/MarkerCluster.css','lib/MarkerCluster.Default.css','icons/icon-192.png'];
self.addEventListener('install',e=>{e.waitUntil(caches.open(CACHE).then(c=>c.addAll(SHELL)).catch(()=>{}));self.skipWaiting()});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==CACHE).map(k=>caches.delete(k)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',e=>{
  const req=e.request,url=new URL(req.url);
  if(req.method!=='GET'||url.origin!==location.origin)return;
  e.respondWith(fetch(req).then(res=>{
    if(res.ok&&res.type==='basic'){const copy=res.clone();caches.open(CACHE).then(c=>c.put(req,copy))}
    return res;
  }).catch(()=>caches.match(req).then(r=>r||caches.match('index.html'))));
});
