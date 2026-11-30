// Service worker : l'appli s'ouvre même sans réseau (dernière version consultée).
const CACHE='mandats-v2';
const SHELL=['./','index.html','manifest.webmanifest','lib/leaflet.js','lib/leaflet.css','lib/leaflet.markercluster.js','lib/MarkerCluster.css','lib/MarkerCluster.Default.css','icons/icon-192.png'];
self.addEventListener('install',e=>{e.waitUntil(caches.open(CACHE).then(c=>c.addAll(SHELL)).catch(()=>{}));self.skipWaiting()});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==CACHE).map(k=>caches.delete(k)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',e=>{
  const req=e.request,url=new URL(req.url);
  if(req.method!=='GET'||url.origin!==location.origin||url.pathname.includes('/api/'))return;
  e.respondWith(fetch(req).then(res=>{
    if(res.ok&&res.type==='basic'){const copy=res.clone();caches.open(CACHE).then(c=>c.put(req,copy))}
    return res;
  }).catch(()=>caches.match(req).then(r=>r||caches.match('index.html'))));
});

// Notifications push envoyées chaque matin par le robot
self.addEventListener('push',e=>{let d={};try{d=e.data.json()}catch(_){d={title:'MabilleMandats',body:e.data?e.data.text():''}}
  e.waitUntil(self.registration.showNotification(d.title||'MabilleMandats',{body:d.body||'',icon:'icons/icon-192.png',badge:'icons/icon-192.png',data:{url:d.url||'./'},tag:'mandats'}))});
self.addEventListener('notificationclick',e=>{e.notification.close();const url=new URL(e.notification.data&&e.notification.data.url||'./',self.registration.scope).href;
  e.waitUntil(clients.matchAll({type:'window',includeUncontrolled:true}).then(ws=>{for(const w of ws){if('focus' in w){w.navigate(url).catch(()=>{});return w.focus()}}return clients.openWindow(url)}))});
