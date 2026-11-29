// AÖF YBS Çalışma Platformu Service Worker v6
// - Aynı kökenli HTML/veri: Network-First (güncellemeler anında gelir, çevrimdışıyken önbellek)
// - CDN kaynakları (Tailwind, Font Awesome, fontlar, confetti, qrcode): Cache-First
// Not: Önbellek sürümünü değiştirmek için yalnızca CACHE_NAME'i artırmak yeterli;
// activate adımı eski önbellekleri otomatik siler.
const CACHE_NAME = 'aof-ybs-cache-v6';

const LOCAL_ASSETS = [
  './',
  './index.html',
  './manifest.json',
  './public/icons/icon-192.png',
  './public/icons/icon-512.png',
  './public/icons/favicon.png',
  './public/data/courses.json',
  './public/data/bundled_data.js'
];

// mode, index.html'deki etiketle AYNI olmalı: crossorigin="anonymous" → 'cors', yoksa 'no-cors'.
// Aksi halde önbellekteki yanıt sayfanın isteğiyle uyuşmaz ve tarayıcı reddeder.
const CDN_ASSETS = [
  { url: 'https://cdn.tailwindcss.com/3.4.17', mode: 'no-cors' },
  { url: 'https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.1/css/all.min.css', mode: 'cors' },
  { url: 'https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;600&display=swap', mode: 'cors' },
  { url: 'https://cdn.jsdelivr.net/npm/canvas-confetti@1.9.2/dist/confetti.browser.min.js', mode: 'cors' },
  { url: 'https://cdnjs.cloudflare.com/ajax/libs/qrcodejs/1.0.0/qrcode.min.js', mode: 'cors' }
];

// Opak (no-cors) yanıtların durum kodu 0'dır; bunlar da geçerli kabul edilmeli.
function isCacheable(response) {
  return response && (response.ok || response.type === 'opaque');
}

async function precache() {
  const cache = await caches.open(CACHE_NAME);
  const jobs = [
    ...LOCAL_ASSETS.map((url) => cache.add(url)),
    ...CDN_ASSETS.map(async ({ url, mode }) => {
      // cache.add() opak yanıtları reddeder; bu yüzden elle fetch + put
      const res = await fetch(new Request(url, { mode }));
      if (isCacheable(res)) await cache.put(url, res);
    })
  ];
  const results = await Promise.allSettled(jobs);
  results.forEach((r) => {
    if (r.status === 'rejected') console.log('Cache item failed:', r.reason);
  });
}

self.addEventListener('install', (event) => {
  self.skipWaiting();
  event.waitUntil(precache());
});

self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches.keys().then((keys) => Promise.all(
      keys.filter((key) => key !== CACHE_NAME).map((key) => {
        console.log('Old cache purged:', key);
        return caches.delete(key);
      })
    )).then(() => self.clients.claim())
  );
});

function putInCache(request, response) {
  if (!isCacheable(response)) return;
  const copy = response.clone();
  caches.open(CACHE_NAME).then((cache) => cache.put(request, copy));
}

self.addEventListener('fetch', (event) => {
  if (event.request.method !== 'GET') return;
  const url = new URL(event.request.url);
  const sameOrigin = url.origin === self.location.origin;

  // Network-First: aynı kökenli sayfa ve veri dosyaları
  if (sameOrigin && (
    event.request.mode === 'navigate' ||
    url.pathname.endsWith('/') ||
    url.pathname.endsWith('.html') ||
    url.pathname.endsWith('.json') ||
    url.pathname.endsWith('bundled_data.js')
  )) {
    event.respondWith(
      fetch(event.request)
        .then((networkResponse) => {
          if (networkResponse && networkResponse.status === 200) putInCache(event.request, networkResponse);
          return networkResponse;
        })
        .catch(() => caches.match(event.request).then((cached) => {
          if (cached) return cached;
          if (event.request.mode === 'navigate') return caches.match('./index.html');
          return Response.error();
        }))
    );
    return;
  }

  // Cache-First: ikonlar, CDN script/stilleri ve font dosyaları
  event.respondWith(
    caches.match(event.request).then((cached) => {
      if (cached) return cached;
      return fetch(event.request).then((networkResponse) => {
        putInCache(event.request, networkResponse);
        return networkResponse;
      });
    })
  );
});
