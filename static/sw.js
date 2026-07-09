const CACHE_NAME = "pulse-cache-v1";
const ASSETS = [
    "/",
    "/static/css/style.css",
    "/static/js/main.js",
    "/api/results"
];

// Install Event: Cache critical assets
self.addEventListener("install", (event) => {
    event.waitUntil(
        caches.open(CACHE_NAME).then((cache) => {
            return cache.addAll(ASSETS);
        })
    );
});

// Fetch Event: Serve from cache if offline
self.addEventListener("fetch", (event) => {
    event.respondWith(
        fetch(event.request).catch(() => {
            return caches.match(event.request);
        })
    );
});