// Tema II – Inferencia sobre la varianza σ² o el desvío σ (Chi-Cuadrado). (Traducción de estad/varianza.py)
import { riesgos, relacion_pedida, comprobar_n, de_datos, nc, NO_RECHAZA, RECHAZA, C, Fchi, Resultado, Z, alfa_de_conf, arriba, fmt, garcia, texto_criterio, nota_chi,
  ValueError, pyRepr } from "./core.js";

const nada = (x) => x === null || x === undefined;

function _datos(r, ...pares) { r.paso("Datos: " + pares.filter((t) => t).join("; ") + "."); }
function _nota(r, p, v) { const t = nota_chi(p, v); if (t) r.paso(t); }
function _pct(a) { return fmt((1 - a) * 100, 2); }

/** IC para σ² (sobre='varianza') o σ (sobre='desvio'). unilateral='superior' da el máximo. */
export function intervalo(n = null, S = null, conf = 0.95, sobre = "desvio", unilateral = null, datos = null) {
  const a = alfa_de_conf(conf);
  const par = sobre === "desvio" ? "σ" : "σ²";
  const r = new Resultado(`Intervalo de confianza para ${par}`);
  [, n, S] = de_datos(r, datos, null, n, S);
  if (nada(n) || nada(S)) throw ValueError("Falta n y S: cargalos o cargá los datos de la muestra (se calculan solos).");
  const v = n - 1;
  _datos(r, `n = ${n}`, `S = ${fmt(S)}`, `1 − α = ${nc(a)} → α = ${fmt(a)}`, `se pide el intervalo para ${par}`);
  r.paso(`Para la varianza se usa la Chi-Cuadrado: (n−1)S²/σ² ~ χ² con ν = n − 1 = ${v} grados de libertad.`);
  r.paso(`S² = ${fmt(S)}² = ${fmt(S * S)}; (n−1)S² = ${v}·${fmt(S * S)} = ${fmt(v * S * S)}.`);
  if (![null, undefined, "", "superior", "inferior"].includes(unilateral)) {
    throw ValueError(`unilateral debe ser 'superior' o 'inferior' (se recibió ${pyRepr(unilateral)})`);
  }
  if (unilateral === "inferior") {
    const q = C(1 - a, v);
    const A = v * S * S / q;
    r.paso(`Se pide solo el mínimo → un solo límite, todo α en una cola. Cuantil: χ²(1−α; ν) = ` +
      `χ²(${fmt(1 - a, 3)}; ${v}) = ${fmt(q)}.`);
    _nota(r, 1 - a, v);
    r.paso(`A = (n−1)S²/χ²(1−α; ν) = ${fmt(v * S * S)}/${fmt(q)} = ${fmt(A)}.`);
    r.valores = { A: sobre === "desvio" ? Math.sqrt(A) : A };
    if (sobre === "desvio") r.paso(`Para σ se saca la raíz: √A = √${fmt(A)} = ${fmt(Math.sqrt(A))}.`);
    r.conclusion = `P(${par} ≥ ${fmt(r.valores.A)}) = ${nc(a)}`;
    r.paso(`Se interpreta: con ${_pct(a)} % de confianza, ${par} es como mínimo ${fmt(r.valores.A)}.`);
    return r;
  }
  if (unilateral === "superior") {
    const q = C(a, v);
    const B = v * S * S / q;
    r.paso(`Se pide solo el máximo → un solo límite, todo α en una cola. Cuantil: χ²(α; ν) = ` +
      `χ²(${fmt(a, 3)}; ${v}) = ${fmt(q)}.`);
    _nota(r, a, v);
    r.paso(`B = (n−1)S²/χ²(α; ν) = ${fmt(v * S * S)}/${fmt(q)} = ${fmt(B)}.`);
    r.valores = { B: sobre === "desvio" ? Math.sqrt(B) : B };
    if (sobre === "desvio") r.paso(`Para σ se saca la raíz: √B = √${fmt(B)} = ${fmt(Math.sqrt(B))}.`);
    r.conclusion = `P(${par} ≤ ${fmt(r.valores.B)}) = ${nc(a)}`;
    r.paso(`Se interpreta: con ${_pct(a)} % de confianza, ${par} es como máximo ${fmt(r.valores.B)}.`);
  } else {
    const q1 = C(a / 2, v), q2 = C(1 - a / 2, v);
    const A = v * S * S / q2;
    const B = v * S * S / q1;
    r.paso(`Intervalo bilateral: α/2 = ${fmt(a / 2)} en cada cola → cuantiles χ²(α/2; ν) = χ²(${fmt(a / 2, 3)}; ${v}) = ` +
      `${fmt(q1)} y χ²(1−α/2; ν) = χ²(${fmt(1 - a / 2, 3)}; ${v}) = ${fmt(q2)}.`);
    _nota(r, a / 2, v);
    _nota(r, 1 - a / 2, v);
    r.paso(`A = (n−1)S²/χ²(1−α/2; ν) = ${fmt(v * S * S)}/${fmt(q2)} = ${fmt(A)} ` +
      `(el cuantil más grande da el límite inferior).`);
    r.paso(`B = (n−1)S²/χ²(α/2; ν) = ${fmt(v * S * S)}/${fmt(q1)} = ${fmt(B)}.`);
    if (sobre === "desvio") {
      r.paso(`Para σ se saca la raíz de cada límite: A' = √A = √${fmt(A)} = ${fmt(Math.sqrt(A))}; ` +
        `B' = √B = √${fmt(B)} = ${fmt(Math.sqrt(B))}.`);
      r.valores = { "A'": Math.sqrt(A), "B'": Math.sqrt(B) };
      r.conclusion = `P(${fmt(Math.sqrt(A))} ≤ σ ≤ ${fmt(Math.sqrt(B))}) = ${nc(a)}`;
      r.paso(`Se interpreta: con ${_pct(a)} % de confianza, el desvío de la población está entre ` +
        `${fmt(Math.sqrt(A))} y ${fmt(Math.sqrt(B))}.`);
    } else {
      r.valores = { A, B };
      r.conclusion = `P(${fmt(A)} ≤ σ² ≤ ${fmt(B)}) = ${nc(a)}`;
      r.paso(`Se interpreta: con ${_pct(a)} % de confianza, la varianza de la población está entre ${fmt(A)} y ${fmt(B)}.`);
    }
  }
  return r;
}

/** n para que B/A = R. Si sobre='desvio', R es la relación entre los límites de σ (se eleva al cuadrado). */
export function n_relacion(R = null, conf = 0.95, sobre = "desvio", n_actual = 0, A = null, B = null, reduccion = null) {
  let txt_R;
  [R, txt_R] = relacion_pedida(R, A, B, reduccion, sobre === "desvio" ? "σ" : "σ²", sobre === "desvio");
  const a = alfa_de_conf(conf);
  const Rv = sobre === "desvio" ? R * R : R;
  const z = Z(1 - a / 2);
  const [aa, v] = garcia(Rv, z);
  const n = arriba(v + 1);
  const c = Rv ** (1 / 3);
  const r = new Resultado("Tamaño de muestra por relación entre límites (García)");
  _datos(r, `R = ${fmt(R)} (relación B/A entre los límites de ${sobre === "desvio" ? "σ" : "σ²"})`,
    `1 − α = ${nc(a)} → α = ${fmt(a)}`, n_actual ? `ya se tienen ${n_actual}` : "");
  if (txt_R) r.paso(txt_R);
  r.paso("En el intervalo para σ², B/A = χ²(1−α/2; ν)/χ²(α/2; ν): se busca el ν que da esa relación " +
    "con la ecuación de García.");
  if (sobre === "desvio") r.paso(`R' = ${fmt(R)} es para σ → para σ² se eleva al cuadrado: R = R'² = ${fmt(R)}² = ${fmt(Rv)}.`);
  r.paso(`Cuantil: Z(1−α/2) = Z(${fmt(1 - a / 2, 3)}) = ${fmt(z)}; ∛R = ∛${fmt(Rv)} = ${fmt(c)}.`);
  r.paso(`a = Z(1−α/2)(∛R + 1)/(2(∛R − 1)) = ${fmt(z)}·(${fmt(c)} + 1)/(2·(${fmt(c)} − 1)) = ${fmt(aa)}.`);
  r.paso(`ν = (2/9)(a + √(a²+1))² = (2/9)(${fmt(aa)} + ${fmt(Math.sqrt(aa * aa + 1))})² = ${fmt(v)}.`);
  r.paso(`n = ν + 1 = ${fmt(v + 1)} → n siempre se redondea hacia arriba: ${n}.`);
  const rel = (k) => {
    const c1 = C(1 - a / 2, k - 1), c2 = C(a / 2, k - 1);
    return [c1 / c2, `B/A${sobre === "desvio" ? " (para σ²)" : ""} = χ²(1−α/2; ${k - 1})/χ²(α/2; ${k - 1}) = ` +
      `${fmt(c1)}/${fmt(c2)}`];
  };
  comprobar_n(r, n, rel, Rv, "B/A");
  r.valores = { nu: v, n };
  if (n_actual) {
    r.valores.adicionales = n - n_actual;
    r.paso(`Adicionales: ${n} − ${n_actual} = ${n - n_actual}.`);
  }
  return r;
}

function _texto_caso(caso, alpha) {
  if (caso === "I") return `Caso I (H0 con ≤): se rechaza H0 si S² sale bastante mayor que σ0² → zona de rechazo en la ` +
    `cola derecha, con todo α = ${fmt(alpha)} en esa cola.`;
  if (caso === "II") return `Caso II (H0 con ≥): se rechaza H0 si S² sale bastante menor que σ0² → zona de rechazo en la ` +
    `cola izquierda, con todo α = ${fmt(alpha)} en esa cola.`;
  return `Caso III (H0 con =): se rechaza H0 si S² se aleja de σ0² hacia cualquier lado → α/2 = ${fmt(alpha / 2)} en cada cola.`;
}

/** Ensayo a priori sobre σ. caso 'I': H0 σ ≤ σ0 (rechazo si S > Sc); 'II': H0 σ ≥ σ0 (rechazo si S < Sc). */
export function ensayo(sigma0, caso, alpha, n = null, S = null, sigma1 = null, criterio = null, datos = null) {
  caso = String(caso).toUpperCase();
  if (!["I", "II", "III"].includes(caso)) throw ValueError(`caso debe ser 'I', 'II' o 'III' (se recibió ${pyRepr(caso)})`);
  const r = new Resultado(`Ensayo de hipótesis para σ (caso ${caso})`);
  if (criterio) r.paso(texto_criterio(criterio));
  [, n, S] = de_datos(r, datos, null, n, S);
  if (nada(n)) throw ValueError("Falta n: cargalo o cargá los datos de la muestra (n y S se calculan solos).");
  const v = n - 1;
  const s0 = sigma0 ** 2;
  _datos(r, `σ0 = ${fmt(sigma0)} → σ0² = ${fmt(s0)}`, `n = ${n}`, `α = ${fmt(alpha)}`,
    !nada(S) ? `S = ${fmt(S)} → S² = ${fmt(S * S)}` : "", !nada(sigma1) ? `σ1 = ${fmt(sigma1)}` : "");
  r.paso(_texto_caso(caso, alpha));
  r.paso(`Si H0 es cierta con σ = σ0: (n−1)S²/σ0² ~ χ² con ν = n − 1 = ${v} → el valor crítico de S² sale de ` +
    `Sc² = σ0²·χ²/(n−1).`);
  if (caso === "III") {
    const c1 = C(alpha / 2, v), c2 = C(1 - alpha / 2, v);
    const S1c2 = c1 * s0 / v, S2c2 = c2 * s0 / v;
    r.plantear("σ²", "=", s0, `α = ${fmt(alpha)}; n = ${n}; ν = ${v}`);
    r.paso(`Cuantiles: χ²(${fmt(alpha / 2, 3)}; ${v}) = ${fmt(c1)}; χ²(${fmt(1 - alpha / 2, 3)}; ${v}) = ${fmt(c2)}.`);
    _nota(r, alpha / 2, v);
    _nota(r, 1 - alpha / 2, v);
    r.paso(`S1c² = ${fmt(s0)}·${fmt(c1)}/${v} = ${fmt(S1c2)}; S2c² = ${fmt(s0)}·${fmt(c2)}/${v} = ${fmt(S2c2)}.`);
    r.critico = `S1c² = σ0²·χ²(${fmt(alpha / 2, 3)}; ${v})/(n−1) = ${fmt(S1c2)}; ` +
      `S2c² = σ0²·χ²(${fmt(1 - alpha / 2, 3)}; ${v})/(n−1) = ${fmt(S2c2)}`;
    r.cr = `Si S² < ${fmt(S1c2)} o S² > ${fmt(S2c2)} → R. H0`;
    r.rd = `Si en ${n} observaciones la varianza muestral queda fuera de [${fmt(S1c2)}; ${fmt(S2c2)}], se rechaza H0.`;
    r.valores = { S1c2, S2c2 };
    if (!nada(S)) {
      const S2 = S * S;
      r.decision = (S2 < S1c2 || S2 > S2c2) ? RECHAZA : NO_RECHAZA;
      let cmp;
      if (S2 < S1c2) cmp = `S² = ${fmt(S2)} < S1c² = ${fmt(S1c2)} → cae en la zona de rechazo`;
      else if (S2 > S2c2) cmp = `S² = ${fmt(S2)} > S2c² = ${fmt(S2c2)} → cae en la zona de rechazo`;
      else cmp = `S² = ${fmt(S2)} está dentro de [${fmt(S1c2)}; ${fmt(S2c2)}] → no cae en la zona de rechazo`;
      r.paso(`Muestra: ${cmp} → ${r.decision}.`);
      r.concluir();
    }
    if (!nada(sigma1)) {
      const x1 = v * S1c2 / sigma1 ** 2, x2 = v * S2c2 / sigma1 ** 2;
      const b = Fchi(x2, v) - Fchi(x1, v);
      Object.assign(r.valores, { beta: b, potencia: 1 - b });
      r.paso(`β = probabilidad de NO rechazar H0 si en realidad σ = σ1 = ${fmt(sigma1)}: β = P(S1c² ≤ S² ≤ S2c² | σ1).`);
      r.paso(`(n−1)S1c²/σ1² = ${v}·${fmt(S1c2)}/${fmt(sigma1 ** 2)} = ${fmt(x1)}; ` +
        `(n−1)S2c²/σ1² = ${v}·${fmt(S2c2)}/${fmt(sigma1 ** 2)} = ${fmt(x2)}.`);
      r.paso(`β = Fχ²(${fmt(x2)}; ${v}) − Fχ²(${fmt(x1)}; ${v}) = ${fmt(Fchi(x2, v))} − ${fmt(Fchi(x1, v))} = ` +
        `${fmt(b)}; potencia 1 − β = ${fmt(1 - b)}.`);
    }
    return r;
  }
  const p = caso === "I" ? 1 - alpha : alpha;
  const q = C(p, v);
  const Sc2 = q * s0 / v;
  const Sc = Math.sqrt(Sc2);
  r.plantear("σ²", caso === "I" ? "≤" : "≥", s0, `α = ${fmt(alpha)}; n = ${n}; ν = ${v}`);
  r.paso(`Cuantil: χ²(${caso === "I" ? "1−α" : "α"}; ν) = χ²(${fmt(p, 3)}; ${v}) = ${fmt(q)}.`);
  _nota(r, p, v);
  r.paso(`Valor crítico: Sc² = σ0²·χ²(${fmt(p, 3)}; ${v})/(n−1) = ${fmt(s0)}·${fmt(q)}/${v} = ${fmt(Sc2)} ` +
    `→ Sc = √${fmt(Sc2)} = ${fmt(Sc)}.`);
  r.critico = `Sc² = σ0²·χ²(${fmt(p, 3)}; ${v})/(n−1) = ${fmt(s0)}·${fmt(q)}/${v} = ${fmt(Sc2)} (Sc = ${fmt(Sc)})`;
  r.cr = `Si S² ${caso === "I" ? ">" : "<"} ${fmt(Sc2)} → R. H0`;
  r.rd = `Si en ${n} observaciones la varianza muestral es ${caso === "I" ? "mayor" : "menor"} que ${fmt(Sc2)}, se rechaza H0.`;
  r.valores = { Sc, Sc2 };
  if (!nada(S)) {
    const rej = caso === "I" ? S > Sc : S < Sc;
    r.decision = rej ? RECHAZA : NO_RECHAZA;
    const cmp = rej
      ? `S² = ${fmt(S * S)} ${caso === "I" ? ">" : "<"} Sc² = ${fmt(Sc2)} → cae en la zona de rechazo`
      : `S² = ${fmt(S * S)} ${caso === "I" ? "≤" : "≥"} Sc² = ${fmt(Sc2)} → no cae en la zona de rechazo`;
    r.paso(`Muestra: ${cmp} → ${r.decision}.`);
    r.concluir();
  }
  if (!nada(sigma1)) {
    const x = v * Sc2 / sigma1 ** 2;
    const b = caso === "I" ? Fchi(x, v) : 1 - Fchi(x, v);
    Object.assign(r.valores, { beta: b, potencia: 1 - b });
    r.paso(`β = probabilidad de NO rechazar H0 si en realidad σ = σ1 = ${fmt(sigma1)}: ` +
      `β = P(S² ${caso === "I" ? "≤" : "≥"} Sc² | σ1).`);
    r.paso(`(n−1)Sc²/σ1² = ${v}·${fmt(Sc2)}/${fmt(sigma1 ** 2)} = ${fmt(x)}.`);
    if (caso === "I") r.paso(`β = Fχ²(${fmt(x)}; ${v}) = ${fmt(b)}; potencia 1 − β = ${fmt(1 - b)}.`);
    else r.paso(`β = 1 − Fχ²(${fmt(x)}; ${v}) = 1 − ${fmt(Fchi(x, v))} = ${fmt(b)}; potencia 1 − β = ${fmt(1 - b)}.`);
  }
  return r;
}

/** n por α y β (García, variante de ensayos). El caso sale de comparar σ1 con σ0. */
export function n_alfa_beta(sigma0, sigma1, alpha, beta, n_actual = 0) {
  const aviso = riesgos(alpha, beta);
  const caso = sigma1 > sigma0 ? "I" : "II";
  const R = caso === "I" ? (sigma1 / sigma0) ** 2 : (sigma0 / sigma1) ** 2;
  const za = Z(1 - alpha), zb = Z(1 - beta);
  // Apunte (Ensayos, pp. 38 y 40): en el caso II se invierten los Z de la «a» de García.
  const [aa, v] = caso === "I" ? garcia(R, za, zb) : garcia(R, zb, za);
  const n = arriba(v + 1);
  const c = R ** (1 / 3);
  const r = new Resultado("Tamaño de muestra para α y β (García)");
  _datos(r, `σ0 = ${fmt(sigma0)}`, `σ1 = ${fmt(sigma1)}`, `α = ${fmt(alpha)}`, `β = ${fmt(beta)}`,
    n_actual ? `ya se tienen ${n_actual}` : "");
  if (aviso) r.paso(aviso);
  if (caso === "I") r.paso(`σ1 = ${fmt(sigma1)} > σ0 = ${fmt(sigma0)} → caso I. R = σ1²/σ0² = ${fmt(sigma1 ** 2)}/${fmt(sigma0 ** 2)} = ${fmt(R)}.`);
  else r.paso(`σ1 = ${fmt(sigma1)} < σ0 = ${fmt(sigma0)} → caso II. R = σ0²/σ1² = ${fmt(sigma0 ** 2)}/${fmt(sigma1 ** 2)} = ${fmt(R)}.`);
  r.paso(`Cuantiles: Z(1−α) = Z(${fmt(1 - alpha, 3)}) = ${fmt(za)}; Z(1−β) = Z(${fmt(1 - beta, 3)}) = ${fmt(zb)}; ` +
    `∛R = ∛${fmt(R)} = ${fmt(c)}.`);
  if (caso === "I") {
    r.paso(`Ecuación de García (caso I): a = (Z(1−α) + Z(1−β)·∛R)/(2(∛R − 1)) = (${fmt(za)} + ${fmt(zb)}·${fmt(c)})/` +
      `(2·(${fmt(c)} − 1)) = ${fmt(aa)}.`);
  } else {
    r.paso(`Ecuación de García (caso II, el apunte invierte los Z): a = (Z(1−β) + Z(1−α)·∛R)/(2(∛R − 1)) = ` +
      `(${fmt(zb)} + ${fmt(za)}·${fmt(c)})/(2·(${fmt(c)} − 1)) = ${fmt(aa)}.`);
  }
  r.paso(`ν = (2/9)(a + √(a²+1))² = ${fmt(v)}; n = ν + 1 = ${fmt(v + 1)} → n siempre se redondea hacia arriba: ${n}.`);
  r.valores = { R, nu: v, n };
  if (n_actual) {
    r.valores.adicionales = n - n_actual;
    r.paso(`Ya se tienen ${n_actual} → faltan ${n} − ${n_actual} = ${n - n_actual}.`);
  }
  const e = ensayo(sigma0, caso, alpha, n);
  r.valores.Sc = e.get("Sc");
  r.paso(`Con n = ${n}: ${e.critico}.`);
  const bet = (k) => {
    const nu = k - 1;
    if (caso === "I") {
      const x = C(1 - alpha, nu) * sigma0 ** 2 / sigma1 ** 2;
      const b = Fchi(x, nu);
      return [b, `β = Fχ²(χ²(1−α; ${nu})·σ0²/σ1²; ${nu}) = Fχ²(${fmt(C(1 - alpha, nu))}·${fmt(sigma0 ** 2)}/` +
        `${fmt(sigma1 ** 2)}; ${nu}) = Fχ²(${fmt(x)}; ${nu})`];
    }
    const x = C(alpha, nu) * sigma0 ** 2 / sigma1 ** 2;
    const b = 1 - Fchi(x, nu);
    return [b, `β = 1 − Fχ²(χ²(α; ${nu})·σ0²/σ1²; ${nu}) = 1 − Fχ²(${fmt(C(alpha, nu))}·${fmt(sigma0 ** 2)}/` +
      `${fmt(sigma1 ** 2)}; ${nu}) = 1 − Fχ²(${fmt(x)}; ${nu})`];
  };
  comprobar_n(r, n, bet, beta, "β");
  return r;
}
