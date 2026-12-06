// Tema V – Comparación de dos medias: σ conocidos, amalgamado, Welch, apareadas y porcentual (h).
// (Traducción de estad/comp_medias.py)
import { prueba_F_previa } from "./comp_varianzas.js";
import { comprobar_n, nc, NO_RECHAZA, RECHAZA, Resultado, T, Z, alfa_de_conf, fmt, iterar_n, brentq, statMean, statStdev,
  pySum, ValueError, pyRepr } from "./core.js";

const nada = (x) => x === null || x === undefined;

export function nu_welch(S1, n1, S2, n2, h = 1.0) {
  const a = S1 ** 2 / n1, b = h ** 2 * S2 ** 2 / n2;
  return Math.floor((a + b) ** 2 / (a ** 2 / (n1 - 1) + b ** 2 / (n2 - 1)));
}

export function S_amalgamado(S1, n1, S2, n2) {
  return Math.sqrt(((n1 - 1) * S1 ** 2 + (n2 - 1) * S2 ** 2) / (n1 + n2 - 2));
}

const _AVISO_III = "Caso III (bilateral): α/2 en cada cola. Ojo: si la pregunta es «¿existen diferencias?», " +
  "el profesor la plantea a la luz de los datos (caso I o II según el signo de d).";

function _signo(caso) {
  const s = { I: "≤", II: "≥", III: "=" }[caso];
  if (!s) throw ValueError(`caso debe ser 'I', 'II' o 'III' (se recibió ${pyRepr(caso)})`);
  return s;
}

function _desvio(metodo, S1, n1, S2, n2, h, sigma1, sigma2) {
  if (metodo === "conocidos") {
    const s = Math.sqrt(sigma1 ** 2 / n1 + h ** 2 * sigma2 ** 2 / n2);
    return [s, null, `σd = √(σ1²/n1 + h²σ2²/n2) = ${fmt(s)} (Normal).`];
  }
  if (metodo === "amalgamado") {
    const Sa = S_amalgamado(S1, n1, S2, n2);
    const s = Sa * Math.sqrt(1 / n1 + h ** 2 / n2);
    const v = n1 + n2 - 2;
    return [s, v, `Sa = √(((n1−1)S1² + (n2−1)S2²)/(n1+n2−2)) = ${fmt(Sa)}; σd = Sa·√(1/n1 + h²/n2) = ${fmt(s)}; ν = ${v}.`];
  }
  const s = Math.sqrt(S1 ** 2 / n1 + h ** 2 * S2 ** 2 / n2);
  const v = nu_welch(S1, n1, S2, n2, h);
  return [s, v, `Welch: σd = √(S1²/n1 + h²S2²/n2) = ${fmt(s)}; ν de Welch (entero inferior) = ${v}.`];
}

/** Muestras independientes. */
export function comparar(x1, S1, n1, x2, S2, n2, caso = null, alpha = null, delta0 = 0.0, h = null, metodo = "auto",
  sigma1 = null, sigma2 = null, conf = null, unilateral = null) {
  const solo_estimar = !nada(conf) && nada(caso) && nada(alpha);
  caso = String(caso || "I").toUpperCase();
  alpha = nada(alpha) ? 0.05 : alpha;
  const hh = nada(h) ? 1.0 : h;
  const r = new Resultado("Comparación de medias (muestras independientes)" + (solo_estimar ? " – estimación" : ""));
  if (!nada(sigma1) && !nada(sigma2)) metodo = "conocidos";
  if (metodo === "auto") {
    const f = prueba_F_previa(S1, n1, S2, n2);
    r.pasos.push(...f.pasos);
    metodo = f.get("metodo");
    r.valores.j2_previa = f.get("j2");
  }
  const [sd, v, txt] = _desvio(metodo, S1, n1, S2, n2, hh, sigma1, sigma2);
  r.paso(txt);
  const q = v === null ? (p) => Z(p) : (p) => T(p, v);
  const d = x1 - hh * x2;
  const signo = _signo(caso);
  if (solo_estimar) {
    r.paso(`d = x̄1 − ${nada(h) ? "" : fmt(hh) + "·"}x̄2 = ${fmt(d)}.`);
    Object.assign(r.valores, { metodo, sd, nu: v !== null ? v : "Z", d });
  } else if (nada(h)) {
    r.plantear("μ1 − μ2", signo, delta0, `α = ${fmt(alpha)}`);
    r.paso(`δ = μ1 − μ2; d = x̄1 − x̄2 = ${fmt(x1)} − ${fmt(x2)} = ${fmt(d)}.`);
  } else {
    delta0 = 0.0;
    r.plantear(`μ1 − ${fmt(hh)}·μ2`, signo, 0, `α = ${fmt(alpha)}`);
    r.paso(`δ* = μ1 − ${fmt(hh)}·μ2; d* = x̄1 − h·x̄2 = ${fmt(x1)} − ${fmt(hh)}·${fmt(x2)} = ${fmt(d)}.`);
  }
  if (!solo_estimar) {
    const pr = caso === "III" ? 1 - alpha / 2 : 1 - alpha;
    const cuantil = `${v === null ? "Z" : "t"}(${fmt(pr, 3)}${v === null ? "" : "; " + v})`;
    let rej, dc;
    if (caso === "III") {
      const dc1 = delta0 - q(pr) * sd, dc2 = delta0 + q(pr) * sd;
      rej = d < dc1 || d > dc2;
      r.critico = `dc1; dc2 = δ0 ∓ ${cuantil}·σd = ${fmt(delta0)} ∓ ${fmt(q(pr))}·${fmt(sd)} → dc1 = ${fmt(dc1)}; dc2 = ${fmt(dc2)}`;
      r.cr = `Si d < ${fmt(dc1)} o d > ${fmt(dc2)} → R. H0`;
      r.rd = `Si la diferencia muestral d queda fuera de [${fmt(dc1)}; ${fmt(dc2)}], se rechaza H0.`;
      r.paso(_AVISO_III);
      dc = [dc1, dc2];
    } else {
      dc = caso === "I" ? delta0 + q(pr) * sd : delta0 - q(pr) * sd;
      rej = caso === "I" ? d > dc : d < dc;
      const sg = caso === "I" ? "+" : "−";
      r.critico = `dc = δ0 ${sg} ${cuantil}·σd = ${fmt(delta0)} ${sg} ${fmt(q(pr))}·${fmt(sd)} = ${fmt(dc)}`;
      r.cr = `Si d ${caso === "I" ? ">" : "<"} ${fmt(dc)} → R. H0`;
      r.rd = `Si la diferencia muestral d es ${caso === "I" ? "mayor" : "menor"} que ${fmt(dc)}, se rechaza H0.`;
    }
    r.decision = rej ? RECHAZA : NO_RECHAZA;
    r.paso(`d = ${fmt(d)} → ${r.decision}.`);
    r.concluir();
    Object.assign(r.valores, { metodo, sd, nu: v !== null ? v : "Z", d });
    if (caso === "III") Object.assign(r.valores, { dc1: dc[0], dc2: dc[1] });
    else r.valores.dc = dc;
    const lim = d - q(1 - alpha) * sd;
    r.valores.minimo_garantizado = lim;
    r.paso(`Diferencia mínima que se puede garantizar con ${fmt((1 - alpha) * 100, 2)} %: d − cuantil·σd = ${fmt(lim)}.`);
  }
  if (!nada(conf)) {
    const a = alfa_de_conf(conf);
    if (unilateral) {
      const e = q(1 - a) * sd;
      if (unilateral === "superior") {
        r.valores.maximo = d + e;
        r.paso(`Diferencia máxima esperada (${fmt((1 - a) * 100, 2)} %, un solo límite): d + cuantil(1−α)·σd = ${fmt(d)} + ${fmt(e)} = ${fmt(d + e)}.`);
        r.conclusion += `\nEstimación: P(δ ≤ ${fmt(d + e)}) = ${nc(a)} (diferencia máxima)`;
      } else {
        r.valores.minimo = d - e;
        r.paso(`Diferencia mínima (${fmt((1 - a) * 100, 2)} %, un solo límite): d − cuantil(1−α)·σd = ${fmt(d)} − ${fmt(e)} = ${fmt(d - e)}.`);
        r.conclusion += `\nEstimación: P(δ ≥ ${fmt(d - e)}) = ${nc(a)} (diferencia mínima)`;
      }
    } else {
      const e = q(1 - a / 2) * sd;
      Object.assign(r.valores, { A: d - e, B: d + e });
      r.paso(`IC del ${fmt((1 - a) * 100, 2)} %: B; A = d ± cuantil(1−α/2)·σd = ${fmt(d)} ± ${fmt(e)} → [${fmt(d - e)}; ${fmt(d + e)}].`);
      r.conclusion += `\nEstimación: P(${fmt(d - e)} ≤ δ ≤ ${fmt(d + e)}) = ${nc(a)}`;
    }
  }
  r.conclusion = r.conclusion.trim();
  return r;
}

/** Igual que comparar(), pero a partir de una tabla de frecuencias con las mismas marcas de clase. */
export function comparar_agrupados(marcas, frec1, frec2, caso = null, alpha = null, delta0 = 0.0, h = null,
  metodo = "auto", conf = null, unilateral = null) {
  const desc = (f) => {
    const m = Math.min(marcas.length, f.length);
    const n = pySum(f);
    const x = pySum(Array.from({ length: m }, (_, i) => marcas[i] * f[i])) / n;
    const S = Math.sqrt(pySum(Array.from({ length: m }, (_, i) => f[i] * (marcas[i] - x) ** 2)) / (n - 1));
    return [x, S, Math.trunc(n)];
  };
  const [x1, S1, n1] = desc(frec1);
  const [x2, S2, n2] = desc(frec2);
  const r = comparar(x1, S1, n1, x2, S2, n2, caso, alpha, delta0, h, metodo, null, null, conf, unilateral);
  r.pasos.unshift(`Con marcas de clase: población 1 → n = ${n1}, x̄ = ${fmt(x1)}, S = ${fmt(S1)}; población 2 → n = ${n2}, x̄ = ${fmt(x2)}, S = ${fmt(S2)}.`);
  Object.assign(r.valores, { x1, S1, n1, x2, S2, n2 });
  return r;
}

/** Muestras apareadas: dᵢ = aᵢ − h·bᵢ (h = 1 si no se indica). */
export function apareadas(a, b, caso = null, alpha = null, delta0 = 0.0, h = null, conf = null, unilateral = null) {
  const solo_estimar = !nada(conf) && nada(caso) && nada(alpha);
  caso = String(caso || "I").toUpperCase();
  alpha = nada(alpha) ? 0.05 : alpha;
  const hh = nada(h) ? 1.0 : h;
  const m = Math.min(a.length, b.length);
  const d = Array.from({ length: m }, (_, i) => a[i] - hh * b[i]);
  const n = d.length;
  const dm = statMean(d), Sd = statStdev(d);
  const sd = Sd / Math.sqrt(n);
  const v = n - 1;
  const r = new Resultado("Comparación de medias (muestras apareadas)" + (solo_estimar ? " – estimación" : ""));
  if (!nada(h)) delta0 = 0.0;
  if (!solo_estimar) r.plantear(nada(h) ? "δ" : "δ*", _signo(caso), delta0, `α = ${fmt(alpha)}; n = ${n}; ν = ${v}`);
  r.tabla("Diferencias por unidad", ["i", "x1", "x2", nada(h) ? "dᵢ = x1 − x2" : `dᵢ = x1 − ${fmt(hh)}·x2`],
    d.map((di, i) => [i + 1, a[i], b[i], di]));
  r.paso(`d̄ = Σdᵢ/n = ${fmt(dm)}; Sd = √(Σ(dᵢ − d̄)²/(n−1)) = ${fmt(Sd)}; σd = Sd/√n = ${fmt(sd)}; ν = n − 1 = ${v}.`);
  r.valores = { d_media: dm, Sd };
  if (!solo_estimar) {
    const pr = caso === "III" ? 1 - alpha / 2 : 1 - alpha;
    const tq = T(pr, v);
    let rej, dc1, dc2, dc;
    if (caso === "III") {
      dc1 = delta0 - tq * sd; dc2 = delta0 + tq * sd;
      rej = dm < dc1 || dm > dc2;
      r.critico = `d̄c1; d̄c2 = δ0 ∓ t(${fmt(pr, 3)}; ${v})·Sd/√n = ${fmt(delta0)} ∓ ${fmt(tq)}·${fmt(Sd)}/√${n}` +
        ` → d̄c1 = ${fmt(dc1)}; d̄c2 = ${fmt(dc2)}`;
      r.cr = `Si d̄ < ${fmt(dc1)} o d̄ > ${fmt(dc2)} → R. H0`;
      r.rd = `Si el promedio de las ${n} diferencias queda fuera de [${fmt(dc1)}; ${fmt(dc2)}], se rechaza H0.`;
      r.paso(_AVISO_III);
    } else {
      dc = caso === "I" ? delta0 + tq * sd : delta0 - tq * sd;
      rej = caso === "I" ? dm > dc : dm < dc;
      const sg = caso === "I" ? "+" : "−";
      r.critico = `d̄c = δ0 ${sg} t(${fmt(pr, 3)}; ${v})·Sd/√n = ${fmt(delta0)} ` +
        `${sg} ${fmt(tq)}·${fmt(Sd)}/√${n} = ${fmt(dc)}`;
      r.cr = `Si d̄ ${caso === "I" ? ">" : "<"} ${fmt(dc)} → R. H0`;
      r.rd = `Si el promedio de las ${n} diferencias es ${caso === "I" ? "mayor" : "menor"} que ${fmt(dc)}, se rechaza H0.`;
    }
    r.decision = rej ? RECHAZA : NO_RECHAZA;
    r.paso(`d̄ = ${fmt(dm)} → ${r.decision}.`);
    r.concluir();
    r.valores.minimo_garantizado = dm - T(1 - alpha, v) * sd;
    if (caso === "III") Object.assign(r.valores, { dc1, dc2 });
    else r.valores.dc = dc;
  }
  if (!nada(conf)) {
    const al = alfa_de_conf(conf);
    if (unilateral) {
      const e = T(1 - al, v) * sd;
      if (unilateral === "superior") {
        r.valores.maximo = dm + e;
        r.paso(`Diferencia máxima (${fmt((1 - al) * 100, 2)} %, un solo límite): d̄ + t(1−α; ${v})·Sd/√n = ${fmt(dm)} + ${fmt(e)} = ${fmt(dm + e)}.`);
        r.conclusion += `\nEstimación: P(δ ≤ ${fmt(dm + e)}) = ${nc(al)} (diferencia máxima)`;
      } else {
        r.valores.minimo = dm - e;
        r.paso(`Diferencia mínima (${fmt((1 - al) * 100, 2)} %, un solo límite): d̄ − t(1−α; ${v})·Sd/√n = ${fmt(dm)} − ${fmt(e)} = ${fmt(dm - e)}.`);
        r.conclusion += `\nEstimación: P(δ ≥ ${fmt(dm - e)}) = ${nc(al)} (diferencia mínima)`;
      }
    } else {
      const e = T(1 - al / 2, v) * sd;
      Object.assign(r.valores, { A: dm - e, B: dm + e });
      r.paso(`IC: B; A = d̄ ± t(1−α/2; ${v})·Sd/√n = ${fmt(dm)} ± ${fmt(e)} → [${fmt(dm - e)}; ${fmt(dm + e)}].`);
      r.conclusion += `\nEstimación: P(${fmt(dm - e)} ≤ δ ≤ ${fmt(dm + e)}) = ${nc(al)}`;
    }
  }
  r.conclusion = r.conclusion.trim();
  return r;
}

/** Porcentaje mínimo garantizado: h tal que d* = d*c (caso I). Con Welch, ν se recalcula con cada h. */
export function h_minimo(x1, S1, n1, x2, S2, n2, alpha = 0.05, metodo = "auto", sigma1 = null, sigma2 = null) {
  const r = new Resultado("Porcentaje mínimo que se puede garantizar");
  if (!nada(sigma1) && !nada(sigma2)) metodo = "conocidos";
  if (metodo === "auto") {
    const f = prueba_F_previa(S1, n1, S2, n2);
    r.pasos.push(...f.pasos);
    metodo = f.get("metodo");
  }
  const g = (h) => {
    const [sd, v] = _desvio(metodo, S1, n1, S2, n2, h, sigma1, sigma2);
    const q = v === null ? Z(1 - alpha) : T(1 - alpha, v);
    return (x1 - h * x2) - q * sd;
  };
  const h = brentq(g, 1e-9, x2 ? x1 / x2 : 10, 1e-12);
  r.paso(`Se busca h con x̄1 − h·x̄2 = cuantil(1−α)·σd*(h) (${metodo}) → h = ${fmt(h, 6)}.`);
  r.paso(`Porcentaje mínimo: (h − 1)·100 = ${fmt((h - 1) * 100)} %.`);
  r.valores = { h, porcentaje: (h - 1) * 100 };
  return r;
}

/** n (igual en ambas) para un error e. metodo: 'amalgamado', 'welch' o 'apareadas' (Sd). */
export function n_para_error(e, conf = 0.95, S1 = null, S2 = null, Sd = null, metodo = "amalgamado", n1 = null, n2 = null) {
  const a = alfa_de_conf(conf);
  const r = new Resultado("Tamaño de muestra para comparar medias");
  let n, Sa;
  if (metodo === "apareadas") {
    n = iterar_n((n) => (T(1 - a / 2, n - 1) * Sd / e) ** 2);
    r.paso(`n = (t(1−α/2; n−1)·Sd/e)², iterando → ${n}.`);
  } else if (metodo === "amalgamado") {
    Sa = n1 ? S_amalgamado(S1, n1, S2, n2) : Math.sqrt((S1 ** 2 + S2 ** 2) / 2);
    n = iterar_n((n) => 2 * (T(1 - a / 2, 2 * n - 2) * Sa / e) ** 2);
    r.paso(`Sa = ${fmt(Sa)}. n = 2(t(1−α/2; 2n−2)·Sa/e)², iterando → ${n}.`);
  } else {
    n = iterar_n((n) => (T(1 - a / 2, nu_welch(S1, n, S2, n)) / e) ** 2 * (S1 ** 2 + S2 ** 2));
    r.paso(`n = (t(1−α/2; ν Welch)/e)²·(S1² + S2²), recalculando ν en cada iteración → ${n}.`);
  }
  const err = (k) => {
    if (metodo === "apareadas") {
      const t = T(1 - a / 2, k - 1);
      return [t * Sd / Math.sqrt(k), `e = t(1−α/2; ${k - 1})·Sd/√n = ${fmt(t)}·${fmt(Sd)}/√${k}`];
    }
    if (metodo === "amalgamado") {
      const t = T(1 - a / 2, 2 * k - 2);
      return [t * Sa * Math.sqrt(2 / k), `e = t(1−α/2; ${2 * k - 2})·Sa·√(2/n) = ${fmt(t)}·${fmt(Sa)}·√(2/${k})`];
    }
    const nu = nu_welch(S1, k, S2, k);
    const t = T(1 - a / 2, nu);
    return [t * Math.sqrt((S1 ** 2 + S2 ** 2) / k),
      `e = t(1−α/2; ${nu})·√((S1² + S2²)/n) = ${fmt(t)}·√((${fmt(S1 ** 2)} + ${fmt(S2 ** 2)})/${k})`];
  };
  comprobar_n(r, n, err, e, "e");
  r.valores = { n };
  return r;
}
