// Temas VII y VIII – Regresión y correlación simple y múltiple. (Traducción de estad/regresion.py)
import { nc, NO_RECHAZA, RECHAZA, F, Resultado, T, Z, alfa_de_conf, fmt, npSum, npMean, pyStr, pyRepr, ErrorPy,
  ValueError } from "./core.js";

export const R2_MIN = { social: 0.4, econometria: 0.6, industrial: 0.8, cualquiera: 0.9 };
export const MODELOS = { lineal: "ŷ = b0 + b1·x", doble_log: "ln ŷ = b0 + b1·ln x → ŷ = e^b0·x^b1",
  log_lineal: "ln ŷ = b0 + b1·x → ŷ = e^b0·(e^b1)^x", lineal_log: "ŷ = b0 + b1·ln x" };
const QUE_SE_TRANSFORMA = { doble_log: "ln(x) y ln(y)", log_lineal: "x y ln(y)", lineal_log: "ln(x) e y" };
const RECTA = { lineal: ["ŷ", "x"], doble_log: ["ln ŷ", "ln x"], log_lineal: ["ln ŷ", "x"], lineal_log: ["ŷ", "ln x"] };
// El número entre paréntesis si es negativo (para que no quede «1 + -0,89»).
const _p = (x) => (x < 0 ? `(${fmt(x)})` : fmt(x));
const nada = (x) => x === null || x === undefined;

/** Regresión lineal simple y = b0 + b1·x. Se construye con datos (x, y) o con las sumas. */
export class Simple {
  constructor(x = null, y = null, n = null, sx = null, sy = null, sxx = null, syy = null, sxy = null, transformacion = "lineal") {
    this.transformacion = transformacion;
    if (!nada(x)) {
      x = x.map(Number); y = y.map(Number);
      const tx = transformacion === "doble_log" || transformacion === "lineal_log";
      const ty = transformacion === "doble_log" || transformacion === "log_lineal";
      if ((tx && x.some((v) => v <= 0)) || (ty && y.some((v) => v <= 0))) {
        throw ValueError("La transformación logarítmica requiere valores positivos");
      }
      if (tx) x = x.map(Math.log);
      if (ty) y = y.map(Math.log);
      n = x.length; sx = npSum(x); sy = npSum(y);
      sxx = npSum(x.map((v) => v * v)); syy = npSum(y.map((v) => v * v)); sxy = npSum(x.map((v, i) => v * y[i]));
    }
    Object.assign(this, { n, sx, sy, sxx, syy, sxy });
    this.xm = sx / n; this.ym = sy / n;
    this.Sxx = sxx - n * this.xm ** 2;
    this.Syy = syy - n * this.ym ** 2;
    this.Sxy = sxy - n * this.xm * this.ym;
    this.b1 = this.Sxy / this.Sxx;
    this.b0 = this.ym - this.b1 * this.xm;
    this.SCR = syy - this.b0 * sy - this.b1 * sxy;
    if (n - 2 === 0) throw new ErrorPy("ZeroDivisionError", "float division by zero");
    if (this.SCR / (n - 2) < 0) throw ValueError("math domain error");
    this.S = Math.sqrt(this.SCR / (n - 2));
    this.Sb1 = this.S / Math.sqrt(this.Sxx);
    this.r = this.Sxy / Math.sqrt(this.Sxx * this.Syy);
  }

  _datos_modelo(r) {
    if (this.transformacion !== "lineal") {
      r.paso(`Modelo ${this.transformacion} (${MODELOS[this.transformacion]}): todas las cuentas se hacen con ` +
        `${QUE_SE_TRANSFORMA[this.transformacion]}; x̄, ȳ y las sumas son de esos valores.`);
    }
  }

  ajuste(alpha = 0.05, campo = null) {
    const r = new Resultado("Recta de mínimos cuadrados y validación" + (this.transformacion === "lineal" ? "" : ` (${this.transformacion})`));
    const n = this.n, v = this.n - 2;
    this._datos_modelo(r);
    r.paso(`Datos: n = ${n}; x̄ = Σx/n = ${fmt(this.sx)}/${n} = ${fmt(this.xm)}; ȳ = Σy/n = ${fmt(this.sy)}/${n} = ${fmt(this.ym)}.`);
    r.paso(`Sumas de cuadrados: Sxx = Σx² − n·x̄² = ${fmt(this.sxx)} − ${n}·${fmt(this.xm)}² = ${fmt(this.Sxx)}; ` +
      `Syy = Σy² − n·ȳ² = ${fmt(this.syy)} − ${n}·${fmt(this.ym)}² = ${fmt(this.Syy)}; ` +
      `Sxy = Σyx − n·x̄·ȳ = ${fmt(this.sxy)} − ${n}·${fmt(this.xm)}·${fmt(this.ym)} = ${fmt(this.Sxy)}.`);
    const [yy, xx] = RECTA[this.transformacion];
    r.paso("Recta de mínimos cuadrados (la que hace mínima la suma de los desvíos al cuadrado): " +
      `pendiente b1 = Sxy/Sxx = ${fmt(this.Sxy)}/${fmt(this.Sxx)} = ${fmt(this.b1)}; ` +
      `ordenada b0 = ȳ − b1·x̄ = ${fmt(this.ym)} − (${fmt(this.b1)})·${fmt(this.xm)} = ${fmt(this.b0)} ` +
      `→ ${yy} = ${fmt(this.b0)} + (${fmt(this.b1)})·${xx}.`);
    if (this.transformacion === "lineal") {
      r.paso(`Se interpretan los estimadores: b1 = ${fmt(this.b1)} → por cada unidad que aumenta x, y ` +
        `${this.b1 >= 0 ? "aumenta" : "disminuye"} en promedio ${fmt(Math.abs(this.b1))}. ` +
        `b0 = ${fmt(this.b0)} → valor medio de y cuando x = 0 (solo tiene sentido físico si x = 0 está ` +
        "dentro o cerca del rango de los datos).");
    }
    r.paso("Desvío de la regresión (cuánto se apartan los puntos de la recta): S = √((Σy² − b0·Σy − b1·Σyx)/(n − 2)) " +
      `= √((${fmt(this.syy)} − (${fmt(this.b0)})·${fmt(this.sy)} − (${fmt(this.b1)})·${fmt(this.sxy)})/${v}) ` +
      `= √(${fmt(this.SCR)}/${v}) = ${fmt(this.S)}. Se divide por n − 2 porque se estimaron dos parámetros (b0 y b1).`);
    r.paso(`Desvío de b1: Sb1 = S/√Sxx = ${fmt(this.S)}/√${fmt(this.Sxx)} = ${fmt(this.Sb1)}.`);
    const tc = this.b1 / this.Sb1;
    const crit = T(1 - alpha, v);
    const existe = Math.abs(tc) > crit;
    r.paso("Criterio 1 (existencia): ¿x influye en y? Si β1 = 0, la recta es horizontal y x no sirve para explicar y. " +
      `H0: β1 = 0. El estadístico tc = b1/Sb1 = ${fmt(this.b1)}/${fmt(this.Sb1)} = ${fmt(tc)} tiene distribución t ` +
      `con ν = n − 2 = ${v}; según el apunte se compara con t(1−α; n−2) = t(${fmt(1 - alpha, 3)}; ${v}) = ${fmt(crit)}. ` +
      (existe ? `|tc| = ${fmt(Math.abs(tc))} > ${fmt(crit)} → se rechaza H0: existe relación lineal.`
        : `|tc| = ${fmt(Math.abs(tc))} ≤ ${fmt(crit)} → no se rechaza H0: no se puede asegurar que exista relación lineal.`));
    r.paso(`Coeficiente de correlación: r = Sxy/√(Sxx·Syy) = ${fmt(this.Sxy)}/√(${fmt(this.Sxx)}·${fmt(this.Syy)}) = ${fmt(this.r)}. ` +
      `Signo ${this.r >= 0 ? "positivo: cuando x sube, y sube" : "negativo: cuando x sube, y baja"}. ` +
      (Math.abs(this.r) >= 0.7 ? "|r| ≥ 0,7 → relación fuerte (criterio del apunte)."
        : "|r| < 0,7 → relación débil (el apunte pide |r| ≥ 0,7)."));
    const r2 = this.r ** 2;
    let txt = `Criterio 2 (fuerza): r² = ${_p(this.r)}² = ${fmt(r2)} → la influencia porcentual de x es ${fmt(100 * r2, 2)} %: ` +
      `ese porcentaje de la variación de y se explica por x; el ${fmt(100 * (1 - r2), 2)} % restante se debe a otros factores.`;
    if (campo) {
      if (!(campo in R2_MIN)) throw new ErrorPy("KeyError", pyRepr(campo));
      txt += ` Mínimo para ${campo}: ${fmt(R2_MIN[campo])} → ${r2 >= R2_MIN[campo] ? "cumple" : "no cumple"}.`;
    } else {
      txt += " Mínimos: 0,4 social; 0,6 econometría; 0,8 procesos industriales; 0,9 cualquier campo.";
    }
    r.paso(txt);
    r.decision = existe ? RECHAZA + ": existe relación lineal" : NO_RECHAZA;
    r.plantear("β1", "=", 0, `α = ${fmt(alpha)}; ν = n − 2 = ${v}`);
    r.critico = `tc = b1/Sb1 = ${fmt(this.b1)}/${fmt(this.Sb1)} = ${fmt(tc)}; t(${fmt(1 - alpha, 3)}; ${v}) = ${fmt(crit)}`;
    r.cr = `Si |tc| > ${fmt(crit)} → R. H0`;
    r.conclusion = existe
      ? `Se rechaza H0: existe relación lineal; r = ${fmt(this.r)}, r² = ${fmt(r2)}` +
        (Math.abs(this.r) >= 0.7 ? " (relación fuerte)." : " (relación débil: |r| < 0,7).")
      : "No se rechaza H0: no se puede asegurar que exista relación lineal.";
    r.valores = { b0: this.b0, b1: this.b1, S: this.S, Sb1: this.Sb1, r: this.r, r2, tc, t_critico: crit };
    if (this.transformacion === "doble_log") {
      r.paso(`Doble log: ŷ = e^b0·x^b1 = ${fmt(Math.exp(this.b0))}·x^${fmt(this.b1)}. b1 es la elasticidad: ` +
        `si x aumenta un 1 %, y cambia en promedio un ${fmt(this.b1)} %.`);
      r.valores.beta0 = Math.exp(this.b0);
    } else if (this.transformacion === "log_lineal") {
      r.paso(`Log-lineal: ŷ = e^b0·(e^b1)^x; (e^b1 − 1)·100 = ${fmt((Math.exp(this.b1) - 1) * 100)} % de cambio ` +
        "en y por cada unidad que aumenta x.");
    } else if (this.transformacion === "lineal_log") {
      r.paso(`Lineal-log: b1/100 = ${fmt(this.b1 / 100)} de cambio en y por cada 1 % que aumenta x.`);
    }
    if (existe) {
      const entre = this.transformacion === "lineal" ? "x e y" : QUE_SE_TRANSFORMA[this.transformacion];
      r.paso(`Se interpreta: existe relación lineal entre ${entre} (${Math.abs(this.r) >= 0.7 ? "fuerte" : "débil"}, ` +
        `r = ${fmt(this.r)}), y x explica el ${fmt(100 * r2, 2)} % de la variación de y.`);
    } else {
      r.paso("Se interpreta: con estos datos no se puede asegurar que x influya en y; la recta no sirve para estimar.");
    }
    return r;
  }

  ic_rho(conf = 0.95) {
    const a = alfa_de_conf(conf);
    const z = 0.5 * Math.log((1 + this.r) / (1 - this.r));
    const zq = Z(1 - a / 2);
    const d = zq / Math.sqrt(this.n - 3);
    const back = (w) => (Math.exp(2 * w) - 1) / (Math.exp(2 * w) + 1);
    const A = back(z - d), B = back(z + d);
    const r = new Resultado("Intervalo para ρ (Fisher Z) y ρ²");
    r.paso(`Datos: r = ${fmt(this.r)}; n = ${this.n}; 1 − α = ${nc(a)} → α = ${fmt(a)}. ρ es la correlación de la ` +
      "población; r, la de la muestra.");
    r.paso("r no tiene distribución Normal (está acotado entre −1 y 1 y es asimétrico), por eso se usa la transformación " +
      "Z de Fisher, que sí es aproximadamente Normal, con desvío 1/√(n − 3).");
    r.paso(`Z = ½·ln((1 + r)/(1 − r)) = ½·ln((1 + ${_p(this.r)})/(1 − ${_p(this.r)})) = ${fmt(z)}.`);
    r.paso(`Intervalo bilateral: α/2 en cada cola → Z(1−α/2) = Z(${fmt(1 - a / 2, 3)}) = ${fmt(zq)}. ` +
      `Error: Z(1−α/2)/√(n − 3) = ${fmt(zq)}/√${this.n - 3} = ${fmt(d)}.`);
    r.paso(`Límites en la escala de Z: ${fmt(z)} − ${fmt(d)} = ${fmt(z - d)}; ${fmt(z)} + ${fmt(d)} = ${fmt(z + d)}.`);
    r.paso(`Se vuelve a la escala de ρ con ρ = (e^(2Z) − 1)/(e^(2Z) + 1): A = ${fmt(A)}; B = ${fmt(B)}.`);
    let lo, hi;
    if (A * B > 0) [lo, hi] = [A * A, B * B].sort((u, w) => u - w);
    else { lo = 0.0; hi = Math.max(A * A, B * B); }
    r.paso(`ρ² se obtiene elevando al cuadrado los límites: ρ² ∈ [${fmt(lo)}; ${fmt(hi)}]` +
      (A * B <= 0 ? " (el intervalo de ρ incluye el 0, así que el mínimo de ρ² es 0)." : "."));
    r.paso(`Se interpreta: con ${fmt(100 * (1 - a))} % de confianza, la correlación de la población está entre ` +
      `${fmt(A)} y ${fmt(B)}` +
      (A * B <= 0 ? ", y como el intervalo incluye el 0 no se puede asegurar que haya correlación" : "") +
      `; x explicaría entre el ${fmt(100 * lo, 2)} % y el ${fmt(100 * hi, 2)} % de la variación de y.`);
    r.valores = { A, B, rho2_A: lo, rho2_B: hi };
    r.conclusion = `P(${fmt(A)} ≤ ρ ≤ ${fmt(B)}) = ${nc(a)}\nP(${fmt(lo)} ≤ ρ² ≤ ${fmt(hi)}) = ${nc(a)}`;
    return r;
  }

  ic_b1(conf = 0.95, unilateral = null) {
    const a = alfa_de_conf(conf);
    const v = this.n - 2;
    const r = new Resultado("Intervalo para β1");
    r.paso(`Datos: b1 = ${fmt(this.b1)}; S = ${fmt(this.S)}; Sxx = ${fmt(this.Sxx)}; n = ${this.n}; ` +
      `1 − α = ${nc(a)} → α = ${fmt(a)}.`);
    r.paso("β1 es la pendiente de la población: cuánto cambia en promedio y por cada unidad que aumenta x. " +
      `Se estima con b1; como σ es desconocido, se usa la t de Student con ν = n − 2 = ${v} (se estimaron b0 y b1).`);
    r.paso(`Desvío de b1: Sb1 = S/√Sxx = ${fmt(this.S)}/√${fmt(this.Sxx)} = ${fmt(this.Sb1)}.`);
    const p = unilateral ? 1 - a : 1 - a / 2;
    const t = T(p, v);
    const e = t * this.Sb1;
    if (unilateral) {
      r.paso(`Piden solo el ${unilateral === "inferior" ? "mínimo" : "máximo"} → un solo límite, todo α en una cola: ` +
        `t(1−α; ν) = t(${fmt(p, 3)}; ${v}) = ${fmt(t)}.`);
    } else {
      r.paso(`Intervalo bilateral: α/2 en cada cola → t(1−α/2; ν) = t(${fmt(p, 3)}; ${v}) = ${fmt(t)}.`);
    }
    r.paso(`Error máximo: e = t·Sb1 = ${fmt(t)}·${fmt(this.Sb1)} = ${fmt(e)}.`);
    const pct = fmt(100 * (1 - a));
    const ojo = "Ojo: b1 es negativo (y baja cuando x sube). El límite inferior es la pendiente más negativa, o sea la " +
      "influencia más grande en valor absoluto; si piden la influencia mínima en valor absoluto, es el límite superior.";
    if (unilateral === "inferior") {
      r.paso(`Límite inferior: A = b1 − e = ${fmt(this.b1)} − ${fmt(e)} = ${fmt(this.b1 - e)}.`);
      r.paso(`Se interpreta: con ${pct} % de confianza, por cada unidad que aumenta x, y cambia en promedio por lo ` +
        `menos ${fmt(this.b1 - e)}.` + (this.b1 < 0 ? " " + ojo : ""));
      r.valores = { A: this.b1 - e };
      r.conclusion = `P(β1 ≥ ${fmt(this.b1 - e)}) = ${nc(a)}`;
      return r;
    }
    if (unilateral) {
      r.paso(`Límite superior: B = b1 + e = ${fmt(this.b1)} + ${fmt(e)} = ${fmt(this.b1 + e)}.`);
      r.paso(`Se interpreta: con ${pct} % de confianza, por cada unidad que aumenta x, y cambia en promedio a lo ` +
        `sumo ${fmt(this.b1 + e)}.` + (this.b1 < 0 ? " " + ojo : ""));
      r.valores = { B: this.b1 + e };
      r.conclusion = `P(β1 ≤ ${fmt(this.b1 + e)}) = ${nc(a)}`;
      return r;
    }
    const A = this.b1 - e, B = this.b1 + e;
    r.paso(`Límites: A = b1 − e = ${fmt(this.b1)} − ${fmt(e)} = ${fmt(A)}; B = b1 + e = ${fmt(this.b1)} + ${fmt(e)} = ${fmt(B)}.`);
    const signo = A > 0 ? "Todo el intervalo es positivo: se puede asegurar que y aumenta cuando x aumenta."
      : B < 0 ? "Todo el intervalo es negativo: se puede asegurar que y disminuye cuando x aumenta."
        : "El intervalo incluye el 0: no se puede asegurar que x influya en y.";
    r.paso(`Se interpreta: con ${pct} % de confianza, por cada unidad que aumenta x, y cambia en promedio entre ` +
      `${fmt(A)} y ${fmt(B)}. ${signo}`);
    r.valores = { A, B };
    r.conclusion = `P(${fmt(A)} ≤ β1 ≤ ${fmt(B)}) = ${nc(a)}`;
    return r;
  }

  ensayo_b1(beta10, caso, alpha = 0.05) {
    caso = String(caso).toUpperCase();
    if (!["I", "II", "III"].includes(caso)) throw ValueError(`caso debe ser 'I', 'II' o 'III' (se recibió ${pyRepr(caso)})`);
    const v = this.n - 2;
    const r = new Resultado(`Ensayo sobre β1 (caso ${caso})`);
    r.paso(`Datos: b1 = ${fmt(this.b1)}; S = ${fmt(this.S)}; Sxx = ${fmt(this.Sxx)}; n = ${this.n}; β10 = ${fmt(beta10)}; ` +
      `α = ${fmt(alpha)}. β1 es cuánto cambia en promedio y por cada unidad de x.`);
    r.paso(`Desvío de b1: Sb1 = S/√Sxx = ${fmt(this.S)}/√${fmt(this.Sxx)} = ${fmt(this.Sb1)}. Si H0 es cierta, ` +
      `(b1 − β10)/Sb1 tiene distribución t con ν = n − 2 = ${v}.`);
    if (caso === "III") {
      const p = 1 - alpha / 2;
      const t = T(p, v);
      const q = t * this.Sb1;
      const b1 = beta10 - q, b2 = beta10 + q;
      r.paso(`Caso III (H0 con =): se rechaza si b1 se aleja de β10 hacia cualquier lado → α/2 = ${fmt(alpha / 2)} ` +
        `en cada cola: t(1−α/2; ν) = t(${fmt(p, 3)}; ${v}) = ${fmt(t)}.`);
      r.paso(`Valores críticos: b1c = β10 ∓ t·Sb1 = ${fmt(beta10)} ∓ ${fmt(t)}·${fmt(this.Sb1)} = ${fmt(beta10)} ∓ ${fmt(q)} ` +
        `→ ${fmt(b1)} y ${fmt(b2)}.`);
      r.plantear("β1", "=", beta10, `α = ${fmt(alpha)}; ν = ${v}`);
      r.critico = `b1c = β10 ∓ t(${fmt(p, 3)}; ${v})·Sb1 = ${fmt(beta10)} ∓ ` +
        `${fmt(t)}·${fmt(this.Sb1)} → ${fmt(b1)}; ${fmt(b2)}`;
      r.cr = `Si b1 < ${fmt(b1)} o b1 > ${fmt(b2)} → R. H0`;
      const rej = this.b1 < b1 || this.b1 > b2;
      r.decision = rej ? RECHAZA : NO_RECHAZA;
      r.paso(`Muestra: b1 = ${fmt(this.b1)} ` + (rej ? `está fuera de [${fmt(b1)}; ${fmt(b2)}] → cae en la zona de rechazo`
        : `está dentro de [${fmt(b1)}; ${fmt(b2)}] → no cae en la zona de rechazo`) + ` → ${r.decision}.`);
      r.concluir();
      r.valores = { b1c_inf: b1, b1c_sup: b2, b1: this.b1 };
      return r;
    }
    const p = 1 - alpha;
    const t = T(p, v);
    const q = t * this.Sb1;
    const bc = caso === "I" ? beta10 + q : beta10 - q;
    const rej = caso === "I" ? this.b1 > bc : this.b1 < bc;
    const sg = caso === "I" ? "+" : "−";
    if (caso === "I") {
      r.paso(`Caso I (H0 con ≤): se quiere probar que β1 es MAYOR que ${fmt(beta10)} → se rechaza H0 si b1 sale bastante ` +
        `más grande → zona de rechazo en la cola derecha, con todo α = ${fmt(alpha)} en esa cola: ` +
        `t(1−α; ν) = t(${fmt(p, 3)}; ${v}) = ${fmt(t)}.`);
    } else {
      r.paso(`Caso II (H0 con ≥): se quiere probar que β1 es MENOR que ${fmt(beta10)} → se rechaza H0 si b1 sale bastante ` +
        `más chico → zona de rechazo en la cola izquierda, con todo α = ${fmt(alpha)} en esa cola: ` +
        `t(1−α; ν) = t(${fmt(p, 3)}; ${v}) = ${fmt(t)}.`);
    }
    r.paso(`Valor crítico: b1c = β10 ${sg} t·Sb1 = ${fmt(beta10)} ${sg} ${fmt(t)}·${fmt(this.Sb1)} = ${fmt(bc)}.`);
    r.plantear("β1", caso === "I" ? "≤" : "≥", beta10, `α = ${fmt(alpha)}; ν = ${v}`);
    r.critico = `b1c = β10 ${sg} t(${fmt(p, 3)}; ${v})·Sb1 = ${fmt(beta10)} ` +
      `${sg} ${fmt(t)}·${fmt(this.Sb1)} = ${fmt(bc)}`;
    r.cr = `Si b1 ${caso === "I" ? ">" : "<"} ${fmt(bc)} → R. H0`;
    r.decision = rej ? RECHAZA : NO_RECHAZA;
    const op = caso === "I" ? (rej ? ">" : "≤") : (rej ? "<" : "≥");
    r.paso(`Muestra: b1 = ${fmt(this.b1)} ${op} b1c = ${fmt(bc)} → ` +
      (rej ? "cae en la zona de rechazo" : "no cae en la zona de rechazo") + ` → ${r.decision}.`);
    r.concluir();
    r.valores = { b1c: bc, b1: this.b1 };
    return r;
  }

  intervalo_y(x0, conf = 0.95, prediccion = false, unilateral = null) {
    const a = alfa_de_conf(conf);
    const logx = this.transformacion === "doble_log" || this.transformacion === "lineal_log";
    const logy = this.transformacion === "doble_log" || this.transformacion === "log_lineal";
    const xt = logx ? Math.log(x0) : x0;
    const y0 = this.b0 + this.b1 * xt;
    const h = Math.sqrt((prediccion ? 1 : 0) + 1 / this.n + (xt - this.xm) ** 2 / this.Sxx);
    const p = unilateral ? 1 - a : 1 - a / 2;
    const e = T(p, this.n - 2) * this.S * h;
    const A = y0 - e, B = y0 + e;
    const r = new Resultado((prediccion ? "Predicción individual" : "Intervalo de la media de y") + ` en x0 = ${fmt(x0)}`);
    const v = this.n - 2;
    const t = T(p, v);
    r.paso(`Datos: x0 = ${fmt(x0)}; n = ${this.n}; 1 − α = ${nc(a)} → α = ${fmt(a)}. De la recta: b0 = ${fmt(this.b0)}; ` +
      `b1 = ${fmt(this.b1)}; S = ${fmt(this.S)}; x̄ = ${fmt(this.xm)}; Sxx = Σx² − n·x̄² = ${fmt(this.Sxx)}.`);
    if (logx) r.paso(`La recta se ajustó con ln(x): x0 se transforma igual → ln(${fmt(x0)}) = ${fmt(xt)}.`);
    const que = prediccion ? "un valor individual de y (una sola observación nueva)"
      : "el valor medio de y (el promedio de todas las observaciones con ese x)";
    r.paso(`Se pide ${que} cuando x = ${fmt(x0)}. Estimador puntual (se reemplaza x0 en la recta): ` +
      `ŷ0 = b0 + b1·${logx ? "ln(x0)" : "x0"} = ${fmt(this.b0)} + (${fmt(this.b1)})·${fmt(xt)} = ${fmt(y0)}.`);
    const cola = unilateral
      ? `un solo límite → todo α en una cola: t(1−α; ν) = t(${fmt(p, 3)}; ${v}) = ${fmt(t)}`
      : `intervalo bilateral → α/2 en cada cola: t(1−α/2; ν) = t(${fmt(p, 3)}; ${v}) = ${fmt(t)}`;
    r.paso(`σ es desconocido (se estima con S) → t de Student con ν = n − 2 = ${v} (se estimaron b0 y b1); ${cola}.`);
    const uno = prediccion ? "1 + " : "";
    r.paso(`Desvío del estimador: S·√(${uno}1/n + (x0 − x̄)²/Sxx) = ${fmt(this.S)}·√(${uno}1/${this.n} + ` +
      `(${fmt(xt)} − ${fmt(this.xm)})²/${fmt(this.Sxx)}) = ${fmt(this.S)}·${fmt(h)} = ${fmt(this.S * h)}.` +
      (prediccion ? " El «1 +» suma la dispersión de un valor individual alrededor de la recta: por eso la predicción es " +
        "más ancha que el intervalo de la media." : "") +
      " Cuanto más lejos está x0 de x̄, más ancho sale el intervalo.");
    r.paso(`Error máximo: e = t·S·√(…) = ${fmt(t)}·${fmt(this.S * h)} = ${fmt(e)}.`);
    const back = logy ? (w) => Math.exp(w) : (w) => w;
    const quien = prediccion ? "y" : "μy";
    if (unilateral === "inferior") r.paso(`Límite inferior (mínimo): A = ŷ0 − e = ${fmt(y0)} − ${fmt(e)} = ${fmt(A)}.`);
    else if (unilateral === "superior") r.paso(`Límite superior (máximo): B = ŷ0 + e = ${fmt(y0)} + ${fmt(e)} = ${fmt(B)}.`);
    else r.paso(`Límites: A = ŷ0 − e = ${fmt(y0)} − ${fmt(e)} = ${fmt(A)}; B = ŷ0 + e = ${fmt(y0)} + ${fmt(e)} = ${fmt(B)}.`);
    if (logy) {
      const partes = [["ŷ0", y0, !unilateral], ["A", A, unilateral !== "superior"], ["B", B, unilateral !== "inferior"]]
        .filter(([, , ok]) => ok).map(([k, w]) => `${k} = e^${fmt(w)} = ${fmt(Math.exp(w))}`);
      r.paso("La recta se ajustó con ln(y): se des-transforma con e^( ) → " + partes.join("; ") + ".");
    }
    const sujeto = prediccion ? `una observación individual con x = ${fmt(x0)} tendrá y` : `el valor medio de y para x = ${fmt(x0)}`;
    const pct = fmt(100 * (1 - a));
    if (unilateral === "inferior") {
      r.valores = { A: back(A) };
      r.paso(`Se interpreta: con ${pct} % de confianza, ${sujeto} ${prediccion ? "como mínimo" : "es por lo menos"} ${fmt(back(A))}.`);
      r.conclusion = `P(${quien} ≥ ${fmt(back(A))} / x0 = ${fmt(x0)}) = ${nc(a)}`;
    } else if (unilateral === "superior") {
      r.valores = { B: back(B) };
      r.paso(`Se interpreta: con ${pct} % de confianza, ${sujeto} ${prediccion ? "como máximo" : "es a lo sumo"} ${fmt(back(B))}.`);
      r.conclusion = `P(${quien} ≤ ${fmt(back(B))} / x0 = ${fmt(x0)}) = ${nc(a)}`;
    } else {
      r.valores = { y0: back(y0), A: back(A), B: back(B) };
      r.paso(`Se interpreta: con ${pct} % de confianza, ${sujeto} ${prediccion ? "entre" : "está entre"} ${fmt(back(A))} y ${fmt(back(B))}.`);
      r.conclusion = `P(${fmt(back(A))} ≤ ${quien} ≤ ${fmt(back(B))} / x0 = ${fmt(x0)}) = ${nc(a)}`;
    }
    return r;
  }
}

export function por_origen(x, y) {
  x = x.map(Number); y = y.map(Number);
  const sxy = npSum(x.map((v, i) => v * y[i])), sxx = npSum(x.map((v) => v * v));
  const b1 = sxy / sxx;
  const r = new Resultado("Recta por el origen");
  r.paso(`Datos: n = ${x.length}. Modelo sin ordenada: ŷ = b1·x (la recta pasa por el punto (0; 0)). Se usa solo si por ` +
    "la lógica del problema y vale 0 cuando x = 0 (ej.: sin producción no hay costo variable).");
  r.paso(`Mínimos cuadrados con b0 = 0: b1 = Σyx/Σx² = ${fmt(sxy)}/${fmt(sxx)} = ${fmt(b1)} → ŷ = ${fmt(b1)}·x.`);
  r.paso("Ojo: si los datos están lejos de x = 0, forzar la recta por el origen puede ajustar bastante peor que la " +
    "recta común con b0; conviene comparar con «Recta de mínimos cuadrados y validación».");
  r.paso("Se interpreta: y es proporcional a x; por cada unidad que aumenta x, y " +
    `${b1 >= 0 ? "aumenta" : "disminuye"} en promedio ${fmt(Math.abs(b1))}.`);
  r.valores = { b1 };
  return r;
}

/** Ajusta lineal, doble log, log-lineal y lineal-log; se elige el de mayor |r|. */
export function comparar_modelos(x, y) {
  const r = new Resultado("Comparación de modelos linealizables");
  r.paso("Se prueban los cuatro modelos linealizables del apunte: a cada uno se le ajusta una recta con los datos " +
    "transformados y se mira cuán bien quedan alineados los puntos (|r|).");
  const mejores = [];
  for (const t of ["lineal", "doble_log", "log_lineal", "lineal_log"]) {
    try {
      const m = new Simple(x, y, null, null, null, null, null, null, t);
      mejores.push([Math.abs(m.r), t]);
      r.paso(`${t} (${MODELOS[t]}): r = ${fmt(m.r)}; r² = ${fmt(m.r ** 2)}; b0 = ${fmt(m.b0)}; b1 = ${fmt(m.b1)}.`);
    } catch (e) {
      if (!(e instanceof ErrorPy && e.tipo === "ValueError")) throw e;
      r.paso(`${t} (${MODELOS[t]}): no aplicable (hay valores ≤ 0 y no se les puede sacar logaritmo).`);
    }
  }
  let mejor = mejores[0];
  for (const m of mejores) if (m[0] > mejor[0] || (m[0] === mejor[0] && m[1] > mejor[1])) mejor = m;
  r.valores = { elegido: mejor[1] };
  r.paso(`Se elige el de mayor |r|: ${mejor[1]}, con |r| = ${fmt(mejor[0])} (es el que mejor se ajusta a una recta).`);
  r.paso(`Después, para validarlo e interpretarlo, usá «Recta de mínimos cuadrados y validación» con transformación = ${mejor[1]}.`);
  return r;
}

// ---------------- Álgebra lineal (lo que usa numpy) ----------------
const transp = (A) => A[0].map((_, j) => A.map((f) => f[j]));
const prod = (A, B) => A.map((f) => B[0].map((_, j) => {
  let s = 0; for (let k = 0; k < f.length; k++) s += f[k] * B[k][j]; return s;
}));
const prodV = (A, v) => A.map((f) => { let s = 0; for (let k = 0; k < f.length; k++) s += f[k] * v[k]; return s; });
// LU con pivoteo parcial (como LAPACK getrf)
function lu(A) {
  const n = A.length, M = A.map((f) => [...f]), piv = [...Array(n).keys()];
  let signo = 1;
  for (let k = 0; k < n; k++) {
    let p = k;
    for (let i = k + 1; i < n; i++) if (Math.abs(M[i][k]) > Math.abs(M[p][k])) p = i;
    if (p !== k) { [M[p], M[k]] = [M[k], M[p]]; [piv[p], piv[k]] = [piv[k], piv[p]]; signo = -signo; }
    if (M[k][k] === 0) continue;
    for (let i = k + 1; i < n; i++) {
      const f = M[i][k] / M[k][k];
      M[i][k] = f;
      for (let j = k + 1; j < n; j++) M[i][j] -= f * M[k][j];
    }
  }
  return { M, piv, signo };
}
export function det(A) {
  const { M, signo } = lu(A);
  let d = signo; for (let i = 0; i < M.length; i++) d *= M[i][i];
  return d;
}
export function inv(A) {
  const n = A.length, { M, piv } = lu(A);
  for (let i = 0; i < n; i++) if (M[i][i] === 0) throw new ErrorPy("LinAlgError", "Singular matrix");
  const X = [];
  for (let c = 0; c < n; c++) {
    const b = piv.map((p) => (p === c ? 1 : 0));
    const y = new Array(n);
    for (let i = 0; i < n; i++) { let s = b[i]; for (let j = 0; j < i; j++) s -= M[i][j] * y[j]; y[i] = s; }
    const x = new Array(n);
    for (let i = n - 1; i >= 0; i--) { let s = y[i]; for (let j = i + 1; j < n; j++) s -= M[i][j] * x[j]; x[i] = s / M[i][i]; }
    X.push(x);
  }
  return transp(X);
}
// np.corrcoef de filas (variables)
export function corrcoef(filas) {
  const n = filas[0].length;
  const c = filas.map((f) => { const m = npMean(f); return f.map((v) => v - m); });
  const cov = c.map((a) => c.map((b) => npSum(a.map((v, i) => v * b[i])) / (n - 1)));
  const d = cov.map((f, i) => Math.sqrt(f[i]));
  return cov.map((f, i) => f.map((v, j) => Math.max(-1, Math.min(1, v / d[i] / d[j]))));
}

function _ajustar(X, y) { // X: filas = observaciones
  const M = y.map((_, i) => [1, ...X[i]]);
  const Mt = transp(M);
  const MtMi = inv(prod(Mt, M));
  const b = prodV(prod(MtMi, Mt), y);
  const e = y.map((v, i) => v - prodV([M[i]], b)[0]);
  const H = prod(prod(M, MtMi), Mt);
  const sse = e.reduce((s, v) => s + v * v, 0);
  const press = npSum(e.map((v, i) => (v / (1 - H[i][i])) ** 2));
  return [M, b, sse, MtMi, press];
}
function combinaciones(n, m) {
  const out = [];
  const rec = (ini, act) => {
    if (act.length === m) { out.push([...act]); return; }
    for (let i = ini; i < n; i++) { act.push(i); rec(i + 1, act); act.pop(); }
  };
  rec(0, []);
  return out;
}

/** X: una lista por variable (columnas). Exploratorio con todos los modelos y confirmatorio del completo. */
export function multiple(X, y, nombres = null, alpha = 0.05) {
  const Xa = transp(X.map((c) => c.map(Number)));
  y = y.map(Number);
  const n = Xa.length, k = Xa[0].length;
  nombres = nombres && nombres.length ? nombres : Array.from({ length: k }, (_, i) => `x${i + 1}`);
  const ym = npMean(y);
  const sct = npSum(y.map((v) => (v - ym) ** 2));
  const [, , scrF] = _ajustar(Xa, y);
  const S2F = scrF / (n - k - 1);
  const r = new Resultado("Regresión múltiple");
  r.paso(`Datos: n = ${n} observaciones; k = ${k} variables (${nombres.join(", ")}); el modelo completo tiene ` +
    `p = k + 1 = ${k + 1} parámetros (b0 y una b por variable).`);
  r.paso(`Paso 1 — Exploratorio: se ajustan todos los modelos posibles con esas variables (${2 ** k - 1} modelos). ` +
    "Para cada uno: R² = 1 − SCR/SCT; R²aj = 1 − (1 − R²)(n − 1)/(n − p); S² = SCR/(n − p); " +
    "Cp = SCR/S²(completo) − (n − 2p); PRESS = suma de los cuadrados de los errores de predicción al dejar afuera cada dato; " +
    "DET = determinante de la matriz de correlación entre las x del modelo.");
  r.paso("Cómo se lee: DET ≤ 0,1 → multicolinealidad (las x están muy correlacionadas entre sí y los b no son " +
    "confiables) → se descarta. Cp/p ≥ 5 → modelo sesgado (le faltan variables importantes) → se descarta. " +
    "Entre los que quedan conviene el de R² ajustado más alto y S² y PRESS más bajos.");
  const tabla = [];
  for (let m = 1; m <= k; m++) {
    for (const cols of combinaciones(k, m)) {
      const sub = Xa.map((f) => cols.map((c) => f[c]));
      const [, , scr, , press] = _ajustar(sub, y);
      const p = m + 1;
      const R2 = 1 - scr / sct;
      const R2a = 1 - (1 - R2) * (n - 1) / (n - p);
      const cp = scr / S2F - (n - 2 * p);
      const dt = m > 1 ? det(corrcoef(cols.map((c) => Xa.map((f) => f[c])))) : 1.0;
      const nom = cols.map((c) => nombres[c]).join("+");
      tabla.push({ modelo: nom, "Cp/p": cp / p, R2, R2aj: R2a, S2: scr / (n - p), PRESS: press, DET: dt });
      const motivo = dt <= 0.1 ? "descartado (DET ≤ 0,1)" : cp / p >= 5 ? "descartado (Cp/p ≥ 5)" : "candidato";
      r.paso(`   ${nom}: Cp/p = ${fmt(cp / p)}; R² = ${fmt(R2)}; R²aj = ${fmt(R2a)}; S² = ${fmt(scr / (n - p))}; ` +
        `PRESS = ${fmt(press)}; DET = ${fmt(dt)} → ${motivo}.`);
    }
  }
  const [, b, scr, MtMi] = _ajustar(Xa, y);
  const p = k + 1;
  const R2 = 1 - scr / sct;
  const S = Math.sqrt(scr / (n - p));
  const Fc = (R2 / k) / ((1 - R2) / (n - p));
  const Fq = F(1 - alpha, k, n - p);
  const R2aj = 1 - (1 - R2) * (n - 1) / (n - p);
  const ec = b.slice(1).map((v, i) => `${v >= 0 ? "+" : "−"} ${fmt(Math.abs(v))}·${nombres[i]}`).join(" ");
  r.paso(`Paso 2 — Confirmatorio del modelo completo. Coeficientes: b = (${b.map((v) => fmt(v)).join("; ")}) ` +
    `→ ŷ = ${fmt(b[0])} ${ec}.`);
  r.paso("Se interpretan los coeficientes: cada bᵢ es cuánto cambia en promedio y si xᵢ aumenta una unidad y las " +
    "demás variables quedan fijas.");
  r.paso(`Variación total SCT = Σ(y − ȳ)² = ${fmt(sct)}; no explicada SCR = Σ(y − ŷ)² = ${fmt(scr)}. ` +
    `R² = 1 − SCR/SCT = 1 − ${fmt(scr)}/${fmt(sct)} = ${fmt(R2)} → el modelo explica el ${fmt(100 * R2, 2)} % de la ` +
    `variación de y. R²aj = 1 − (1 − R²)(n − 1)/(n − p) = ${fmt(R2aj)} (corrige R² por la cantidad de variables).`);
  r.paso(`F global (¿sirve alguna variable?): H0: todos los βᵢ = 0. Fc = (R²/k)/((1−R²)/(n−p)) = ${fmt(Fc)} vs ` +
    `F(1−α; ${k}; ${n - p}) = ${fmt(Fq)} → ` +
    (Fc > Fq ? "se rechaza H0: alguna variable aporta." : "no se rechaza H0: ninguna variable aporta con seguridad.") +
    " Según el apunte esta prueba no es robusta: hay que mirar cada variable con su t.");
  const crit = T(1 - alpha, n - p);
  r.paso(`Ensayo de cada variable: H0: βᵢ = 0 (la variable no aporta). S = √(SCR/(n − p)) = √(${fmt(scr)}/${n - p}) = ${fmt(S)}; ` +
    "Sb = S·√Cᵢᵢ (Cᵢᵢ: diagonal de (XᵀX)⁻¹); tc = b/Sb; se compara |tc| con t(1−α; n−p) = " +
    `t(${fmt(1 - alpha, 3)}; ${n - p}) = ${fmt(crit)}.`);
  const tind = {};
  for (let i = 0; i < k; i++) {
    const Sb = S * Math.sqrt(MtMi[i + 1][i + 1]);
    const t = b[i + 1] / Sb;
    tind[nombres[i]] = t;
    r.paso(`${nombres[i]}: Sb = ${fmt(Sb)}; tc = ${fmt(b[i + 1])}/${fmt(Sb)} = ${fmt(t)}; |tc| ` +
      (Math.abs(t) > crit ? `> ${fmt(crit)} → aporta.` : `≤ ${fmt(crit)} → NO aporta: sacarla y reajustar el modelo sin ella.`));
  }
  const parciales = {};
  for (let i = 0; i < k; i++) {
    const ri2 = corrcoef([Xa.map((f) => f[i]), y])[0][1] ** 2;
    parciales[nombres[i]] = 1 - (1 - R2) / (1 - ri2);
  }
  r.paso("R² parciales según el apunte, R²xi = 1 − (1 − R²)/(1 − rᵢ²) con rᵢ² del modelo simple con xᵢ: " +
    Object.entries(parciales).map(([k_, v]) => `${k_}: ${fmt(v)}`).join("; ") + ".");
  r.valores = { b: [...b], R2, R2aj, F: Fc, t: tind, parciales, tabla };
  return r;
}
