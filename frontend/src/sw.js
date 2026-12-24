// The service worker. The build fills in the two values below and writes this file to /sw.js.
// It keeps the app itself, so that it opens without a connection. It never keeps an answer of the API.
const VERSION = '__VERSION__'
const FILES = __FILES__

const CACHE = `placement-portal-${VERSION}`

self.addEventListener('install', (event) => {
  event.waitUntil(
    caches
      .open(CACHE)
      .then((cache) => cache.addAll(FILES.map((file) => new Request(file, { cache: 'reload' }))))
      .then(() => self.skipWaiting()),
  )
})

self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches
      .keys()
      .then((names) =>
        Promise.all(names.filter((name) => name.startsWith('placement-portal-') && name !== CACHE).map((name) => caches.delete(name))),
      )
      .then(() => self.clients.claim()),
  )
})

self.addEventListener('fetch', (event) => {
  const { request } = event
  const url = new URL(request.url)
  if (request.method !== 'GET' || url.origin !== self.location.origin) return
  if (url.pathname.startsWith('/api/') || url.pathname.startsWith('/internal/')) return

  if (request.mode === 'navigate') event.respondWith(newestPage(request))
  else if (FILES.includes(url.pathname)) event.respondWith(keptFile(request))
})

// The network first, so that nobody stays on an old version. The kept copy is for no connection, or a very slow one.
async function newestPage(request) {
  const kept = await caches.match('/', { cacheName: CACHE })
  if (!kept) return fetch(request)
  const slow = new Promise((resolve) => setTimeout(() => resolve(kept.clone()), 4000))
  return Promise.race([fetch(request).catch(() => kept.clone()), slow])
}

// These files carry a hash of their content in their name, or belong to this version.
async function keptFile(request) {
  return (await caches.match(request, { cacheName: CACHE })) || fetch(request)
}
