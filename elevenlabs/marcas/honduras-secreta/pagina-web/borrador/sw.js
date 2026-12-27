// Modo mantenimiento: borra la caché de la app y recarga las pantallas abiertas.
self.addEventListener('install', e => self.skipWaiting());
self.addEventListener('activate', e => e.waitUntil((async () => {
  for (const k of await caches.keys()) await caches.delete(k);
  await self.clients.claim();
  for (const c of await self.clients.matchAll({ type: 'window' })) { try { c.navigate(c.url); } catch (_) {} }
})()));
self.addEventListener('fetch', e => {
  if (e.request.mode === 'navigate' && !new URL(e.request.url).pathname.endsWith('admin.html')) {
    e.respondWith(fetch('./mantenimiento.html', { cache: 'no-store' }).catch(() => new Response('<h1>Honduras Secreta · En mantenimiento</h1>', { headers: { 'Content-Type': 'text/html; charset=utf-8' } })));
  }
});
