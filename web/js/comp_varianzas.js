// Tema IV – Comparación de varianzas (φ² = σ1²/σ2²) o desvíos (φ = σ1/σ2) con F. (Traducción de estad/comp_varianzas.py)
import { riesgos, relacion_pedida, comprobar_n, nc, NO_RECHAZA, RECHAZA, F, FF, Resultado, T, alfa_de_conf, arriba, fmt, ValueError, pyRepr } from "./core.js";

const nada = (x) => x === null || x === undefined;

export function intervalo(S1, n1, S2, n2, conf = 0.95, sobre = "desvio") {
  const a = alfa_de_conf(conf);
  const v1 = n1 - 1, v2 = n2 - 1;
  const j2 = S1 ** 2 / S2 ** 2;
  const A = j2 / F(1 - a / 2, v1, v2);
  const B = j2 / F(a / 2, v1, v2);
  const r = new Resultado(`Intervalo para ${sobre === "desvio" ? "σ1/σ2" : "σ1²/σ2²"}`);
  r.paso(`j² = S1²/S2² = ${fmt(j2)}; ν1 = ${v1}, ν2 = ${v2}.`);
  r.paso(`A = j²/F(1−α/2; ν1; ν2) = ${fmt(j2)}/${fmt(F(1 - a / 2, v1, v2))} = ${fmt(A)}; B = j²/F(α/2; ν1; ν2) = ${fmt(j2)}/${fmt(F(a / 2, v1, v2))} = ${fmt(B)}.`);
  if (sobre === "desvio") {
    r.paso(`Para desvíos: A' = ${fmt(Math.sqrt(A))}; B' = ${fmt(Math.sqrt(B))}.`);
    r.valores = { "A'": Math.sqrt(A), "B'": Math.sqrt(B) };
    r.conclusion = `P(${fmt(Math.sqrt(A))} ≤ σ1/σ2 ≤ ${fmt(Math.sqrt(B))}) = ${nc(a)}`;
  } else {
    r.valores = { A, B };
    r.conclusion = `P(${fmt(A)} ≤ σ1²/σ2² ≤ ${fmt(B)}) = ${nc(a)}`;
  }
  return r;
}

/** caso 'I': H0 φ ≤ φ0 (rechazo si j > jc); 'II': H0 φ ≥ φ0 (rechazo si j < jc). */
export function ensayo(S1, n1, S2, n2, caso, alpha, phi0 = 1.0, sobre = "desvio", phi1 = null) {
  caso = String(caso).toUpperCase();
  if (!["I", "II", "III"].includes(caso)) throw ValueError(`caso debe ser 'I', 'II' o 'III' (se recibió ${pyRepr(caso)})`);
  const v1 = n1 - 1, v2 = n2 - 1;
  const f02 = sobre === "desvio" ? phi0 ** 2 : phi0;
  const j2 = S1 ** 2 / S2 ** 2;
  const r = new Resultado(`Ensayo de comparación de ${sobre === "desvio" ? "desvíos" : "varianzas"} (caso ${caso})`);
  r.plantear(sobre === "desvio" ? "σ1/σ2" : "σ1²/σ2²", { I: "≤", II: "≥", III: "=" }[caso], phi0,
    `α = ${fmt(alpha)}; ν1 = ${v1}; ν2 = ${v2}`);
  let rej, jc1, jc2b, p, jc2;
  if (caso === "III") {
    const p1 = alpha / 2, p2 = 1 - alpha / 2;
    jc1 = f02 * F(p1, v1, v2); jc2b = f02 * F(p2, v1, v2);
    r.critico = `jc1² = φ0²·F(${fmt(p1, 3)}; ${v1}; ${v2}) = ${fmt(jc1)}; ` +
      `jc2² = φ0²·F(${fmt(p2, 3)}; ${v1}; ${v2}) = ${fmt(jc2b)}`;
    r.cr = `Si j² < ${fmt(jc1)} o j² > ${fmt(jc2b)} → R. H0`;
    r.rd = `Si la relación S1²/S2² de las muestras queda fuera de [${fmt(jc1)}; ${fmt(jc2b)}], se rechaza H0.`;
    rej = j2 < jc1 || j2 > jc2b;
    r.paso("Caso III (bilateral): α/2 en cada cola.");
  } else {
    p = caso === "I" ? 1 - alpha : alpha;
    jc2 = f02 * F(p, v1, v2);
    r.critico = `jc² = φ0²·F(${fmt(p, 3)}; ${v1}; ${v2}) = ${fmt(f02)}·${fmt(F(p, v1, v2))} = ${fmt(jc2)}` +
      (sobre === "desvio" ? ` → jc = ${fmt(Math.sqrt(jc2))}` : "");
    r.cr = `Si j² ${caso === "I" ? ">" : "<"} ${fmt(jc2)} → R. H0`;
    r.rd = `Si la relación S1²/S2² de las muestras es ${caso === "I" ? "mayor" : "menor"} que ${fmt(jc2)}, se rechaza H0.`;
    rej = caso === "I" ? j2 > jc2 : j2 < jc2;
  }
  r.decision = rej ? RECHAZA : NO_RECHAZA;
  r.paso(`j² = S1²/S2² = ${fmt(j2)} (j = ${fmt(Math.sqrt(j2))}) → ${r.decision}.`);
  r.concluir();
  if (caso === "III") {
    r.valores = { jc1_2: jc1, jc2_2: jc2b, j: Math.sqrt(j2), j2 };
    if (!nada(phi1)) r.paso("β para el caso III no está implementado (el apunte lo calcula para casos I y II).");
    return r;
  }
  r.valores = { jc: Math.sqrt(jc2), jc2, j: Math.sqrt(j2), j2 };
  if (!nada(phi1)) {
    const f12 = sobre === "desvio" ? phi1 ** 2 : phi1;
    const x = f02 / f12 * F(p, v1, v2);
    const b = caso === "I" ? FF(x, v1, v2) : 1 - FF(x, v1, v2);
    Object.assign(r.valores, { beta: b, potencia: 1 - b });
    const uno = caso === "I" ? "" : "1 − ";
    r.paso(`β = ${uno}FF((φ0²/φ1²)·F) = ${uno}FF(${fmt(x)}) = ${fmt(b)}; potencia = ${fmt(1 - b)}.`);
  }
  return r;
}

/** Paso previo a comparar medias: H0 σ_mayor ≤ σ_menor, S mayor arriba, α = 10 %. */
export function prueba_F_previa(S1, n1, S2, n2, alpha = 0.10) {
  let Sb, nb, Ss, ns, et;
  if (S1 >= S2) { Sb = S1; nb = n1; Ss = S2; ns = n2; et = ["1", "2"]; }
  else { Sb = S2; nb = n2; Ss = S1; ns = n1; et = ["2", "1"]; }
  const j2 = Sb ** 2 / Ss ** 2;
  const Fc = F(1 - alpha, nb - 1, ns - 1);
  const r = new Resultado("Prueba F previa (igualdad de varianzas)");
  r.paso(`H0: σ${et[0]} ≤ σ${et[1]} (S mayor arriba), α = ${fmt(alpha)}.`);
  r.paso(`j² = ${fmt(Sb)}²/${fmt(Ss)}² = ${fmt(j2)}; F(1−α; ${nb - 1}; ${ns - 1}) = ${fmt(Fc)}.`);
  const rej = j2 > Fc;
  r.decision = rej ? RECHAZA : NO_RECHAZA;
  const metodo = rej ? "welch" : "amalgamado";
  r.paso(`${r.decision} → varianzas ${rej ? "distintas: Welch" : "iguales: S amalgamado"}.`);
  r.valores = { j2, F: Fc, metodo };
  return r;
}

function _iter_nu(f, inicio = 10.0) {
  let v = inicio;
  for (let i = 0; i < 500; i++) {
    const nv = f(v);
    if (Math.abs(nv - v) < 1e-9) break;
    v = nv;
  }
  return v;
}

/** n igual en ambas poblaciones para α y β (iterando con t). */
export function n_alfa_beta(phi0, phi1, alpha, beta, sobre = "desvio", n_actual = 0) {
  const aviso = riesgos(alpha, beta);
  const f02 = sobre === "desvio" ? phi0 ** 2 : phi0;
  const f12 = sobre === "desvio" ? phi1 ** 2 : phi1;
  const R = f12 > f02 ? f12 / f02 : f02 / f12;
  const rr = Math.sqrt(R);
  const v = _iter_nu((v) => 4 * rr * (T(1 - alpha, v) + T(1 - beta, v) * rr) * (T(1 - alpha, v) * rr + T(1 - beta, v)) / (R - 1) ** 2);
  const n = arriba(v + 1);
  const r = new Resultado("Tamaño de muestra para α y β (comparación de varianzas)");
  if (aviso) r.paso(aviso);
  r.paso(`R = ${fmt(R)} (> 1). ν = 4√R(t(1−α;ν) + t(1−β;ν)√R)(t(1−α;ν)√R + t(1−β;ν))/(R−1)², iterando → ν = ${fmt(v)}.`);
  r.paso(`n = ν + 1 → ${n} en cada población.`);
  const bet = (k) => {
    const nu = k - 1;
    const f = F(1 - alpha, nu, nu);
    const b = FF(f / R, nu, nu);
    return [b, `β = FF(F(1−α; ${nu}; ${nu})/R; ${nu}; ${nu}) = FF(${fmt(f)}/${fmt(R)}) = FF(${fmt(f / R)})`];
  };
  comprobar_n(r, n, bet, beta, "β");
  r.valores = { nu: v, n };
  if (n_actual) r.valores.adicionales = n - n_actual;
  return r;
}

/** n igual en ambas para que el intervalo tenga relación B/A = R (R de desvíos si sobre='desvio'). */
export function n_relacion(R = null, conf = 0.95, sobre = "desvio", n_actual = 0, A = null, B = null, reduccion = null) {
  let txt_R;
  [R, txt_R] = relacion_pedida(R, A, B, reduccion, sobre === "desvio" ? "φ" : "φ²", sobre === "desvio");
  const a = alfa_de_conf(conf);
  const Rv = sobre === "desvio" ? R ** 2 : R;
  const rr = Math.sqrt(Rv);
  const v = _iter_nu((v) => 4 * T(1 - a / 2, v) ** 2 * rr / (rr - 1) ** 2);
  const n = arriba(v + 1);
  const r = new Resultado("Tamaño de muestra por relación entre límites (comparación de varianzas)");
  if (txt_R) r.paso(txt_R);
  r.paso(`R = ${fmt(Rv)} (para φ²). ν = 4t²(1−α/2; ν)√R/(√R − 1)², iterando → ${fmt(v)}; n = ${n}.`);
  const rel = (k) => {
    const nu = k - 1;
    const f1 = F(1 - a / 2, nu, nu), f2 = F(a / 2, nu, nu);
    return [f1 / f2, `B/A (para φ²) = F(1−α/2; ${nu}; ${nu})/F(α/2; ${nu}; ${nu}) = ${fmt(f1)}/${fmt(f2)}`];
  };
  comprobar_n(r, n, rel, Rv, "B/A");
  r.valores = { nu: v, n };
  if (n_actual) r.valores.adicionales = n - n_actual;
  return r;
}
