const CACHE_NAME = 'hil-v70';
const PRECACHE = [
    '/',
    '/index.html',
    '/stories.html',
    '/methodology.html',
    '/explore.html',
    '/data/maps.json',
    '/data/india-states.geojson',
    '/data/interactive-data.json',
    '/assets/tokens.css',
    '/assets/site.css',
    '/assets/common-header.css',
    '/assets/common-header.js',
    '/assets/site-chrome/site-chrome.css',
    '/assets/site-chrome/site-chrome.js',
    '/assets/site-chrome/ga-load.js',
    '/assets/site-chrome/logo.png',
    '/assets/site-chrome/favicon.png',
    'https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500&display=swap'
];

self.addEventListener('install', e => {
    e.waitUntil(
        caches.open(CACHE_NAME).then(cache => cache.addAll(PRECACHE))
    );
    self.skipWaiting();
});

self.addEventListener('activate', e => {
    e.waitUntil(
        caches.keys().then(keys =>
            Promise.all(keys.filter(k => k !== CACHE_NAME).map(k => caches.delete(k)))
        )
    );
    self.clients.claim();
});

self.addEventListener('fetch', e => {
    // Network-first for HTML, cache-first for assets
    if (e.request.mode === 'navigate') {
        e.respondWith(
            fetch(e.request).catch(() => caches.match(e.request))
        );
    } else {
        e.respondWith(
            caches.match(e.request).then(cached => {
                const fetched = fetch(e.request).then(response => {
                    if (response && response.status === 200) {
                        const clone = response.clone();
                        caches.open(CACHE_NAME).then(cache => cache.put(e.request, clone));
                    }
                    return response;
                }).catch(() => cached);
                return cached || fetched;
            })
        );
    }
});
