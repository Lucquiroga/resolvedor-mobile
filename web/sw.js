/* Service worker: guarda la app (HTML, JS, CSS, guía, JSON) para abrirla sin conexión.
 * Estrategia: responde con lo guardado y lo actualiza en segundo plano (la próxima vez que abrís, ya está la versión nueva).
 * Python (Pyodide) y los .py los guarda el propio py-worker.js en su caché.
 * Subir VERSION cuando cambie la lista de archivos.
 */
const VERSION = "estad-shell-v1";
const ARCHIVOS = [
  "./", "index.html", "app.js", "estilos.css", "py-worker.js", "manifest.webmanifest",
  "catalogo.json", "examenes.json", "archivos.json",
  "icono-192.png", "icono-512.png", "apple-touch-icon.png",
  "../docs/GUIA_DE_USO.md",
];

self.addEventListener("install", ev => {
  ev.waitUntil(caches.open(VERSION).then(c => c.addAll(ARCHIVOS.map(a => new Request(a, { cache: "no-cache" })))));
  self.skipWaiting();
});

self.addEventListener("activate", ev => {
  ev.waitUntil((async () => {
    for (const k of await caches.keys()) if (k.startsWith("estad-shell-") && k !== VERSION) await caches.delete(k);
    await self.clients.claim();
  })());
});

self.addEventListener("fetch", ev => {
  const req = ev.request;
  const url = new URL(req.url);
  if (req.method !== "GET" || url.origin !== location.origin) return;  // Pyodide (CDN) lo maneja el worker
  if (url.pathname.endsWith("/pruebas.html")) return;
  ev.respondWith((async () => {
    const cache = await caches.open(VERSION);
    const clave = req.mode === "navigate" ? new URL("index.html", self.registration.scope).href : req;
    const guardado = await cache.match(clave, { ignoreSearch: true });
    const red = fetch(req, { cache: "no-cache" }).then(r => {
      if (r.ok) cache.put(clave, r.clone());
      return r;
    });
    if (guardado) {
      ev.waitUntil(red.catch(() => {}));
      return guardado;
    }
    return red;
  })());
});
