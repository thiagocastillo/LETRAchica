const CACHE = 'casos-v19';
const SHELL = ['./', 'index.html', 'css/style.css', 'js/app.js', 'voces.json', 'casos/index.json', 'icons/icon.svg', 'icons/icon-192.png', 'icons/icon-512.png', 'icons/icon-maskable-512.png',
  'fonts/Literata-normal-400-700.woff2', 'fonts/Literata-italic-400-700.woff2',
  'fonts/BarlowCondensed-normal-500.woff2', 'fonts/BarlowCondensed-normal-600.woff2', 'fonts/BarlowCondensed-normal-700.woff2',
  'fonts/CutiveMono-normal-400.woff2', 'fonts/ShareTechMono-normal-400.woff2', 'fonts/Kalam-normal-400.woff2', 'fonts/Kalam-normal-700.woff2'];

self.addEventListener('install', e => {
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(SHELL)));
  self.skipWaiting();
});

self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== CACHE).map(k => caches.delete(k)))));
  self.clients.claim();
});

// Red primero (así los cambios se ven al instante); si no hay conexión, usa lo guardado.
self.addEventListener('fetch', e => {
  if (e.request.method !== 'GET' || new URL(e.request.url).origin !== location.origin) return;
  e.respondWith(
    fetch(e.request)
      .then(r => {
        if (r.ok) { const copia = r.clone(); caches.open(CACHE).then(c => c.put(e.request, copia)); }
        return r;
      })
      .catch(() => caches.match(e.request))
  );
});
