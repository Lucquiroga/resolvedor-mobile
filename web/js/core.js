// Núcleo: distribuciones con la notación del apunte, redondeos y el objeto Resultado.
// Traducción de estad/core.py. Las distribuciones se calculan con algoritmos de precisión
// completa (doble precisión), sin depender de scipy: web/pruebas.html las compara con los
// valores de la compu (web/diagnostico.json) y con los resultados de toda la suite de pytest.

export const RECHAZA = "Se rechaza H0";
export const NO_RECHAZA = "No se rechaza H0 (no hay pruebas suficientes)";

export class ErrorPy extends Error {
  // Errores con el mismo tipo que en Python (ValueError, ZeroDivisionError...)
  constructor(tipo, mensaje) { super(mensaje); this.tipo = tipo; }
}
export const ValueError = (m) => new ErrorPy("ValueError", m);

const EPS = 2.220446049250313e-16;
const LN_SQRT_2PI = 0.918938533204672741780329736406; // ln √(2π)
const LN_2PI = 1.837877066409345483560659472811;

// ---------------- Funciones especiales ----------------

// ln Γ(x) (Lanczos, g = 607/128; error relativo ~1e-15)
const LG = [0.99999999999999709182, 57.156235665862923517, -59.597960355475491248, 14.136097974741747174,
  -0.49191381609762019978, 0.33994649984811888699e-4, 0.46523628927048575665e-4, -0.98374475304879564677e-4,
  0.15808870322491248884e-3, -0.21026444172410488319e-3, 0.21743961811521264320e-3, -0.16431810653676389022e-3,
  0.84418223983852743293e-4, -0.26190838401581408670e-4, 0.36899182659531622704e-5];
export function lgamma(x) {
  if (x < 0.5) return Math.log(Math.PI / Math.abs(Math.sin(Math.PI * x))) - lgamma(1 - x);
  if (Number.isInteger(x) && x <= 171) { // exacto para factoriales chicos
    let f = 1; for (let k = 2; k < x; k++) f *= k; return Math.log(f);
  }
  x -= 1;
  let a = LG[0];
  const t = x + 607 / 128 + 0.5;
  for (let i = 1; i < 15; i++) a += LG[i] / (x + i);
  return LN_SQRT_2PI + (x + 0.5) * Math.log(t) - t + Math.log(a);
}
export function gammaFn(x) {
  if (Number.isInteger(x) && x > 0 && x <= 171) { let f = 1; for (let k = 2; k < x; k++) f *= k; return f; }
  if (x < 0.5) return Math.PI / (Math.sin(Math.PI * x) * gammaFn(1 - x));
  x -= 1;
  let a = LG[0];
  const t = x + 607 / 128 + 0.5;
  for (let i = 1; i < 15; i++) a += LG[i] / (x + i);
  return Math.sqrt(2 * Math.PI) * Math.pow(t, x + 0.5) * Math.exp(-t) * a;
}

// Término de error de Stirling: ln Γ(n+1) − [(n+½)ln n − n + ln √(2π)]  (Loader, como R)
const SFERR = [0, 0.1534264097200273452913848, 0.0810614667953272582196702, 0.0548141210519176538961390,
  0.0413406959554092940938221, 0.03316287351993628748511048, 0.02767792568499833914878929,
  0.02374616365629749597132920, 0.02079067210376509311152277, 0.01848845053267318523077934,
  0.01664469118982119216319487, 0.01513497322191737887351255, 0.01387612882307074799874573,
  0.01281046524292022692424986, 0.01189670994589177009505572, 0.01110455975820691732662991,
  0.010411265261972096497478567, 0.009799416126158803298389475, 0.009255462182712732917728637,
  0.008768700134139385462952823, 0.008330563433362871256469318, 0.007934114564314020547248100,
  0.007573675487951840794972024, 0.007244554301320383179543912, 0.006942840107209529865664152,
  0.006665247032707682442354394, 0.006408994188004207068439631, 0.006171712263039457647532867,
  0.005951370112758847735624416, 0.005746216513010115682023589, 0.005554733551962801371038690];
function stirlerr(n) {
  const S0 = 1 / 12, S1 = 1 / 360, S2 = 1 / 1260, S3 = 1 / 1680, S4 = 1 / 1188;
  if (n <= 15) {
    const nn = n + n;
    if (nn === Math.floor(nn)) return SFERR[nn];
    return lgamma(n + 1) - (n + 0.5) * Math.log(n) + n - LN_SQRT_2PI;
  }
  const nn = n * n;
  if (n > 500) return (S0 - S1 / nn) / n;
  if (n > 80) return (S0 - (S1 - S2 / nn) / nn) / n;
  if (n > 35) return (S0 - (S1 - (S2 - S3 / nn) / nn) / nn) / n;
  return (S0 - (S1 - (S2 - (S3 - S4 / nn) / nn) / nn) / nn) / n;
}
// Desvío x·ln(x/np) + np − x calculado sin cancelación (Loader)
function bd0(x, np) {
  if (Math.abs(x - np) < 0.1 * (x + np)) {
    let v = (x - np) / (x + np);
    let s = (x - np) * v;
    let ej = 2 * x * v;
    v *= v;
    for (let j = 1; j < 1000; j++) {
      ej *= v;
      const s1 = s + ej / ((j << 1) + 1);
      if (s1 === s) return s1;
      s = s1;
    }
  }
  return x * Math.log(x / np) + np - x;
}
// C(n,x)·pˣ·qⁿ⁻ˣ (x puede no ser entero: sirve para la beta incompleta)
function dbinomRaw(x, n, p, q) {
  if (p === 0) return x === 0 ? 1 : 0;
  if (q === 0) return x === n ? 1 : 0;
  if (x === 0) {
    if (n === 0) return 1;
    return Math.exp(p < 0.1 ? -bd0(n, n * q) - n * p : n * Math.log(q));
  }
  if (x === n) return Math.exp(q < 0.1 ? -bd0(n, n * p) - n * q : n * Math.log(p));
  if (x < 0 || x > n) return 0;
  const lc = stirlerr(n) - stirlerr(x) - stirlerr(n - x) - bd0(x, n * p) - bd0(n - x, n * q);
  const lf = LN_2PI + Math.log(x) + Math.log1p(-x / n);
  return Math.exp(lc - 0.5 * lf);
}
// e^(−λ)·λˣ/Γ(x+1)
function dpoisRaw(x, lam) {
  if (lam === 0) return x === 0 ? 1 : 0;
  if (x < 0) return 0;
  if (x === 0) return Math.exp(-lam);
  return Math.exp(-stirlerr(x) - bd0(x, lam)) / Math.sqrt(2 * Math.PI * x);
}

// erf y erfc
function erfSerie(x) { // 2/√π·e^(−x²)·Σ 2ⁿx^(2n+1)/(1·3·…·(2n+1)): términos positivos
  const x2 = x * x;
  let t = x, s = x;
  for (let n = 1; n < 500; n++) {
    t *= 2 * x2 / (2 * n + 1);
    const s1 = s + t;
    if (s1 === s) break;
    s = s1;
  }
  return 2 / Math.sqrt(Math.PI) * Math.exp(-x2) * s;
}
function erfcFraccion(x) { // fracción continua (x ≥ 2): e^(−x²)/√π · 1/(x + ½/(x + 1/(x + 3/2/(x + …))))
  const tiny = 1e-300;
  let f = x, C = x, D = 0;
  for (let n = 1; n < 5000; n++) {
    const an = n / 2;
    D = x + an * D; if (D === 0) D = tiny; D = 1 / D;
    C = x + an / C; if (C === 0) C = tiny;
    const delta = C * D;
    f *= delta;
    if (Math.abs(delta - 1) < 1e-16) break;
  }
  // e^(−x²) con x² partido en dos para no perder precisión
  const xa = Math.round(x * 4096) / 4096, xb = x - xa;
  return Math.exp(-xa * xa) * Math.exp(-(2 * xa + xb) * xb) / Math.sqrt(Math.PI) / f;
}
export function erf(x) {
  if (x < 0) return -erf(-x);
  if (x < 3) return erfSerie(x);
  return 1 - erfcFraccion(x);
}
export function erfc(x) {
  if (x < 0) return 2 - erfc(-x);
  if (x < 2) return 1 - erfSerie(x);
  return erfcFraccion(x);
}

// Gamma incompleta regularizada: [P(a,x), Q(a,x)], cada una calculada directamente donde es chica
function gammaInc(a, x) {
  if (x <= 0) return [0, 1];
  if (x === Infinity) return [1, 0];
  if (x < a + 1) {
    // serie: P = e^(−x)xᵃ/Γ(a+1) · Σ xⁿ/((a+1)…(a+n))
    let t = 1, s = 1;
    for (let n = 1; n < 100000; n++) {
      t *= x / (a + n);
      const s1 = s + t;
      if (s1 === s) break;
      s = s1;
    }
    const P = dpoisRaw(a, x) * s;
    return [P, 1 - P];
  }
  // fracción continua (Lentz) para Q = e^(−x)xᵃ/Γ(a) · 1/(x+1−a − 1(1−a)/(x+3−a − …))
  const tiny = 1e-300;
  let b = x + 1 - a, C = 1 / tiny, D = 1 / b, h = D;
  for (let i = 1; i < 100000; i++) {
    const an = -i * (i - a);
    b += 2;
    D = an * D + b; if (Math.abs(D) < tiny) D = tiny;
    C = b + an / C; if (Math.abs(C) < tiny) C = tiny;
    D = 1 / D;
    const del = D * C;
    h *= del;
    if (Math.abs(del - 1) < 1e-16) break;
  }
  const Q = dpoisRaw(a, x) * a * h;
  return [1 - Q, Q];
}

// Beta incompleta regularizada: [I_x(a,b), 1 − I_x(a,b)] con y = 1 − x dado aparte (sin cancelación)
function betaCF(a, b, x) {
  const tiny = 1e-300;
  const qab = a + b, qap = a + 1, qam = a - 1;
  let c = 1, d = 1 - qab * x / qap;
  if (Math.abs(d) < tiny) d = tiny;
  d = 1 / d;
  let h = d;
  for (let m = 1; m < 100000; m++) {
    const m2 = 2 * m;
    let aa = m * (b - m) * x / ((qam + m2) * (a + m2));
    d = 1 + aa * d; if (Math.abs(d) < tiny) d = tiny;
    c = 1 + aa / c; if (Math.abs(c) < tiny) c = tiny;
    d = 1 / d; h *= d * c;
    aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2));
    d = 1 + aa * d; if (Math.abs(d) < tiny) d = tiny;
    c = 1 + aa / c; if (Math.abs(c) < tiny) c = tiny;
    d = 1 / d;
    const del = d * c;
    h *= del;
    if (Math.abs(del - 1) < 1e-16) break;
  }
  return h;
}
export function betaInc(a, b, x, y = 1 - x) {
  if (x <= 0) return [0, 1];
  if (y <= 0) return [1, 0];
  // xᵃyᵇ/(a·B(a,b)) = dbinom(a; a+b; x)·b/(a+b)
  if (x < (a + 1) / (a + b + 2)) {
    const I = dbinomRaw(a, a + b, x, y) * b / (a + b) * betaCF(a, b, x);
    return [I, 1 - I];
  }
  const J = dbinomRaw(b, a + b, y, x) * a / (a + b) * betaCF(b, a, y);
  return [1 - J, J];
}

// ---------------- brentq (traducción literal de scipy/optimize/Zeros/brentq.c) ----------------
export function brentq(f, xa, xb, xtol = 2e-12, rtol = 4 * EPS, maxiter = 100) {
  let xpre = xa, xcur = xb, xblk = 0, fblk = 0, spre = 0, scur = 0;
  let fpre = f(xpre), fcur = f(xcur);
  if (fpre === 0) return xpre;
  if (fcur === 0) return xcur;
  if (Math.sign(fpre) === Math.sign(fcur)) throw ValueError("f(a) and f(b) must have different signs");
  for (let i = 0; i < maxiter; i++) {
    if (fpre !== 0 && fcur !== 0 && Math.sign(fpre) !== Math.sign(fcur)) {
      xblk = xpre; fblk = fpre; spre = scur = xcur - xpre;
    }
    if (Math.abs(fblk) < Math.abs(fcur)) {
      xpre = xcur; xcur = xblk; xblk = xpre;
      fpre = fcur; fcur = fblk; fblk = fpre;
    }
    const delta = (xtol + rtol * Math.abs(xcur)) / 2;
    const sbis = (xblk - xcur) / 2;
    if (fcur === 0 || Math.abs(sbis) < delta) return xcur;
    if (Math.abs(spre) > delta && Math.abs(fcur) < Math.abs(fpre)) {
      let stry;
      if (xpre === xblk) stry = -fcur * (xcur - xpre) / (fcur - fpre);
      else {
        const dpre = (fpre - fcur) / (xpre - xcur);
        const dblk = (fblk - fcur) / (xblk - xcur);
        stry = -fcur * (fblk * dblk - fpre * dpre) / (dblk * dpre * (fblk - fpre));
      }
      if (2 * Math.abs(stry) < Math.min(Math.abs(spre), 3 * Math.abs(sbis) - delta)) { spre = scur; scur = stry; }
      else { spre = sbis; scur = sbis; }
    } else { spre = sbis; scur = sbis; }
    xpre = xcur; fpre = fcur;
    if (Math.abs(scur) > delta) xcur += scur;
    else xcur += (sbis > 0 ? delta : -delta);
    fcur = f(xcur);
  }
  throw new ErrorPy("RuntimeError", `Failed to converge after ${maxiter} iterations, value is ${xcur}`);
}

// Raíz de g creciente en (0, ∞), buscando primero un intervalo que la encierre
function raiz(g, inicial) {
  let b = inicial, k = 0;
  while (g(b) < 0 && k++ < 3000) b *= 2;
  let a = b / 2;
  while (g(a) > 0 && a > 1e-300) a /= 2;
  return brentq(g, a, b, 1e-300, 4 * EPS, 400);
}
// Inversa de una acumulada continua en (0, ∞). colas(x) = [F(x), 1 − F(x)]: se usa la cola chica.
function invertir(colas, p, inicial) {
  if (!(p >= 0 && p <= 1)) return NaN;
  if (p === 0) return 0;
  if (p === 1) return Infinity;
  if (p > 0.5) { const q = 1 - p; return raiz((x) => q - colas(x)[1], inicial); }
  return raiz((x) => colas(x)[0] - p, inicial);
}

// ---------------- Distribuciones (notación del apunte) ----------------
const SQRT1_2 = Math.SQRT1_2;
export function Phi(z) {
  if (Number.isNaN(z)) return NaN;
  const x = z * SQRT1_2;
  if (Math.abs(x) < SQRT1_2) return 0.5 + 0.5 * erf(x);
  return x > 0 ? 1 - 0.5 * erfc(x) : 0.5 * erfc(-x);
}
function colasNormal(z) {
  const x = z * SQRT1_2;
  if (z >= 0) { const s = 0.5 * erfc(x); return [1 - s, s]; }
  const c = 0.5 * erfc(-x); return [c, 1 - c];
}
/** Fractil de la Normal estándar: Z(p) tal que Φ(Z) = p. */
export function Z(p) {
  if (!(p >= 0 && p <= 1)) return NaN;
  if (p === 0) return -Infinity;
  if (p === 1) return Infinity;
  if (p === 0.5) return 0;
  // aproximación inicial (Acklam) y refinamiento de Newton sobre la cola chica
  const a = [-3.969683028665376e+01, 2.209460984245205e+02, -2.759285104469687e+02, 1.383577518672690e+02, -3.066479806614716e+01, 2.506628277459239e+00];
  const b = [-5.447609879822406e+01, 1.615858368580409e+02, -1.556989798598866e+02, 6.680131188771972e+01, -1.328068155288572e+01];
  const c = [-7.784894002430293e-03, -3.223964580411365e-01, -2.400758277161838e+00, -2.549732539343734e+00, 4.374664141464968e+00, 2.938163982698783e+00];
  const d = [7.784695709041462e-03, 3.224671290700398e-01, 2.445134137142996e+00, 3.754408661907416e+00];
  const q0 = Math.min(p, 1 - p);
  let x;
  if (q0 < 0.02425) {
    const q = Math.sqrt(-2 * Math.log(q0));
    x = -Math.abs((((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]) / ((((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q + 1));
  } else {
    const q = q0 - 0.5, r = q * q;
    x = (((((a[0] * r + a[1]) * r + a[2]) * r + a[3]) * r + a[4]) * r + a[5]) * q / (((((b[0] * r + b[1]) * r + b[2]) * r + b[3]) * r + b[4]) * r + 1);
  }
  // x aproxima Z(q0) (≤ 0); Halley con la cola izquierda exacta
  for (let i = 0; i < 6; i++) {
    const e = 0.5 * erfc(-x * SQRT1_2) - q0;
    const u = e * Math.sqrt(2 * Math.PI) * Math.exp(x * x / 2);
    const nx = x - u / (1 + x * u / 2);
    if (nx === x) break;
    x = nx;
  }
  return p < 0.5 ? x : -x;
}

function colasT(t, v) {
  if (t === 0) return [0.5, 0.5];
  if (v === Infinity) return colasNormal(t);
  const t2 = t * t;
  // P(|T| > |t|) = I_{v/(v+t²)}(v/2, 1/2)
  const [I] = betaInc(v / 2, 0.5, v / (v + t2), t2 / (v + t2));
  const cola = I / 2;
  return t > 0 ? [1 - cola, cola] : [cola, 1 - cola];
}
export function Ft(x, v) { return colasT(x, v)[0]; }
export function T(p, v) {
  if (!(p >= 0 && p <= 1)) return NaN;
  if (p === 0.5) return 0;
  const ini = Math.max(Math.abs(Z(p)), 1e-3) * 1.5;
  if (p < 0.5) return -raiz((x) => p - colasT(x, v)[1], ini);
  return invertir((x) => colasT(x, v), p, ini);
}

function colasChi(x, v) { return x <= 0 ? [0, 1] : gammaInc(v / 2, x / 2); }
/** Fractil Chi-Cuadrado χ²(p; ν). */
export function C(p, v) {
  return invertir((x) => colasChi(x, v), p, Math.max(v, 1e-3));
}
/** Aproximación del apunte para ν > 150. */
export function C_aprox(p, v) { return 0.5 * (Z(p) + Math.sqrt(2 * v - 1)) ** 2; }
/** Con ν > 150, el valor que da la aproximación del apunte (las tablas llegan a 150); si no, "". */
export function nota_chi(p, v) {
  if (v <= 150) return "";
  return `Con la aproximación del apunte (ν > 150): χ²(${fmt(p, 3)}; ${v}) ≈ ½(Z(${fmt(p, 3)}) + √(2ν−1))² = ` +
    `½(${fmt(Z(p))} + √${fmt(2 * v - 1)})² = ${fmt(C_aprox(p, v))} (valor exacto: ${fmt(C(p, v))}).`;
}
export function riesgos(alpha, beta) {
  for (const [nom, x] of [["α", alpha], ["β", beta]]) {
    if (!(0 < x && x < 1)) throw ValueError(`${nom} = ${fmt(x)} tiene que estar entre 0 y 1 (es un riesgo, ej. 0,05 o 0,10).`);
  }
  if (alpha + beta >= 1 - 1e-12) {
    throw ValueError(`α + β = ${fmt(alpha)} + ${fmt(beta)} = ${fmt(alpha + beta)} ≥ 1: con esos riesgos no existe un n ` +
      `que tenga sentido. β es el riesgo de NO detectar el cambio; si el enunciado dice «detectarlo ` +
      `con probabilidad ${fmt(beta)}», esa es la potencia 1 − β, entonces β = ${fmt(1 - beta)}.`);
  }
  if (beta > 0.5) {
    return `Ojo: β = ${fmt(beta)} es mayor que 0,5. β es el riesgo de NO detectar el cambio; si el enunciado da ` +
      `la probabilidad de detectarlo (potencia), β = 1 − esa probabilidad = ${fmt(1 - beta)}.`;
  }
  return "";
}
// R para los n por relación B/A: R a mano, o B/A de un intervalo anterior, y si piden «disminuir la relación un X %»,
// R = (B/A)·(1 − X/100). reduccion acepta 0,30 o 30. Devuelve [R, texto].
export function relacion_pedida(R = null, A = null, B = null, reduccion = null, lim = "σ", prima = true) {
  const vacio = (x) => x === null || x === undefined || x === "";
  const [a_, b_] = prima ? ["A'", "B'"] : ["A", "B"];
  const textos = [];
  if (!vacio(A) || !vacio(B)) {
    if (vacio(A) || vacio(B)) throw ValueError(`Para usar el intervalo anterior cargá los dos límites, ${a_} y ${b_}.`);
    if (!vacio(R)) throw ValueError(`Cargá R o los límites ${a_} y ${b_} del intervalo anterior, no los dos.`);
    if (!(0 < A && A < B)) throw ValueError(`Los límites tienen que cumplir 0 < ${a_} < ${b_} (cargaste ${fmt(A)} y ${fmt(B)}).`);
    R = B / A;
    textos.push(`Relación del intervalo anterior (límites de ${lim}): ${b_}/${a_} = ${fmt(B)}/${fmt(A)} = ${fmt(R)}.`);
  }
  if (vacio(R)) {
    throw ValueError(`Falta R: cargá la relación B/A pedida, o los límites ${a_} y ${b_} del intervalo anterior ` +
      "(y, si piden achicarla, la reducción).");
  }
  if (!vacio(reduccion)) {
    const red = reduccion >= 1 ? reduccion / 100 : reduccion;
    if (!(0 < red && red < 1)) {
      throw ValueError(`La reducción va entre 0 y 1 (0,30 para un 30 %) o en porcentaje (30); cargaste ${fmt(reduccion)}.`);
    }
    const R0 = R;
    R = R * (1 - red);
    textos.push(`Se pide disminuir la relación un ${fmt(red * 100)} %: R = ${fmt(R0)}·(1 − ${fmt(red)}) = ${fmt(R)}.`);
  }
  if (R <= 1) throw ValueError(`R = ${fmt(R)}: la relación B/A siempre es mayor que 1 (B es el límite más grande).`);
  return [R, textos.join(" ")];
}
// Con los datos crudos de la muestra calcula lo que no se cargó (x̄, n y, si hace falta, S) y lo muestra.
export function de_datos(r, datos, xbar = null, n = null, S = null, usa_S = true) {
  const vacio = (x) => x === null || x === undefined;
  if (vacio(datos) || datos === "") return [xbar, n, S];
  const crudos = Array.isArray(datos) ? datos : [datos];
  const malos = crudos.filter((x) => typeof x !== "number");
  if (malos.length) {
    throw ValueError(`En «datos» hay algo que no es un número: «${malos[0]}». Separá los valores con espacio o ;.`);
  }
  const xs = crudos.map(Number);
  const k = xs.length;
  if (k < 2) throw ValueError("En «datos» hacen falta al menos 2 valores (separados por espacio o ;).");
  if (!vacio(n) && Math.trunc(n) !== k) {
    throw ValueError(`Cargaste n = ${fmt(n)} pero hay ${k} datos: dejá n vacío o corregí los datos.`);
  }
  let suma = 0;
  for (const x of xs) suma += x;
  const m = suma / k;
  let sc = 0;
  for (const x of xs) sc += (x - m) ** 2;
  const partes = [`n = ${k}`];
  if (vacio(xbar)) {
    xbar = m;
    partes.push(`x̄ = Σx/n = ${fmt(suma)}/${k} = ${fmt(m)}`);
  }
  if (usa_S && vacio(S)) {
    S = Math.sqrt(sc / (k - 1));
    partes.push(`S = √(Σ(x − x̄)²/(n − 1)) = √(${fmt(sc)}/${k - 1}) = ${fmt(S)}`);
  }
  r.paso("Con los datos de la muestra: " + partes.join("; ") + ".");
  return [xbar, k, S];
}

export function comprobar_n(r, n, f, objetivo, nombre, variable = "n", minimo = 2) {
  const dec = (x) => { // decimales necesarios para que x y el objetivo no se vean iguales
    let d = 4;
    while (d < 8 && x !== objetivo && fmt(x, d) === fmt(objetivo, d)) d++;
    return d;
  };
  const [v, txt] = f(n);
  const ok = v <= objetivo + 1e-12;
  r.paso(`Comprobación: con ${variable} = ${n}, ${txt} = ${fmt(v, dec(v))} ${ok ? "≤" : ">"} ${fmt(objetivo)} ${ok ? "✓" : "✗"}.`);
  if (!ok) {
    let k = n + 1;
    while (k <= 2 * n + 20 && f(k)[0] > objetivo + 1e-12) k++;
    const extra = k <= 2 * n + 20 ? ` El primer ${variable} que cumple es ${k} (${nombre} = ${fmt(f(k)[0], dec(f(k)[0]))}).` : "";
    r.paso(`La fórmula es aproximada y con ${variable} = ${n} no se llega a ${nombre} ≤ ${fmt(objetivo)}.${extra}`);
    return;
  }
  if (n - 1 < minimo) return;
  const [v1] = f(n - 1);
  if (v1 > objetivo + 1e-12) {
    r.paso(`Con ${variable} = ${n - 1} daría ${nombre} = ${fmt(v1, dec(v1))} > ${fmt(objetivo)}: no alcanza, por eso ${variable} = ${n}.`);
  } else {
    r.paso(`Con ${variable} = ${n - 1} también daría ${nombre} = ${fmt(v1, dec(v1))} ≤ ${fmt(objetivo)}: la fórmula es aproximada; ` +
      `se informa ${variable} = ${n}, como da el cálculo del apunte.`);
  }
}
export function Fchi(x, v) { return colasChi(x, v)[0]; }

function colasF(x, v1, v2) {
  if (x <= 0) return [0, 1];
  const u = v1 * x;
  return betaInc(v1 / 2, v2 / 2, u / (u + v2), v2 / (u + v2));
}
export function F(p, v1, v2) { return invertir((x) => colasF(x, v1, v2), p, 1); }
export function FF(x, v1, v2) { return colasF(x, v1, v2)[0]; }

// Distribuciones de la gamma y la beta para otros módulos (chi2)
export function gammaCdf(x, k, escala = 1) { return x <= 0 ? 0 : gammaInc(k, x / escala)[0]; }
export function gammaSf(x, k, escala = 1) { return x <= 0 ? 1 : gammaInc(k, x / escala)[1]; }
export function normCdf(x, loc = 0, escala = 1) { return Phi((x - loc) / escala); }
export function normSf(x, loc = 0, escala = 1) { return Phi(-(x - loc) / escala); }

// ---------------- Binomial y Poisson ----------------
// P(R ≤ r) y P(R > r) sumando la cola chica término a término (cada término con precisión completa)
function colasBinom(r, n, p) {
  r = Math.floor(r);
  if (Number.isNaN(r) || !(p >= 0 && p <= 1)) return [NaN, NaN];
  if (r < 0) return [0, 1];
  if (r >= n) return [1, 0];
  const q = 1 - p;
  const media = n * p;
  if (r < media) { // cola izquierda: k = r, r−1, … (términos decrecientes)
    let s = 0;
    for (let k = r; k >= 0; k--) {
      const t = dbinomRaw(k, n, p, q);
      s += t;
      if (t < s * 1e-17 && k < media) break;
    }
    return [Math.min(s, 1), Math.max(0, 1 - s)];
  }
  let s = 0;
  for (let k = r + 1; k <= n; k++) {
    const t = dbinomRaw(k, n, p, q);
    s += t;
    if (t < s * 1e-17 && k > media) break;
  }
  return [Math.max(0, 1 - s), Math.min(s, 1)];
}
function colasPoisson(r, m) {
  r = Math.floor(r);
  if (r < 0) return [0, 1];
  if (m <= 0) return [1, 0];
  if (r < m) {
    let s = 0;
    for (let k = r; k >= 0; k--) {
      const t = dpoisRaw(k, m);
      s += t;
      if (t < s * 1e-17) break;
    }
    return [Math.min(s, 1), Math.max(0, 1 - s)];
  }
  let s = 0;
  for (let k = r + 1; k < r + 100000; k++) {
    const t = dpoisRaw(k, m);
    s += t;
    if (t < s * 1e-17) break;
  }
  return [Math.max(0, 1 - s), Math.min(s, 1)];
}
// Para un (n, p): P(R ≤ k) y P(R > k) para k = 0..n, sumando cada cola desde su extremo (plan exacto)
const _tablas = new Map();
export function tablas_binom(n, p) {
  const clave = n + "|" + p;
  let t = _tablas.get(clave);
  if (t) return t;
  const q = 1 - p;
  const pmf = new Float64Array(n + 1);
  for (let k = 0; k <= n; k++) pmf[k] = dbinomRaw(k, n, p, q);
  const izq = new Float64Array(n + 1), der = new Float64Array(n + 1);
  let s = 0;
  for (let k = 0; k <= n; k++) { s += pmf[k]; izq[k] = Math.min(s, 1); }
  s = 0;
  for (let k = n; k >= 0; k--) { der[k] = Math.min(s, 1); s += pmf[k]; }
  t = { izq, der };
  if (_tablas.size > 4096) _tablas.clear();
  _tablas.set(clave, t);
  return t;
}
export function binom_pmf(k, n, p) { return k < 0 || k > n ? 0 : dbinomRaw(k, n, p, 1 - p); }
export function poisson_pmf(k, m) { return dpoisRaw(k, m); }
/** P(R ≤ r) */
export function binom_cdf(r, n, p) { return colasBinom(r, n, p)[0]; }
/** P(R > r) */
export function binom_sf(r, n, p) { return colasBinom(r, n, p)[1]; }
export function binom_cola_exacta(r, n, p, izquierda) { return colasBinom(r, n, p)[izquierda ? 0 : 1]; }
export function poisson_cola_exacta(r, m, izquierda) { return colasPoisson(r, m)[izquierda ? 0 : 1]; }
/** Binomial acumulada izquierda: P(R ≤ r). */
export function Fb(r, n, p) { return binom_cdf(r, n, p); }
/** Binomial acumulada derecha: P(R ≥ r). */
export function Gb(r, n, p) { return binom_sf(r - 1, n, p); }
export function Fp(r, m) { return colasPoisson(r, m)[0]; }
export function Gp(r, m) { return colasPoisson(r - 1, m)[1]; }

/** Busca p en (0,1) con f(p) = objetivo (f monótona). */
export function resolver_p(f, objetivo) { return brentq((p) => f(p) - objetivo, 1e-12, 1 - 1e-12, 1e-14); }

// ---------------- Convenciones ----------------
/** Tamaños de muestra: SIEMPRE al entero superior (con tolerancia numérica). */
export function arriba(x) { return Math.ceil(x - 1e-9); }

/** Iteración del apunte para n con t de Student: se repite hasta que n se estabiliza. */
export function iterar_n(f, inicio = 100, max_iter = 100) {
  let n = inicio;
  const vistos = [];
  for (let i = 0; i < max_iter; i++) {
    const nn = Math.max(2, arriba(f(n)));
    if (nn === n) return n;
    if (vistos.includes(nn)) return Math.max(nn, n);
    vistos.push(n);
    n = nn;
  }
  return n;
}

/** Ecuación de García. Devuelve [a, ν]. */
export function garcia(R, z_a, z_b = null, variante = "varianza") {
  const c = R ** (1 / 3);
  let a;
  if (z_b === null || z_b === undefined) a = z_a * (c + 1) / (2 * (c - 1));
  else if (variante === "poisson") a = (z_b + z_a * c) / (2 * (c - 1));
  else a = (z_a + z_b * c) / (2 * (c - 1));
  const v = 2 / 9 * (a + Math.sqrt(a * a + 1)) ** 2;
  return [a, v];
}

/** Acepta 0.95 o 95. */
export function alfa_de_conf(conf) { return 1 - (conf > 1 ? conf / 100 : conf); }

// ---------------- Números como los escribe Python ----------------

// Redondeo a d decimales como el formato de Python (valor binario exacto, empate al par)
export function pyFixed(x, d) {
  if (!Number.isFinite(x)) return pyStr(x);
  let s = x.toFixed(d);
  const ax = Math.abs(x);
  if (ax < 1e21 && d + 1 <= 100) {
    const exacto = ax.toFixed(100);
    const punto = exacto.indexOf(".");
    const resto = exacto.slice(punto + 1 + d);
    if (resto[0] === "5" && /^50*$/.test(resto)) {
      // empate exacto: toFixed redondea hacia arriba en valor absoluto; Python, al par
      const abajo = exacto.slice(0, punto + 1 + d).replace(/\.$/, "");
      const ultimo = d > 0 ? +abajo[abajo.length - 1] : +abajo.slice(0, punto)[punto - 1];
      if (ultimo % 2 === 0) s = (x < 0 ? "-" : "") + abajo;
    }
  }
  if (Object.is(x, -0) || (x < 0 && !s.startsWith("-"))) s = "-" + s;
  return s;
}

/** round(x, d) de Python (empate al par sobre el valor exacto). */
export function pyRound(x, d = 0) {
  if (!Number.isFinite(x)) return x;
  if (d === 0) {
    const f = Math.floor(x), r = x - f;
    if (r > 0.5) return f + 1;
    if (r < 0.5) return f;
    return f % 2 === 0 ? f : f + 1;
  }
  return parseFloat(pyFixed(x, d));
}

function agruparMiles(ent) {
  const neg = ent.startsWith("-");
  let s = neg ? ent.slice(1) : ent;
  let out = "";
  while (s.length > 3) { out = "." + s.slice(-3) + out; s = s.slice(0, -3); }
  return (neg ? "-" : "") + s + out;
}

/** str(x) de Python para un número (repr de float: 0.1, 1e-05, 2.0). */
export function pyFloatRepr(x) {
  if (Number.isNaN(x)) return "nan";
  if (x === Infinity) return "inf";
  if (x === -Infinity) return "-inf";
  if (x === 0) return Object.is(x, -0) ? "-0.0" : "0.0";
  const [mant, expS] = x.toExponential().split("e");
  const exp = parseInt(expS, 10);
  if (exp < -4 || exp >= 16) {
    return mant + "e" + (exp < 0 ? "-" : "+") + String(Math.abs(exp)).padStart(2, "0");
  }
  const s = String(x);
  if (s.includes("e")) { // JS usa exponente desde 1e21: armar la forma decimal
    return BigInt(x).toString() + ".0";
  }
  return s.includes(".") ? s : s + ".0";
}

// Marca de "float" para números que en Python son float pero valen un entero (se imprimen "2.0")
export class PyFloat { constructor(v) { this.v = v; } valueOf() { return this.v; } }
export const flt = (v) => new PyFloat(v);

/** str() de Python. Los números enteros se toman como int salvo que vengan marcados como float. */
export function pyStr(x) {
  if (x === null || x === undefined) return "None";
  if (x === true) return "True";
  if (x === false) return "False";
  if (x instanceof PyFloat) return pyFloatRepr(x.v);
  if (typeof x === "number") return Number.isInteger(x) && !Object.is(x, -0) ? String(x) : pyFloatRepr(x);
  if (typeof x === "string") return x;
  return pyRepr(x);
}
/** repr() de Python. */
export function pyRepr(x) {
  if (typeof x === "string") {
    const q = x.includes("'") && !x.includes('"') ? '"' : "'";
    let s = x.replace(/\\/g, "\\\\").replace(/\n/g, "\\n").replace(/\t/g, "\\t");
    if (q === "'") s = s.replace(/'/g, "\\'");
    return q + s + q;
  }
  if (x instanceof Tupla) return x.length === 1 ? "(" + pyRepr(x[0]) + ",)" : "(" + x.map(pyRepr).join(", ") + ")";
  if (Array.isArray(x)) return "[" + x.map(pyRepr).join(", ") + "]";
  if (x && typeof x === "object" && !(x instanceof PyFloat)) {
    return "{" + Object.entries(x).map(([k, v]) => pyRepr(k) + ": " + pyRepr(v)).join(", ") + "}";
  }
  return pyStr(x);
}
// Tupla de Python (se imprime con paréntesis)
export class Tupla extends Array {}
export const tupla = (...xs) => { const t = new Tupla(); t.push(...xs); return t; };

// ---------------- Formato ----------------
export function fmt(x, d = 4) {
  if (x === null || x === undefined || typeof x === "boolean") return pyStr(x);
  if (x instanceof PyFloat) x = x.v;
  else if (typeof x === "number" && Number.isInteger(x) && !Object.is(x, -0) && Math.abs(x) < 1e16) {
    return agruparMiles(String(x));
  }
  if (typeof x === "number") {
    if (!Number.isFinite(x)) return pyStr(x);
    const s = pyFixed(x, d);
    const i = s.indexOf(".");
    const ent = i < 0 ? s : s.slice(0, i);
    const dec = i < 0 ? "" : s.slice(i + 1).replace(/0+$/, "");
    return agruparMiles(ent) + (dec ? "," + dec : "");
  }
  return pyStr(x);
}

/** Nivel de confianza 1 − α con dos decimales, como se escribe en la hoja (0,90; 0,95). */
export function nc(alpha) { return pyFixed(1 - alpha, 2).replace(".", ","); }

// ---------------- Sumas como Python y numpy ----------------
/** sum() de Python 3.12 (compensada de Neumaier). */
export function pySum(xs, inicio = 0) {
  let s = inicio, c = 0;
  for (const x of xs) {
    const t = s + x;
    if (Math.abs(s) >= Math.abs(x)) c += (s - t) + x;
    else c += (x - t) + s;
    s = t;
  }
  if (c && Number.isFinite(c)) s += c;
  return s;
}
/** math.fsum: suma exactamente redondeada (Shewchuk). */
export function fsum(xs) {
  const parciales = [];
  for (let x of xs) {
    let i = 0;
    for (let y of parciales) {
      if (Math.abs(x) < Math.abs(y)) { const t = x; x = y; y = t; }
      const hi = x + y, lo = y - (hi - x);
      if (lo !== 0) parciales[i++] = lo;
      x = hi;
    }
    parciales.length = i;
    parciales.push(x);
  }
  let n = parciales.length;
  if (n === 0) return 0;
  let hi = parciales[--n], lo = 0;
  while (n > 0) {
    const x = hi, y = parciales[--n];
    hi = x + y;
    const yr = hi - x;
    lo = y - yr;
    if (lo !== 0) break;
  }
  if (n > 0 && ((lo < 0 && parciales[n - 1] < 0) || (lo > 0 && parciales[n - 1] > 0))) {
    const y = lo * 2, x = hi + y, yr = x - hi;
    if (y === yr) hi = x;
  }
  return hi;
}
/** Suma de numpy (por pares, en bloques de 8). */
export function npSum(xs) {
  const a = Array.from(xs, Number);
  const rec = (i0, n) => {
    if (n < 8) { let s = -0; for (let i = 0; i < n; i++) s += a[i0 + i]; return n ? s : 0; }
    if (n <= 128) {
      const r = a.slice(i0, i0 + 8);
      let i;
      for (i = 8; i < n - (n % 8); i += 8) for (let j = 0; j < 8; j++) r[j] += a[i0 + i + j];
      let res = ((r[0] + r[1]) + (r[2] + r[3])) + ((r[4] + r[5]) + (r[6] + r[7]));
      for (; i < n; i++) res += a[i0 + i];
      return res;
    }
    let n2 = Math.floor(n / 2); n2 -= n2 % 8;
    return rec(i0, n2) + rec(i0 + n2, n - n2);
  };
  return a.length ? rec(0, a.length) : 0;
}
export function npMean(xs) { return npSum(xs) / xs.length; }

// ---- statistics.mean / stdev de Python (cálculo exacto con fracciones y redondeo correcto) ----
function aFraccion(x) { // float → [numerador, denominador] BigInt exactos
  if (Number.isInteger(x)) return [BigInt(x), 1n];
  const buf = new DataView(new ArrayBuffer(8));
  buf.setFloat64(0, x);
  const hi = buf.getUint32(0), lo = buf.getUint32(4);
  const signo = hi >>> 31 ? -1n : 1n;
  const e = (hi >>> 20) & 0x7ff;
  let m = (BigInt(hi & 0xfffff) << 32n) | BigInt(lo);
  let exp;
  if (e === 0) exp = -1074; else { m |= 1n << 52n; exp = e - 1075; }
  if (exp >= 0) return [signo * (m << BigInt(exp)), 1n];
  return [signo * m, 1n << BigInt(-exp)];
}
function bitLen(n) { if (n < 0n) n = -n; return n === 0n ? 0 : n.toString(2).length; }
/** int/int de Python: división correctamente redondeada. */
export function divEntera(a, b) {
  if (b < 0n) { a = -a; b = -b; }
  const neg = a < 0n; if (neg) a = -a;
  if (a === 0n) return neg ? -0 : 0;
  // escalar para que el cociente tenga 55 bits como mínimo
  const k = 55 - (bitLen(a) - bitLen(b));
  let num = a, den = b;
  if (k > 0) num <<= BigInt(k); else den <<= BigInt(-k);
  let q = num / den;
  const r = num % den;
  // q tiene 55 o 56 bits: redondear a 53 con empate al par, usando el resto como bit pegajoso
  const extra = bitLen(q) - 53;
  const mascara = (1n << BigInt(extra)) - 1n;
  const baja = q & mascara, mitad = 1n << BigInt(extra - 1);
  q >>= BigInt(extra);
  if (baja > mitad || (baja === mitad && (r !== 0n || (q & 1n)))) q += 1n;
  const v = Number(q) * Math.pow(2, extra - k);
  return neg ? -v : v;
}
function sumaExacta(datos) { // Σ como fracción exacta [N, D] con D potencia de 2
  let N = 0n, D = 1n;
  for (const x of datos) {
    const [n, d] = aFraccion(x);
    if (d > D) { N *= d / D; D = d; N += n; } else N += n * (D / d);
  }
  return [N, D];
}
export function statMean(datos) {
  if (!datos.length) throw new ErrorPy("StatisticsError", "mean requires at least one data point");
  const [N, D] = sumaExacta(datos);
  return divEntera(N, D * BigInt(datos.length));
}
function isqrt(n) {
  if (n < 2n) return n;
  let x = BigInt(Math.floor(Math.sqrt(Number(n))));
  if (x === 0n) x = 1n;
  for (;;) { const y = (x + n / x) >> 1n; if (y >= x) { if (x * x > n) x -= 1n; else if ((x + 1n) * (x + 1n) <= n) x += 1n; else return x; } else x = y; }
}
function sqrtFraccion(n, m) { // _float_sqrt_of_frac de Python
  const q = Math.floor((bitLen(n) - bitLen(m) - 109) / 2);
  const rto = (a, b) => { const s = isqrt(a / b); return s * s * b !== a ? s | 1n : s; };
  if (q >= 0) return divEntera(rto(n, m << BigInt(2 * q)) << BigInt(q), 1n);
  return divEntera(rto(n << BigInt(-2 * q), m), 1n << BigInt(-q));
}
function sumaCuadrados(datos, xbar) { // Σ(x − x̄)² exacta como fracción
  let N, D;
  if (xbar === undefined) {
    const [S, Ds] = sumaExacta(datos);
    const n = BigInt(datos.length);
    // Σx² − (Σx)²/n
    let N2 = 0n, D2 = 1n;
    for (const x of datos) {
      const [a, b] = aFraccion(x);
      const a2 = a * a, b2 = b * b;
      if (b2 > D2) { N2 *= b2 / D2; D2 = b2; N2 += a2; } else N2 += a2 * (D2 / b2);
    }
    N = N2 * Ds * Ds * n - S * S * D2; D = D2 * Ds * Ds * n;
  } else {
    const [xn, xd] = aFraccion(xbar);
    N = 0n; D = 1n;
    for (const x of datos) {
      const [a, b] = aFraccion(x);
      const dn = a * xd - xn * b, dd = b * xd;
      const n2 = dn * dn, d2 = dd * dd;
      N = N * d2 + n2 * D; D = D * d2;
    }
  }
  return [N, D];
}
export function statVariance(datos, xbar) {
  if (datos.length < 2) throw new ErrorPy("StatisticsError", "variance requires at least two data points");
  const [N, D] = sumaCuadrados(datos, xbar);
  return divEntera(N, D * BigInt(datos.length - 1));
}
export function statStdev(datos, xbar) {
  if (datos.length < 2) throw new ErrorPy("StatisticsError", "stdev requires at least two data points");
  const [N, D] = sumaCuadrados(datos, xbar);
  return sqrtFraccion(N, D * BigInt(datos.length - 1));
}
export function statPstdev(datos, mu) {
  if (datos.length < 1) throw new ErrorPy("StatisticsError", "pstdev requires at least one data point");
  const [N, D] = sumaCuadrados(datos, mu);
  return sqrtFraccion(N, D * BigInt(datos.length));
}

// ---------------- Resultado ----------------
const OPUESTO = { "≤": ">", "≥": "<", "=": "≠" };
const largo = (s) => [...String(s)].length;
const rjust = (s, a) => " ".repeat(Math.max(0, a - largo(s))) + s;

export class Resultado {
  constructor(titulo, valores = {}, decision = null) {
    this.titulo = titulo;
    this.valores = valores;
    this.decision = decision;
    this.pasos = [];
    this.hipotesis = [];
    this.riesgo = "";
    this.tablas = [];
    this.critico = "";
    this.cr = "";
    this.rd = "";
    this.conclusion = "";
  }
  get(k) {
    if (!(k in this.valores)) throw new ErrorPy("KeyError", pyRepr(k));
    return this.valores[k];
  }
  paso(texto) { this.pasos.push(texto); return this; }
  plantear(parametro, signo, valor, riesgo = "") {
    const v = typeof valor === "string" ? valor : fmt(valor);
    this.hipotesis = [`H0) ${parametro} ${signo} ${v}`, `H1) ${parametro} ${OPUESTO[signo]} ${v}`];
    this.riesgo = riesgo;
    return this;
  }
  tabla(titulo, columnas, filas) {
    this.tablas.push({ titulo, columnas, filas: filas.map((f) => f.map((c) => (typeof c === "string" ? c : fmt(c)))) });
    return this;
  }
  concluir() {
    const h1 = this.hipotesis.length > 1 ? this.hipotesis[1].split(") ").slice(1).join(") ") : "";
    if (this.decision && this.decision.startsWith(RECHAZA)) {
      this.conclusion = h1 ? `Se rechaza H0: se puede asegurar que ${h1}.` : "Se rechaza H0.";
    } else if (this.decision) {
      this.conclusion = h1 ? `No se rechaza H0: no se puede asegurar que ${h1}.` : "No se rechaza H0.";
    }
    return this;
  }
  toString() {
    const lineas = [`== ${this.titulo} ==`];
    if (this.hipotesis.length) lineas.push(this.hipotesis.join("   ") + (this.riesgo ? `   [${this.riesgo}]` : ""));
    for (const t of this.tablas) {
      lineas.push(t.titulo ? `${t.titulo}:` : "");
      const filas = [t.columnas, ...t.filas];
      const ncol = Math.min(...filas.map((f) => f.length));
      const anchos = [];
      for (let j = 0; j < ncol; j++) anchos.push(Math.max(...filas.map((f) => largo(pyStr(f[j])))));
      for (const fila of filas) lineas.push("  " + anchos.map((a, j) => rjust(pyStr(fila[j]), a)).join(" | "));
    }
    this.pasos.forEach((p, i) => lineas.push(`${i + 1}. ${p}`));
    for (const [nombre, texto] of [["Valor crítico", this.critico], ["CR", this.cr], ["RD", this.rd], ["Conclusión", this.conclusion]]) {
      if (texto) lineas.push(`${nombre}: ${texto}`);
    }
    const entradas = Object.entries(this.valores);
    if (entradas.length) {
      lineas.push("Resultados: " + entradas
        .filter(([, v]) => !(Array.isArray(v) && v.length && v[0] && typeof v[0] === "object" && !Array.isArray(v[0]) && !(v[0] instanceof PyFloat)))
        .map(([k, v]) => `${k} = ${fmt(v)}`).join(" · "));
    }
    if (this.decision) lineas.push(`Decisión: ${this.decision}`);
    return lineas.join("\n");
  }
}

export function texto_criterio(criterio) {
  if (criterio === "optimista") return "Criterio optimista (control / recepción): H0 supone que el proceso o lote está bien.";
  if (criterio === "pesimista") return "Criterio pesimista (inversión / cambio): H0 es lo contrario de lo que se quiere probar; si se rechaza, se invierte.";
  return "Lo que se quiere probar va en H1.";
}
