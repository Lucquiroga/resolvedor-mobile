// Tema II – Inferencia sobre la varianza σ² o el desvío σ (Chi-Cuadrado). (Traducción de estad/varianza.py)
import { nc, NO_RECHAZA, RECHAZA, C, Fchi, Resultado, Z, alfa_de_conf, arriba, fmt, garcia, texto_criterio,
  ValueError, pyRepr } from "./core.js";

const nada = (x) => x === null || x === undefined;

/** IC para σ² (sobre='varianza') o σ (sobre='desvio'). unilateral='superior' da el máximo. */
export function intervalo(n, S, conf = 0.95, sobre = "desvio", unilateral = null) {
  const a = alfa_de_conf(conf);
  const v = n - 1;
  const r = new Resultado(`Intervalo de confianza para ${sobre === "desvio" ? "σ" : "σ²"}`);
  r.paso(`(n−1)S²/σ² ~ χ² con ν = ${v}. S² = ${fmt(S * S)}.`);
  if (![null, undefined, "", "superior", "inferior"].includes(unilateral)) {
    throw ValueError(`unilateral debe ser 'superior' o 'inferior' (se recibió ${pyRepr(unilateral)})`);
  }
  const par = sobre === "desvio" ? "σ" : "σ²";
  if (unilateral === "inferior") {
    const A = v * S * S / C(1 - a, v);
    r.paso(`Un solo límite: A = (n−1)S²/χ²(1−α; ν) = ${fmt(v * S * S)}/${fmt(C(1 - a, v))} = ${fmt(A)}.`);
    r.valores = { A: sobre === "desvio" ? Math.sqrt(A) : A };
    r.conclusion = `P(${par} ≥ ${fmt(r.valores.A)}) = ${nc(a)}`;
    return r;
  }
  if (unilateral === "superior") {
    const B = v * S * S / C(a, v);
    r.paso(`Un solo límite: B = (n−1)S²/χ²(α; ν) = ${fmt(v * S * S)}/${fmt(C(a, v))} = ${fmt(B)}.`);
    r.valores = { B: sobre === "desvio" ? Math.sqrt(B) : B };
    r.conclusion = `P(${par} ≤ ${fmt(r.valores.B)}) = ${nc(a)}`;
  } else {
    const A = v * S * S / C(1 - a / 2, v);
    const B = v * S * S / C(a / 2, v);
    r.paso(`A = (n−1)S²/χ²(1−α/2; ν) = ${fmt(v * S * S)}/${fmt(C(1 - a / 2, v))} = ${fmt(A)}.`);
    r.paso(`B = (n−1)S²/χ²(α/2; ν) = ${fmt(v * S * S)}/${fmt(C(a / 2, v))} = ${fmt(B)}.`);
    if (sobre === "desvio") {
      r.paso(`Para σ: A' = √A = ${fmt(Math.sqrt(A))}; B' = √B = ${fmt(Math.sqrt(B))}.`);
      r.valores = { "A'": Math.sqrt(A), "B'": Math.sqrt(B) };
      r.conclusion = `P(${fmt(Math.sqrt(A))} ≤ σ ≤ ${fmt(Math.sqrt(B))}) = ${nc(a)}`;
    } else {
      r.valores = { A, B };
      r.conclusion = `P(${fmt(A)} ≤ σ² ≤ ${fmt(B)}) = ${nc(a)}`;
    }
  }
  return r;
}

/** n para que B/A = R. Si sobre='desvio', R es la relación entre los límites de σ (se eleva al cuadrado). */
export function n_relacion(R, conf = 0.95, sobre = "desvio", n_actual = 0) {
  const a = alfa_de_conf(conf);
  const Rv = sobre === "desvio" ? R * R : R;
  const [aa, v] = garcia(Rv, Z(1 - a / 2));
  const n = arriba(v + 1);
  const r = new Resultado("Tamaño de muestra por relación entre límites (García)");
  if (sobre === "desvio") r.paso(`R' = ${fmt(R)} para σ → R = R'² = ${fmt(Rv)} para σ².`);
  r.paso(`a = Z(1−α/2)(∛R + 1)/(2(∛R − 1)) = ${fmt(aa)}; ν = (2/9)(a + √(a²+1))² = ${fmt(v)}.`);
  r.paso(`n = ν + 1 = ${fmt(v + 1)} → ${n}.`);
  r.valores = { nu: v, n };
  if (n_actual) {
    r.valores.adicionales = n - n_actual;
    r.paso(`Adicionales: ${n} − ${n_actual} = ${n - n_actual}.`);
  }
  return r;
}

/** Ensayo a priori sobre σ. caso 'I': H0 σ ≤ σ0 (rechazo si S > Sc); 'II': H0 σ ≥ σ0 (rechazo si S < Sc). */
export function ensayo(sigma0, caso, alpha, n, S = null, sigma1 = null, criterio = null) {
  caso = String(caso).toUpperCase();
  if (!["I", "II", "III"].includes(caso)) throw ValueError(`caso debe ser 'I', 'II' o 'III' (se recibió ${pyRepr(caso)})`);
  const v = n - 1;
  const r = new Resultado(`Ensayo de hipótesis para σ (caso ${caso})`);
  if (criterio) r.paso(texto_criterio(criterio));
  if (caso === "III") {
    const c1 = C(alpha / 2, v), c2 = C(1 - alpha / 2, v);
    const S1c2 = c1 * sigma0 ** 2 / v, S2c2 = c2 * sigma0 ** 2 / v;
    r.plantear("σ²", "=", sigma0 ** 2, `α = ${fmt(alpha)}; n = ${n}; ν = ${v}`);
    r.paso("Caso III (bilateral): α/2 en cada cola.");
    r.critico = `S1c² = σ0²·χ²(${fmt(alpha / 2, 3)}; ${v})/(n−1) = ${fmt(S1c2)}; ` +
      `S2c² = σ0²·χ²(${fmt(1 - alpha / 2, 3)}; ${v})/(n−1) = ${fmt(S2c2)}`;
    r.cr = `Si S² < ${fmt(S1c2)} o S² > ${fmt(S2c2)} → R. H0`;
    r.rd = `Si en ${n} observaciones la varianza muestral queda fuera de [${fmt(S1c2)}; ${fmt(S2c2)}], se rechaza H0.`;
    r.valores = { S1c2, S2c2 };
    if (!nada(S)) {
      r.decision = (S * S < S1c2 || S * S > S2c2) ? RECHAZA : NO_RECHAZA;
      r.paso(`Muestra: S² = ${fmt(S * S)} (S = ${fmt(S)}) → ${r.decision}.`);
      r.concluir();
    }
    if (!nada(sigma1)) {
      const b = Fchi(v * S2c2 / sigma1 ** 2, v) - Fchi(v * S1c2 / sigma1 ** 2, v);
      Object.assign(r.valores, { beta: b, potencia: 1 - b });
      r.paso(`β = Fχ²((n−1)S2c²/σ1²) − Fχ²((n−1)S1c²/σ1²) = ${fmt(b)}; potencia = ${fmt(1 - b)}.`);
    }
    return r;
  }
  const p = caso === "I" ? 1 - alpha : alpha;
  const Sc2 = C(p, v) * sigma0 ** 2 / v;
  const Sc = Math.sqrt(Sc2);
  r.plantear("σ²", caso === "I" ? "≤" : "≥", sigma0 ** 2, `α = ${fmt(alpha)}; n = ${n}; ν = ${v}`);
  r.critico = `Sc² = σ0²·χ²(${fmt(p, 3)}; ${v})/(n−1) = ${fmt(sigma0 ** 2)}·${fmt(C(p, v))}/${v} = ${fmt(Sc2)} (Sc = ${fmt(Sc)})`;
  r.cr = `Si S² ${caso === "I" ? ">" : "<"} ${fmt(Sc2)} → R. H0`;
  r.rd = `Si en ${n} observaciones la varianza muestral es ${caso === "I" ? "mayor" : "menor"} que ${fmt(Sc2)}, se rechaza H0.`;
  r.valores = { Sc, Sc2 };
  if (!nada(S)) {
    const rej = caso === "I" ? S > Sc : S < Sc;
    r.decision = rej ? RECHAZA : NO_RECHAZA;
    r.paso(`Muestra: S² = ${fmt(S * S)} (S = ${fmt(S)}) → ${r.decision}.`);
    r.concluir();
  }
  if (!nada(sigma1)) {
    const x = v * Sc2 / sigma1 ** 2;
    const b = caso === "I" ? Fchi(x, v) : 1 - Fchi(x, v);
    Object.assign(r.valores, { beta: b, potencia: 1 - b });
    const uno = caso === "I" ? "" : "1 − ";
    r.paso(`β = ${uno}Fχ²((n−1)Sc²/σ1²; ν) = ${uno}Fχ²(${fmt(x)}; ${v}) = ${fmt(b)}; potencia = ${fmt(1 - b)}.`);
  }
  return r;
}

/** n por α y β (García, variante de ensayos). El caso sale de comparar σ1 con σ0. */
export function n_alfa_beta(sigma0, sigma1, alpha, beta, n_actual = 0) {
  const caso = sigma1 > sigma0 ? "I" : "II";
  const R = caso === "I" ? (sigma1 / sigma0) ** 2 : (sigma0 / sigma1) ** 2;
  const [aa, v] = garcia(R, Z(1 - alpha), Z(1 - beta));
  const n = arriba(v + 1);
  const r = new Resultado("Tamaño de muestra para α y β (García)");
  r.paso(`Caso ${caso}: R = ${caso === "I" ? "σ1²/σ0²" : "σ0²/σ1²"} = ${fmt(R)}.`);
  r.paso(`a = (Z(1−α) + Z(1−β)·∛R)/(2(∛R − 1)) = ${fmt(aa)}; ν = ${fmt(v)}; n = ν + 1 → ${n}.`);
  r.valores = { R, nu: v, n };
  if (n_actual) r.valores.adicionales = n - n_actual;
  const e = ensayo(sigma0, caso, alpha, n);
  r.valores.Sc = e.get("Sc");
  r.paso(`Con n = ${n}: Sc = ${fmt(e.get("Sc"))}.`);
  return r;
}
