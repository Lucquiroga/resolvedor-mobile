// Tema III – Inferencia en los procesos de Bernoulli. (Traducción de estad/bernoulli.py)
// Regla del apunte: estimación y ensayo con la Binomial EXACTA; las aproximaciones (Normal y Poisson)
// solo para calcular tamaños de muestra.
import { riesgos, comprobar_n, nc, NO_RECHAZA, RECHAZA, C, F, Fb, Gb, Resultado, Z, alfa_de_conf, arriba, fmt, garcia, resolver_p,
  texto_criterio, ValueError, pyRepr, pyRound, tablas_binom } from "./core.js";

const nada = (x) => x === null || x === undefined;

function _datos(res, ...pares) { res.paso("Datos: " + pares.filter((t) => t).join("; ") + "."); }
function _pct(a) { return fmt((1 - a) * 100, 2); }
function _par(x) { return x < 0 ? `(${fmt(x)})` : fmt(x); }

/** IC exacto para p. */
export function intervalo(r, n, conf = 0.95, unilateral = null, r0_alfa = "apunte") {
  const a = alfa_de_conf(conf);
  const res = new Resultado("Intervalo de confianza exacto para p");
  if (![null, undefined, "", "superior", "inferior"].includes(unilateral)) {
    throw ValueError(`unilateral debe ser 'superior' o 'inferior' (se recibió ${pyRepr(unilateral)})`);
  }
  _datos(res, `r = ${r}`, `n = ${n}`, `p̂ = r/n = ${r}/${n} = ${fmt(r / n)}`, `1 − α = ${nc(a)} → α = ${fmt(a)}`);
  if (unilateral === "inferior") {
    const A = r > 0 ? resolver_p((p) => Gb(r, n, p), a) : 0.0;
    res.paso(`Se usa la binomial exacta. Se pide solo el mínimo → un solo límite con todo α: A es el p con el que ` +
      `sacar ${r} éxitos o más tiene probabilidad α → Gb(${r}/${n}; A) = ${fmt(a)} → A = ${fmt(A)}.`);
    if (0 < r && r < n) {
      const fa = F(1 - a, 2 * n - 2 * r + 2, 2 * r);
      res.paso(`Verificación con la F: F(1−α; 2(n−r+1); 2r) = F(${fmt(1 - a, 3)}; ${2 * n - 2 * r + 2}; ${2 * r}) = ` +
        `${fmt(fa)} → A = 1/(1 + (n−r+1)/r·F) = 1/(1 + ${n - r + 1}/${r}·${fmt(fa)}) = ` +
        `${fmt(1 / (1 + (n - r + 1) / r * fa))}.`);
    }
    res.valores = { A };
    res.conclusion = `P(p ≥ ${fmt(A)}) = ${nc(a)}`;
    res.paso(`Se interpreta: con ${_pct(a)} % de confianza, la proporción de la población es como mínimo ${fmt(A)}.`);
    return res;
  }
  if (unilateral === "superior") {
    const B = resolver_p((p) => Fb(r, n, p), a);
    res.paso(`Se usa la binomial exacta. Se pide solo el máximo → un solo límite con todo α: B es el p con el que ` +
      `sacar ${r} éxitos o menos tiene probabilidad α → Fb(${r}/${n}; B) = ${fmt(a)} → B = ${fmt(B)}.`);
    res.valores = { B };
    res.conclusion = `P(p ≤ ${fmt(B)}) = ${nc(a)}`;
    res.paso(`Se interpreta: con ${_pct(a)} % de confianza, la proporción de la población es como máximo ${fmt(B)}.`);
    return res;
  }
  res.paso(`Se usa la binomial exacta: cada límite es el valor de p con el que lo observado (${r} éxitos en ${n}) ` +
    `queda justo en una cola de probabilidad α/2 = ${fmt(a / 2)}.`);
  let A, objetivo;
  if (r === 0) {
    A = 0.0;
    objetivo = r0_alfa === "apunte" ? a : a / 2;
    res.paso(`r = 0 → A = 0 (no puede haber menos de 0 éxitos), y para B se usa ` +
      `${r0_alfa === "apunte" ? "α = " + fmt(objetivo) + ", según el apunte" : "α/2 = " + fmt(objetivo) + ", como en la guía"}.`);
  } else {
    A = resolver_p((p) => Gb(r, n, p), a / 2);
    objetivo = a / 2;
    res.paso(`Límite inferior A: el p con el que sacar ${r} éxitos o más tiene probabilidad α/2 → ` +
      `Gb(${r}/${n}; A) = ${fmt(a / 2)} → A = ${fmt(A)}.`);
  }
  const B = resolver_p((p) => Fb(r, n, p), objetivo);
  res.paso(`Límite superior B: el p con el que sacar ${r} éxitos o menos tiene probabilidad ${fmt(objetivo)} → ` +
    `Fb(${r}/${n}; B) = ${fmt(objetivo)} → B = ${fmt(B)}.`);
  if (r > 0 && r < n) {
    const fa = F(1 - a / 2, 2 * n - 2 * r + 2, 2 * r);
    const fb = F(1 - a / 2, 2 * r + 2, 2 * n - 2 * r);
    res.paso(`Verificación con la F: F(1−α/2; 2(n−r+1); 2r) = F(${fmt(1 - a / 2, 3)}; ${2 * n - 2 * r + 2}; ${2 * r}) = ` +
      `${fmt(fa)} → A = 1/(1 + (n−r+1)/r·F) = 1/(1 + ${n - r + 1}/${r}·${fmt(fa)}) = ` +
      `${fmt(1 / (1 + (n - r + 1) / r * fa))}.`);
    res.paso(`F(1−α/2; 2(r+1); 2(n−r)) = F(${fmt(1 - a / 2, 3)}; ${2 * r + 2}; ${2 * n - 2 * r}) = ${fmt(fb)} → ` +
      `B = 1/(1 + (n−r)/((r+1)·F)) = 1/(1 + ${n - r}/(${r + 1}·${fmt(fb)})) = ` +
      `${fmt(1 / (1 + (n - r) / ((r + 1) * fb)))}.`);
  }
  res.valores = { A, B, p_hat: r / n };
  res.conclusion = `P(${fmt(A)} ≤ p ≤ ${fmt(B)}) = ${nc(a)}`;
  res.paso(`Se interpreta: con ${_pct(a)} % de confianza, la proporción de la población está entre ${fmt(A)} y ${fmt(B)}.`);
  return res;
}

/** Normal, Poisson o criterio de Mermoz. */
export function elegir_aproximacion(n, p) {
  const res = new Resultado("Elección de la aproximación");
  const normal = n * p > 10 && n * (1 - p) > 10;
  const poisson = p <= 0.005;
  _datos(res, `n = ${n}`, `p = ${fmt(p)}`);
  res.paso(`Condición para la Normal: np > 10 y n(1−p) > 10 → np = ${n}·${fmt(p)} = ${fmt(n * p)}; ` +
    `n(1−p) = ${n}·${fmt(1 - p)} = ${fmt(n * (1 - p))} → ${normal ? "se cumple" : "no se cumple"}.`);
  res.paso(`Condición para Poisson: p ≤ 0,005 → p = ${fmt(p)} → ${poisson ? "se cumple" : "no se cumple"}.`);
  let elec;
  if (normal !== poisson) {
    elec = normal ? "Normal" : "Poisson";
    res.paso(`Se cumple solo la condición de ${elec} → se usa ${elec}.`);
  } else {
    let n0, txt;
    if (p <= 0.5) {
      n0 = 0.23 * (1 - p) ** 2 / p ** 3;
      txt = `n0 = 0,23·(1−p)²/p³ = 0,23·${fmt(1 - p)}²/${fmt(p)}³ = ${fmt(n0)}`;
    } else {
      n0 = 0.23 * p ** 2 / (1 - p) ** 3;
      txt = `n0 = 0,23·p²/(1−p)³ = 0,23·${fmt(p)}²/${fmt(1 - p)}³ = ${fmt(n0)}`;
    }
    elec = n > n0 ? "Normal" : "Poisson";
    res.paso(`Se cumplen las dos condiciones o ninguna → se decide con el criterio de Mermoz: ${txt}.`);
    res.paso(`n = ${n} ${n > n0 ? ">" : "<"} n0 = ${fmt(n0)} → ${elec}.`);
    res.valores.n0 = n0;
  }
  res.valores.aproximacion = elec;
  return res;
}

/** n para estimar p con error e (aproximación Normal con n − 1): n = (Z/e)²·p̂(1−p̂) + 1. */
export function n_estimar(e, conf = 0.95, p_hat = 0.5, n_actual = 0) {
  const a = alfa_de_conf(conf);
  const z = Z(1 - a / 2);
  const bruto = (Z(1 - a / 2) / e) ** 2 * p_hat * (1 - p_hat) + 1;
  const n = arriba(bruto);
  const res = new Resultado("Tamaño de muestra para estimar p (aproximación Normal)");
  _datos(res, `e = ${fmt(e)}`, `1 − α = ${nc(a)} → α = ${fmt(a)}`, `p̂ = ${fmt(p_hat)}`,
    n_actual ? `ya se tienen ${n_actual}` : "");
  res.paso("Con la aproximación Normal (con n − 1, como en el apunte): e = Z(1−α/2)·√(p̂(1−p̂)/(n−1)) → " +
    "despejando, n = (Z(1−α/2)/e)²·p̂(1−p̂) + 1.");
  res.paso(`Cuantil: Z(1−α/2) = Z(${fmt(1 - a / 2, 3)}) = ${fmt(z)}; p̂(1−p̂) = ${fmt(p_hat)}·${fmt(1 - p_hat)} = ` +
    `${fmt(p_hat * (1 - p_hat))}.`);
  res.paso(`n = (${fmt(z)}/${fmt(e)})²·${fmt(p_hat * (1 - p_hat))} + 1 = ${fmt((z / e) ** 2)}·${fmt(p_hat * (1 - p_hat))} + 1 = ` +
    `${fmt(bruto)} → n siempre se redondea hacia arriba: ${n}.`);
  const err = (k) => {
    const v = z * Math.sqrt(p_hat * (1 - p_hat) / (k - 1));
    return [v, `e = Z(1−α/2)·√(p̂(1−p̂)/(n−1)) = ${fmt(z)}·√(${fmt(p_hat * (1 - p_hat))}/${k - 1})`];
  };
  comprobar_n(res, n, err, e, "e");
  res.valores = { n };
  if (n_actual) {
    res.valores.adicionales = n - n_actual;
    res.paso(`Ya se tienen ${n_actual} → faltan ${n} − ${n_actual} = ${n - n_actual}.`);
  }
  return res;
}

export function rc_exacto(n, p0, alpha, caso) {
  // Igual que estad/bernoulli.py (caso I: el menor r con Gb ≤ α; si no, el mayor r con Fb ≤ α, o −1),
  // pero con búsqueda binaria: Gb decrece y Fb crece con r, así que da el mismo r con muchas menos cuentas.
  if (String(caso).toUpperCase() === "I") {
    let lo = 0, hi = n + 1; // Gb(n+1) = 0 ≤ α siempre
    while (lo < hi) { const m = (lo + hi) >> 1; if (Gb(m, n, p0) > alpha) lo = m + 1; else hi = m; }
    return lo;
  }
  let lo = -1, hi = n; // el resultado está en [−1, n]
  while (lo < hi) { const m = (lo + hi + 1) >> 1; if (Fb(m, n, p0) > alpha) hi = m - 1; else lo = m; }
  return lo;
}

function _ensayo_bilateral(p0, alpha, n, r, p1, criterio) {
  const rc1 = rc_exacto(n, p0, alpha / 2, "II"), rc2 = rc_exacto(n, p0, alpha / 2, "I");
  const res = new Resultado("Ensayo exacto para p (caso III)");
  if (criterio) res.paso(texto_criterio(criterio));
  res.plantear("p", "=", p0, `α = ${fmt(alpha)}; n = ${n}`);
  _datos(res, `p0 = ${fmt(p0)}`, `n = ${n}`, `α = ${fmt(alpha)}`,
    !nada(r) ? `r = ${r} (p̂ = ${fmt(r / n)})` : "", !nada(p1) ? `p1 = ${fmt(p1)}` : "");
  res.paso(`Caso III (H0 con =): se rechaza H0 si hay muy pocos o demasiados éxitos → α/2 = ${fmt(alpha / 2)} ` +
    `en cada cola. Se usa la binomial exacta con p = p0.`);
  const a1 = rc1 >= 0 ? Fb(rc1, n, p0) : 0.0;
  const a2 = Gb(rc2, n, p0);
  res.paso(`Cola izquierda: rc1 es el mayor r con Fb(r/${n}; ${fmt(p0)}) ≤ α/2 → rc1 = ${rc1} (Fb = ${fmt(a1)}).`);
  res.paso(`Cola derecha: rc2 es el menor r con Gb(r/${n}; ${fmt(p0)}) ≤ α/2 → rc2 = ${rc2} (Gb = ${fmt(a2)}).`);
  res.paso(`α real = ${fmt(a1)} + ${fmt(a2)} = ${fmt(a1 + a2)} (con la binomial no se logra exactamente α).`);
  res.critico = `Fb(rc1/${n}; ${fmt(p0)}) ≤ α/2 → rc1 = ${rc1} (Fb = ${fmt(a1)}); ` +
    `Gb(rc2/${n}; ${fmt(p0)}) ≤ α/2 → rc2 = ${rc2} (Gb = ${fmt(a2)})`;
  res.cr = `Si r ≤ ${rc1} o r ≥ ${rc2} → R. H0`;
  res.rd = `Si en una muestra de ${n} hay ${rc1} éxitos o menos, o ${rc2} o más, se rechaza H0.`;
  res.valores = { rc1, rc2, alfa_real: a1 + a2 };
  if (!nada(r)) {
    res.decision = (r <= rc1 || r >= rc2) ? RECHAZA : NO_RECHAZA;
    let cmp;
    if (r <= rc1) cmp = `r = ${r} ≤ rc1 = ${rc1} → cae en la zona de rechazo`;
    else if (r >= rc2) cmp = `r = ${r} ≥ rc2 = ${rc2} → cae en la zona de rechazo`;
    else cmp = `${rc1} < r = ${r} < ${rc2} → no cae en la zona de rechazo`;
    res.paso(`Muestra: ${cmp} → ${res.decision}.`);
    res.concluir();
  }
  if (!nada(p1)) {
    const f2 = Fb(rc2 - 1, n, p1);
    const f1 = rc1 >= 0 ? Fb(rc1, n, p1) : 0.0;
    const b = f2 - f1;
    Object.assign(res.valores, { beta: b, potencia: 1 - b });
    res.paso(`β = probabilidad de NO rechazar H0 si en realidad p = p1 = ${fmt(p1)}: β = P(${rc1} < r < ${rc2} | p1).`);
    res.paso(`β = Fb(${rc2 - 1}/${n}; ${fmt(p1)}) − Fb(${rc1}/${n}; ${fmt(p1)}) = ${fmt(f2)} − ${fmt(f1)} = ${fmt(b)}; ` +
      `potencia 1 − β = ${fmt(1 - b)}.`);
  }
  return res;
}

/** Ensayo exacto. caso 'I': H0 p ≤ p0 (rechazo si r ≥ rc); 'II': H0 p ≥ p0 (rechazo si r ≤ rc). */
export function ensayo(p0, caso, alpha, n, r = null, p1 = null, criterio = null) {
  caso = String(caso).toUpperCase();
  if (!["I", "II", "III"].includes(caso)) throw ValueError(`caso debe ser 'I', 'II' o 'III' (se recibió ${pyRepr(caso)})`);
  if (caso === "III") return _ensayo_bilateral(p0, alpha, n, r, p1, criterio);
  const rc = rc_exacto(n, p0, alpha, caso);
  const res = new Resultado(`Ensayo exacto para p (caso ${caso})`);
  if (criterio) res.paso(texto_criterio(criterio));
  res.plantear("p", caso === "I" ? "≤" : "≥", p0, `α = ${fmt(alpha)}; n = ${n}`);
  _datos(res, `p0 = ${fmt(p0)}`, `n = ${n}`, `α = ${fmt(alpha)}`,
    !nada(r) ? `r = ${r} (p̂ = ${fmt(r / n)})` : "", !nada(p1) ? `p1 = ${fmt(p1)}` : "");
  let ar;
  if (caso === "I") {
    ar = Gb(rc, n, p0);
    const g_ant = Gb(rc - 1, n, p0);
    res.paso(`Caso I (H0 con ≤): se rechaza H0 si aparecen muchos éxitos → rc es el menor r con ` +
      `Gb(r/${n}; ${fmt(p0)}) ≤ α (probabilidad de r éxitos o más si p = p0). Se usa la binomial exacta.`);
    res.paso(`Búsqueda de rc: Gb(${rc - 1}/${n}; ${fmt(p0)}) = ${fmt(g_ant)} > α = ${fmt(alpha)} (no alcanza); ` +
      `Gb(${rc}/${n}; ${fmt(p0)}) = ${fmt(ar)} ≤ α → rc = ${rc}.`);
    res.critico = `Gb(rc/${n}; ${fmt(p0)}) ≤ α: Gb(${rc - 1}/${n}; ${fmt(p0)}) = ${fmt(g_ant)}; ` +
      `Gb(${rc}/${n}; ${fmt(p0)}) = ${fmt(ar)} → rc = ${rc}`;
    res.cr = `Si r ≥ ${rc} → R. H0`;
    res.rd = `Si en una muestra de ${n} hay ${rc} éxitos o más, se rechaza H0.`;
  } else {
    ar = Fb(rc, n, p0);
    const f_sig = Fb(rc + 1, n, p0);
    res.paso(`Caso II (H0 con ≥): se rechaza H0 si aparecen pocos éxitos → rc es el mayor r con ` +
      `Fb(r/${n}; ${fmt(p0)}) ≤ α (probabilidad de r éxitos o menos si p = p0). Se usa la binomial exacta.`);
    res.paso(`Búsqueda de rc: Fb(${rc + 1}/${n}; ${fmt(p0)}) = ${fmt(f_sig)} > α = ${fmt(alpha)} (se pasa); ` +
      `Fb(${rc}/${n}; ${fmt(p0)}) = ${fmt(ar)} ≤ α → rc = ${rc}.`);
    res.critico = `Fb(rc/${n}; ${fmt(p0)}) ≤ α: Fb(${rc}/${n}; ${fmt(p0)}) = ${fmt(ar)}; ` +
      `Fb(${rc + 1}/${n}; ${fmt(p0)}) = ${fmt(f_sig)} → rc = ${rc}`;
    res.cr = `Si r ≤ ${rc} → R. H0`;
    res.rd = `Si en una muestra de ${n} hay ${rc} éxitos o menos, se rechaza H0.`;
  }
  res.paso(`α real = ${fmt(ar)} (con la binomial no se logra exactamente α; el real queda por debajo).`);
  res.valores = { rc, alfa_real: ar };
  if (!nada(r)) {
    const rej = caso === "I" ? r >= rc : r <= rc;
    res.decision = rej ? RECHAZA : NO_RECHAZA;
    let cmp;
    if (caso === "I") cmp = rej ? `r = ${r} ≥ rc = ${rc} → cae en la zona de rechazo` : `r = ${r} < rc = ${rc} → no cae en la zona de rechazo`;
    else cmp = rej ? `r = ${r} ≤ rc = ${rc} → cae en la zona de rechazo` : `r = ${r} > rc = ${rc} → no cae en la zona de rechazo`;
    res.paso(`Muestra: ${cmp} → ${res.decision}.`);
    res.concluir();
  }
  if (!nada(p1)) {
    const b = caso === "I" ? Fb(rc - 1, n, p1) : Gb(rc + 1, n, p1);
    Object.assign(res.valores, { beta: b, potencia: 1 - b });
    if (caso === "I") res.paso(`β = probabilidad de NO rechazar H0 si en realidad p = p1 = ${fmt(p1)}: P(r ≤ rc − 1) = ` +
      `Fb(${rc - 1}/${n}; ${fmt(p1)}) = ${fmt(b)}; potencia 1 − β = ${fmt(1 - b)}.`);
    else res.paso(`β = probabilidad de NO rechazar H0 si en realidad p = p1 = ${fmt(p1)}: P(r ≥ rc + 1) = ` +
      `Gb(${rc + 1}/${n}; ${fmt(p1)}) = ${fmt(b)}; potencia 1 − β = ${fmt(1 - b)}.`);
  }
  return res;
}

export function alfa_posteriori(p0, n, r, caso) {
  const uno = String(caso).toUpperCase() === "I";
  const a = uno ? Gb(r, n, p0) : Fb(r, n, p0);
  const res = new Resultado("Riesgo a posteriori α*");
  res.valores = { "alfa*": a };
  _datos(res, `p0 = ${fmt(p0)}`, `n = ${n}`, `r = ${r}`, `caso ${String(caso).toUpperCase()}`);
  res.paso(`α* es el riesgo más chico con el que se rechazaría H0 con esta muestra: la probabilidad, si p = p0, ` +
    `de obtener ${r} éxitos o ${uno ? "más" : "menos"}.`);
  res.paso(`α* = ${uno ? "Gb" : "Fb"}(${r}/${n}; ${fmt(p0)}) = ${fmt(a)}.`);
  res.paso(`Con α ≥ ${fmt(a * 100, 2)} % se rechazaría H0; con un α menor, no.`);
  return res;
}

function _cumple(n, rc, p0, p1, alpha, beta, caso) {
  if (caso === "I") return Gb(rc, n, p0) <= alpha && Fb(rc - 1, n, p1) <= beta;
  return Fb(rc, n, p0) <= alpha && Gb(rc + 1, n, p1) <= beta;
}

/** Plan (n, rc) exacto que cumple α real ≤ α y β real ≤ β. */
export function plan_exacto(p0, p1, alpha, beta, criterio = "guia", n_desde = 1, n_hasta = null) {
  const aviso = riesgos(alpha, beta);
  const caso = p1 > p0 ? "I" : "II";
  const res = new Resultado(`Plan de muestreo exacto (caso ${caso})`);
  let n = Math.max(1, n_desde), rc;
  for (;;) {
    rc = rc_exacto(n, p0, alpha, caso);
    if (rc >= 0 && _cumple(n, rc, p0, p1, alpha, beta, caso)) break;
    n += 1;
    if (n > 200000) throw ValueError("No se encontró plan");
  }
  const n_min = n, rc_min = rc;
  if (criterio === "guia") {
    const tope = n_hasta || Math.trunc(n_min * 1.5) + 50;
    let mejor = [Infinity, n_min, rc_min];
    for (let nn = n_min; nn <= tope; nn++) {
      const t0 = tablas_binom(nn, p0), t1 = tablas_binom(nn, p1);
      let dmin = Infinity, imin = -1;
      for (let r = 0; r <= nn; r++) {
        let al, be;
        if (caso === "I") {
          al = r - 1 < 0 ? 1 : t0.der[r - 1];  // Gb(r/n;p0)
          be = r - 1 < 0 ? 0 : t1.izq[r - 1];  // Fb(r−1/n;p1)
        } else {
          al = t0.izq[r];                      // Fb(r/n;p0)
          be = t1.der[r];                      // Gb(r+1/n;p1)
        }
        if (al <= alpha && be <= beta) {
          const d = Math.abs(al - alpha) + Math.abs(be - beta);
          if (d < dmin) { dmin = d; imin = r; }
        }
      }
      if (imin >= 0 && dmin < mejor[0]) mejor = [dmin, nn, imin];
    }
    n = mejor[1]; rc = mejor[2];
  }
  let a, b;
  _datos(res, `p0 = ${fmt(p0)}`, `p1 = ${fmt(p1)}`, `α = ${fmt(alpha)}`, `β = ${fmt(beta)}`);
  if (aviso) res.paso(aviso);
  if (caso === "I") {
    a = Gb(rc, n, p0); b = Fb(rc - 1, n, p1);
    res.paso(`p1 = ${fmt(p1)} > p0 = ${fmt(p0)} → caso I: se rechaza H0 si r ≥ rc.`);
    res.paso(`Se buscan n y rc que cumplan las dos condiciones a la vez: α real = Gb(rc/n; ${fmt(p0)}) ≤ ${fmt(alpha)} ` +
      `y β real = Fb(rc−1/n; ${fmt(p1)}) ≤ ${fmt(beta)}.`);
    res.paso(`Se prueba n = 1, 2, 3, …: para cada n se toma el rc exacto (el menor r con Gb ≤ α) y se mira si ` +
      `β real ≤ β. Primer n que cumple: n = ${n_min}, rc = ${rc_min}.`);
  } else {
    a = Fb(rc, n, p0); b = Gb(rc + 1, n, p1);
    res.paso(`p1 = ${fmt(p1)} < p0 = ${fmt(p0)} → caso II: se rechaza H0 si r ≤ rc.`);
    res.paso(`Se buscan n y rc que cumplan las dos condiciones a la vez: α real = Fb(rc/n; ${fmt(p0)}) ≤ ${fmt(alpha)} ` +
      `y β real = Gb(rc+1/n; ${fmt(p1)}) ≤ ${fmt(beta)}.`);
    res.paso(`Se prueba n = 1, 2, 3, …: para cada n se toma el rc exacto (el mayor r con Fb ≤ α) y se mira si ` +
      `β real ≤ β. Primer n que cumple: n = ${n_min}, rc = ${rc_min}.`);
  }
  if (criterio === "guia") {
    res.paso(`Solución óptima (α y β reales más próximos a los pedidos): n = ${n}, rc = ${rc} (α real = ${fmt(a)}, β real = ${fmt(b)}).`);
  }
  if (caso === "I") res.paso(`Verificación: α real = Gb(${rc}/${n}; ${fmt(p0)}) = ${fmt(a)} ≤ ${fmt(alpha)}; ` +
    `β real = Fb(${rc - 1}/${n}; ${fmt(p1)}) = ${fmt(b)} ≤ ${fmt(beta)}.`);
  else res.paso(`Verificación: α real = Fb(${rc}/${n}; ${fmt(p0)}) = ${fmt(a)} ≤ ${fmt(alpha)}; ` +
    `β real = Gb(${rc + 1}/${n}; ${fmt(p1)}) = ${fmt(b)} ≤ ${fmt(beta)}.`);
  res.paso(`RD: revisar ${n} unidades; rechazar H0 si r ${caso === "I" ? "≥" : "≤"} ${rc}.`);
  res.valores = { n, rc, alfa_real: a, beta_real: b, n_minimo: n_min, rc_minimo: rc_min };
  return res;
}

/** n por aproximación Normal; luego rc exacto con ese n. */
// Comprobación con la binomial exacta de un plan (n, rc) que salió de una aproximación.
function _comprobar_plan(res, n, rc, p0, p1, alpha, beta, caso) {
  let a, b, ta, tb;
  if (caso === "I") {
    a = Gb(rc, n, p0); b = Fb(rc - 1, n, p1);
    ta = `Gb(${rc}/${n}; ${fmt(p0)})`; tb = `Fb(${rc - 1}/${n}; ${fmt(p1)})`;
  } else {
    a = Fb(rc, n, p0); b = Gb(rc + 1, n, p1);
    ta = `Fb(${rc}/${n}; ${fmt(p0)})`; tb = `Gb(${rc + 1}/${n}; ${fmt(p1)})`;
  }
  const oka = a <= alpha + 1e-12, okb = b <= beta + 1e-12;
  res.paso(`Comprobación con la binomial exacta (n = ${n}, rc = ${rc}): α real = ${ta} = ${fmt(a)} ` +
    `${oka ? "≤" : ">"} ${fmt(alpha)} ${oka ? "✓" : "✗"}; β real = ${tb} = ${fmt(b)} ` +
    `${okb ? "≤" : ">"} ${fmt(beta)} ${okb ? "✓" : "✗"}.`);
  if (!(oka && okb)) {
    res.paso("La aproximación no alcanza con este n: el plan exacto (plan_exacto) da el n y rc que cumplen los dos riesgos.");
  }
  return [a, b];
}

export function n_normal(p0, p1, alpha, beta) {
  const aviso = riesgos(alpha, beta);
  const caso = p1 > p0 ? "I" : "II";
  const bruto = ((Z(1 - alpha) * Math.sqrt(p0 * (1 - p0)) + Z(1 - beta) * Math.sqrt(p1 * (1 - p1))) / (p1 - p0)) ** 2;
  const n = arriba(bruto);
  const rc = rc_exacto(n, p0, alpha, caso);
  const res = new Resultado("Plan por aproximación Normal");
  const za = Z(1 - alpha), zb = Z(1 - beta);
  const s0 = Math.sqrt(p0 * (1 - p0)), s1 = Math.sqrt(p1 * (1 - p1));
  _datos(res, `p0 = ${fmt(p0)}`, `p1 = ${fmt(p1)}`, `α = ${fmt(alpha)}`, `β = ${fmt(beta)}`);
  if (aviso) res.paso(aviso);
  res.paso(`p1 = ${fmt(p1)} ${caso === "I" ? ">" : "<"} p0 = ${fmt(p0)} → caso ${caso}: se rechaza H0 si ` +
    `r ${caso === "I" ? "≥" : "≤"} rc.`);
  res.paso(`Cuantiles: Z(1−α) = Z(${fmt(1 - alpha, 3)}) = ${fmt(za)}; Z(1−β) = Z(${fmt(1 - beta, 3)}) = ${fmt(zb)}.`);
  res.paso(`√(p0q0) = √(${fmt(p0)}·${fmt(1 - p0)}) = ${fmt(s0)}; √(p1q1) = √(${fmt(p1)}·${fmt(1 - p1)}) = ${fmt(s1)}.`);
  res.paso(`n = [(Z(1−α)√(p0q0) + Z(1−β)√(p1q1))/(p1 − p0)]² = [(${fmt(za)}·${fmt(s0)} + ${fmt(zb)}·${fmt(s1)})/` +
    `${_par(p1 - p0)}]² = ${fmt(bruto)} → n siempre se redondea hacia arriba: ${n}.`);
  const b = caso === "I" ? Fb(rc - 1, n, p1) : Gb(rc + 1, n, p1);
  if (caso === "I") res.paso(`Con n = ${n} se busca el rc exacto (binomial): rc = ${rc}; β real = Fb(${rc - 1}/${n}; ${fmt(p1)}) = ${fmt(b)}.`);
  else res.paso(`Con n = ${n} se busca el rc exacto (binomial): rc = ${rc}; β real = Gb(${rc + 1}/${n}; ${fmt(p1)}) = ${fmt(b)}.`);
  _comprobar_plan(res, n, rc, p0, p1, alpha, beta, caso);
  res.valores = { n, rc, beta_real: b };
  return res;
}

/** n por aproximación de Poisson con la ecuación de García (apunte, Ensayos de Hipótesis, pp. 46‑47). */
export function n_poisson(p0, p1, alpha, beta, variante = "libro", redondeo_rc = "libro") {
  const aviso = riesgos(alpha, beta);
  const caso = p1 > p0 ? "I" : "II";
  const R = caso === "I" ? p1 / p0 : p0 / p1;
  if (variante === "libro") variante = caso === "I" ? "poisson" : "varianza";
  const [aa, v] = garcia(R, Z(1 - alpha), Z(1 - beta), variante);
  let rd;
  if (redondeo_rc === "libro") rd = caso === "I" ? Math.floor : Math.ceil;
  else rd = redondeo_rc === "arriba" ? Math.ceil : (redondeo_rc === "abajo" ? Math.floor : (x) => pyRound(x));
  const res = new Resultado(`Plan por aproximación de Poisson (caso ${caso})`);
  const formula = variante === "poisson" ? "(Z(1−β) + Z(1−α)·∛R)" : "(Z(1−α) + Z(1−β)·∛R)";
  _datos(res, `p0 = ${fmt(p0)}`, `p1 = ${fmt(p1)}`, `α = ${fmt(alpha)}`, `β = ${fmt(beta)}`);
  if (aviso) res.paso(aviso);
  if (caso === "I") res.paso(`p1 = ${fmt(p1)} > p0 = ${fmt(p0)} → caso I; R = p1/p0 = ${fmt(p1)}/${fmt(p0)} = ${fmt(R)}.`);
  else res.paso(`p1 = ${fmt(p1)} < p0 = ${fmt(p0)} → caso II; R = p0/p1 = ${fmt(p0)}/${fmt(p1)} = ${fmt(R)}.`);
  res.paso(`Cuantiles: Z(1−α) = Z(${fmt(1 - alpha, 3)}) = ${fmt(Z(1 - alpha))}; Z(1−β) = Z(${fmt(1 - beta, 3)}) = ` +
    `${fmt(Z(1 - beta))}. Con Poisson, 2np ~ χ² y la ecuación de García da los grados de libertad ν.`);
  res.paso(`R = ${fmt(R)}; a = ${formula}/(2(∛R − 1)) = ${fmt(aa)}; ν = (2/9)(a + √(a² + 1))² = ${fmt(v)}.`);
  let na, nb;
  if (caso === "I") {
    const rcn = Math.trunc(rd(v / 2));
    const nu = 2 * rcn;
    na = C(alpha, nu) / (2 * p0); nb = C(1 - beta, nu) / (2 * p1);
    res.paso(`rc = ν/2 → ${rcn}; ν = 2rc = ${nu}. n = máx(χ²(α; ν)/(2p0), χ²(1−β; ν)/(2p1)) = máx(${fmt(na)}, ${fmt(nb)}).`);
  } else {
    const rcn = Math.trunc(rd((v - 2) / 2));
    const nu = 2 * rcn + 2;
    na = C(1 - alpha, nu) / (2 * p0); nb = C(beta, nu) / (2 * p1);
    res.paso(`rc = (ν−2)/2 → ${rcn}; ν = 2rc + 2 = ${nu}. n = máx(χ²(1−α; ν)/(2p0), χ²(β; ν)/(2p1)) = máx(${fmt(na)}, ${fmt(nb)}).`);
  }
  const n = arriba(Math.max(na, nb));
  const rc = rc_exacto(n, p0, alpha, caso);
  res.paso(`n = ${n}. Valor crítico para ese n: rc = ${rc} (RD: rechazar H0 si r ${caso === "I" ? "≥" : "≤"} ${rc}).`);
  _comprobar_plan(res, n, rc, p0, p1, alpha, beta, caso);
  res.valores = { nu_garcia: v, rc, n };
  return res;
}

/** Para un plan (n, rc) de caso I: AQL con Gb(rc/n;p0) = α y LTPD con Fb(rc−1/n;p1) = β. */
export function aql_ltpd(n, rc, alpha = null, beta = null, p0 = null, p1 = null) {
  const nada = (x) => x === null || x === undefined;
  if (nada(alpha) && nada(p0) && nada(beta) && nada(p1)) throw ValueError("Cargá α o el AQL (p0), y/o β o el LTPD (p1).");
  for (const [nom, x] of [["α", alpha], ["β", beta], ["AQL (p0)", p0], ["LTPD (p1)", p1]]) {
    if (!nada(x) && !(0 < x && x < 1)) throw ValueError(`${nom} = ${fmt(x)} tiene que estar entre 0 y 1 (ej. 0,05).`);
  }
  const res = new Resultado("AQL y LTPD de un plan");
  _datos(res, `n = ${n}`, `rc = ${rc}`, !nada(alpha) ? `α = ${fmt(alpha)}` : "",
    !nada(beta) ? `β = ${fmt(beta)}` : "", !nada(p0) ? `AQL = p0 = ${fmt(p0)}` : "",
    !nada(p1) ? `LTPD = p1 = ${fmt(p1)}` : "");
  res.paso(`Plan de caso I: se revisan ${n} unidades y se rechaza el lote si r ≥ ${rc} (se acepta si r ≤ ${rc - 1}).`);
  res.valores = {};
  const interp = [];
  if (!nada(p0)) {
    alpha = Gb(rc, n, p0);
    res.paso(`Riesgo del proveedor (α): probabilidad de rechazar un lote bueno, con p = AQL = ${fmt(p0)} → ` +
      `α = P(r ≥ ${rc}) = Gb(${rc}/${n}; ${fmt(p0)}) = ${fmt(alpha)}.`);
    Object.assign(res.valores, { AQL: p0, alfa: alpha });
  } else if (!nada(alpha)) {
    p0 = resolver_p((p) => Gb(rc, n, p), alpha);
    res.paso(`AQL (p0): el p con el que el plan rechaza con probabilidad α → Gb(${rc}/${n}; p0) = ${fmt(alpha)} → AQL = ${fmt(p0)}.`);
    res.valores.AQL = p0;
  }
  if (!nada(p0)) {
    interp.push(`un lote con ${fmt(p0 * 100, 2)} % defectuoso se rechaza por error con probabilidad ${fmt(alpha)} ` +
      "(riesgo del proveedor)");
  }
  if (!nada(p1)) {
    beta = Fb(rc - 1, n, p1);
    res.paso(`Riesgo del consumidor (β): probabilidad de aceptar un lote malo, con p = LTPD = ${fmt(p1)} → ` +
      `β = P(r ≤ ${rc - 1}) = Fb(${rc - 1}/${n}; ${fmt(p1)}) = ${fmt(beta)}.`);
    Object.assign(res.valores, { LTPD: p1, beta });
  } else if (!nada(beta)) {
    p1 = resolver_p((p) => Fb(rc - 1, n, p), beta);
    res.paso(`LTPD (p1): el p con el que el plan acepta con probabilidad β → Fb(${rc - 1}/${n}; p1) = ${fmt(beta)} → LTPD = ${fmt(p1)}.`);
    res.valores.LTPD = p1;
  }
  if (!nada(p1)) {
    interp.push(`un lote con ${fmt(p1 * 100, 2)} % defectuoso se acepta por error con probabilidad ${fmt(beta)} ` +
      "(riesgo del consumidor)");
  }
  res.paso("Se interpreta: " + interp.join("; ") + ".");
  return res;
}

/** n para que la relación entre límites del intervalo de p sea R = B/A (guía III-15 d). */
export function n_relacion(R, conf = 0.95, p_hat = 0.5, metodo = "normal") {
  const a = alfa_de_conf(conf);
  const res = new Resultado("Tamaño de muestra por relación entre límites (Bernoulli)");
  _datos(res, `R = ${fmt(R)} (relación B/A entre los límites del intervalo para p)`, `1 − α = ${nc(a)} → α = ${fmt(a)}`,
    `p̂ = ${fmt(p_hat)}`);
  let n;
  if (metodo === "normal") {
    const z = Z(1 - a / 2);
    const bruto = ((R + 1) * Z(1 - a / 2) / (R - 1)) ** 2 * (1 / p_hat - 1) + 1;
    n = arriba(bruto);
    res.paso("Con la aproximación Normal: n = [(R + 1)·Z(1−α/2)/(R − 1)]²·(1/p̂ − 1) + 1.");
    res.paso(`Cuantil: Z(1−α/2) = Z(${fmt(1 - a / 2, 3)}) = ${fmt(z)}.`);
    res.paso(`n = [(${fmt(R)} + 1)·${fmt(z)}/(${fmt(R)} − 1)]²·(1/${fmt(p_hat)} − 1) + 1 = ` +
      `${fmt((R + 1) * z / (R - 1))}²·${fmt(1 / p_hat - 1)} + 1 = ${fmt(bruto)} → n siempre se redondea hacia arriba: ${n}.`);
    const rel = (k) => {
      const e = z * Math.sqrt(p_hat * (1 - p_hat) / (k - 1));
      const v = p_hat > e ? (p_hat + e) / (p_hat - e) : Infinity;
      return [v, `e = Z(1−α/2)·√(p̂(1−p̂)/(n−1)) = ${fmt(e)} y B/A = (p̂ + e)/(p̂ − e) = ` +
        `(${fmt(p_hat)} + ${fmt(e)})/(${fmt(p_hat)} − ${fmt(e)})`];
    };
    comprobar_n(res, n, rel, R, "B/A");
  } else if (p_hat < 0.5) {
    let r = 1;
    while (C(1 - a / 2, 2 * r + 2) / C(a / 2, 2 * r) > R) r += 1;
    n = arriba(r / p_hat);
    res.paso(`Poisson: menor r con χ²(1−α/2; 2r+2)/χ²(α/2; 2r) ≤ R → r = ${r}; n = r/p̂ → ${n}.`);
    const rel = (k) => {
      const c1 = C(1 - a / 2, 2 * k + 2), c2 = C(a / 2, 2 * k);
      return [c1 / c2, `B/A = χ²(1−α/2; ${2 * k + 2})/χ²(α/2; ${2 * k}) = ${fmt(c1)}/${fmt(c2)}`];
    };
    comprobar_n(res, r, rel, R, "B/A", "r", 1);
  } else {
    const q = 1 - p_hat;
    const f = (n) => (2 * n - C(a / 2, 2 * n * q)) / (2 * n - C(1 - a / 2, 2 * n * q + 2));
    let lo = 2;
    while (!(2 * lo - C(1 - a / 2, 2 * lo * q + 2) > 0 && f(lo) > R)) lo += 1;
    let hi = lo * 2;
    while (f(hi) > R) { lo = hi; hi = hi * 2; }
    while (hi - lo > 1) {
      const mid = Math.floor((lo + hi) / 2);
      if (f(mid) > R) lo = mid; else hi = mid;
    }
    n = hi;
    res.paso(`Poisson con fracasos (p̂ ≥ 0,5): (2n − χ²(α/2; 2nq))/(2n − χ²(1−α/2; 2nq+2)) = R, probando n → ${n}.`);
    comprobar_n(res, n, (k) => [f(k), "B/A = (2n − χ²(α/2; 2nq))/(2n − χ²(1−α/2; 2nq+2))"], R, "B/A", "n", lo);
  }
  res.valores = { n };
  return res;
}
