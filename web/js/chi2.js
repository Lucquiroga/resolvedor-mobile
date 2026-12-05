// Tema VI – Contrastes Chi-Cuadrado: consistencia, independencia y bondad de ajuste. (Traducción de estad/chi2.py)
// Siempre cola derecha: se rechaza H0 si χ²c > χ²(1−α; ν). Fe ≥ 5 (si no, amalgamar) y n ≥ 60.
import { NO_RECHAZA, RECHAZA, C, nota_chi, Gp, Resultado, binom_sf, binom_pmf, poisson_pmf, fmt, npSum, pySum, pyRound,
  statMean, statStdev, brentq, gammaFn, gammaCdf, Phi, tupla, ValueError } from "./core.js";

export const EULER = 0.5772156649;
const _SIMBOLO_PARAM = { lam: "λ", mu: "μ", sigma: "σ", theta: "θ", beta: "β", delta: "δ", D: "D", m: "m" };
const nada = (x) => x === null || x === undefined;
const zip = (a, b) => Array.from({ length: Math.min(a.length, b.length) }, (_, i) => [a[i], b[i]]);

/** Tabla de contingencia (independencia) o prueba de consistencia (k proporciones). Mismo cálculo. */
export function contingencia(tabla, alpha = 0.05, tipo = "independencia") {
  const O = tabla.map((f) => f.map(Number));
  const nf = O.length, nco = O[0].length;
  const tot = npSum(O.flat());
  const tf = O.map((f) => npSum(f));
  const tc = Array.from({ length: nco }, (_, j) => npSum(O.map((f) => f[j])));
  const E = O.map((f, i) => f.map((_, j) => tf[i] * tc[j] / tot));
  const x2 = npSum(O.flatMap((f, i) => f.map((o, j) => (o - E[i][j]) ** 2 / E[i][j])));
  const v = (nf - 1) * (nco - 1);
  const crit = C(1 - alpha, v);
  const r = new Resultado("Prueba de " + (tipo === "independencia" ? "independencia" : "consistencia"));
  if (tipo === "independencia") r.hipotesis = ["H0) las clasificaciones son independientes", "H1) las clasificaciones están asociadas"];
  else r.hipotesis = ["H0) las proporciones son iguales en todos los grupos", "H1) alguna proporción es distinta"];
  r.riesgo = `α = ${fmt(alpha)}`;
  if (nota_chi(1 - alpha, v)) r.paso(nota_chi(1 - alpha, v));
  const cab = [""].concat(Array.from({ length: nco }, (_, j) => `Col. ${j + 1}`), ["Total"]);
  r.tabla("Valores observados (Oᵢⱼ)", cab,
    O.map((f, i) => [`Fila ${i + 1}`, ...f, tf[i]]).concat([["Total", ...tc, tot]]));
  r.tabla("Valores esperados Eᵢⱼ = Tᵢ·Tⱼ/T", cab.slice(0, -1), E.map((f, i) => [`Fila ${i + 1}`, ...f.map((x) => pyRound(x, 2))]));
  const emin = Math.min(...E.flat());
  if (emin < 5) r.paso(`Atención: hay Fe < 5 (mínima ${fmt(emin, 2)}); el apunte pide amalgamar categorías.`);
  if (tot < 60) r.paso(`Atención: n = ${fmt(tot)} < 60.`);
  r.paso(`χ²obs = ΣΣ(Oᵢⱼ − Eᵢⱼ)²/Eᵢⱼ = ${fmt(x2)}.`);
  r.critico = `ν = (R − 1)(K − 1) = (${nf} − 1)(${nco} − 1) = ${v}; χ²(${fmt(1 - alpha, 3)}; ${v}) = ${fmt(crit)}`;
  r.cr = `Si χ²obs > ${fmt(crit)} → R. H0`;
  r.decision = x2 > crit ? RECHAZA : NO_RECHAZA;
  r.paso(`χ²obs = ${fmt(x2)} ${x2 > crit ? ">" : "≤"} ${fmt(crit)} → ${r.decision}.`);
  if (tipo === "independencia") {
    r.conclusion = x2 > crit ? "Se rechaza H0: las clasificaciones están asociadas (no son independientes)." :
      "No se rechaza H0: no se puede asegurar que las clasificaciones estén asociadas; se consideran independientes.";
  } else {
    r.conclusion = x2 > crit ? "Se rechaza H0: se puede asegurar que las proporciones no son iguales en todos los grupos." :
      "No se rechaza H0: no se puede asegurar que las proporciones difieran entre los grupos.";
  }
  r.valores = { chi2: x2, nu: v, critico: crit };
  return r;
}

/** Une clases con Fe < mínimo con la vecina (desde las colas hacia el centro). */
export function amalgamar(obs, esp, etiquetas = null, minimo = 5.0) {
  const o = obs.map(Number), e = esp.map(Number);
  const et = etiquetas && etiquetas.length ? [...etiquetas] : o.map((_, i) => String(i + 1));
  let cambio = true;
  while (cambio && e.length > 1) {
    cambio = false;
    let i = 0;
    for (let k = 1; k < e.length; k++) if (e[k] < e[i]) i = k;
    if (e[i] < minimo) {
      const j = i === 0 ? i + 1 : (i === e.length - 1 ? i - 1 : (e[i - 1] <= e[i + 1] ? i - 1 : i + 1));
      const a = Math.min(i, j), b = Math.max(i, j);
      o.splice(a, b - a + 1, o[a] + o[b]);
      e.splice(a, b - a + 1, e[a] + e[b]);
      et.splice(a, b - a + 1, `${et[a]}+${et[b]}`);
      cambio = true;
    }
  }
  return tupla(o, e, et);
}

/** Bondad de ajuste con probabilidades por clase (deben sumar 1). */
export function bondad_ajuste(observadas, probabilidades, p_estimados = 0, alpha = 0.05, etiquetas = null,
  modelo = "el modelo propuesto") {
  if (observadas.length !== probabilidades.length) {
    throw ValueError(`Hay ${observadas.length} frecuencias observadas y ${probabilidades.length} probabilidades: ` +
      "tienen que ser la misma cantidad.");
  }
  const n = pySum(observadas);
  const esp = probabilidades.map((p) => n * p);
  const r = new Resultado("Bondad de ajuste");
  r.hipotesis = [`H0) los datos siguen ${modelo}`, "H1) los datos no siguen ese modelo"];
  r.riesgo = `α = ${fmt(alpha)}; n = ${fmt(n)}`;
  const et0 = etiquetas && etiquetas.length ? [...etiquetas] : observadas.map((_, i) => String(i + 1));
  const m = Math.min(et0.length, observadas.length, probabilidades.length);
  const filas = [];
  for (let i = 0; i < m; i++) filas.push([et0[i], Number(observadas[i]), pyRound(probabilidades[i], 4), pyRound(esp[i], 2)]);
  filas.push(["Total", n, pyRound(pySum(probabilidades), 4), pyRound(pySum(esp), 2)]);
  r.tabla("", ["kᵢ", "Foᵢ", "P(kᵢ)", "Feᵢ = n·P(kᵢ)"], filas);
  const [o, e, et] = amalgamar(observadas, esp, etiquetas);
  if (o.length < observadas.length) {
    r.paso(`Feᵢ < 5 → se amalgaman clases; quedan k = ${o.length} clases efectivas.`);
    r.tabla("Clases efectivas (amalgamadas)", ["kᵢ", "Foᵢ", "Feᵢ"], o.map((a, i) => [et[i], a, pyRound(e[i], 2)]));
  }
  const x2 = pySum(o.map((a, i) => (a - e[i]) ** 2 / e[i]));
  const v = o.length - 1 - p_estimados;
  const crit = C(1 - alpha, v);
  r.paso(`χ²obs = Σ(Foᵢ − Feᵢ)²/Feᵢ = (${fmt(o[0], 2)} − ${fmt(e[0], 2)})²/${fmt(e[0], 2)} + … ` +
    `+ (${fmt(o[o.length - 1], 2)} − ${fmt(e[e.length - 1], 2)})²/${fmt(e[e.length - 1], 2)} = ${fmt(x2)}.`);
  r.critico = `ν = k − 1 − p = ${o.length} − 1 − ${p_estimados} = ${v}; χ²(${fmt(1 - alpha, 3)}; ${v}) = ${fmt(crit)}`;
  r.cr = `Si χ²obs > ${fmt(crit)} → R. H0`;
  if (nota_chi(1 - alpha, v)) r.paso(nota_chi(1 - alpha, v));
  if (n < 60) r.paso(`Atención: n = ${fmt(n)} < 60.`);
  r.decision = x2 > crit ? RECHAZA : NO_RECHAZA;
  r.paso(`χ²obs = ${fmt(x2)} ${x2 > crit ? ">" : "≤"} ${fmt(crit)} → ${r.decision}.`);
  r.conclusion = x2 > crit ? "Se rechaza H0: los datos no siguen el modelo." :
    "No se rechaza H0: no se puede asegurar que los datos no sigan el modelo; es un buen candidato.";
  if (x2 < C(alpha, v)) r.paso(`χ²c < χ²(α; ν) = ${fmt(C(alpha, v))}: según el apunte, se pone en duda la veracidad de los datos.`);
  r.valores = { chi2: x2, nu: v, critico: crit, k: o.length };
  return r;
}

// ---------- Probabilidades por clase para los modelos ----------
export function probs_discreto(valores, pmf, sf) {
  const p = valores.slice(0, -1).map((v) => pmf(v));
  p.push(sf(valores[valores.length - 1] - 1));
  return p;
}
export function probs_poisson(valores, m) {
  return probs_discreto(valores, (x) => poisson_pmf(x, m), (x) => Gp(x + 1, m));
}
export function probs_binomial(valores, n, p) {
  return probs_discreto(valores, (x) => binom_pmf(x, n, p), (x) => binom_sf(x, n, p));
}

/** Función de distribución acumulada F(x) para los modelos del Apéndice A. */
export function distribucion(modelo, par) {
  const m = modelo.toLowerCase();
  if (m === "normal") return (x) => Phi((x - par.mu) / par.sigma);
  if (m === "lognormal" || m === "log-normal") return (x) => (x > 0 ? Phi((Math.log(x) - par.m) / par.D) : 0.0);
  if (m === "exponencial") return (x) => (x > 0 ? 1 - Math.exp(-par.lam * x) : 0.0);
  if (m === "gamma") return (x) => gammaCdf(x, par.r, 1 / par.lam);
  if (m === "pareto") return (x) => (x > par.theta ? 1 - (par.theta / x) ** par.b : 0.0);
  if (m === "gumbel_max") return (x) => Math.exp(-Math.exp(-(x - par.theta) / par.beta));
  if (m === "gumbel_min") return (x) => 1 - Math.exp(-Math.exp((x - par.theta) / par.beta));
  if (m === "weibull") return (x) => (x > 0 ? 1 - Math.exp(-((x / par.delta) ** par.beta)) : 0.0);
  if (m === "uniforme") return (x) => Math.min(1.0, Math.max(0.0, (x - par.a) / (par.b - par.a)));
  throw ValueError(`Modelo desconocido: ${modelo}`);
}

/** Clases definidas por límites internos: (−∞, L1], (L1, L2], …, (Lk, +∞). */
export function probs_continuo(limites, cdf) {
  const F_ = limites.map((x) => cdf(x));
  return [F_[0]].concat(F_.slice(1).map((f, i) => f - F_[i]), [1 - F_[F_.length - 1]]);
}

/** Estimadores por momentos del Apéndice A. Devuelve [parámetros, cantidad estimada p]. */
export function momentos(modelo, xbar, S, theta = null) {
  const m = modelo.toLowerCase();
  if (m === "normal") return tupla({ mu: xbar, sigma: S }, 2);
  if (m === "lognormal" || m === "log-normal") {
    const cv2 = (S / xbar) ** 2;
    return tupla({ m: Math.log(xbar / Math.sqrt(1 + cv2)), D: Math.sqrt(Math.log(1 + cv2)) }, 2);
  }
  if (m === "exponencial") return tupla({ lam: 1 / xbar }, 1);
  if (m === "gamma") return tupla({ lam: xbar / S ** 2, r: xbar ** 2 / S ** 2 }, 2);
  if (m === "pareto") return tupla({ theta, b: xbar / (xbar - theta) }, 1);
  if (m === "gumbel_max" || m === "gumbel_min") {
    const b = S * Math.sqrt(6) / Math.PI;
    return tupla({ beta: b, theta: m === "gumbel_max" ? xbar - b * EULER : xbar + b * EULER }, 2);
  }
  if (m === "weibull") {
    const cv2 = (S / xbar) ** 2;
    const beta = brentq((k) => gammaFn(1 + 2 / k) / gammaFn(1 + 1 / k) ** 2 - 1 - cv2, 0.05, 50);
    return tupla({ beta, delta: xbar / gammaFn(1 + 1 / beta) }, 2);
  }
  if (m === "poisson") return tupla({ m: xbar }, 1);
  throw ValueError(modelo);
}

export function media_desvio_agrupados(marcas, frecuencias) {
  const n = pySum(frecuencias);
  const xm = pySum(zip(marcas, frecuencias).map(([x, f]) => x * f)) / n;
  const S = Math.sqrt(pySum(zip(marcas, frecuencias).map(([x, f]) => f * (x - xm) ** 2)) / (n - 1));
  return tupla(xm, S);
}

/** Ajuste a Poisson estimando m = x̄ (p = 1). */
export function ajuste_poisson(valores, frecuencias, alpha = 0.05) {
  const n = pySum(frecuencias);
  const m = pySum(zip(valores, frecuencias).map(([v, f]) => v * f)) / n;
  const ult = valores[valores.length - 1];
  const probs = valores.map((v) => poisson_pmf(v, m)).concat([Gp(ult + 1, m)]);
  const r = bondad_ajuste([...frecuencias, 0], probs, 1, alpha, valores.map(String).concat([`${ult + 1} o más`]),
    `una Poisson con m̂ = ${fmt(m)}`);
  r.pasos.unshift(`m̂ = x̄ = ${fmt(m)} (1 parámetro estimado).`);
  r.valores.m = m;
  return r;
}

/** Ajuste a un modelo continuo (parámetros por momentos si no se dan). */
export function ajuste_continuo(limites, frecuencias, modelo, alpha = 0.05, params = null, datos = null, marcas = null,
  theta = null, extremos = null, p_estimados = null) {
  const k = frecuencias.length;
  if (limites.length === k + 1) {
    if (nada(extremos)) extremos = [limites[0], limites[limites.length - 1]];
    limites = limites.slice(1, -1);
  } else if (limites.length !== k - 1) {
    throw ValueError(`Con ${k} clases van ${k - 1} límites internos o los ${k + 1} límites de la tabla; ` +
      `se cargaron ${limites.length}.`);
  }
  let p_est = nada(p_estimados) ? 0 : Math.trunc(p_estimados);
  if (nada(params)) {
    if (nada(datos) && nada(marcas)) {
      if (!nada(extremos)) {
        const izq = [extremos[0], ...limites], der = [...limites, extremos[1]];
        marcas = zip(izq, der).map(([a, b]) => (a + b) / 2);
      } else {
        throw ValueError("Para estimar los parámetros hacen falta los datos, las marcas de clase " +
          "o todos los límites de la tabla.");
      }
    }
    let xb, S;
    if (!nada(datos)) { xb = statMean(datos); S = statStdev(datos); }
    else [xb, S] = media_desvio_agrupados(marcas, frecuencias);
    [params, p_est] = momentos(modelo, xb, S, theta);
  }
  const cdf = distribucion(modelo, params);
  if (nada(extremos) && !nada(marcas)) {
    extremos = [2 * marcas[0] - limites[0], 2 * marcas[marcas.length - 1] - limites[limites.length - 1]];
  }
  let obs = [...frecuencias], probs = probs_continuo(limites, cdf);
  const L = limites.length;
  let et = [`≤ ${fmt(limites[0])}`].concat(limites.slice(1).map((b, i) => `${fmt(limites[i])}–${fmt(b)}`), [`> ${fmt(limites[L - 1])}`]);
  if (!nada(extremos)) {
    const [lo, hi] = extremos;
    const p_lo = cdf(lo), p_hi = 1 - cdf(hi);
    probs[0] -= p_lo;
    probs[probs.length - 1] -= p_hi;
    et[0] = `${fmt(lo)}–${fmt(limites[0])}`;
    et[et.length - 1] = `${fmt(limites[L - 1])}–${fmt(hi)}`;
    if (p_lo > 1e-12) { obs = [0, ...obs]; probs = [p_lo, ...probs]; et = [`≤ ${fmt(lo)}`, ...et]; }
    else probs[0] += p_lo;
    if (p_hi > 1e-12) { obs = [...obs, 0]; probs = [...probs, p_hi]; et = [...et, `> ${fmt(hi)}`]; }
    else probs[probs.length - 1] += p_hi;
  }
  const r = bondad_ajuste(obs, probs, p_est, alpha, et,
    `una ${modelo} con ` + Object.entries(params).map(([k, v]) => `${_SIMBOLO_PARAM[k] || k} = ${fmt(v)}`).join(", "));
  Object.assign(r.valores, params);
  return r;
}
