// Keeps a copy of the game on the device, so it opens without internet after the first visit.
const NAME = 'sifr-4d0c36d63d', FILES = ['./', 'three.module.min.js', 'tajawal-500.woff2', 'tajawal-700.woff2', 'tajawal-800.woff2'];
self.addEventListener('install', e => e.waitUntil(caches.open(NAME).then(c => c.addAll(FILES.map(f => new Request(f, { cache: 'reload' })))).then(() => self.skipWaiting())));
self.addEventListener('activate', e => e.waitUntil(caches.keys().then(k => Promise.all(k.filter(n => n.startsWith('sifr-') && n !== NAME).map(n => caches.delete(n)))).then(() => self.clients.claim())));
const kept = r => caches.open(NAME).then(c => c.match(r, { ignoreSearch: true }));
self.addEventListener('fetch', e => {
  const r = e.request; if (r.method !== 'GET' || new URL(r.url).origin !== location.origin) return;
  if (r.mode === 'navigate') {   // the newest page when there is internet, the kept one when there isn't or it is slow
    const net = fetch(r).then(a => a.ok ? a : Promise.reject(a)), late = new Promise((_, no) => setTimeout(no, 4000));
    e.respondWith(Promise.race([net, late]).catch(() => kept('./').then(a => a || net))); return;
  }
  e.respondWith(kept(r).then(a => a || fetch(r)));
});
