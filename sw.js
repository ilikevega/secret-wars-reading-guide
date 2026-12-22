// Offline support for the reading guide.
//
// Online, nothing changes: every request goes to the network first, so updates show up
// straight away, and a copy is kept. Offline, the kept copy is used, so the list, your
// progress and ticking issues keep working. Covers come from Marvel's servers and are not
// stored here; offline you see only the covers your browser already has.
const CACHE = 'secret-wars-guide-v1';
const SHELL = [
  './', 'index.html', 'reading-list.html', 'hickman-reading-list.json', 'google-signin.js',
  'manifest.webmanifest', 'icons/icon-192.png', 'icons/icon-512.png', 'icons/apple-touch-icon.png',
];

self.addEventListener('install', event => {
  event.waitUntil(caches.open(CACHE).then(cache => cache.addAll(SHELL)).then(() => self.skipWaiting()));
});

self.addEventListener('activate', event => {
  event.waitUntil(
    caches.keys()
      .then(keys => Promise.all(keys.filter(key => key !== CACHE).map(key => caches.delete(key))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', event => {
  const request = event.request;
  if (request.method !== 'GET' || new URL(request.url).origin !== location.origin) return;
  event.respondWith(
    fetch(request)
      .then(response => {
        if (response.ok) {
          const copy = response.clone();
          caches.open(CACHE).then(cache => cache.put(request, copy));
        }
        return response;
      })
      .catch(() => caches.match(request, { ignoreSearch: true })
        .then(hit => hit || (request.mode === 'navigate' ? caches.match('reading-list.html') : Response.error())))
  );
});
