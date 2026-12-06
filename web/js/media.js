// Tema I – Inferencia para la media poblacional μ. (Traducción de estad/media.py)
import { riesgos, comprobar_n, de_datos, ValueError, nc, NO_RECHAZA, RECHAZA, Phi, Ft, Resultado, T, Z, alfa_de_conf, arriba, fmt, iterar_n, texto_criterio,
  statMean, statStdev, tupla, ErrorPy, pyRepr } from "./core.js";

/** x̄, S (cuasi desvío) y n de una lista de datos. */
export function describir(datos) {
  return tupla(statMean(datos), statStdev(datos), datos.length);
}

function _fc(N, n) { return N ? Math.sqrt((N - n) / N) : 1.0; }

const nada = (x) => x === null || x === undefined;

// Número entre paréntesis si es negativo (para elevarlo al cuadrado o restarlo).
function _par(x) { return x < 0 ? `(${fmt(x)})` : fmt(x); }
function _pct(a) { return fmt((1 - a) * 100, 2); }

// Primer paso: los datos del problema, «Datos: x̄ = 52,3; n = 36; …».
function _faltan(xbar, n, sigma, S, pide_xbar = true) {
  if ((pide_xbar && nada(xbar)) || nada(n)) {
    throw ValueError("Falta x̄ y n: cargalos o cargá los datos de la muestra (se calculan solos).");
  }
  if (nada(sigma) && nada(S)) {
    throw ValueError("Falta σ (si es conocido) o S: cargalo o cargá los datos de la muestra (S se calcula sola).");
  }
}

function _datos(r, ...pares) { r.paso("Datos: " + pares.filter((t) => t).join("; ") + "."); }

// Corrección por población finita (si hay N) y desvío del estimador con los números.
function _pasos_desvio(r, conocido, dato, n, N, fc, desv) {
  const [sim, base] = conocido ? ["σx̄", "σ"] : ["Sx̄", "S"];
  if (N) {
    r.paso(`Población finita (N = ${N}): el desvío se corrige con √((N−n)/N) = √((${N}−${n})/${N}) = ${fmt(fc)}.`);
    r.paso(`Desvío del estimador: ${sim} = ${base}/√n·√((N−n)/N) = ${fmt(dato)}/√${n}·${fmt(fc)} = ` +
      `${fmt(dato)}/${fmt(Math.sqrt(n))}·${fmt(fc)} = ${fmt(desv)}.`);
  } else {
    r.paso(`Desvío del estimador: ${sim} = ${base}/√n = ${fmt(dato)}/√${n} = ${fmt(dato)}/${fmt(Math.sqrt(n))} = ${fmt(desv)}.`);
  }
}

function _texto_distribucion(conocido, n) {
  if (conocido) return "σ es conocido → x̄ tiene distribución Normal: Z = (x̄ − μ)/σx̄ ~ N(0; 1).";
  return `σ es desconocido → se usa S y la t de Student con ν = n − 1 = ${n - 1} grados de libertad: t = (x̄ − μ)/Sx̄.`;
}

/** Intervalo de confianza para μ. */
export function intervalo(xbar = null, n = null, conf = 0.95, sigma = null, S = null, N = null, unilateral = null,
  datos = null) {
  const a = alfa_de_conf(conf);
  const p = unilateral ? 1 - a : 1 - a / 2;
  const r = new Resultado("Intervalo de confianza para μ");
  [xbar, n, S] = de_datos(r, datos, xbar, n, S, nada(sigma));
  _faltan(xbar, n, sigma, S);
  const fc = _fc(N, n);
  const conocido = !nada(sigma);
  const dato = conocido ? sigma : S;
  _datos(r, `x̄ = ${fmt(xbar)}`, `n = ${n}`, conocido ? `σ = ${fmt(sigma)}` : `S = ${fmt(S)}`,
    N ? `N = ${N}` : "", `1 − α = ${nc(a)} → α = ${fmt(a)}`);
  r.paso(_texto_distribucion(conocido, n));
  let q, nq, tabla;
  if (conocido) { q = Z(p); nq = `Z(${fmt(p, 3)})`; tabla = "tabla Normal"; }
  else { q = T(p, n - 1); nq = `t(${fmt(p, 3)}; ${n - 1})`; tabla = "tabla t"; }
  const desv = dato / Math.sqrt(n) * fc;
  if (unilateral) {
    const lado = unilateral === "inferior" ? "el mínimo" : "el máximo";
    r.paso(`Se pide solo ${lado} → un solo límite: todo α = ${fmt(a)} en una cola. ` +
      `Cuantil: ${nq} = ${fmt(q)} (${tabla}: deja ${fmt(p, 3)} a la izquierda).`);
  } else {
    r.paso(`Intervalo bilateral: α se reparte en las dos colas → α/2 = ${fmt(a / 2)} en cada una. ` +
      `Cuantil: ${nq} = ${fmt(q)} (${tabla}: deja ${fmt(p, 3)} a la izquierda).`);
  }
  _pasos_desvio(r, conocido, dato, n, N, fc, desv);
  const e = q * desv;
  const sim = conocido ? "σx̄" : "Sx̄";
  r.paso(`Error muestral: e = ${nq}·${sim} = ${fmt(q)}·${fmt(desv)} = ${fmt(e)}.`);
  const nc_ = nc(a);
  let interp;
  if (unilateral === "inferior") {
    r.valores = { A: xbar - e };
    r.paso(`Límite inferior (mínimo garantizado): A = x̄ − e = ${fmt(xbar)} − ${fmt(e)} = ${fmt(xbar - e)}.`);
    r.conclusion = `P(μ ≥ ${fmt(xbar - e)}) = ${nc_}`;
    interp = `con ${_pct(a)} % de confianza, la media de la población es como mínimo ${fmt(xbar - e)}.`;
  } else if (unilateral === "superior") {
    r.valores = { B: xbar + e };
    r.paso(`Límite superior (máximo): B = x̄ + e = ${fmt(xbar)} + ${fmt(e)} = ${fmt(xbar + e)}.`);
    r.conclusion = `P(μ ≤ ${fmt(xbar + e)}) = ${nc_}`;
    interp = `con ${_pct(a)} % de confianza, la media de la población es como máximo ${fmt(xbar + e)}.`;
  } else {
    r.valores = { A: xbar - e, B: xbar + e, e };
    r.paso(`Límites: A = x̄ − e = ${fmt(xbar)} − ${fmt(e)} = ${fmt(xbar - e)}; ` +
      `B = x̄ + e = ${fmt(xbar)} + ${fmt(e)} = ${fmt(xbar + e)}.`);
    r.conclusion = `P(${fmt(xbar - e)} ≤ μ ≤ ${fmt(xbar + e)}) = ${nc_}`;
    interp = `con ${_pct(a)} % de confianza, la media de la población está entre ${fmt(xbar - e)} y ${fmt(xbar + e)}.`;
  }
  if (N) {
    for (const [k, v] of Object.entries(r.valores)) if (k === "A" || k === "B") r.valores[k + "_total"] = v * N;
    const tot = ["A", "B"].filter((k) => k in r.valores)
      .map((k) => `${k}·N = ${fmt(r.valores[k])}·${N} = ${fmt(r.valores[k + "_total"])}`).join("; ");
    r.paso(`Total de la población τ = N·μ: se multiplican los límites por N → ${tot}.`);
  }
  r.paso("Se interpreta: " + interp);
  return r;
}

/** Tamaño de muestra para estimar μ con un error e. */
export function n_para_error(e, conf = 0.95, sigma = null, S = null, N = null, n_actual = 0, datos = null) {
  const a = alfa_de_conf(conf);
  const r = new Resultado("Tamaño de muestra para estimar μ");
  if (!nada(datos) && datos !== "") {
    let k;
    [, k, S] = de_datos(r, datos, 0.0, null, S, nada(sigma));
    n_actual = n_actual || k;
  }
  if (nada(sigma) && nada(S)) {
    throw ValueError("Falta σ (si es conocido) o S: cargalo o cargá los datos de la muestra (S se calcula sola).");
  }
  _datos(r, `e = ${fmt(e)}`, !nada(sigma) ? `σ = ${fmt(sigma)}` : `S = ${fmt(S)}`,
    N ? `N = ${N}` : "", `1 − α = ${nc(a)} → α = ${fmt(a)}`, n_actual ? `ya se tienen ${n_actual}` : "");
  let ninf;
  if (!nada(sigma)) {
    const z = Z(1 - a / 2);
    r.paso("Se busca el n que hace que el error muestral sea e: Z(1−α/2)·σ/√n = e → despejando, n = (Z(1−α/2)·σ/e)².");
    r.paso(`Cuantil: Z(1 − α/2) = Z(${fmt(1 - a / 2, 3)}) = ${fmt(z)}.`);
    const bruto = (Z(1 - a / 2) * sigma / e) ** 2;
    ninf = arriba(bruto);
    r.paso(`n∞ = (Z(1−α/2)·σ/e)² = (${fmt(z)}·${fmt(sigma)}/${fmt(e)})² = ${fmt(z * sigma / e)}² = ${fmt(bruto)} ` +
      `→ n siempre se redondea hacia arriba: ${ninf}.`);
  } else {
    r.paso("Se busca el n que hace que el error muestral sea e: t(1−α/2; n−1)·S/√n = e → n = (t(1−α/2; n−1)·S/e)².");
    ninf = iterar_n((n) => (T(1 - a / 2, n - 1) * S / e) ** 2);
    r.paso(`Como t depende de n (ν = n − 1), se itera: se empieza con n = 100, se calcula n = (t·S/e)² ` +
      `con ese ν y se repite hasta que n no cambia → ${ninf}.`);
  }
  let n = ninf;
  if (N) {
    n = arriba(N * ninf / (N + ninf));
    r.paso(`Población finita (n∞ ya redondeado arriba): n = N·n∞/(N + n∞) = ${N}·${ninf}/(${N} + ${ninf}) = ` +
      `${fmt(N * ninf / (N + ninf))} → ${n}.`);
  }
  const err = (k) => {
    const fc = _fc(N, k);
    const cfc = N ? `·√((${N}−${k})/${N})` : "";
    const ffc = N ? "·√((N−n)/N)" : "";
    let q, est, d, dn;
    if (!nada(sigma)) { q = Z(1 - a / 2); est = "Z(1−α/2)"; d = sigma; dn = "σ"; }
    else { q = T(1 - a / 2, k - 1); est = `t(1−α/2; ${k - 1})`; d = S; dn = "S"; }
    const v = q * d / Math.sqrt(k) * fc;
    return [v, `e = ${est}·${dn}/√n${ffc} = ${fmt(q)}·${fmt(d)}/√${k}${cfc}`];
  };
  comprobar_n(r, n, err, e, "e");
  r.valores = { n };
  if (n_actual) {
    r.valores.adicionales = Math.max(0, n - n_actual);
    r.paso(`Ya se tienen ${n_actual} → faltan ${n} − ${n_actual} = ${Math.max(0, n - n_actual)}.`);
  }
  return r;
}

function _caso(caso) {
  return String(caso).toUpperCase();
}

function _texto_caso(caso, alpha, est = "x̄", ref = "μ0") {
  if (caso === "I") return `Caso I (H0 con ≤): se rechaza H0 si ${est} sale bastante mayor que ${ref} → ` +
    `zona de rechazo en la cola derecha, con todo α = ${fmt(alpha)} en esa cola.`;
  if (caso === "II") return `Caso II (H0 con ≥): se rechaza H0 si ${est} sale bastante menor que ${ref} → ` +
    `zona de rechazo en la cola izquierda, con todo α = ${fmt(alpha)} en esa cola.`;
  return `Caso III (H0 con =): se rechaza H0 si ${est} se aleja de ${ref} hacia cualquier lado → ` +
    `dos zonas de rechazo, α/2 = ${fmt(alpha / 2)} en cada cola.`;
}

// Pasos y valor de β (σ conocido).
function _pasos_beta(mu0, caso, alpha, desv, mu1) {
  const pasos = [];
  let b;
  if (caso === "I") {
    const xc = mu0 + Z(1 - alpha) * desv;
    const z = (xc - mu1) / desv;
    b = Phi(z);
    pasos.push(`β = probabilidad de NO rechazar H0 cuando en realidad μ = μ1 = ${fmt(mu1)}: β = P(x̄ ≤ x̄c | μ1).`);
    pasos.push(`z = (x̄c − μ1)/σx̄ = (${fmt(xc)} − ${fmt(mu1)})/${fmt(desv)} = ${fmt(z)}.`);
    pasos.push(`β = Φ(${fmt(z)}) = ${fmt(b)}; potencia 1 − β = ${fmt(1 - b)}.`);
  } else if (caso === "II") {
    const xc = mu0 - Z(1 - alpha) * desv;
    const z = (xc - mu1) / desv;
    b = 1 - Phi(z);
    pasos.push(`β = probabilidad de NO rechazar H0 cuando en realidad μ = μ1 = ${fmt(mu1)}: β = P(x̄ ≥ x̄c | μ1).`);
    pasos.push(`z = (x̄c − μ1)/σx̄ = (${fmt(xc)} − ${fmt(mu1)})/${fmt(desv)} = ${fmt(z)}.`);
    pasos.push(`β = 1 − Φ(${fmt(z)}) = 1 − ${fmt(Phi(z))} = ${fmt(b)}; potencia 1 − β = ${fmt(1 - b)}.`);
  } else {
    const q = Z(1 - alpha / 2);
    const c1 = mu0 - q * desv, c2 = mu0 + q * desv;
    const z1 = (c1 - mu1) / desv, z2 = (c2 - mu1) / desv;
    b = Phi(z2) - Phi(z1);
    pasos.push(`β = probabilidad de NO rechazar H0 cuando en realidad μ = μ1 = ${fmt(mu1)}: β = P(x̄c1 ≤ x̄ ≤ x̄c2 | μ1).`);
    pasos.push(`z1 = (x̄c1 − μ1)/σx̄ = (${fmt(c1)} − ${fmt(mu1)})/${fmt(desv)} = ${fmt(z1)}; ` +
      `z2 = (x̄c2 − μ1)/σx̄ = (${fmt(c2)} − ${fmt(mu1)})/${fmt(desv)} = ${fmt(z2)}.`);
    pasos.push(`β = Φ(${fmt(z2)}) − Φ(${fmt(z1)}) = ${fmt(Phi(z2))} − ${fmt(Phi(z1))} = ${fmt(b)}; potencia 1 − β = ${fmt(1 - b)}.`);
  }
  return [pasos, b];
}

/** Ensayo de hipótesis a priori para μ. */
export function ensayo(mu0, caso, alpha, n = null, sigma = null, S = null, xbar = null, N = null, criterio = null,
  mu1 = null, datos = null) {
  caso = _caso(caso);
  const signos = { I: "≤", II: "≥", III: "=" };
  const r = new Resultado(`Ensayo de hipótesis para μ (caso ${caso})`);
  if (criterio) r.paso(texto_criterio(criterio));
  [xbar, n, S] = de_datos(r, datos, xbar, n, S, nada(sigma));
  _faltan(xbar, n, sigma, S, false);
  if (!(caso in signos)) throw new ErrorPy("KeyError", pyRepr(caso));
  r.plantear("μ", signos[caso], mu0, `α = ${fmt(alpha)}; n = ${n}`);
  const fc = _fc(N, n);
  const conocido = !nada(sigma);
  const dato = conocido ? sigma : S;
  const desv = dato / Math.sqrt(n) * fc;
  const fr = conocido ? (p) => Z(p) : (p) => T(p, n - 1);
  const nom = (pr) => (conocido ? `Z(${fmt(pr, 3)})` : `t(${fmt(pr, 3)}; ${n - 1})`);
  const sim = conocido ? "σx̄" : "Sx̄";
  _datos(r, `μ0 = ${fmt(mu0)}`, conocido ? `σ = ${fmt(sigma)}` : `S = ${fmt(S)}`, `n = ${n}`,
    N ? `N = ${N}` : "", `α = ${fmt(alpha)}`, !nada(xbar) ? `x̄ = ${fmt(xbar)}` : "",
    !nada(mu1) ? `μ1 = ${fmt(mu1)}` : "");
  r.paso(_texto_caso(caso, alpha));
  const pr = caso === "III" ? 1 - alpha / 2 : 1 - alpha;
  const q = fr(pr);
  r.paso((conocido ? "σ conocido → Normal." : `σ desconocido → t de Student con ν = n − 1 = ${n - 1}.`) +
    ` Cuantil: ${nom(pr)} = ${fmt(q)}.`);
  _pasos_desvio(r, conocido, dato, n, N, fc, desv);
  let cmp;
  if (caso === "III") {
    const c1 = mu0 - q * desv, c2 = mu0 + q * desv;
    r.valores = { "xc1 (LIC)": c1, "xc2 (LSC)": c2 };
    r.paso(`Valores críticos (separan la zona de aceptación de las de rechazo): ` +
      `x̄c1;2 = μ0 ∓ ${nom(pr)}·${sim} = ${fmt(mu0)} ∓ ${fmt(q)}·${fmt(desv)} = ${fmt(mu0)} ∓ ${fmt(q * desv)} ` +
      `→ x̄c1 = ${fmt(c1)}; x̄c2 = ${fmt(c2)}.`);
    r.critico = `x̄c1;2 = μ0 ∓ ${nom(pr)}·${sim} = ${fmt(mu0)} ∓ ${fmt(q)}·${fmt(desv)} → x̄c1 = ${fmt(c1)}; x̄c2 = ${fmt(c2)}`;
    r.cr = `Si x̄ < ${fmt(c1)} o x̄ > ${fmt(c2)} → R. H0`;
    r.rd = `Si el promedio de ${n} observaciones queda fuera de [${fmt(c1)}; ${fmt(c2)}], se rechaza H0.`;
    if (!nada(xbar)) {
      r.decision = (xbar < c1 || xbar > c2) ? RECHAZA : NO_RECHAZA;
      if (xbar < c1) cmp = `x̄ = ${fmt(xbar)} < x̄c1 = ${fmt(c1)} → cae en la zona de rechazo`;
      else if (xbar > c2) cmp = `x̄ = ${fmt(xbar)} > x̄c2 = ${fmt(c2)} → cae en la zona de rechazo`;
      else cmp = `x̄ = ${fmt(xbar)} está dentro de [${fmt(c1)}; ${fmt(c2)}] → no cae en la zona de rechazo`;
    }
  } else {
    const signo = caso === "I" ? "+" : "−";
    const xc = caso === "I" ? mu0 + q * desv : mu0 - q * desv;
    r.valores = { xc };
    r.paso(`Valor crítico (separa la zona de aceptación de la de rechazo): x̄c = μ0 ${signo} ${nom(pr)}·${sim} = ` +
      `${fmt(mu0)} ${signo} ${fmt(q)}·${fmt(desv)} = ${fmt(mu0)} ${signo} ${fmt(q * desv)} = ${fmt(xc)}.`);
    r.critico = `x̄c = μ0 ${signo} ${nom(pr)}·${sim} = ${fmt(mu0)} ${signo} ${fmt(q)}·${fmt(desv)} = ${fmt(xc)}`;
    const cr = caso === "I" ? ">" : "<";
    r.cr = `Si x̄ ${cr} ${fmt(xc)} → R. H0`;
    r.rd = `Si el promedio de ${n} observaciones es ${caso === "I" ? "mayor" : "menor"} que ${fmt(xc)}, se rechaza H0.`;
    if (!nada(xbar)) {
      const rej = caso === "I" ? xbar > xc : xbar < xc;
      r.decision = rej ? RECHAZA : NO_RECHAZA;
      cmp = rej ? `x̄ = ${fmt(xbar)} ${cr} x̄c = ${fmt(xc)} → cae en la zona de rechazo`
        : `x̄ = ${fmt(xbar)} ${caso === "I" ? "≤" : "≥"} x̄c = ${fmt(xc)} → no cae en la zona de rechazo`;
    }
  }
  if (!nada(xbar)) {
    r.valores.xbar = xbar;
    r.paso(`Muestra: ${cmp} → ${r.decision}.`);
    r.concluir();
  }
  if (!nada(mu1)) {
    if (!conocido) r.paso("Con σ desconocido el apunte no desarrolla β ni potencia (t no central).");
    else {
      const [pasos, b] = _pasos_beta(mu0, caso, alpha, desv, mu1);
      Object.assign(r.valores, { beta: b, potencia: 1 - b });
      r.pasos.push(...pasos);
    }
  }
  return r;
}

/** β y potencia (σ conocido). */
export function beta(mu0, caso, alpha, n, sigma, mu1, N = null) {
  caso = _caso(caso);
  const fc = _fc(N, n);
  const desv = sigma / Math.sqrt(n) * fc;
  const r = new Resultado("Error de tipo II");
  _datos(r, `μ0 = ${fmt(mu0)}`, `caso ${caso}`, `α = ${fmt(alpha)}`, `n = ${n}`, `σ = ${fmt(sigma)}`,
    N ? `N = ${N}` : "", `μ1 = ${fmt(mu1)}`);
  _pasos_desvio(r, true, sigma, n, N, fc, desv);
  if (caso === "III") {
    const q = Z(1 - alpha / 2);
    r.paso(`Valores críticos: x̄c1;2 = μ0 ∓ Z(${fmt(1 - alpha / 2, 3)})·σx̄ = ${fmt(mu0)} ∓ ${fmt(q)}·${fmt(desv)} ` +
      `→ x̄c1 = ${fmt(mu0 - q * desv)}; x̄c2 = ${fmt(mu0 + q * desv)}.`);
  } else if (caso === "I" || caso === "II") {
    const q = Z(1 - alpha);
    const signo = caso === "I" ? "+" : "−";
    const xc = caso === "I" ? mu0 + q * desv : mu0 - q * desv;
    r.paso(`Valor crítico: x̄c = μ0 ${signo} Z(${fmt(1 - alpha, 3)})·σx̄ = ${fmt(mu0)} ${signo} ${fmt(q)}·${fmt(desv)} = ${fmt(xc)}.`);
  }
  const [pasos, b] = _pasos_beta(mu0, caso, alpha, desv, mu1);
  r.pasos.push(...pasos);
  r.valores = { beta: b, potencia: 1 - b };
  return r;
}

/** n para α y β dados (σ conocido). caso 'III' usa Z(1−α/2). Devuelve también x̄c. */
export function n_alfa_beta(mu0, mu1, sigma, alpha, beta_, caso = "auto") {
  const aviso = riesgos(alpha, beta_);
  caso = _caso(caso);
  const auto = caso === "AUTO";
  if (auto) caso = mu1 > mu0 ? "I" : "II";
  const za = caso === "III" ? Z(1 - alpha / 2) : Z(1 - alpha);
  const zb = Z(1 - beta_);
  const bruto = ((za + zb) * sigma / (mu1 - mu0)) ** 2;
  const n = arriba(bruto);
  const r = new Resultado("Tamaño de muestra para α y β");
  _datos(r, `μ0 = ${fmt(mu0)}`, `μ1 = ${fmt(mu1)}`, `σ = ${fmt(sigma)}`, `α = ${fmt(alpha)}`, `β = ${fmt(beta_)}`);
  if (aviso) r.paso(aviso);
  if (auto) r.paso(`μ1 = ${fmt(mu1)} ${caso === "I" ? ">" : "<"} μ0 = ${fmt(mu0)} → caso ${caso} ` +
    `(cola ${caso === "I" ? "derecha" : "izquierda"}).`);
  else r.paso(`Caso ${caso}.`);
  const pa = caso === "III" ? "1−α/2" : "1−α";
  r.paso(`Cuantiles: Z(${pa}) = Z(${fmt(caso === "III" ? 1 - alpha / 2 : 1 - alpha, 3)}) = ${fmt(za)}; ` +
    `Z(1−β) = Z(${fmt(1 - beta_, 3)}) = ${fmt(zb)}.`);
  r.paso(`Se pide que el mismo x̄c deje α del lado de μ0 y β del lado de μ1: ` +
    `x̄c = μ0 ± Z(${pa})·σ/√n = μ1 ∓ Z(1−β)·σ/√n → despejando, n = [(Z(${pa}) + Z(1−β))·σ/(μ1 − μ0)]².`);
  const dif = mu1 > mu0 ? fmt(mu1 - mu0) : `(${fmt(mu1 - mu0)})`;
  r.paso(`n = [(${fmt(za)} + ${fmt(zb)})·${fmt(sigma)}/${dif}]² = ${_par((za + zb) * sigma / (mu1 - mu0))}² = ${fmt(bruto)} ` +
    `→ n siempre se redondea hacia arriba: ${n}.`);
  const e = ensayo(mu0, caso, alpha, n, sigma);
  r.valores = { n, ...e.valores };
  const desv = sigma / Math.sqrt(n);
  r.paso(`Con n = ${n}: σx̄ = σ/√n = ${fmt(sigma)}/√${n} = ${fmt(desv)}; ${e.critico}.`);
  const bet = (k) => {
    const d = sigma / Math.sqrt(k);
    const b = beta(mu0, caso, alpha, k, sigma, mu1).valores.beta;
    if (caso === "III") {
      const q = Z(1 - alpha / 2);
      const c1 = mu0 - q * d, c2 = mu0 + q * d;
      return [b, `x̄c1 = ${fmt(c1)}, x̄c2 = ${fmt(c2)} y β = Φ((x̄c2 − μ1)/σx̄) − Φ((x̄c1 − μ1)/σx̄) = ` +
        `Φ((${fmt(c2)} − ${fmt(mu1)})/${fmt(d)}) − Φ((${fmt(c1)} − ${fmt(mu1)})/${fmt(d)})`];
    }
    const q = Z(1 - alpha);
    const xc = caso === "I" ? mu0 + q * d : mu0 - q * d;
    const f = caso === "I" ? "Φ" : "1 − Φ";
    return [b, `x̄c = ${fmt(xc)} y β = ${f}((x̄c − μ1)/σx̄) = ${f}((${fmt(xc)} − ${fmt(mu1)})/${fmt(d)})`];
  };
  comprobar_n(r, n, bet, beta_, "β", "n", 1);
  return r;
}

/** α* (riesgo a posteriori): con qué riesgo se rechazaría H0 con la muestra obtenida. */
export function alfa_posteriori(mu0, xbar = null, n = null, sigma = null, S = null, N = null, datos = null) {
  const r = new Resultado("Riesgo a posteriori α*");
  [xbar, n, S] = de_datos(r, datos, xbar, n, S, nada(sigma));
  _faltan(xbar, n, sigma, S);
  const conocido = !nada(sigma);
  const dato = conocido ? sigma : S;
  const fc = _fc(N, n);
  const desv = dato / Math.sqrt(n) * fc;
  const z = Math.abs(xbar - mu0) / desv;
  const cdf = conocido ? Phi(z) : Ft(z, n - 1);
  const a = 1 - cdf;
  r.valores = { "alfa*": a };
  _datos(r, `μ0 = ${fmt(mu0)}`, `x̄ = ${fmt(xbar)}`, `n = ${n}`, conocido ? `σ = ${fmt(sigma)}` : `S = ${fmt(S)}`,
    N ? `N = ${N}` : "");
  r.paso(`α* es el riesgo más chico con el que se rechazaría H0 con esta muestra: la probabilidad, si μ = μ0, ` +
    `de obtener un x̄ tan alejado de μ0 como ${fmt(xbar)}.`);
  _pasos_desvio(r, conocido, dato, n, N, fc, desv);
  const sim = conocido ? "σx̄" : "Sx̄";
  r.paso(`${conocido ? "Z" : "t"} = |x̄ − μ0|/${sim} = |${fmt(xbar)} − ${fmt(mu0)}|/${fmt(desv)} = ${fmt(z)}.`);
  if (conocido) r.paso(`α* = 1 − Φ(${fmt(z)}) = 1 − ${fmt(cdf)} = ${fmt(a)}.`);
  else r.paso(`α* = 1 − Ft(${fmt(z)}; ${n - 1}) = 1 − ${fmt(cdf)} = ${fmt(a)}.`);
  r.paso(`Con α ≥ ${fmt(a * 100, 2)} % se rechazaría H0; con un α menor, no.`);
  return r;
}
