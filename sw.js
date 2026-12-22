// Offline support for the reading guide.
//
// Online, every request goes to the network first and checks for a newer version, so updates
// show up on the next load, and a copy is kept. Offline, the kept copy is used, so the list, your
// progress and ticking issues keep working. Covers come from Marvel's servers and are not
// stored here; offline you see only the covers your browser already has.
const CACHE = 'secret-wars-guide-v2';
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
  // 'no-cache' makes the browser check with the server every time instead of reusing its own
  // copy for up to ten minutes (GitHub Pages' default), so a new version shows on the next load.
  // A page-navigation request can't be re-issued with options, so it is fetched by address.
  const fresh = request.mode === 'navigate'
    ? fetch(request.url, { cache: 'no-cache' })
    : fetch(request, { cache: 'no-cache' });
  event.respondWith(
    fresh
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
