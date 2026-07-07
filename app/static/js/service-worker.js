const CACHE_NAME = "velocity-bikes-v1";
const ASSETS = ["/", "/products", "/static/css/styles.css", "/static/js/main.js"];

self.addEventListener("install", (event) => {
  event.waitUntil(caches.open(CACHE_NAME).then((cache) => cache.addAll(ASSETS)));
});

self.addEventListener("fetch", (event) => {
  event.respondWith(fetch(event.request).catch(() => caches.match(event.request)));
});
