// ZokaPusula service worker: önce internet, yoksa önbellek
const SURUM='zp-v4';
const DOSYALAR=['./','./index.html','./takim-ornek.html','./logo.svg','./manifest.json','./icon-192.png','./icon-512.png','./apple-touch-icon.png'];
self.addEventListener('install',e=>{e.waitUntil(caches.open(SURUM).then(c=>c.addAll(DOSYALAR.map(u=>new Request(u,{cache:'reload'})))));self.skipWaiting()});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x!=SURUM).map(x=>caches.delete(x)))));self.clients.claim()});
self.addEventListener('fetch',e=>{
 if(e.request.method!='GET'||/\.mp4(\?|$)/.test(e.request.url))return;
 const ayni=e.request.url.startsWith(self.location.origin);
 e.respondWith(fetch(ayni?e.request.url:e.request,ayni?{cache:'no-cache',credentials:'same-origin'}:undefined).then(r=>{
  if(r.ok&&(e.request.url.startsWith(self.location.origin)||/open-meteo|unpkg/.test(e.request.url))){const k=r.clone();caches.open(SURUM).then(c=>c.put(e.request,k))}
  return r;
 }).catch(()=>caches.match(e.request)));
});
