/* Worker de Python: carga Pyodide + numpy + scipy en segundo plano y corre el paquete estad tal cual.
 *
 * Todo lo que baja (Pyodide del CDN y los .py del repo) queda en Cache Storage, así la segunda vez
 * arranca sin conexión. No depende de que el service worker controle a este worker (en iPhone no
 * siempre pasa): el propio worker reemplaza fetch e importScripts por versiones que miran la caché.
 */
const PYODIDE = "https://cdn.jsdelivr.net/pyodide/v0.29.5/full/";
const CACHE_CDN = "estad-pyodide-v0.29.5";
const CACHE_APP = "estad-app-py";

let RAIZ = "";            // URL de la raíz del repo (la carpeta que tiene estad/, ejemplos/ y web/)
let pyodide = null;
let web = null;           // módulo estad.web

const fetchOriginal = self.fetch.bind(self);

function estado(texto, pct) { postMessage({ tipo: "estado", texto, pct }); }

async function deCache(nombreCache, url, revalidar) {
  const cache = await caches.open(nombreCache);
  const hit = await cache.match(url);
  if (hit) {
    if (revalidar) {  // archivos del repo: se usan los guardados y se actualizan para la próxima
      fetchOriginal(url, { cache: "no-cache" }).then(r => { if (r.ok) cache.put(url, r); }).catch(() => {});
    }
    return hit;
  }
  const r = await fetchOriginal(url, { cache: revalidar ? "no-cache" : "default" });
  if (r.ok) await cache.put(url, r.clone());
  return r;
}

// fetch de Pyodide (wasm, stdlib, lock, wheels): primero la caché
self.fetch = (entrada, opciones) => {
  const url = entrada instanceof Request ? entrada.url : String(entrada);  // string, URL o Request
  if (url.startsWith(PYODIDE)) return deCache(CACHE_CDN, url, false);
  return fetchOriginal(entrada, opciones);
};

// importScripts de pyodide.asm.js: se baja con fetch (pasa por la caché) y se evalúa
const scripts = {};
const importOriginal = self.importScripts.bind(self);
self.importScripts = (...urls) => {
  for (const u of urls) {
    if (scripts[u] !== undefined) (0, eval)(scripts[u] + "\n//# sourceURL=" + u);
    else importOriginal(u);
  }
};
async function precargarScript(url) {
  scripts[url] = await (await self.fetch(url)).text();
}

async function iniciar() {
  const t0 = Date.now();
  estado("Bajando Python…", 5);
  await precargarScript(PYODIDE + "pyodide.js");
  (0, eval)(scripts[PYODIDE + "pyodide.js"]);
  await precargarScript(PYODIDE + "pyodide.asm.js");
  estado("Iniciando Python…", 20);
  pyodide = await loadPyodide({ indexURL: PYODIDE });
  estado("Cargando numpy y scipy…", 45);
  await pyodide.loadPackage(["numpy", "scipy", "pyyaml"]);
  estado("Copiando el resolvedor…", 75);
  const lista = await (await deCache(CACHE_APP, RAIZ + "web/archivos.json", true)).json();
  pyodide.FS.mkdirTree("/proyecto/estad");
  pyodide.FS.mkdirTree("/proyecto/ejemplos");
  await Promise.all(lista.map(async rel => {
    const r = await deCache(CACHE_APP, RAIZ + rel, true);
    if (!r.ok) throw new Error("No se pudo bajar " + rel);
    pyodide.FS.writeFile("/proyecto/" + rel, await r.text());
  }));
  estado("Importando scipy.stats…", 88);
  pyodide.runPython(`
import sys
sys.path.insert(0, "/proyecto")
import scipy.stats, scipy.optimize, scipy.special, numpy, yaml
from estad import web
`);
  web = pyodide.globals.get("web");
  estado("Listo", 100);
  postMessage({ tipo: "listo", segundos: (Date.now() - t0) / 1000 });
}

const cola = [];
let ocupado = false;
async function procesar() {
  if (ocupado || !web) return;
  ocupado = true;
  while (cola.length) {
    const { id, fn, args } = cola.shift();
    let json;
    try {
      json = web[fn](...args);
    } catch (e) {
      json = JSON.stringify({ ok: false, error: String(e.message || e).split("\n").filter(Boolean).pop() });
    }
    postMessage({ tipo: "respuesta", id, json });
  }
  ocupado = false;
}

onmessage = async ev => {
  const m = ev.data;
  if (m.tipo === "iniciar") {
    RAIZ = m.raiz;
    try {
      await iniciar();
      procesar();
    } catch (e) {
      postMessage({ tipo: "error", texto: String(e.message || e) });
    }
  } else if (m.tipo === "llamar") {
    cola.push(m);
    procesar();
  } else if (m.tipo === "pytest") {
    // Solo para web/pruebas.html: corre la suite de tests dentro de Pyodide
    try {
      await pyodide.loadPackage(["pytest"]);
      for (const rel of m.archivos) {
        const r = await fetchOriginal(RAIZ + rel, { cache: "no-cache" });
        pyodide.FS.mkdirTree("/proyecto/" + rel.split("/").slice(0, -1).join("/"));
        pyodide.FS.writeFile("/proyecto/" + rel, await r.text());
      }
      let salida = "";
      pyodide.setStdout({ batched: s => { salida += s + "\n"; postMessage({ tipo: "pytest-linea", texto: s }); } });
      pyodide.setStderr({ batched: s => { salida += s + "\n"; postMessage({ tipo: "pytest-linea", texto: s }); } });
      const codigo = pyodide.runPython(`
import os, pytest
os.chdir("/proyecto")
int(pytest.main(["-q", "-p", "no:cacheprovider", *${JSON.stringify(m.args)}]))
`);
      postMessage({ tipo: "pytest-fin", codigo: Number(codigo), salida });
    } catch (e) {
      postMessage({ tipo: "pytest-fin", codigo: -1, salida: String(e) });
    }
  }
};
