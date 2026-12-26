// offline cache. Pages are network-first (so updates show at once), the rest comes from the cache and refreshes in the background
const C = 'heimtraining-v34', FILES = ['./', 'index.html', 'manifest.webmanifest', 'apple-touch-icon.png', 'icon-192.png', 'icon-512.png'], FB = ['app', 'auth', 'firestore'].map(n => (/\/test\/$/.test(self.registration.scope) ? '../' : '') + 'fb/firebase-' + n + '-compat.js');
self.addEventListener('install', e => { e.waitUntil(caches.open(C).then(c => c.addAll(FILES)).then(() => caches.open('ht-fb-1').then(c => Promise.all(FB.map(async f => (await c.match(f)) || c.add(f)))).catch(() => {})).then(() => self.skipWaiting())); });
self.addEventListener('activate', e => { e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== C && k.startsWith(C.replace(/\d+$/, '')) && /^\d+$/.test(k.slice(C.replace(/\d+$/, '').length))).map(k => caches.delete(k)))).then(() => self.clients.claim())); });
self.addEventListener('fetch', e => {
  const u = new URL(e.request.url);
  if (e.request.method !== 'GET') return;
  if (u.origin === location.origin && /\/(fb|zxing)\/[^/]+\.js$/.test(u.pathname)) { e.respondWith(caches.open('ht-fb-1').then(async c => (await c.match(e.request)) || fetch(e.request).then(r => { if (r.ok) c.put(e.request, r.clone()); return r; }))); return; } // ändert sich nur mit einer neuen Fassung der Bibliothek, dann ht-fb-2
  if (u.origin === location.origin && u.pathname.includes('/karte/')) { e.respondWith(caches.open('ht-karte-6').then(async c => (await c.match(e.request)) || fetch(e.request).then(r => { if (r.ok) c.put(e.request, r.clone()); return r; }))); return; }
  if (u.origin !== location.origin) return;
  if (u.pathname.includes('/ki/')) { // Die großen Dateien der Bilderkennung hat sie selbst im Speicher. Ihr Programm wird hier gemerkt, damit Foto und Zählen auch ohne Netz starten
    if (!/\.(js|mjs|wasm)$/.test(u.pathname)) return;
    e.respondWith(fetch(e.request).then(r => { if (r.status === 200) { const k = r.clone(); caches.open('ht-kip-1').then(c => c.put(u.origin + u.pathname, k)).catch(() => {}); } return r; }, async err => { const r = await caches.match(u.origin + u.pathname, { cacheName: 'ht-kip-1' }).catch(() => null); if (r) return r; throw err; }));
    return;
  }
  if (u.pathname.endsWith('/v.txt')) return; // Versionsnummer kommt immer frisch vom Server
  const isPage = e.request.mode === 'navigate' || u.pathname.endsWith('/') || u.pathname.endsWith('index.html');
  if (isPage) {
    const key = u.origin + u.pathname; // ohne ?…, sonst liegt jede Abfrage einzeln im Speicher
    e.respondWith(caches.open(C).then(async c => {
      const hit = await c.match(key);
      const net = fetch(e.request, { cache: 'no-store' }).then(r => { if (r.ok) c.put(key, r.clone()); return r; });
      if (!hit) return net;
      return Promise.race([net.catch(() => hit), new Promise(res => setTimeout(() => res(hit), 4000))]);
    }));
    return;
  }
  e.respondWith(caches.open(C).then(async c => {
    const hit = await c.match(e.request, { ignoreSearch: true });
    const net = fetch(e.request).then(r => { if (r.ok) c.put(e.request, r.clone()); return r; }).catch(() => hit);
    return hit || net;
  }));
});
