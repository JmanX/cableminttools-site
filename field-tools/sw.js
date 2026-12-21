const CACHE = 'cablemint-field-tools-v32-calculator-languages';
const staticFiles = new Set([
  './', './index.html', './password-controls.js', './credential-preferences.js', './manifest.webmanifest', '../logo.png',
  '/vendor/supabase-2.120.0.js', '/company-access.js', '/site-language.css?v=4', './calculator-language.js?v=1', '/cablemint-actions.css?v=20261221-mint-1',
  'https://cdn.jsdelivr.net/npm/jspdf@2.5.1/dist/jspdf.umd.min.js',
  'https://cdn.jsdelivr.net/npm/jspdf-autotable@3.8.4/dist/jspdf.plugin.autotable.min.js',
].map(path => new URL(path, self.location.href).href));
const shell = new URL('./', self.location.href).href;
self.addEventListener('install', event => event.waitUntil((async () => {
  const cache = await caches.open(CACHE);
  await cache.addAll([...staticFiles].filter(url => new URL(url).origin === self.location.origin));
  await self.skipWaiting();
})()));
self.addEventListener('activate', event => event.waitUntil((async () => {
  const keys = await caches.keys();
  await Promise.all(keys.filter(key => key.startsWith('cablemint-field-tools-') && key !== CACHE).map(key => caches.delete(key)));
  await self.clients.claim();
})()));
self.addEventListener('fetch', event => {
  const {request} = event;
  const url = new URL(request.url);
  if (request.method !== 'GET' || request.headers.has('authorization')) return;
  const cachedUrl = request.mode === 'navigate' && url.origin === self.location.origin &&
    ['/field-tools/', '/field-tools/index.html'].includes(url.pathname) ? shell : request.url;
  if (!staticFiles.has(cachedUrl)) return;
  event.respondWith((async () => {
    const cache = await caches.open(CACHE);
    try {
      const response = await fetch(request);
      if (response.ok && !response.redirected && !url.search) await cache.put(cachedUrl,response.clone());
      return response;
    } catch (error) {
      const cached = await cache.match(cachedUrl);
      if (cached) return cached;
      throw error;
    }
  })());
});
