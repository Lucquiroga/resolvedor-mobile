/* Service worker: guarda la app (HTML, JS, CSS, guía, JSON) para abrirla sin conexión.
 * Estrategia: con conexión trae la versión nueva (y la guarda); sin conexión, responde con lo guardado.
 * Los cálculos son JavaScript (js/): no hace falta nada más para usarla sin conexión.
 * Subir VERSION cuando cambie la lista de archivos, y el ?v= de app.js y estilos.css en index.html en cada cambio.
 */
const VERSION = "estad-shell-v4";
const ARCHIVOS = [
  "./", "index.html", "app.js", "estilos.css", "manifest.webmanifest",
  "catalogo.json", "examenes.json", "firmas.json", "diagnostico.json", "planteo.json",
  "js/core.js", "js/media.js", "js/varianza.js", "js/bernoulli.js", "js/comp_varianzas.js", "js/comp_medias.js",
  "js/chi2.js", "js/regresion.js", "js/estad.js", "js/yaml.js",
  "icono-192.png", "icono-512.png", "apple-touch-icon.png",
  "../docs/GUIA_DE_USO.md",
];

self.addEventListener("install", ev => {
  ev.waitUntil(caches.open(VERSION).then(c => c.addAll(ARCHIVOS.map(a => new Request(a, { cache: "no-cache" })))));
  self.skipWaiting();
});

self.addEventListener("activate", ev => {
  ev.waitUntil((async () => {
    // también borra lo que guardaba la versión con Python (Pyodide, unos 30 MB)
    for (const k of await caches.keys()) if (k.startsWith("estad-") && k !== VERSION) await caches.delete(k);
    await self.clients.claim();
  })());
});

self.addEventListener("fetch", ev => {
  const req = ev.request;
  const url = new URL(req.url);
  if (req.method !== "GET" || url.origin !== location.origin) return;
  if (url.pathname.endsWith("/pruebas.html") || url.pathname.endsWith("/casos.json") || url.pathname.endsWith("/pruebas.js")) return;
  ev.respondWith((async () => {
    // Con conexión: la versión nueva (si responde en 5 s). Sin conexión: la guardada.
    const cache = await caches.open(VERSION);
    const clave = req.mode === "navigate" ? new URL("index.html", self.registration.scope).href : req;
    try {
      const control = new AbortController();
      const t = setTimeout(() => control.abort(), 5000);
      const r = await fetch(req, { cache: "no-cache", signal: control.signal });
      clearTimeout(t);
      if (r.ok) { await cache.put(clave, r.clone()); return r; }
      const guardado = await cache.match(clave, { ignoreSearch: true });
      return guardado || r;
    } catch {
      const guardado = await cache.match(clave, { ignoreSearch: true });
      if (guardado) return guardado;
      throw new Error("sin conexión");
    }
  })());
});
