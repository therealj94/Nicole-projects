// Service worker de la web app Honduras Secreta.
const V = 'hs-v119';
const SHELL = ['./', './index.html', './manifest.webmanifest', './fonts/fonts.css',
  './fonts/nunito-latin-3.woff2', './fonts/nunito-latin-ext-2.woff2', './fonts/baloo2-latin-1.woff2', './fonts/baloo2-latin-ext-0.woff2',
  './js/supabase.min.js', './img/logo.png', './img/logo_blanco.png', './img/icon-192.png', './img/coin.png',
  './img/intro_poster.jpg', './img/banner_turismo.jpg', './img/ic_turismo.png', './img/ic_episodios.png', './img/ic_puntos.png',
  './img/ic_tienda.png', './img/ic_mas.png', './snd/tap.mp3', './snd/coin.mp3', './snd/whoosh.mp3', './snd/fanfare.mp3', './img/pet/avatar.webp'];
self.addEventListener('install', e => e.waitUntil(caches.open(V).then(c => c.addAll(SHELL)).then(() => self.skipWaiting())));
self.addEventListener('activate', e => e.waitUntil(caches.keys()
  // Se conserva la versión anterior: si hay una partida abierta, sigue con lo que ya bajó.
  // El almacén «carrera-fotos» no se toca: las fotos se bajan una sola vez.
  .then(k => { k = k.filter(x => /^hs-v/.test(x)); const n = x => +(x.match(/\d+$/) || [0])[0], otras = k.filter(x => x !== V).sort((a, b) => n(b) - n(a)); return Promise.all(otras.slice(1).map(x => caches.delete(x))); }).then(() => self.clients.claim())));
self.addEventListener('fetch', e => {
  const r = e.request, u = new URL(r.url);
  if (r.method !== 'GET') return;
  // Servidor de datos, YouTube y estadísticas: siempre en vivo, nunca desde la caché.
  if (u.origin !== location.origin && !/^i\.ytimg\.com$/.test(u.hostname)) return;
  // La página: primero la red (para recibir actualizaciones); sin conexión, la copia guardada.
  if (r.mode === 'navigate') {
    const app = /\/(index\.html)?$/.test(u.pathname);
    e.respondWith(fetch(r).then(res => { if (app && res.ok) { const c = res.clone(); caches.open(V).then(x => x.put('./index.html', c)); } return res; })
      .catch(() => caches.match(app ? './index.html' : r).then(h => h || caches.match('./index.html'))));
    return;
  }
  // El video de la intro va directo (las peticiones por rangos no se guardan bien).
  if (r.headers.has('range') || u.pathname.endsWith('.mp4')) return;
  // Las fotos de la carrera van directo: el juego las guarda en su propio almacén.
  if (u.pathname.includes('/img/carrera/foto/')) return;
  // Página de prueba oculta (prueba-v2.html): siempre de la red, no ocupa la caché de la app.
  if (u.pathname.includes('/pruebav2/') || u.pathname.includes('/img/carrera/v2/')) return;
  // Imágenes, letras y sonidos: se muestran desde la caché y se actualizan por detrás.
  e.respondWith(caches.open(V).then(c => c.match(r).then(h => h || caches.match(r)).then(hit => {
    const net = fetch(r).then(res => { if (res.ok || res.type === 'opaque') c.put(r, res.clone()); return res; }).catch(() => hit);
    return hit || net;
  })));
});
// Notificaciones push: el servidor envía {title, body, url, tag} (avisos de Colmillín y novedades)
self.addEventListener('push', e => {
  const d = e.data ? e.data.json() : {};
  e.waitUntil(self.registration.showNotification(d.title || 'Honduras Secreta', {
    body: d.body || '', icon: 'img/icon-192.png', badge: 'img/badge-96.png', data: { url: d.url || './' }, tag: d.tag || undefined, renotify: !!d.tag
  }));
});
self.addEventListener('notificationclick', e => {
  e.notification.close();
  e.waitUntil(clients.matchAll({ type: 'window', includeUncontrolled: true }).then(w => {
    const t = w.find(x => x.url.includes(location.origin));
    return t ? t.focus().then(c => c.navigate(e.notification.data.url)) : clients.openWindow(e.notification.data.url);
  }));
});
