// Puente entre la app del celular y el paquete en JavaScript (traducción de estad/web.py y estad/meta.py).
// Lee lo escrito en el formulario como lo hace la interfaz de escritorio, resuelve los exámenes guardados
// y los YAML pegados, y arma el resultado para la pantalla.
import * as core from "./core.js";
import * as media from "./media.js";
import * as varianza from "./varianza.js";
import * as bernoulli from "./bernoulli.js";
import * as comp_varianzas from "./comp_varianzas.js";
import * as comp_medias from "./comp_medias.js";
import * as chi2 from "./chi2.js";
import * as regresion from "./regresion.js";
import { leerYaml } from "./yaml.js";

export const MODULOS = { core, media, varianza, bernoulli, comp_varianzas, comp_medias, chi2, regresion };
// Orden de los temas (igual que TEMAS en estad/__main__.py)
export const TEMAS = ["media", "varianza", "bernoulli", "comp_varianzas", "comp_medias", "chi2", "regresion"];
export const VALORES = {
  "A'": "A' (desvío)", "B'": "B' (desvío)", A_total: "A · N (total)", B_total: "B · N (total)",
  e: "e (error)", xc: "x̄c", "xc1 (LIC)": "x̄c1 (LIC)", "xc2 (LSC)": "x̄c2 (LSC)", xbar: "x̄",
  beta: "β", potencia: "1 − β", "alfa*": "α*", alfa_real: "α real", beta_real: "β real",
  Sc2: "Sc²", jc2: "jc²", j2: "j²", j2_previa: "j² (F previa)",
  sd: "σd", nu: "ν", nu_garcia: "ν (García)", d_media: "d̄",
  minimo_garantizado: "mínimo garantizado", maximo: "máximo", minimo: "mínimo",
  x1: "x̄1", x2: "x̄2", p_hat: "p̂", porcentaje: "% mínimo", metodo: "método",
  chi2: "χ²c", critico: "χ²(1−α; ν)", k: "k (clases)", mu: "μ", sigma: "σ", lam: "λ",
  theta: "θ", delta: "δ",
  r2: "r²", t_critico: "t(1−α; n−2)",
  rho2_A: "ρ² A", rho2_B: "ρ² B", y0: "ŷ0", R2: "R²", R2aj: "R² ajustado",
  n_minimo: "n mínimo", rc_minimo: "rc mínimo",
};

let FIRMAS = null, SIMBOLOS = {};
/** firmas: web/firmas.json; catalogo: web/catalogo.json (para los nombres de los campos en los errores). */
export function iniciar(firmas, catalogo) {
  FIRMAS = firmas;
  SIMBOLOS = {};
  for (const t of catalogo || []) for (const c of t.calculos) for (const p of c.params) SIMBOLOS[p.nombre] = p.simbolo;
}

// ---------- llamar funciones con argumentos por nombre (como **kwargs de Python) ----------
function funcion(nombre) {
  const [mod, ...resto] = nombre.split(".");
  const m = MODULOS[mod];
  if (resto.length === 1) {
    const f = m && m[resto[0]];
    if (typeof f !== "function") throw new core.ErrorPy("AttributeError", `module 'estad.${mod}' has no attribute '${resto[0]}'`);
    return f;
  }
  return null;
}
function posicionales(nombre, kwargs, quien) {
  const firma = FIRMAS[nombre];
  if (!firma) throw new core.ErrorPy("AttributeError", `no existe ${nombre}`);
  const nombres = firma.map((p) => p.n);
  for (const k of Object.keys(kwargs)) {
    if (!nombres.includes(k)) throw new core.ErrorPy("TypeError", `${quien}() got an unexpected keyword argument '${k}'`);
  }
  const faltan = firma.filter((p) => p.o && !(p.n in kwargs)).map((p) => `'${p.n}'`);
  if (faltan.length) {
    throw new core.ErrorPy("TypeError", `${quien}() missing ${faltan.length} required positional argument${faltan.length > 1 ? "s" : ""}: ` +
      (faltan.length > 1 ? faltan.slice(0, -1).join(", ") + " and " + faltan[faltan.length - 1] : faltan[0]));
  }
  return nombres.map((n) => (n in kwargs ? kwargs[n] : undefined));
}
export function llamar(nombre, kwargs = {}) {
  return funcion(nombre)(...posicionales(nombre, kwargs, nombre.split(".").pop()));
}
export function nuevoSimple(kwargs = {}) {
  return new regresion.Simple(...posicionales("regresion.Simple", kwargs, "__init__"));
}
export function metodoSimple(modelo, metodo, kwargs = {}) {
  if (!regresion.Simple.prototype[metodo]) throw new core.ErrorPy("AttributeError", `'Simple' object has no attribute '${metodo}'`);
  return modelo[metodo](...posicionales(`regresion.Simple.${metodo}`, kwargs, metodo));
}

// ---------- lectura de los campos de texto (estad/__main__._valor y meta.leer) ----------
const ENTERO = /^[+-]?\d+(_\d+)*$/;
const REAL = /^[+-]?((\d+(_\d+)*)?\.?\d*(_\d+)*([eE][+-]?\d+)?|inf|infinity|nan)$/i;
function num(s) {
  const l = s.toLowerCase();
  if (["si", "sí", "s", "true", "verdadero"].includes(l)) return true;
  if (["no", "false", "falso"].includes(l)) return false;
  const t = s.replace(/,/g, ".");
  if (ENTERO.test(t)) return parseInt(t.replace(/_/g, ""), 10);
  if (REAL.test(t) && /\d|inf|nan/i.test(t)) {
    const u = t.replace(/_/g, "").toLowerCase();
    if (u.includes("nan")) return NaN;
    if (u.includes("inf")) return u.startsWith("-") ? -Infinity : Infinity;
    const v = Number(u);
    if (!Number.isNaN(v)) return v;
  }
  return s;
}
export function valor(txt) {
  txt = String(txt ?? "").trim();
  if (txt === "") return null;
  if (txt.includes(";")) return txt.split(";").filter((f) => f.trim()).map(valor);
  let partes;
  // Un guion suelto separa datos, como en la guía ("3,8 – 3,74 – 3,98"); pegado a un número es el signo.
  if (/\s/.test(txt)) partes = txt.split(/\s+/).filter((p) => !["-", "–", "—"].includes(p));
  else if ((txt.match(/,/g) || []).length > 1) partes = txt.split(",");
  else partes = [txt];
  const vals = partes.map(num);
  return vals.length > 1 ? vals : vals[0];
}
const verdad = (v) => !(v === false || v === 0 || v === "" || v === null || (Array.isArray(v) && !v.length));
/** Convierte lo escrito en cada campo ({nombre: texto}) en los argumentos de la función. */
export function leer(params, textos) {
  const args = {};
  for (const p of params) {
    const txt = textos[p.n] ?? "";
    let v = valor(txt);
    if (p.t === "bool") {
      if (v !== null) args[p.n] = verdad(v);
      continue;
    }
    if (v === null) {
      if (p.o) throw core.ValueError(`Falta completar «${SIMBOLOS[p.n] || p.n}».`);
      continue;
    }
    if (p.t === "str") v = Array.isArray(v) ? String(txt).trim() : core.pyStr(v);
    args[p.n] = v;
  }
  return args;
}

/** Resuelve el cálculo con lo escrito en los campos. Devuelve la lista de Resultado a mostrar. */
export function resolverCalculo(tema, interno, textos) {
  const mod = TEMAS[tema];
  if (interno.startsWith("simple → ")) {
    const metodo = interno.split("→ ")[1];
    const modelo = nuevoSimple(leer(FIRMAS["regresion.Simple"], textos));
    const args = leer(FIRMAS[`regresion.Simple.${metodo}`], textos);
    if (metodo === "ajuste") return [metodoSimple(modelo, "ajuste", args)];
    return [modelo.ajuste(), metodoSimple(modelo, metodo, args)];
  }
  return [llamar(`${mod}.${interno}`, leer(FIRMAS[`${mod}.${interno}`], textos))];
}

// ---------- resultado para la pantalla ----------
function aviso(res) {
  const numeros = Object.values(res.valores).filter((v) => typeof v === "number");
  if (numeros.some((v) => !Number.isFinite(v)) || /\b(nan|inf)\b/.test(String(res))) {
    return "Algún valor salió «nan» o infinito: este resultado NO es confiable, no lo copies. " +
      "Revisá los datos o resolvelo en la compu.";
  }
  return "";
}
export function aDict(res) {
  const tipo = res.decision ? (res.decision.startsWith(core.RECHAZA) ? "rechaza" : "norechaza") : "estima";
  const valores = Object.entries(res.valores)
    .filter(([, v]) => !(Array.isArray(v) && v.length && v[0] && typeof v[0] === "object" && !Array.isArray(v[0])));
  return {
    titulo: res.titulo,
    hipotesis: [...res.hipotesis],
    riesgo: res.riesgo,
    tablas: res.tablas,
    critico: res.critico,
    cr: res.cr,
    rd: res.rd,
    pasos: [...res.pasos],
    conclusion: res.conclusion,
    decision: res.decision || "",
    tipo,
    valores: valores.map(([k, v]) => [VALORES[k] || k, core.fmt(v)]),
    texto: String(res),
    aviso: aviso(res),
  };
}
function respuesta(fn) {
  try {
    return { ok: true, resultados: fn().map(aDict) };
  } catch (e) {
    if (!(e instanceof core.ErrorPy)) console.error(e);
    return { ok: false, error: e.message || e.tipo || String(e) };
  }
}
export function resolver(tema, interno, textos) {
  return respuesta(() => resolverCalculo(Number(tema), interno, textos));
}

// ---------- exámenes guardados y YAML ----------
/** Igual que `python -m estad resolver` (__main__.resolver), pero devolviendo los resultados. */
export function resolverProblema(p) {
  if (p.funcion === "simple") {
    const m = nuevoSimple(p.datos || {});
    const res = [metodoSimple(m, "ajuste", p.ajuste || {})];
    for (const ped of p.pedidos || []) res.push(metodoSimple(m, ped.metodo, ped.args || {}));
    return res;
  }
  if (!MODULOS[p.tema] || p.tema === "core") throw new core.ErrorPy("KeyError", core.pyRepr(p.tema));
  return [llamar(`${p.tema}.${p.funcion}`, p.datos || {})];
}
export function resolverExamen(problema) {
  return respuesta(() => resolverProblema(problema));
}
/** Resuelve un YAML pegado o abierto desde el celular (todos sus problemas, en orden). */
export function resolverYaml(texto) {
  return respuesta(() => {
    let doc = leerYaml(texto);
    if (!Array.isArray(doc)) doc = [doc];
    const res = [];
    for (const p of doc) {
      const r = resolverProblema(p);
      if (p.titulo) r[0].titulo = `${p.titulo} — ${r[0].titulo}`;
      res.push(...r);
    }
    return res;
  });
}

// ---------- diagnóstico: las distribuciones de este dispositivo contra las de la compu (scipy) ----------
function evaluar(e) {
  let m;
  const c = core;
  if ((m = e.match(/^Z\((.*)\)$/))) return c.Z(+m[1]);
  if ((m = e.match(/^t\((.*);(.*)\)$/))) return c.T(+m[1], +m[2]);
  if ((m = e.match(/^χ²\((.*);(.*)\)$/))) return c.C(+m[1].replace(",", "."), +m[2]);
  if ((m = e.match(/^F\((.*);(.*);(.*)\)$/))) return c.F(+m[1], +m[2], +m[3]);
  if ((m = e.match(/^Φ\((.*)\)$/))) return c.Phi(+m[1]);
  if ((m = e.match(/^Ft\((.*);(.*)\)$/))) return c.Ft(+m[1], +m[2]);
  if ((m = e.match(/^Fχ²\((.*);(.*)\)$/))) return c.Fchi(+m[1], +m[2]);
  if ((m = e.match(/^FF\((.*);(.*);(.*)\)$/))) return c.FF(+m[1], +m[2], +m[3]);
  if ((m = e.match(/^Gamma\((.*);(.*);(.*)\)$/))) return c.gammaCdf(+m[1], +m[2], 1 / +m[3]);
  if ((m = e.match(/^binom\.cdf\((.*);(.*);(.*)\)$/))) return c.binom_cdf(+m[1], +m[2], +m[3]);
  if ((m = e.match(/^binom\.sf\((.*);(.*);(.*)\)$/))) return c.binom_sf(+m[1], +m[2], +m[3]);
  if ((m = e.match(/^Fb\((.*)\/(.*);(.*)\) app$/))) return c.Fb(+m[1], +m[2], +m[3]);
  if ((m = e.match(/^Gb\((.*)\/(.*);(.*)\) app$/))) return c.Gb(+m[1], +m[2], +m[3]);
  if ((m = e.match(/^poisson\.cdf\((.*);(.*)\)$/))) return c.Fp(+m[1], +m[2]);
  if ((m = e.match(/^poisson\.sf\((.*);(.*)\)$/))) return c.Gp(+m[1] + 1, +m[2]);
  if ((m = e.match(/^Fp\((.*);(.*)\) app$/))) return c.Fp(+m[1], +m[2]);
  if ((m = e.match(/^betainc\((.*);(.*);(.*)\)$/))) return c.betaInc(+m[1], +m[2], +m[3])[0];
  return NaN;
}
/** Compara con web/diagnostico.json (valores de scipy en la compu, con 12 cifras). */
export function diagnostico(esperados) {
  const distintos = [];
  for (const [etiqueta, ref] of esperados) {
    const v = evaluar(etiqueta);
    const bien = typeof ref === "number" && Number.isFinite(v) &&
      Math.abs(v - ref) <= 1e-10 * Math.max(Math.abs(ref), 1e-12) + 1e-14;
    if (!bien) distintos.push([etiqueta, String(v), String(ref)]);
  }
  return { total: esperados.length, distintos };
}
