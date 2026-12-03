// Tema III – Inferencia en los procesos de Bernoulli. (Traducción de estad/bernoulli.py)
// Regla del apunte: estimación y ensayo con la Binomial EXACTA; las aproximaciones (Normal y Poisson)
// solo para calcular tamaños de muestra.
import { nc, NO_RECHAZA, RECHAZA, C, F, Fb, Gb, Resultado, Z, alfa_de_conf, arriba, fmt, garcia, resolver_p,
  texto_criterio, ValueError, pyRepr, pyRound, tablas_binom } from "./core.js";

const nada = (x) => x === null || x === undefined;

/** IC exacto para p. */
export function intervalo(r, n, conf = 0.95, unilateral = null, r0_alfa = "apunte") {
  const a = alfa_de_conf(conf);
  const res = new Resultado("Intervalo de confianza exacto para p");
  if (![null, undefined, "", "superior", "inferior"].includes(unilateral)) {
    throw ValueError(`unilateral debe ser 'superior' o 'inferior' (se recibió ${pyRepr(unilateral)})`);
  }
  if (unilateral === "inferior") {
    const A = r > 0 ? resolver_p((p) => Gb(r, n, p), a) : 0.0;
    res.paso(`Un solo límite: Gb(${r}/${n}; A) = ${fmt(a)} → A = ${fmt(A)}.`);
    if (0 < r && r < n) {
      const fa = F(1 - a, 2 * n - 2 * r + 2, 2 * r);
      res.paso(`Verificación con F: A = 1/(1 + (n−r+1)/r·F(1−α)) = 1/(1 + ${n - r + 1}/${r}·${fmt(fa)}) = ` +
        `${fmt(1 / (1 + (n - r + 1) / r * fa))}.`);
    }
    res.valores = { A };
    res.conclusion = `P(p ≥ ${fmt(A)}) = ${nc(a)}`;
    return res;
  }
  if (unilateral === "superior") {
    const B = resolver_p((p) => Fb(r, n, p), a);
    res.paso(`Un solo límite: Fb(${r}/${n}; B) = ${fmt(a)} → B = ${fmt(B)}.`);
    res.valores = { B };
    res.conclusion = `P(p ≤ ${fmt(B)}) = ${nc(a)}`;
    return res;
  }
  let A, objetivo;
  if (r === 0) {
    A = 0.0;
    objetivo = r0_alfa === "apunte" ? a : a / 2;
    res.paso(`r = 0 → A = 0 y Fb(0/${n}; B) = ${fmt(objetivo)} (${r0_alfa === "apunte" ? "α, según apunte" : "α/2, como en la guía"}).`);
  } else {
    A = resolver_p((p) => Gb(r, n, p), a / 2);
    objetivo = a / 2;
    res.paso(`Gb(${r}/${n}; A) = α/2 = ${fmt(a / 2)} → A = ${fmt(A)}.`);
  }
  const B = resolver_p((p) => Fb(r, n, p), objetivo);
  res.paso(`Fb(${r}/${n}; B) = ${fmt(objetivo)} → B = ${fmt(B)}.`);
  if (r > 0 && r < n) {
    const fa = F(1 - a / 2, 2 * n - 2 * r + 2, 2 * r);
    const fb = F(1 - a / 2, 2 * r + 2, 2 * n - 2 * r);
    res.paso(`Verificación con F: A = 1/(1 + (n−r+1)/r·${fmt(fa)}) = ${fmt(1 / (1 + (n - r + 1) / r * fa))}; ` +
      `B = 1/(1 + (n−r)/((r+1)·${fmt(fb)})) = ${fmt(1 / (1 + (n - r) / ((r + 1) * fb)))}.`);
  }
  res.valores = { A, B, p_hat: r / n };
  res.conclusion = `P(${fmt(A)} ≤ p ≤ ${fmt(B)}) = ${nc(a)}`;
  return res;
}

/** Normal, Poisson o criterio de Mermoz. */
export function elegir_aproximacion(n, p) {
  const res = new Resultado("Elección de la aproximación");
  const normal = n * p > 10 && n * (1 - p) > 10;
  const poisson = p <= 0.005;
  res.paso(`np = ${fmt(n * p)}; n(1−p) = ${fmt(n * (1 - p))}; p = ${fmt(p)}.`);
  let elec;
  if (normal !== poisson) {
    elec = normal ? "Normal" : "Poisson";
    res.paso(`Se cumple solo la condición de ${elec}.`);
  } else {
    const n0 = p <= 0.5 ? 0.23 * (1 - p) ** 2 / p ** 3 : 0.23 * p ** 2 / (1 - p) ** 3;
    elec = n > n0 ? "Normal" : "Poisson";
    res.paso(`Se cumplen ambas o ninguna → Mermoz: n0 = ${fmt(n0)}; n ${n > n0 ? ">" : "<"} n0 → ${elec}.`);
    res.valores.n0 = n0;
  }
  res.valores.aproximacion = elec;
  return res;
}

/** n para estimar p con error e (aproximación Normal con n − 1): n = (Z/e)²·p̂(1−p̂) + 1. */
export function n_estimar(e, conf = 0.95, p_hat = 0.5, n_actual = 0) {
  const a = alfa_de_conf(conf);
  const bruto = (Z(1 - a / 2) / e) ** 2 * p_hat * (1 - p_hat) + 1;
  const n = arriba(bruto);
  const res = new Resultado("Tamaño de muestra para estimar p (aproximación Normal)");
  res.paso(`n = (Z(1−α/2)/e)²·p̂(1−p̂) + 1 = (${fmt(Z(1 - a / 2))}/${fmt(e)})²·${fmt(p_hat * (1 - p_hat))} + 1 = ${fmt(bruto)} → ${n}.`);
  res.valores = { n };
  if (n_actual) res.valores.adicionales = n - n_actual;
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
  res.paso("Caso III (bilateral): α/2 en cada cola.");
  const a1 = rc1 >= 0 ? Fb(rc1, n, p0) : 0.0;
  const a2 = Gb(rc2, n, p0);
  res.critico = `Fb(rc1/${n}; ${fmt(p0)}) ≤ α/2 → rc1 = ${rc1} (Fb = ${fmt(a1)}); ` +
    `Gb(rc2/${n}; ${fmt(p0)}) ≤ α/2 → rc2 = ${rc2} (Gb = ${fmt(a2)})`;
  res.cr = `Si r ≤ ${rc1} o r ≥ ${rc2} → R. H0`;
  res.rd = `Si en una muestra de ${n} hay ${rc1} éxitos o menos, o ${rc2} o más, se rechaza H0.`;
  res.valores = { rc1, rc2, alfa_real: a1 + a2 };
  if (!nada(r)) {
    res.decision = (r <= rc1 || r >= rc2) ? RECHAZA : NO_RECHAZA;
    res.paso(`Muestra: r = ${r} (p̂ = ${fmt(r / n)}) → ${res.decision}.`);
    res.concluir();
  }
  if (!nada(p1)) {
    const b = Fb(rc2 - 1, n, p1) - (rc1 >= 0 ? Fb(rc1, n, p1) : 0.0);
    Object.assign(res.valores, { beta: b, potencia: 1 - b });
    res.paso(`β = Fb(${rc2 - 1}/${n}; ${fmt(p1)}) − Fb(${rc1}/${n}; ${fmt(p1)}) = ${fmt(b)}; potencia = ${fmt(1 - b)}.`);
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
  let ar;
  if (caso === "I") {
    ar = Gb(rc, n, p0);
    res.critico = `Gb(rc/${n}; ${fmt(p0)}) ≤ α: Gb(${rc - 1}/${n}; ${fmt(p0)}) = ${fmt(Gb(rc - 1, n, p0))}; ` +
      `Gb(${rc}/${n}; ${fmt(p0)}) = ${fmt(ar)} → rc = ${rc}`;
    res.cr = `Si r ≥ ${rc} → R. H0`;
    res.rd = `Si en una muestra de ${n} hay ${rc} éxitos o más, se rechaza H0.`;
  } else {
    ar = Fb(rc, n, p0);
    res.critico = `Fb(rc/${n}; ${fmt(p0)}) ≤ α: Fb(${rc}/${n}; ${fmt(p0)}) = ${fmt(ar)}; ` +
      `Fb(${rc + 1}/${n}; ${fmt(p0)}) = ${fmt(Fb(rc + 1, n, p0))} → rc = ${rc}`;
    res.cr = `Si r ≤ ${rc} → R. H0`;
    res.rd = `Si en una muestra de ${n} hay ${rc} éxitos o menos, se rechaza H0.`;
  }
  res.valores = { rc, alfa_real: ar };
  if (!nada(r)) {
    const rej = caso === "I" ? r >= rc : r <= rc;
    res.decision = rej ? RECHAZA : NO_RECHAZA;
    res.paso(`Muestra: r = ${r} (p̂ = ${fmt(r / n)}) → ${res.decision}.`);
    res.concluir();
  }
  if (!nada(p1)) {
    const b = caso === "I" ? Fb(rc - 1, n, p1) : Gb(rc + 1, n, p1);
    Object.assign(res.valores, { beta: b, potencia: 1 - b });
    res.paso(`β = ${caso === "I" ? "Fb(" + (rc - 1) : "Gb(" + (rc + 1)}/${n}; ${fmt(p1)}) = ${fmt(b)}; potencia = ${fmt(1 - b)}.`);
  }
  return res;
}

export function alfa_posteriori(p0, n, r, caso) {
  const uno = String(caso).toUpperCase() === "I";
  const a = uno ? Gb(r, n, p0) : Fb(r, n, p0);
  const res = new Resultado("Riesgo a posteriori α*");
  res.valores = { "alfa*": a };
  res.paso(`α* = ${uno ? "Gb" : "Fb"}(${r}/${n}; ${fmt(p0)}) = ${fmt(a)}.`);
  return res;
}

function _cumple(n, rc, p0, p1, alpha, beta, caso) {
  if (caso === "I") return Gb(rc, n, p0) <= alpha && Fb(rc - 1, n, p1) <= beta;
  return Fb(rc, n, p0) <= alpha && Gb(rc + 1, n, p1) <= beta;
}

/** Plan (n, rc) exacto que cumple α real ≤ α y β real ≤ β. */
export function plan_exacto(p0, p1, alpha, beta, criterio = "guia", n_desde = 1, n_hasta = null) {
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
  if (caso === "I") {
    a = Gb(rc, n, p0); b = Fb(rc - 1, n, p1);
    res.paso(`Se buscan n y rc con Gb(rc/n; ${fmt(p0)}) ≤ ${fmt(alpha)} y Fb(rc−1/n; ${fmt(p1)}) ≤ ${fmt(beta)}.`);
  } else {
    a = Fb(rc, n, p0); b = Gb(rc + 1, n, p1);
    res.paso(`Se buscan n y rc con Fb(rc/n; ${fmt(p0)}) ≤ ${fmt(alpha)} y Gb(rc+1/n; ${fmt(p1)}) ≤ ${fmt(beta)}.`);
  }
  res.paso(`Primer n que cumple: n = ${n_min}, rc = ${rc_min}.`);
  if (criterio === "guia") {
    res.paso(`Solución óptima (α y β reales más próximos a los pedidos): n = ${n}, rc = ${rc} (α real = ${fmt(a)}, β real = ${fmt(b)}).`);
  }
  res.paso(`RD: revisar ${n} unidades; rechazar H0 si r ${caso === "I" ? "≥" : "≤"} ${rc}.`);
  res.valores = { n, rc, alfa_real: a, beta_real: b, n_minimo: n_min, rc_minimo: rc_min };
  return res;
}

/** n por aproximación Normal; luego rc exacto con ese n. */
export function n_normal(p0, p1, alpha, beta) {
  const caso = p1 > p0 ? "I" : "II";
  const bruto = ((Z(1 - alpha) * Math.sqrt(p0 * (1 - p0)) + Z(1 - beta) * Math.sqrt(p1 * (1 - p1))) / (p1 - p0)) ** 2;
  const n = arriba(bruto);
  const rc = rc_exacto(n, p0, alpha, caso);
  const res = new Resultado("Plan por aproximación Normal");
  res.paso(`n = [(Z(1−α)√(p0q0) + Z(1−β)√(p1q1))/(p1 − p0)]² = ${fmt(bruto)} → ${n}.`);
  res.paso(`rc exacto con n = ${n}: ${rc}.`);
  const b = caso === "I" ? Fb(rc - 1, n, p1) : Gb(rc + 1, n, p1);
  res.valores = { n, rc, beta_real: b };
  return res;
}

/** n por aproximación de Poisson con la ecuación de García (apunte, Ensayos de Hipótesis, pp. 46‑47). */
export function n_poisson(p0, p1, alpha, beta, variante = "libro", redondeo_rc = "libro") {
  const caso = p1 > p0 ? "I" : "II";
  const R = caso === "I" ? p1 / p0 : p0 / p1;
  if (variante === "libro") variante = caso === "I" ? "poisson" : "varianza";
  const [aa, v] = garcia(R, Z(1 - alpha), Z(1 - beta), variante);
  let rd;
  if (redondeo_rc === "libro") rd = caso === "I" ? Math.floor : Math.ceil;
  else rd = redondeo_rc === "arriba" ? Math.ceil : (redondeo_rc === "abajo" ? Math.floor : (x) => pyRound(x));
  const res = new Resultado(`Plan por aproximación de Poisson (caso ${caso})`);
  const formula = variante === "poisson" ? "(Z(1−β) + Z(1−α)·∛R)" : "(Z(1−α) + Z(1−β)·∛R)";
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
  res.valores = { nu_garcia: v, rc, n };
  return res;
}

/** Para un plan (n, rc) de caso I: AQL con Gb(rc/n;p0) = α y LTPD con Fb(rc−1/n;p1) = β. */
export function aql_ltpd(n, rc, alpha, beta) {
  const p0 = resolver_p((p) => Gb(rc, n, p), alpha);
  const p1 = resolver_p((p) => Fb(rc - 1, n, p), beta);
  const res = new Resultado("AQL y LTPD de un plan");
  res.paso(`Gb(${rc}/${n}; p0) = ${fmt(alpha)} → AQL = ${fmt(p0)}.`);
  res.paso(`Fb(${rc - 1}/${n}; p1) = ${fmt(beta)} → LTPD = ${fmt(p1)}.`);
  res.valores = { AQL: p0, LTPD: p1 };
  return res;
}

/** n para que la relación entre límites del intervalo de p sea R = B/A (guía III-15 d). */
export function n_relacion(R, conf = 0.95, p_hat = 0.5, metodo = "normal") {
  const a = alfa_de_conf(conf);
  const res = new Resultado("Tamaño de muestra por relación entre límites (Bernoulli)");
  let n;
  if (metodo === "normal") {
    const bruto = ((R + 1) * Z(1 - a / 2) / (R - 1)) ** 2 * (1 / p_hat - 1) + 1;
    n = arriba(bruto);
    res.paso(`n = [(R + 1)·Z(1−α/2)/(R − 1)]²·(1/p̂ − 1) + 1 = ${fmt(bruto)} → ${n}.`);
  } else if (p_hat < 0.5) {
    let r = 1;
    while (C(1 - a / 2, 2 * r + 2) / C(a / 2, 2 * r) > R) r += 1;
    n = arriba(r / p_hat);
    res.paso(`Poisson: menor r con χ²(1−α/2; 2r+2)/χ²(α/2; 2r) ≤ R → r = ${r}; n = r/p̂ → ${n}.`);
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
  }
  res.valores = { n };
  return res;
}
