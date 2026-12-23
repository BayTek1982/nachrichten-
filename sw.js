/* Zwischenspeicher: zuerst Internet, ohne Internet die letzte gespeicherte Fassung.
   Der Zeitstempel (?t=…) wird beim Speichern entfernt, damit es jede Datei nur einmal gibt. */
const CACHE = "nachrichten-v2";
const GRUND = ["./", "kompass-start.js", "kompass-farben.js", "manifest.webmanifest", "icons/nachrichten-192.png", "icons/nachrichten.svg", "data/index.json", "data/verlauf.json"];
self.addEventListener("install", e => { self.skipWaiting(); e.waitUntil(caches.open(CACHE).then(c => Promise.all(GRUND.map(u => c.add(new Request(u, {cache: "reload"})).catch(() => {}))))); });
self.addEventListener("activate", e => e.waitUntil(caches.keys().then(k => Promise.all(k.filter(x => x.startsWith("nachrichten-v") && x !== CACHE).map(x => caches.delete(x)))).then(() => self.clients.claim())));
self.addEventListener("fetch", e => {
  const r = e.request, u = new URL(r.url);
  if (r.method !== "GET" || u.origin !== location.origin || r.headers.has("range")) return;
  const schluessel = r.mode === "navigate" && /\/(index\.html)?$/.test(u.pathname) ? new URL("./", self.registration.scope).href : u.origin + u.pathname;
  e.respondWith(fetch(r).then(a => {
    if (a.status === 200) { const k = a.clone(); e.waitUntil(caches.open(CACHE).then(c => c.put(schluessel, k)).catch(() => {})); }
    return a;
  }).catch(() => caches.match(schluessel).then(a => a || Response.error())));
});
