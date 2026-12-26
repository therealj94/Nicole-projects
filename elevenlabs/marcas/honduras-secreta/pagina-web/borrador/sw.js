// Service worker de la web app Honduras Secreta (para la versión publicada en su dominio).
const CACHE = 'hs-v1';
const SHELL = ['./', './index.html', './manifest.webmanifest', './img/logo.png', './img/icon-192.png'];
self.addEventListener('install', e => e.waitUntil(caches.open(CACHE).then(c => c.addAll(SHELL))));
self.addEventListener('activate', e => e.waitUntil(caches.keys().then(k => Promise.all(k.filter(x => x !== CACHE).map(x => caches.delete(x))))));
self.addEventListener('fetch', e => {
  if (e.request.method !== 'GET') return;
  e.respondWith(caches.match(e.request).then(r => r || fetch(e.request)));
});
// Notificaciones push: el servidor envía {title, body, url, tipo: "video" | "operador" | "producto"}
self.addEventListener('push', e => {
  const d = e.data ? e.data.json() : {};
  e.waitUntil(self.registration.showNotification(d.title || 'Honduras Secreta', {
    body: d.body || '', icon: 'img/icon-192.png', badge: 'img/icon-192.png', data: { url: d.url || './' }
  }));
});
self.addEventListener('notificationclick', e => {
  e.notification.close();
  e.waitUntil(clients.openWindow(e.notification.data.url));
});
