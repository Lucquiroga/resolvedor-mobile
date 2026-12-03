// Corre contra la versión JavaScript todos los casos grabados de la suite de pytest (web/js/casos.json,
// lo genera web/grabar_casos.py) y los exámenes guardados. Exige el mismo texto para la hoja, los mismos
// valores (error relativo ≤ 1e-9), la misma decisión y los mismos errores.
import * as E from "./estad.js";
import { leerYaml } from "./yaml.js";

const TOL = 1e-9;

function decodificar(v) {
  if (Array.isArray(v)) return v.map(decodificar);
  if (v && typeof v === "object") {
    if ("$float" in v) {
      const f = v.$float;
      return f === "nan" ? NaN : f === "inf" ? Infinity : f === "-inf" ? -Infinity : f;
    }
    if ("$dict" in v) return Object.fromEntries(v.$dict.map(([k, x]) => [k, decodificar(x)]));
    return Object.fromEntries(Object.entries(v).map(([k, x]) => [k, decodificar(x)]));
  }
  return v;
}

function cercanos(a, b) {
  if (typeof a === "number" && typeof b === "number") {
    if (Number.isNaN(a) || Number.isNaN(b)) return Number.isNaN(a) && Number.isNaN(b);
    if (a === b) return true;
    return Math.abs(a - b) <= TOL * Math.max(Math.abs(a), Math.abs(b)) + 1e-13;
  }
  return false;
}
// Compara lo esperado (JSON de Python) con lo obtenido en JS. Devuelve "" si es igual o el motivo.
function comparar(esp, obt, ruta = "") {
  if (esp && typeof esp === "object" && "$resultado" in esp) {
    const R = esp.$resultado;
    if (!obt || typeof obt.toString !== "function" || !("valores" in obt)) return `${ruta}: se esperaba un Resultado`;
    const texto = String(obt);
    if (!textosIguales(R.texto, texto)) return `${ruta} texto distinto:\n${diferencia(R.texto, texto)}`;
    if ((obt.decision || null) !== (R.decision || null)) return `${ruta} decisión: ${R.decision} ≠ ${obt.decision}`;
    if (obt.titulo !== R.titulo) return `${ruta} título: ${R.titulo} ≠ ${obt.titulo}`;
    return comparar(R.valores, obt.valores, ruta + ".valores");
  }
  if (esp && typeof esp === "object" && "$dict" in esp) {
    if (!obt || typeof obt !== "object") return `${ruta}: se esperaba un dict`;
    const claves = esp.$dict.map(([k]) => k), ko = Object.keys(obt);
    if (claves.join("|") !== ko.join("|")) return `${ruta} claves: [${claves}] ≠ [${ko}]`;
    for (const [k, x] of esp.$dict) { const m = comparar(x, obt[k], `${ruta}.${k}`); if (m) return m; }
    return "";
  }
  if (esp && typeof esp === "object" && "$float" in esp) return cercanos(decodificar(esp), obt) ? "" : `${ruta}: ${decodificar(esp)} ≠ ${obt}`;
  if (Array.isArray(esp)) {
    if (!Array.isArray(obt) || obt.length !== esp.length) return `${ruta}: lista ${JSON.stringify(esp).slice(0, 80)} ≠ ${JSON.stringify(obt)?.slice(0, 80)}`;
    for (let i = 0; i < esp.length; i++) { const m = comparar(esp[i], obt[i], `${ruta}[${i}]`); if (m) return m; }
    return "";
  }
  if (typeof esp === "number") return cercanos(esp, typeof obt === "object" && obt !== null ? Number(obt) : obt) ? "" : `${ruta}: ${esp} ≠ ${obt}`;
  if (esp === null) return obt === null || obt === undefined ? "" : `${ruta}: None ≠ ${obt}`;
  return esp === obt ? "" : `${ruta}: ${JSON.stringify(esp)} ≠ ${JSON.stringify(obt)}`;
}
// Números "crudos" de numpy/LAPACK (listas y dicts impresos con repr, 16 cifras): pueden diferir en las
// últimas cifras. Se comparan con la misma tolerancia que los valores; el resto del texto, exacto.
const CRUDO = /-?\d+\.\d{8,}(e[+-]\d+)?/g;
function textosIguales(a, b) {
  if (a === b) return true;
  if (a.replace(CRUDO, "#") !== b.replace(CRUDO, "#")) return false;
  const na = a.match(CRUDO) || [], nb = b.match(CRUDO) || [];
  return na.length === nb.length && na.every((x, i) => cercanos(Number(x), Number(nb[i])));
}
function diferencia(a, b) {
  const la = a.split("\n"), lb = b.split("\n");
  for (let i = 0; i < Math.max(la.length, lb.length); i++) {
    if (la[i] !== lb[i]) return `  línea ${i + 1}\n  Python: ${la[i]}\n  JS:     ${lb[i]}`;
  }
  return "";
}

function correrCaso(c, examenes) {
  const args = decodificar(c.args);
  if (c.fn === "$examen") {
    const ex = examenes.find((x) => x.archivo === args.archivo);
    const r = E.resolverExamen(ex.problemas[args.indice].problema);
    return r.ok ? r.resultados.map((x) => x.texto) : { error: r.error };
  }
  if (c.fn === "$formulario") {
    const r = E.resolver(args.tema, args.interno, args.textos);
    return r.ok ? r.resultados.map((x) => x.texto) : { error: r.error };
  }
  if (c.fn.startsWith("regresion.Simple")) {
    const modelo = E.nuevoSimple(decodificar(c.init));
    if (c.fn === "regresion.Simple") return modelo;
    return E.metodoSimple(modelo, c.fn.split(".").pop(), args);
  }
  return E.llamar(c.fn, args);
}

function verificar(c, examenes) {
  let obt;
  try {
    obt = correrCaso(c, examenes);
  } catch (e) {
    if ("error" in c) {
      if (e.tipo !== c.error) return `error ${c.error} esperado, salió ${e.tipo || e.name}: ${e.message}`;
      if (c.error !== "web" && e.message !== c.mensaje) return `mensaje distinto:\n  Python: ${c.mensaje}\n  JS:     ${e.message}`;
      return "";
    }
    return `excepción: ${e.tipo || e.name}: ${e.message}\n${(e.stack || "").split("\n").slice(0, 4).join("\n")}`;
  }
  if ("error" in c) {
    if (c.error === "web" && obt && obt.error !== undefined) return "";
    return `se esperaba el error ${c.error}: ${c.mensaje}`;
  }
  if (c.fn === "$examen" || c.fn === "$formulario") {
    if (obt.error) return `error: ${obt.error}`;
    if (obt.length !== c.ok.length) return `${c.ok.length} resultados esperados, salieron ${obt.length}`;
    for (let i = 0; i < obt.length; i++) {
      if (!textosIguales(c.ok[i], obt[i])) return `resultado ${i + 1}:\n${diferencia(c.ok[i], obt[i])}`;
    }
    return "";
  }
  return comparar(c.ok, obt, c.fn);
}

/** Corre todo. informar(texto) recibe el avance. Devuelve {total, fallas: [[caso, motivo]], ms}. */
export async function correr(informar = () => {}, base = "") {
  const traer = (u) => fetch(base + u, { cache: "no-cache" }).then((r) => { if (!r.ok) throw new Error(u + ": " + r.status); return r.json(); });
  const [casos, firmas, catalogo, examenes, diag] = await Promise.all(
    ["js/casos.json", "firmas.json", "catalogo.json", "examenes.json", "diagnostico.json"].map(traer));
  E.iniciar(firmas, catalogo);
  const fallas = [];
  const t0 = performance.now();
  // 1) distribuciones contra scipy
  const d = E.diagnostico(diag);
  for (const x of d.distintos) fallas.push([{ fn: "diagnostico", args: x[0] }, `JS ${x[1]} ≠ scipy ${x[2]}`]);
  // 2) los YAML de ejemplos/ leídos en JS dan los mismos problemas que pyyaml
  for (const ex of examenes) {
    try {
      const texto = await fetch(base + "../ejemplos/" + ex.archivo, { cache: "no-cache" }).then((r) => r.text());
      const doc = leerYaml(texto);
      const m = JSON.stringify(doc) === JSON.stringify(ex.problemas.map((p) => p.problema)) ? "" : "el YAML leído en JS no coincide con pyyaml";
      if (m) fallas.push([{ fn: "yaml", args: ex.archivo }, m]);
    } catch (e) { fallas.push([{ fn: "yaml", args: ex.archivo }, String(e)]); }
  }
  // 3) cada llamada de la suite de pytest
  for (let i = 0; i < casos.length; i++) {
    const c = casos[i];
    const m = verificar(c, examenes);
    if (m) fallas.push([c, m]);
    if (i % 25 === 0) { informar(`${i + 1}/${casos.length} casos…`); await new Promise((r) => setTimeout(r)); }
  }
  return { total: casos.length + d.total + examenes.length, fallas, ms: performance.now() - t0 };
}
