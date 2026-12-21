"""Temas VII y VIII – Regresión y correlación simple y múltiple."""
from __future__ import annotations

import itertools
import math

import numpy as np

from .core import nc, NO_RECHAZA, RECHAZA, F, Resultado, T, Z, alfa_de_conf, fmt

R2_MIN = {"social": 0.4, "econometria": 0.6, "industrial": 0.8, "cualquiera": 0.9}
MODELOS = {"lineal": "ŷ = b0 + b1·x", "doble_log": "ln ŷ = b0 + b1·ln x → ŷ = e^b0·x^b1",
           "log_lineal": "ln ŷ = b0 + b1·x → ŷ = e^b0·(e^b1)^x", "lineal_log": "ŷ = b0 + b1·ln x"}
QUE_SE_TRANSFORMA = {"doble_log": "ln(x) y ln(y)", "log_lineal": "x y ln(y)", "lineal_log": "ln(x) e y"}
RECTA = {"lineal": ("ŷ", "x"), "doble_log": ("ln ŷ", "ln x"), "log_lineal": ("ln ŷ", "x"), "lineal_log": ("ŷ", "ln x")}


def _p(x) -> str:
    """El número entre paréntesis si es negativo (para que no quede «1 + -0,89»)."""
    return f"({fmt(x)})" if x < 0 else fmt(x)


class Simple:
    """Regresión lineal simple y = b0 + b1·x. Se construye con datos (x, y) o con las sumas."""

    def __init__(self, x=None, y=None, *, n=None, sx=None, sy=None, sxx=None, syy=None, sxy=None, transformacion: str = "lineal"):
        self.transformacion = transformacion
        if x is not None:
            x, y = np.asarray(x, float), np.asarray(y, float)
            if (transformacion in ("doble_log", "lineal_log") and (x <= 0).any()) or (transformacion in ("doble_log", "log_lineal") and (y <= 0).any()):
                raise ValueError("La transformación logarítmica requiere valores positivos")
            if transformacion in ("doble_log", "lineal_log"):
                x = np.log(x)
            if transformacion in ("doble_log", "log_lineal"):
                y = np.log(y)
            n, sx, sy, sxx, syy, sxy = len(x), x.sum(), y.sum(), (x * x).sum(), (y * y).sum(), (x * y).sum()
        self.n, self.sx, self.sy, self.sxx, self.syy, self.sxy = n, sx, sy, sxx, syy, sxy
        self.xm, self.ym = sx / n, sy / n
        self.Sxx = sxx - n * self.xm ** 2
        self.Syy = syy - n * self.ym ** 2
        self.Sxy = sxy - n * self.xm * self.ym
        self.b1 = self.Sxy / self.Sxx
        self.b0 = self.ym - self.b1 * self.xm
        self.SCR = syy - self.b0 * sy - self.b1 * sxy
        self.S = math.sqrt(self.SCR / (n - 2))
        self.Sb1 = self.S / math.sqrt(self.Sxx)
        self.r = self.Sxy / math.sqrt(self.Sxx * self.Syy)

    def _datos_modelo(self, r: Resultado) -> None:
        """Si la recta se ajustó con logaritmos, lo aclara antes de las cuentas."""
        if self.transformacion != "lineal":
            r.paso(f"Modelo {self.transformacion} ({MODELOS[self.transformacion]}): todas las cuentas se hacen con "
                   f"{QUE_SE_TRANSFORMA[self.transformacion]}; x̄, ȳ y las sumas son de esos valores.")

    # ----- ajuste y validación -----
    def ajuste(self, alpha: float = 0.05, campo: str | None = None) -> Resultado:
        r = Resultado("Recta de mínimos cuadrados y validación" + ("" if self.transformacion == "lineal" else f" ({self.transformacion})"))
        n, v = self.n, self.n - 2
        self._datos_modelo(r)
        r.paso(f"Datos: n = {n}; x̄ = Σx/n = {fmt(self.sx)}/{n} = {fmt(self.xm)}; ȳ = Σy/n = {fmt(self.sy)}/{n} = {fmt(self.ym)}.")
        r.paso(f"Sumas de cuadrados: Sxx = Σx² − n·x̄² = {fmt(self.sxx)} − {n}·{fmt(self.xm)}² = {fmt(self.Sxx)}; "
               f"Syy = Σy² − n·ȳ² = {fmt(self.syy)} − {n}·{fmt(self.ym)}² = {fmt(self.Syy)}; "
               f"Sxy = Σyx − n·x̄·ȳ = {fmt(self.sxy)} − {n}·{fmt(self.xm)}·{fmt(self.ym)} = {fmt(self.Sxy)}.")
        r.paso(f"Recta de mínimos cuadrados (la que hace mínima la suma de los desvíos al cuadrado): "
               f"pendiente b1 = Sxy/Sxx = {fmt(self.Sxy)}/{fmt(self.Sxx)} = {fmt(self.b1)}; "
               f"ordenada b0 = ȳ − b1·x̄ = {fmt(self.ym)} − ({fmt(self.b1)})·{fmt(self.xm)} = {fmt(self.b0)} "
               f"→ {RECTA[self.transformacion][0]} = {fmt(self.b0)} + ({fmt(self.b1)})·{RECTA[self.transformacion][1]}.")
        if self.transformacion == "lineal":
            r.paso(f"Se interpretan los estimadores: b1 = {fmt(self.b1)} → por cada unidad que aumenta x, y "
                   f"{'aumenta' if self.b1 >= 0 else 'disminuye'} en promedio {fmt(abs(self.b1))}. "
                   f"b0 = {fmt(self.b0)} → valor medio de y cuando x = 0 (solo tiene sentido físico si x = 0 está "
                   f"dentro o cerca del rango de los datos).")
        r.paso(f"Desvío de la regresión (cuánto se apartan los puntos de la recta): S = √((Σy² − b0·Σy − b1·Σyx)/(n − 2)) "
               f"= √(({fmt(self.syy)} − ({fmt(self.b0)})·{fmt(self.sy)} − ({fmt(self.b1)})·{fmt(self.sxy)})/{v}) "
               f"= √({fmt(self.SCR)}/{v}) = {fmt(self.S)}. Se divide por n − 2 porque se estimaron dos parámetros (b0 y b1).")
        r.paso(f"Desvío de b1: Sb1 = S/√Sxx = {fmt(self.S)}/√{fmt(self.Sxx)} = {fmt(self.Sb1)}.")
        tc = self.b1 / self.Sb1
        crit = T(1 - alpha, v)
        existe = abs(tc) > crit
        r.paso(f"Criterio 1 (existencia): ¿x influye en y? Si β1 = 0, la recta es horizontal y x no sirve para explicar y. "
               f"H0: β1 = 0. El estadístico tc = b1/Sb1 = {fmt(self.b1)}/{fmt(self.Sb1)} = {fmt(tc)} tiene distribución t "
               f"con ν = n − 2 = {v}; según el apunte se compara con t(1−α; n−2) = t({fmt(1 - alpha, 3)}; {v}) = {fmt(crit)}. "
               + (f"|tc| = {fmt(abs(tc))} > {fmt(crit)} → se rechaza H0: existe relación lineal." if existe else
                  f"|tc| = {fmt(abs(tc))} ≤ {fmt(crit)} → no se rechaza H0: no se puede asegurar que exista relación lineal."))
        r.paso(f"Coeficiente de correlación: r = Sxy/√(Sxx·Syy) = {fmt(self.Sxy)}/√({fmt(self.Sxx)}·{fmt(self.Syy)}) = {fmt(self.r)}. "
               f"Signo {'positivo: cuando x sube, y sube' if self.r >= 0 else 'negativo: cuando x sube, y baja'}. "
               + ("|r| ≥ 0,7 → relación fuerte (criterio del apunte)." if abs(self.r) >= 0.7
                  else "|r| < 0,7 → relación débil (el apunte pide |r| ≥ 0,7)."))
        r2 = self.r ** 2
        txt = (f"Criterio 2 (fuerza): r² = {_p(self.r)}² = {fmt(r2)} → la influencia porcentual de x es {fmt(100 * r2, 2)} %: "
               f"ese porcentaje de la variación de y se explica por x; el {fmt(100 * (1 - r2), 2)} % restante se debe a otros factores.")
        if campo:
            txt += f" Mínimo para {campo}: {fmt(R2_MIN[campo])} → {'cumple' if r2 >= R2_MIN[campo] else 'no cumple'}."
        else:
            txt += " Mínimos: 0,4 social; 0,6 econometría; 0,8 procesos industriales; 0,9 cualquier campo."
        r.paso(txt)
        r.decision = (RECHAZA + ": existe relación lineal") if existe else NO_RECHAZA
        r.plantear("β1", "=", 0, f"α = {fmt(alpha)}; ν = n − 2 = {v}")
        r.critico = f"tc = b1/Sb1 = {fmt(self.b1)}/{fmt(self.Sb1)} = {fmt(tc)}; t({fmt(1 - alpha, 3)}; {v}) = {fmt(crit)}"
        r.cr = f"Si |tc| > {fmt(crit)} → R. H0"
        r.conclusion = ((f"Se rechaza H0: existe relación lineal; r = {fmt(self.r)}, r² = {fmt(r2)}"
                         + (" (relación fuerte)." if abs(self.r) >= 0.7 else " (relación débil: |r| < 0,7)."))
                        if existe else "No se rechaza H0: no se puede asegurar que exista relación lineal.")
        r.valores = {"b0": self.b0, "b1": self.b1, "S": self.S, "Sb1": self.Sb1, "r": self.r, "r2": r2, "tc": tc, "t_critico": crit}
        if self.transformacion == "doble_log":
            r.paso(f"Doble log: ŷ = e^b0·x^b1 = {fmt(math.exp(self.b0))}·x^{fmt(self.b1)}. b1 es la elasticidad: "
                   f"si x aumenta un 1 %, y cambia en promedio un {fmt(self.b1)} %.")
            r.valores["beta0"] = math.exp(self.b0)
        elif self.transformacion == "log_lineal":
            r.paso(f"Log-lineal: ŷ = e^b0·(e^b1)^x; (e^b1 − 1)·100 = {fmt((math.exp(self.b1) - 1) * 100)} % de cambio "
                   f"en y por cada unidad que aumenta x.")
        elif self.transformacion == "lineal_log":
            r.paso(f"Lineal-log: b1/100 = {fmt(self.b1 / 100)} de cambio en y por cada 1 % que aumenta x.")
        if existe:
            entre = "x e y" if self.transformacion == "lineal" else QUE_SE_TRANSFORMA[self.transformacion]
            r.paso(f"Se interpreta: existe relación lineal entre {entre} ({'fuerte' if abs(self.r) >= 0.7 else 'débil'}, "
                   f"r = {fmt(self.r)}), y x explica el {fmt(100 * r2, 2)} % de la variación de y.")
        else:
            r.paso("Se interpreta: con estos datos no se puede asegurar que x influya en y; la recta no sirve para estimar.")
        return r

    def ic_rho(self, conf: float = 0.95) -> Resultado:
        a = alfa_de_conf(conf)
        z = 0.5 * math.log((1 + self.r) / (1 - self.r))
        zq = Z(1 - a / 2)
        d = zq / math.sqrt(self.n - 3)
        back = lambda w: (math.exp(2 * w) - 1) / (math.exp(2 * w) + 1)
        A, B = back(z - d), back(z + d)
        r = Resultado("Intervalo para ρ (Fisher Z) y ρ²")
        r.paso(f"Datos: r = {fmt(self.r)}; n = {self.n}; 1 − α = {nc(a)} → α = {fmt(a)}. ρ es la correlación de la "
               f"población; r, la de la muestra.")
        r.paso("r no tiene distribución Normal (está acotado entre −1 y 1 y es asimétrico), por eso se usa la transformación "
               "Z de Fisher, que sí es aproximadamente Normal, con desvío 1/√(n − 3).")
        r.paso(f"Z = ½·ln((1 + r)/(1 − r)) = ½·ln((1 + {_p(self.r)})/(1 − {_p(self.r)})) = {fmt(z)}.")
        r.paso(f"Intervalo bilateral: α/2 en cada cola → Z(1−α/2) = Z({fmt(1 - a / 2, 3)}) = {fmt(zq)}. "
               f"Error: Z(1−α/2)/√(n − 3) = {fmt(zq)}/√{self.n - 3} = {fmt(d)}.")
        r.paso(f"Límites en la escala de Z: {fmt(z)} − {fmt(d)} = {fmt(z - d)}; {fmt(z)} + {fmt(d)} = {fmt(z + d)}.")
        r.paso(f"Se vuelve a la escala de ρ con ρ = (e^(2Z) − 1)/(e^(2Z) + 1): A = {fmt(A)}; B = {fmt(B)}.")
        lo, hi = sorted((A * A, B * B)) if A * B > 0 else (0.0, max(A * A, B * B))
        r.paso(f"ρ² se obtiene elevando al cuadrado los límites: ρ² ∈ [{fmt(lo)}; {fmt(hi)}]"
               + (" (el intervalo de ρ incluye el 0, así que el mínimo de ρ² es 0)." if A * B <= 0 else "."))
        r.paso(f"Se interpreta: con {fmt(100 * (1 - a))} % de confianza, la correlación de la población está entre "
               f"{fmt(A)} y {fmt(B)}"
               + (", y como el intervalo incluye el 0 no se puede asegurar que haya correlación" if A * B <= 0 else "")
               + f"; x explicaría entre el {fmt(100 * lo, 2)} % y el {fmt(100 * hi, 2)} % de la variación de y.")
        r.valores = {"A": A, "B": B, "rho2_A": lo, "rho2_B": hi}
        r.conclusion = f"P({fmt(A)} ≤ ρ ≤ {fmt(B)}) = {nc(a)}\nP({fmt(lo)} ≤ ρ² ≤ {fmt(hi)}) = {nc(a)}"
        return r

    def ic_b1(self, conf: float = 0.95, unilateral: str | None = None) -> Resultado:
        """unilateral 'inferior' (valor mínimo de β1) o 'superior' (máximo): un solo límite con t(1−α; n−2)."""
        a = alfa_de_conf(conf)
        v = self.n - 2
        r = Resultado("Intervalo para β1")
        r.paso(f"Datos: b1 = {fmt(self.b1)}; S = {fmt(self.S)}; Sxx = {fmt(self.Sxx)}; n = {self.n}; "
               f"1 − α = {nc(a)} → α = {fmt(a)}.")
        r.paso("β1 es la pendiente de la población: cuánto cambia en promedio y por cada unidad que aumenta x. "
               f"Se estima con b1; como σ es desconocido, se usa la t de Student con ν = n − 2 = {v} (se estimaron b0 y b1).")
        r.paso(f"Desvío de b1: Sb1 = S/√Sxx = {fmt(self.S)}/√{fmt(self.Sxx)} = {fmt(self.Sb1)}.")
        p = 1 - a if unilateral else 1 - a / 2
        t = T(p, v)
        e = t * self.Sb1
        if unilateral:
            r.paso(f"Piden solo el {'mínimo' if unilateral == 'inferior' else 'máximo'} → un solo límite, todo α en una cola: "
                   f"t(1−α; ν) = t({fmt(p, 3)}; {v}) = {fmt(t)}.")
        else:
            r.paso(f"Intervalo bilateral: α/2 en cada cola → t(1−α/2; ν) = t({fmt(p, 3)}; {v}) = {fmt(t)}.")
        r.paso(f"Error máximo: e = t·Sb1 = {fmt(t)}·{fmt(self.Sb1)} = {fmt(e)}.")
        pct = fmt(100 * (1 - a))
        ojo = ("Ojo: b1 es negativo (y baja cuando x sube). El límite inferior es la pendiente más negativa, o sea la "
               "influencia más grande en valor absoluto; si piden la influencia mínima en valor absoluto, es el límite superior.")
        if unilateral == "inferior":
            r.paso(f"Límite inferior: A = b1 − e = {fmt(self.b1)} − {fmt(e)} = {fmt(self.b1 - e)}.")
            r.paso(f"Se interpreta: con {pct} % de confianza, por cada unidad que aumenta x, y cambia en promedio por lo "
                   f"menos {fmt(self.b1 - e)}." + (" " + ojo if self.b1 < 0 else ""))
            r.valores = {"A": self.b1 - e}
            r.conclusion = f"P(β1 ≥ {fmt(self.b1 - e)}) = {nc(a)}"
            return r
        if unilateral:
            r.paso(f"Límite superior: B = b1 + e = {fmt(self.b1)} + {fmt(e)} = {fmt(self.b1 + e)}.")
            r.paso(f"Se interpreta: con {pct} % de confianza, por cada unidad que aumenta x, y cambia en promedio a lo "
                   f"sumo {fmt(self.b1 + e)}." + (" " + ojo if self.b1 < 0 else ""))
            r.valores = {"B": self.b1 + e}
            r.conclusion = f"P(β1 ≤ {fmt(self.b1 + e)}) = {nc(a)}"
            return r
        A, B = self.b1 - e, self.b1 + e
        r.paso(f"Límites: A = b1 − e = {fmt(self.b1)} − {fmt(e)} = {fmt(A)}; B = b1 + e = {fmt(self.b1)} + {fmt(e)} = {fmt(B)}.")
        signo = ("Todo el intervalo es positivo: se puede asegurar que y aumenta cuando x aumenta." if A > 0 else
                 "Todo el intervalo es negativo: se puede asegurar que y disminuye cuando x aumenta." if B < 0 else
                 "El intervalo incluye el 0: no se puede asegurar que x influya en y.")
        r.paso(f"Se interpreta: con {pct} % de confianza, por cada unidad que aumenta x, y cambia en promedio entre "
               f"{fmt(A)} y {fmt(B)}. {signo}")
        r.valores = {"A": A, "B": B}
        r.conclusion = f"P({fmt(A)} ≤ β1 ≤ {fmt(B)}) = {nc(a)}"
        return r

    def ensayo_b1(self, beta10: float, caso: str, alpha: float = 0.05) -> Resultado:
        """caso 'I': H0 β1 ≤ β10; 'II': H0 β1 ≥ β10; 'III': H0 β1 = β10 (bilateral)."""
        caso = caso.upper()
        if caso not in ("I", "II", "III"):
            raise ValueError(f"caso debe ser 'I', 'II' o 'III' (se recibió {caso!r})")
        v = self.n - 2
        r = Resultado(f"Ensayo sobre β1 (caso {caso})")
        r.paso(f"Datos: b1 = {fmt(self.b1)}; S = {fmt(self.S)}; Sxx = {fmt(self.Sxx)}; n = {self.n}; β10 = {fmt(beta10)}; "
               f"α = {fmt(alpha)}. β1 es cuánto cambia en promedio y por cada unidad de x.")
        r.paso(f"Desvío de b1: Sb1 = S/√Sxx = {fmt(self.S)}/√{fmt(self.Sxx)} = {fmt(self.Sb1)}. Si H0 es cierta, "
               f"(b1 − β10)/Sb1 tiene distribución t con ν = n − 2 = {v}.")
        if caso == "III":
            p = 1 - alpha / 2
            t = T(p, v)
            q = t * self.Sb1
            b1, b2 = beta10 - q, beta10 + q
            r.paso(f"Caso III (H0 con =): se rechaza si b1 se aleja de β10 hacia cualquier lado → α/2 = {fmt(alpha / 2)} "
                   f"en cada cola: t(1−α/2; ν) = t({fmt(p, 3)}; {v}) = {fmt(t)}.")
            r.paso(f"Valores críticos: b1c = β10 ∓ t·Sb1 = {fmt(beta10)} ∓ {fmt(t)}·{fmt(self.Sb1)} = {fmt(beta10)} ∓ {fmt(q)} "
                   f"→ {fmt(b1)} y {fmt(b2)}.")
            r.plantear("β1", "=", beta10, f"α = {fmt(alpha)}; ν = {v}")
            r.critico = (f"b1c = β10 ∓ t({fmt(p, 3)}; {v})·Sb1 = {fmt(beta10)} ∓ "
                         f"{fmt(t)}·{fmt(self.Sb1)} → {fmt(b1)}; {fmt(b2)}")
            r.cr = f"Si b1 < {fmt(b1)} o b1 > {fmt(b2)} → R. H0"
            rej = self.b1 < b1 or self.b1 > b2
            r.decision = RECHAZA if rej else NO_RECHAZA
            r.paso(f"Muestra: b1 = {fmt(self.b1)} " + (f"está fuera de [{fmt(b1)}; {fmt(b2)}] → cae en la zona de rechazo"
                   if rej else f"está dentro de [{fmt(b1)}; {fmt(b2)}] → no cae en la zona de rechazo") + f" → {r.decision}.")
            r.concluir()
            r.valores = {"b1c_inf": b1, "b1c_sup": b2, "b1": self.b1}
            return r
        p = 1 - alpha
        t = T(p, v)
        q = t * self.Sb1
        bc = beta10 + q if caso == "I" else beta10 - q
        rej = self.b1 > bc if caso == "I" else self.b1 < bc
        sg = "+" if caso == "I" else "−"
        if caso == "I":
            r.paso(f"Caso I (H0 con ≤): se quiere probar que β1 es MAYOR que {fmt(beta10)} → se rechaza H0 si b1 sale bastante "
                   f"más grande → zona de rechazo en la cola derecha, con todo α = {fmt(alpha)} en esa cola: "
                   f"t(1−α; ν) = t({fmt(p, 3)}; {v}) = {fmt(t)}.")
        else:
            r.paso(f"Caso II (H0 con ≥): se quiere probar que β1 es MENOR que {fmt(beta10)} → se rechaza H0 si b1 sale bastante "
                   f"más chico → zona de rechazo en la cola izquierda, con todo α = {fmt(alpha)} en esa cola: "
                   f"t(1−α; ν) = t({fmt(p, 3)}; {v}) = {fmt(t)}.")
        r.paso(f"Valor crítico: b1c = β10 {sg} t·Sb1 = {fmt(beta10)} {sg} {fmt(t)}·{fmt(self.Sb1)} = {fmt(bc)}.")
        r.plantear("β1", "≤" if caso == "I" else "≥", beta10, f"α = {fmt(alpha)}; ν = {v}")
        r.critico = (f"b1c = β10 {sg} t({fmt(p, 3)}; {v})·Sb1 = {fmt(beta10)} "
                     f"{sg} {fmt(t)}·{fmt(self.Sb1)} = {fmt(bc)}")
        r.cr = f"Si b1 {'>' if caso == 'I' else '<'} {fmt(bc)} → R. H0"
        r.decision = RECHAZA if rej else NO_RECHAZA
        op = (">" if rej else "≤") if caso == "I" else ("<" if rej else "≥")
        r.paso(f"Muestra: b1 = {fmt(self.b1)} {op} b1c = {fmt(bc)} → "
               + ("cae en la zona de rechazo" if rej else "no cae en la zona de rechazo") + f" → {r.decision}.")
        r.concluir()
        r.valores = {"b1c": bc, "b1": self.b1}
        return r

    def intervalo_y(self, x0: float, conf: float = 0.95, prediccion: bool = False, unilateral: str | None = None) -> Resultado:
        """Media de y en x0 (prediccion=False) o valor individual (True). unilateral 'inferior'/'superior'."""
        a = alfa_de_conf(conf)
        xt = math.log(x0) if self.transformacion in ("doble_log", "lineal_log") else x0
        y0 = self.b0 + self.b1 * xt
        h = math.sqrt((1 if prediccion else 0) + 1 / self.n + (xt - self.xm) ** 2 / self.Sxx)
        p = 1 - a if unilateral else 1 - a / 2
        e = T(p, self.n - 2) * self.S * h
        A, B = y0 - e, y0 + e
        r = Resultado(("Predicción individual" if prediccion else "Intervalo de la media de y") + f" en x0 = {fmt(x0)}")
        v = self.n - 2
        t = T(p, v)
        logx = self.transformacion in ("doble_log", "lineal_log")
        logy = self.transformacion in ("doble_log", "log_lineal")
        r.paso(f"Datos: x0 = {fmt(x0)}; n = {self.n}; 1 − α = {nc(a)} → α = {fmt(a)}. De la recta: b0 = {fmt(self.b0)}; "
               f"b1 = {fmt(self.b1)}; S = {fmt(self.S)}; x̄ = {fmt(self.xm)}; Sxx = Σx² − n·x̄² = {fmt(self.Sxx)}.")
        if logx:
            r.paso(f"La recta se ajustó con ln(x): x0 se transforma igual → ln({fmt(x0)}) = {fmt(xt)}.")
        que = ("un valor individual de y (una sola observación nueva)" if prediccion
               else "el valor medio de y (el promedio de todas las observaciones con ese x)")
        r.paso(f"Se pide {que} cuando x = {fmt(x0)}. Estimador puntual (se reemplaza x0 en la recta): "
               f"ŷ0 = b0 + b1·{'ln(x0)' if logx else 'x0'} = {fmt(self.b0)} + ({fmt(self.b1)})·{fmt(xt)} = {fmt(y0)}.")
        cola = (f"un solo límite → todo α en una cola: t(1−α; ν) = t({fmt(p, 3)}; {v}) = {fmt(t)}" if unilateral
                else f"intervalo bilateral → α/2 en cada cola: t(1−α/2; ν) = t({fmt(p, 3)}; {v}) = {fmt(t)}")
        r.paso(f"σ es desconocido (se estima con S) → t de Student con ν = n − 2 = {v} (se estimaron b0 y b1); {cola}.")
        raiz = f"{'1 + ' if prediccion else ''}1/n + (x0 − x̄)²/Sxx"
        num = f"{'1 + ' if prediccion else ''}1/{self.n} + ({fmt(xt)} − {fmt(self.xm)})²/{fmt(self.Sxx)}"
        r.paso(f"Desvío del estimador: S·√({raiz}) = {fmt(self.S)}·√({num}) = {fmt(self.S)}·{fmt(h)} = {fmt(self.S * h)}."
               + (" El «1 +» suma la dispersión de un valor individual alrededor de la recta: por eso la predicción es "
                  "más ancha que el intervalo de la media." if prediccion else "")
               + " Cuanto más lejos está x0 de x̄, más ancho sale el intervalo.")
        r.paso(f"Error máximo: e = t·S·√(…) = {fmt(t)}·{fmt(self.S * h)} = {fmt(e)}.")
        back = (lambda w: math.exp(w)) if logy else (lambda w: w)
        quien = "y" if prediccion else "μy"
        if unilateral == "inferior":
            r.paso(f"Límite inferior (mínimo): A = ŷ0 − e = {fmt(y0)} − {fmt(e)} = {fmt(A)}.")
        elif unilateral == "superior":
            r.paso(f"Límite superior (máximo): B = ŷ0 + e = {fmt(y0)} + {fmt(e)} = {fmt(B)}.")
        else:
            r.paso(f"Límites: A = ŷ0 − e = {fmt(y0)} − {fmt(e)} = {fmt(A)}; B = ŷ0 + e = {fmt(y0)} + {fmt(e)} = {fmt(B)}.")
        if logy:
            r.paso("La recta se ajustó con ln(y): se des-transforma con e^( ) → "
                   + ("; ".join(f"{k} = e^{fmt(w)} = {fmt(math.exp(w))}" for k, w, ok in
                                (("ŷ0", y0, not unilateral), ("A", A, unilateral != "superior"),
                                 ("B", B, unilateral != "inferior")) if ok)) + ".")
        sujeto = (f"una observación individual con x = {fmt(x0)} tendrá y" if prediccion
                  else f"el valor medio de y para x = {fmt(x0)}")
        if unilateral == "inferior":
            r.valores = {"A": back(A)}
            r.paso(f"Se interpreta: con {fmt(100 * (1 - a))} % de confianza, {sujeto} "
                   f"{'como mínimo' if prediccion else 'es por lo menos'} {fmt(back(A))}.")
            r.conclusion = f"P({quien} ≥ {fmt(back(A))} / x0 = {fmt(x0)}) = {nc(a)}"
        elif unilateral == "superior":
            r.valores = {"B": back(B)}
            r.paso(f"Se interpreta: con {fmt(100 * (1 - a))} % de confianza, {sujeto} "
                   f"{'como máximo' if prediccion else 'es a lo sumo'} {fmt(back(B))}.")
            r.conclusion = f"P({quien} ≤ {fmt(back(B))} / x0 = {fmt(x0)}) = {nc(a)}"
        else:
            r.valores = {"y0": back(y0), "A": back(A), "B": back(B)}
            r.paso(f"Se interpreta: con {fmt(100 * (1 - a))} % de confianza, {sujeto} "
                   f"{'entre' if prediccion else 'está entre'} {fmt(back(A))} y {fmt(back(B))}.")
            r.conclusion = f"P({fmt(back(A))} ≤ {quien} ≤ {fmt(back(B))} / x0 = {fmt(x0)}) = {nc(a)}"
        return r


def por_origen(x, y) -> Resultado:
    x, y = np.asarray(x, float), np.asarray(y, float)
    sxy, sxx = float((x * y).sum()), float((x * x).sum())
    b1 = sxy / sxx
    r = Resultado("Recta por el origen")
    r.paso(f"Datos: n = {len(x)}. Modelo sin ordenada: ŷ = b1·x (la recta pasa por el punto (0; 0)). Se usa solo si por "
           f"la lógica del problema y vale 0 cuando x = 0 (ej.: sin producción no hay costo variable).")
    r.paso(f"Mínimos cuadrados con b0 = 0: b1 = Σyx/Σx² = {fmt(sxy)}/{fmt(sxx)} = {fmt(b1)} → ŷ = {fmt(b1)}·x.")
    r.paso("Ojo: si los datos están lejos de x = 0, forzar la recta por el origen puede ajustar bastante peor que la "
           "recta común con b0; conviene comparar con «Recta de mínimos cuadrados y validación».")
    r.paso(f"Se interpreta: y es proporcional a x; por cada unidad que aumenta x, y "
           f"{'aumenta' if b1 >= 0 else 'disminuye'} en promedio {fmt(abs(b1))}.")
    r.valores = {"b1": b1}
    return r


def comparar_modelos(x, y) -> Resultado:
    """Ajusta lineal, doble log, log-lineal y lineal-log; se elige el de mayor |r|."""
    r = Resultado("Comparación de modelos linealizables")
    r.paso("Se prueban los cuatro modelos linealizables del apunte: a cada uno se le ajusta una recta con los datos "
           "transformados y se mira cuán bien quedan alineados los puntos (|r|).")
    mejores = []
    for t in ("lineal", "doble_log", "log_lineal", "lineal_log"):
        try:
            m = Simple(x, y, transformacion=t)
            mejores.append((abs(m.r), t))
            r.paso(f"{t} ({MODELOS[t]}): r = {fmt(m.r)}; r² = {fmt(m.r ** 2)}; b0 = {fmt(m.b0)}; b1 = {fmt(m.b1)}.")
        except ValueError:
            r.paso(f"{t} ({MODELOS[t]}): no aplicable (hay valores ≤ 0 y no se les puede sacar logaritmo).")
    mejor = max(mejores)
    r.valores = {"elegido": mejor[1]}
    r.paso(f"Se elige el de mayor |r|: {mejor[1]}, con |r| = {fmt(mejor[0])} (es el que mejor se ajusta a una recta).")
    r.paso(f"Después, para validarlo e interpretarlo, usá «Recta de mínimos cuadrados y validación» con transformación = {mejor[1]}.")
    return r


# ---------------- Regresión múltiple ----------------
def _ajustar(X: np.ndarray, y: np.ndarray):
    M = np.column_stack([np.ones(len(y)), X])
    MtMi = np.linalg.inv(M.T @ M)
    b = MtMi @ M.T @ y
    e = y - M @ b
    H = M @ MtMi @ M.T
    return M, b, float(e @ e), MtMi, float(((e / (1 - np.diag(H))) ** 2).sum())


def multiple(X: list[list[float]], y: list[float], nombres: list[str] | None = None, alpha: float = 0.05) -> Resultado:
    """X: una lista por variable (columnas). Hace el exploratorio con todos los modelos y el confirmatorio del completo."""
    Xa = np.array(X, float).T
    y = np.asarray(y, float)
    n, k = Xa.shape
    nombres = nombres or [f"x{i + 1}" for i in range(k)]
    sct = float(((y - y.mean()) ** 2).sum())
    _, bF, scrF, _, _ = _ajustar(Xa, y)
    S2F = scrF / (n - k - 1)
    r = Resultado("Regresión múltiple")
    r.paso(f"Datos: n = {n} observaciones; k = {k} variables ({', '.join(nombres)}); el modelo completo tiene "
           f"p = k + 1 = {k + 1} parámetros (b0 y una b por variable).")
    r.paso(f"Paso 1 — Exploratorio: se ajustan todos los modelos posibles con esas variables ({2 ** k - 1} modelos). "
           f"Para cada uno: R² = 1 − SCR/SCT; R²aj = 1 − (1 − R²)(n − 1)/(n − p); S² = SCR/(n − p); "
           f"Cp = SCR/S²(completo) − (n − 2p); PRESS = suma de los cuadrados de los errores de predicción al dejar afuera cada dato; "
           f"DET = determinante de la matriz de correlación entre las x del modelo.")
    r.paso("Cómo se lee: DET ≤ 0,1 → multicolinealidad (las x están muy correlacionadas entre sí y los b no son "
           "confiables) → se descarta. Cp/p ≥ 5 → modelo sesgado (le faltan variables importantes) → se descarta. "
           "Entre los que quedan conviene el de R² ajustado más alto y S² y PRESS más bajos.")
    tabla = []
    for m in range(1, k + 1):
        for cols in itertools.combinations(range(k), m):
            _, b, scr, _, press = _ajustar(Xa[:, cols], y)
            p = m + 1
            R2 = 1 - scr / sct
            R2a = 1 - (1 - R2) * (n - 1) / (n - p)
            cp = scr / S2F - (n - 2 * p)
            det = float(np.linalg.det(np.corrcoef(Xa[:, cols].T))) if m > 1 else 1.0
            nom = "+".join(nombres[c] for c in cols)
            tabla.append({"modelo": nom, "Cp/p": cp / p, "R2": R2, "R2aj": R2a, "S2": scr / (n - p), "PRESS": press, "DET": det})
            motivo = ("descartado (DET ≤ 0,1)" if det <= 0.1 else "descartado (Cp/p ≥ 5)" if cp / p >= 5 else "candidato")
            r.paso(f"   {nom}: Cp/p = {fmt(cp / p)}; R² = {fmt(R2)}; R²aj = {fmt(R2a)}; S² = {fmt(scr / (n - p))}; "
                   f"PRESS = {fmt(press)}; DET = {fmt(det)} → {motivo}.")
    # Confirmatorio del modelo completo
    M, b, scr, MtMi, _ = _ajustar(Xa, y)
    p = k + 1
    R2 = 1 - scr / sct
    S = math.sqrt(scr / (n - p))
    Fc = (R2 / k) / ((1 - R2) / (n - p))
    Fq = F(1 - alpha, k, n - p)
    R2aj = 1 - (1 - R2) * (n - 1) / (n - p)
    ec = " ".join(f"{'+' if float(v) >= 0 else '−'} {fmt(abs(float(v)))}·{nombres[i]}" for i, v in enumerate(b[1:]))
    r.paso(f"Paso 2 — Confirmatorio del modelo completo. Coeficientes: b = ({'; '.join(fmt(float(v)) for v in b)}) "
           f"→ ŷ = {fmt(float(b[0]))} {ec}.")
    r.paso("Se interpretan los coeficientes: cada bᵢ es cuánto cambia en promedio y si xᵢ aumenta una unidad y las "
           "demás variables quedan fijas.")
    r.paso(f"Variación total SCT = Σ(y − ȳ)² = {fmt(sct)}; no explicada SCR = Σ(y − ŷ)² = {fmt(scr)}. "
           f"R² = 1 − SCR/SCT = 1 − {fmt(scr)}/{fmt(sct)} = {fmt(R2)} → el modelo explica el {fmt(100 * R2, 2)} % de la "
           f"variación de y. R²aj = 1 − (1 − R²)(n − 1)/(n − p) = {fmt(R2aj)} (corrige R² por la cantidad de variables).")
    r.paso(f"F global (¿sirve alguna variable?): H0: todos los βᵢ = 0. Fc = (R²/k)/((1−R²)/(n−p)) = {fmt(Fc)} vs "
           f"F(1−α; {k}; {n - p}) = {fmt(Fq)} → "
           + ("se rechaza H0: alguna variable aporta." if Fc > Fq else "no se rechaza H0: ninguna variable aporta con seguridad.")
           + " Según el apunte esta prueba no es robusta: hay que mirar cada variable con su t.")
    crit = T(1 - alpha, n - p)
    r.paso(f"Ensayo de cada variable: H0: βᵢ = 0 (la variable no aporta). S = √(SCR/(n − p)) = √({fmt(scr)}/{n - p}) = {fmt(S)}; "
           f"Sb = S·√Cᵢᵢ (Cᵢᵢ: diagonal de (XᵀX)⁻¹); tc = b/Sb; se compara |tc| con t(1−α; n−p) = "
           f"t({fmt(1 - alpha, 3)}; {n - p}) = {fmt(crit)}.")
    tind = {}
    for i in range(k):
        Sb = S * math.sqrt(MtMi[i + 1, i + 1])
        t = float(b[i + 1] / Sb)
        tind[nombres[i]] = t
        r.paso(f"{nombres[i]}: Sb = {fmt(Sb)}; tc = {fmt(float(b[i + 1]))}/{fmt(Sb)} = {fmt(t)}; |tc| "
               + (f"> {fmt(crit)} → aporta." if abs(t) > crit else f"≤ {fmt(crit)} → NO aporta: sacarla y reajustar el modelo sin ella."))
    parciales = {}
    for i in range(k):
        ri2 = float(np.corrcoef(Xa[:, i], y)[0, 1] ** 2)
        parciales[nombres[i]] = 1 - (1 - R2) / (1 - ri2)
    r.paso("R² parciales según el apunte, R²xi = 1 − (1 − R²)/(1 − rᵢ²) con rᵢ² del modelo simple con xᵢ: "
           + "; ".join(f"{k_}: {fmt(v)}" for k_, v in parciales.items())
           + ".")
    r.valores = {"b": [float(v) for v in b], "R2": R2, "R2aj": R2aj, "F": Fc, "t": tind, "parciales": parciales, "tabla": tabla}
    return r
