/* Service worker de Registro de Horas.
   Guarda la aplicación en caché para que abra sin conexión.
   Para publicar una versión nueva, cambia VERSION (así se renueva la caché). */
const VERSION = '1.2.0';
const CACHE = 'registro-horas-' + VERSION;
const SCOPE = self.registration.scope;

const CORE = [
  './',
  './index.html',
  './manifest.webmanifest',
  './icons/icon-192.png',
  './icons/rf-logo.webp',
  './icons/rf-logo.png',
  './icons/icon-512.png',
  './icons/icon-maskable-192.png',
  './icons/icon-maskable-512.png',
  './icons/apple-touch-icon.png',
  './icons/favicon-32.png',
  './icons/favicon-48.png'
];

/* Recursos externos que usa la página (tipografías y Bootstrap). Si no se pueden bajar, la app funciona igual. */
const EXTERNAL = [
  'https://fonts.googleapis.com/css2?family=Source+Sans+3:wght@400;500;600;700&family=Source+Serif+4:opsz,wght@8..60,500;8..60,600;8..60,700&display=swap',
  'https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/js/bootstrap.bundle.min.js'
];
const EXTERNAL_HOSTS = ['fonts.googleapis.com', 'fonts.gstatic.com', 'cdn.jsdelivr.net'];

self.addEventListener('install', (event) => {
  event.waitUntil((async () => {
    const cache = await caches.open(CACHE);
    await cache.addAll(CORE);
    await Promise.all(EXTERNAL.map(async (url) => {
      try {
        const req = new Request(url, { mode: 'no-cors' });
        const res = await fetch(req);
        await cache.put(req, res);
      } catch (e) { /* sin conexión o bloqueado: se intentará más adelante */ }
    }));
    await self.skipWaiting();
  })());
});

self.addEventListener('activate', (event) => {
  event.waitUntil((async () => {
    const names = await caches.keys();
    await Promise.all(names
      .filter((n) => n.startsWith('registro-horas-') && n !== CACHE)
      .map((n) => caches.delete(n)));
    await self.clients.claim();
  })());
});

/* Responde desde la caché al instante y actualiza en segundo plano. */
async function staleWhileRevalidate(event, request, cacheKeyRequest) {
  const cache = await caches.open(CACHE);
  const hit = await cache.match(cacheKeyRequest || request, { ignoreSearch: !!cacheKeyRequest });
  const network = fetch(request).then((res) => {
    if (res && (res.ok || res.type === 'opaque')) cache.put(cacheKeyRequest || request, res.clone());
    return res;
  }).catch(() => null);
  event.waitUntil(network);
  return hit || (await network) || new Response('Sin conexión', { status: 503, headers: { 'Content-Type': 'text/plain; charset=utf-8' } });
}

self.addEventListener('fetch', (event) => {
  const req = event.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  if (url.protocol !== 'https:' && url.protocol !== 'http:') return;

  if (req.mode === 'navigate') {
    const page = new Request(new URL('./index.html', SCOPE).href);
    event.respondWith(staleWhileRevalidate(event, page, page));
    return;
  }
  if (url.origin === self.location.origin || EXTERNAL_HOSTS.includes(url.hostname)) {
    event.respondWith(staleWhileRevalidate(event, req));
  }
});
