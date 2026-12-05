// Tema I – Inferencia para la media poblacional μ. (Traducción de estad/media.py)
import { nc, NO_RECHAZA, RECHAZA, Phi, Ft, Resultado, T, Z, alfa_de_conf, arriba, fmt, iterar_n, texto_criterio,
  statMean, statStdev, tupla, ErrorPy, pyRepr } from "./core.js";

/** x̄, S (cuasi desvío) y n de una lista de datos. */
export function describir(datos) {
  return tupla(statMean(datos), statStdev(datos), datos.length);
}

function _fc(N, n) { return N ? Math.sqrt((N - n) / N) : 1.0; }

// Texto del desvío del estimador con los números reemplazados: σx̄ = σ/√n (·√((N−n)/N)) = ...
function _desvio(conocido, dato, n, N, fc, desv) {
  const [sim, base] = conocido ? ["σx̄", "σ"] : ["Sx̄", "S"];
  let formula = `${base}/√n`, nums = `${fmt(dato)}/√${n}`;
  if (N) { formula += "·√((N−n)/N)"; nums += `·${fmt(fc)}`; }
  return `${sim} = ${formula} = ${nums} = ${fmt(desv)}`;
}

const nada = (x) => x === null || x === undefined;

/** Intervalo de confianza para μ. */
export function intervalo(xbar, n, conf = 0.95, sigma = null, S = null, N = null, unilateral = null) {
  const a = alfa_de_conf(conf);
  const p = unilateral ? 1 - a : 1 - a / 2;
  const r = new Resultado("Intervalo de confianza para μ");
  const fc = _fc(N, n);
  let q, desv;
  if (!nada(sigma)) {
    q = Z(p);
    desv = sigma / Math.sqrt(n) * fc;
    r.paso(`σ conocido → Normal. Z(${fmt(p, 3)}) = ${fmt(q)}.`);
  } else {
    q = T(p, n - 1);
    desv = S / Math.sqrt(n) * fc;
    r.paso(`σ desconocido → t de Student con ν = ${n - 1}: t(${fmt(p, 3)}; ${n - 1}) = ${fmt(q)}.`);
  }
  if (N) r.paso(`Población finita: factor √((N−n)/N) = √((${N}−${n})/${N}) = ${fmt(fc)}.`);
  const e = q * desv;
  const con = !nada(sigma), sim = con ? "σx̄" : "Sx̄";
  r.paso(`Desvío del estimador: ${_desvio(con, con ? sigma : S, n, N, fc, desv)}; ` +
    `error muestral e = ${con ? "Z" : "t"}·${sim} = ${fmt(q)}·${fmt(desv)} = ${fmt(e)}.`);
  const nc_ = nc(a);
  if (unilateral === "inferior") {
    r.valores = { A: xbar - e };
    r.paso(`Un solo límite (mínimo garantizado): A = x̄ − e = ${fmt(xbar - e)}.`);
    r.conclusion = `P(μ ≥ ${fmt(xbar - e)}) = ${nc_}`;
  } else if (unilateral === "superior") {
    r.valores = { B: xbar + e };
    r.paso(`Un solo límite (máximo): B = x̄ + e = ${fmt(xbar + e)}.`);
    r.conclusion = `P(μ ≤ ${fmt(xbar + e)}) = ${nc_}`;
  } else {
    r.valores = { A: xbar - e, B: xbar + e, e };
    r.paso(`B; A = x̄ ± e = ${fmt(xbar)} ± ${fmt(e)} → A = ${fmt(xbar - e)}; B = ${fmt(xbar + e)}.`);
    r.conclusion = `P(${fmt(xbar - e)} ≤ μ ≤ ${fmt(xbar + e)}) = ${nc_}`;
  }
  if (N) {
    for (const [k, v] of Object.entries(r.valores)) if (k === "A" || k === "B") r.valores[k + "_total"] = v * N;
    r.paso("Total de la población τ = N·μ: multiplicar los límites por N.");
  }
  return r;
}

/** Tamaño de muestra para estimar μ con un error e. */
export function n_para_error(e, conf = 0.95, sigma = null, S = null, N = null, n_actual = 0) {
  const a = alfa_de_conf(conf);
  const r = new Resultado("Tamaño de muestra para estimar μ");
  let ninf;
  if (!nada(sigma)) {
    const bruto = (Z(1 - a / 2) * sigma / e) ** 2;
    ninf = arriba(bruto);
    r.paso(`n∞ = (Z(1−α/2)·σ/e)² = (${fmt(Z(1 - a / 2))}·${fmt(sigma)}/${fmt(e)})² = ${fmt(bruto)} → ${ninf}.`);
  } else {
    ninf = iterar_n((n) => (T(1 - a / 2, n - 1) * S / e) ** 2);
    r.paso(`σ desconocido: se itera n = (t(1−α/2; n−1)·S/e)² desde n = 100 hasta que se repite → ${ninf}.`);
  }
  let n = ninf;
  if (N) {
    n = arriba(N * ninf / (N + ninf));
    r.paso(`Población finita (n∞ ya redondeado arriba): n = N·n∞/(N + n∞) = ${N}·${ninf}/${N + ninf} → ${n}.`);
  }
  r.valores = { n };
  if (n_actual) {
    r.valores.adicionales = Math.max(0, n - n_actual);
    r.paso(`Ya se tienen ${n_actual} → faltan ${Math.max(0, n - n_actual)}.`);
  }
  return r;
}

function _caso(caso) {
  return String(caso).toUpperCase();
}

/** Ensayo de hipótesis a priori para μ. */
export function ensayo(mu0, caso, alpha, n, sigma = null, S = null, xbar = null, N = null, criterio = null, mu1 = null) {
  caso = _caso(caso);
  const signos = { I: "≤", II: "≥", III: "=" };
  const r = new Resultado(`Ensayo de hipótesis para μ (caso ${caso})`);
  if (criterio) r.paso(texto_criterio(criterio));
  if (!(caso in signos)) throw new ErrorPy("KeyError", pyRepr(caso));
  r.plantear("μ", signos[caso], mu0, `α = ${fmt(alpha)}; n = ${n}`);
  const fc = _fc(N, n);
  const conocido = !nada(sigma);
  const desv = (conocido ? sigma : S) / Math.sqrt(n) * fc;
  const fr = conocido ? (p) => Z(p) : (p) => T(p, n - 1);
  const nom = (pr) => (conocido ? `Z(${fmt(pr, 3)})` : `t(${fmt(pr, 3)}; ${n - 1})`);
  const sim = conocido ? "σx̄" : "Sx̄";
  r.paso(`Desvío del estimador: ${_desvio(conocido, conocido ? sigma : S, n, N, fc, desv)}.`);
  if (caso === "III") {
    const q = fr(1 - alpha / 2);
    const c1 = mu0 - q * desv, c2 = mu0 + q * desv;
    r.valores = { "xc1 (LIC)": c1, "xc2 (LSC)": c2 };
    r.critico = `x̄c1;2 = μ0 ∓ ${nom(1 - alpha / 2)}·${sim} = ${fmt(mu0)} ∓ ${fmt(q)}·${fmt(desv)} → x̄c1 = ${fmt(c1)}; x̄c2 = ${fmt(c2)}`;
    r.cr = `Si x̄ < ${fmt(c1)} o x̄ > ${fmt(c2)} → R. H0`;
    r.rd = `Si el promedio de ${n} observaciones queda fuera de [${fmt(c1)}; ${fmt(c2)}], se rechaza H0.`;
    if (!nada(xbar)) r.decision = (xbar < c1 || xbar > c2) ? RECHAZA : NO_RECHAZA;
  } else {
    const q = fr(1 - alpha);
    const xc = caso === "I" ? mu0 + q * desv : mu0 - q * desv;
    r.valores = { xc };
    const signo = caso === "I" ? "+" : "−";
    r.critico = `x̄c = μ0 ${signo} ${nom(1 - alpha)}·${sim} = ${fmt(mu0)} ${signo} ${fmt(q)}·${fmt(desv)} = ${fmt(xc)}`;
    const cr = caso === "I" ? ">" : "<";
    r.cr = `Si x̄ ${cr} ${fmt(xc)} → R. H0`;
    r.rd = `Si el promedio de ${n} observaciones es ${caso === "I" ? "mayor" : "menor"} que ${fmt(xc)}, se rechaza H0.`;
    if (!nada(xbar)) {
      const rej = caso === "I" ? xbar > xc : xbar < xc;
      r.decision = rej ? RECHAZA : NO_RECHAZA;
    }
  }
  if (!nada(xbar)) {
    r.valores.xbar = xbar;
    r.paso(`Muestra: x̄ = ${fmt(xbar)} → ${r.decision}.`);
    r.concluir();
  }
  if (!nada(mu1)) {
    if (!conocido) r.paso("Con σ desconocido el apunte no desarrolla β ni potencia (t no central).");
    else {
      const b = beta(mu0, caso, alpha, n, sigma, mu1, N);
      Object.assign(r.valores, { beta: b.get("beta"), potencia: b.get("potencia") });
      r.pasos.push(...b.pasos.slice(-1));
    }
  }
  return r;
}

/** β y potencia (σ conocido). */
export function beta(mu0, caso, alpha, n, sigma, mu1, N = null) {
  caso = _caso(caso);
  const desv = sigma / Math.sqrt(n) * _fc(N, n);
  const r = new Resultado("Error de tipo II");
  r.paso(`Desvío del estimador: ${_desvio(true, sigma, n, N, _fc(N, n), desv)}.`);
  let b, txt;
  if (caso === "I") {
    const xc = mu0 + Z(1 - alpha) * desv;
    b = Phi((xc - mu1) / desv);
    txt = `β = Φ((x̄c − μ1)/σx̄) = Φ((${fmt(xc)} − ${fmt(mu1)})/${fmt(desv)}) = ${fmt(b)}`;
  } else if (caso === "II") {
    const xc = mu0 - Z(1 - alpha) * desv;
    b = 1 - Phi((xc - mu1) / desv);
    txt = `β = 1 − Φ((x̄c − μ1)/σx̄) = 1 − Φ((${fmt(xc)} − ${fmt(mu1)})/${fmt(desv)}) = ${fmt(b)}`;
  } else {
    const q = Z(1 - alpha / 2);
    const c1 = mu0 - q * desv, c2 = mu0 + q * desv;
    b = Phi((c2 - mu1) / desv) - Phi((c1 - mu1) / desv);
    txt = `β = Φ((LSC − μ1)/σx̄) − Φ((LIC − μ1)/σx̄) = ${fmt(b)}`;
  }
  r.valores = { beta: b, potencia: 1 - b };
  r.paso(`${txt}; potencia 1 − β = ${fmt(1 - b)}.`);
  return r;
}

/** n para α y β dados (σ conocido). caso 'III' usa Z(1−α/2). Devuelve también x̄c. */
export function n_alfa_beta(mu0, mu1, sigma, alpha, beta_, caso = "auto") {
  caso = _caso(caso);
  if (caso === "AUTO") caso = mu1 > mu0 ? "I" : "II";
  const za = caso === "III" ? Z(1 - alpha / 2) : Z(1 - alpha);
  const zb = Z(1 - beta_);
  const bruto = ((za + zb) * sigma / (mu1 - mu0)) ** 2;
  const n = arriba(bruto);
  const r = new Resultado("Tamaño de muestra para α y β");
  const dif = mu1 > mu0 ? fmt(mu1 - mu0) : `(${fmt(mu1 - mu0)})`;
  r.paso(`n = [(Z(1−α${caso === "III" ? "/2" : ""}) + Z(1−β))·σ/(μ1 − μ0)]² = [(${fmt(za)} + ${fmt(zb)})·${fmt(sigma)}/${dif}]² = ${fmt(bruto)} → ${n}.`);
  const e = ensayo(mu0, caso, alpha, n, sigma);
  r.valores = { n, ...e.valores };
  r.pasos.push(...e.pasos);
  r.paso(`Valor crítico con n = ${n}: ${e.critico}.`);
  return r;
}

/** α* (riesgo a posteriori): con qué riesgo se rechazaría H0 con la muestra obtenida. */
export function alfa_posteriori(mu0, xbar, n, sigma = null, S = null, N = null) {
  const desv = (!nada(sigma) ? sigma : S) / Math.sqrt(n) * _fc(N, n);
  const z = Math.abs(xbar - mu0) / desv;
  const a = 1 - (!nada(sigma) ? Phi(z) : Ft(z, n - 1));
  const r = new Resultado("Riesgo a posteriori α*");
  r.valores = { "alfa*": a };
  const con = !nada(sigma);
  r.paso(`Desvío del estimador: ${_desvio(con, con ? sigma : S, n, N, _fc(N, n), desv)}.`);
  r.paso(`${con ? "Z" : "t"} = |x̄ − μ0|/${con ? "σx̄" : "Sx̄"} = |${fmt(xbar)} − ${fmt(mu0)}|/${fmt(desv)} = ${fmt(z)}.`);
  r.paso(`α* = P(estimador más extremo que ${fmt(xbar)} | μ0 = ${fmt(mu0)}) = ${fmt(a)}. Con α ≥ ${fmt(a * 100, 2)} % se rechazaría H0.`);
  return r;
}
