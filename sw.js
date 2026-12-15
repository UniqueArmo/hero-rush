// Hero Rush – Offline-Cache. Bei Updates VERSION hochzählen.
const VERSION = 'hero-rush-v5';
const FILES = ['./', './index.html', './manifest.json', './icon-192.png', './icon-512.png', './apple-touch-icon.png', './three.module.min.js', './libs/GLTFLoader.js', './libs/BufferGeometryUtils.js', './libs/SkeletonUtils.js', './libs/meshopt_decoder.module.js', './models/anims.glb', './models/volt.glb', './models/bastion.glb', './models/weaver.glb', './models/donar.glb'];

self.addEventListener('install', e => {
  e.waitUntil(caches.open(VERSION).then(c => c.addAll(FILES)).then(() => self.skipWaiting()));
});

self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(keys => Promise.all(keys.filter(k => k !== VERSION).map(k => caches.delete(k)))).then(() => self.clients.claim()));
});

// Erst Netz (damit Updates ankommen), offline aus dem Cache
self.addEventListener('fetch', e => {
  if (e.request.method !== 'GET') return;
  e.respondWith(
    fetch(e.request)
      .then(res => { const copy = res.clone(); caches.open(VERSION).then(c => c.put(e.request, copy)); return res; })
      .catch(() => caches.match(e.request).then(r => r || caches.match('./index.html')))
  );
});
