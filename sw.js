// Guarda la app en el dispositivo para abrirla sin internet. Con conexión usa siempre la versión nueva.
const C="n64-v5",BASE=["./","nube.js","market.json","chollos.json","manifest.webmanifest","icono-192.png"];
self.addEventListener("install",e=>{self.skipWaiting();e.waitUntil(caches.open(C).then(c=>c.addAll(BASE)))});
self.addEventListener("activate",e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x!==C).map(x=>caches.delete(x)))).then(()=>self.clients.claim())));
self.addEventListener("fetch",e=>{const r=e.request,u=new URL(r.url);
  if(r.method!=="GET"||!(u.origin===location.origin||u.hostname==="fonts.googleapis.com"||u.hostname==="fonts.gstatic.com"))return;
  e.respondWith((async()=>{const c=await caches.open(C),red=fetch(u.origin===location.origin?new Request(r.url,{cache:"no-cache",credentials:"same-origin"}):r).then(x=>{if(x.ok)c.put(r,x.clone());return x});
    red.catch(()=>{});
    const copia=await c.match(r,{ignoreSearch:u.origin===location.origin});
    if(!copia)return red;
    return Promise.race([red.catch(()=>copia),new Promise(s=>setTimeout(()=>s(copia),4000))])})())});
