"""Temas VII y VIII – Regresión y correlación simple y múltiple."""
from __future__ import annotations

import itertools
import math

import numpy as np

from .core import nc, NO_RECHAZA, RECHAZA, F, Resultado, T, Z, alfa_de_conf, fmt

R2_MIN = {"social": 0.4, "econometria": 0.6, "industrial": 0.8, "cualquiera": 0.9}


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

    # ----- ajuste y validación -----
    def ajuste(self, alpha: float = 0.05, campo: str | None = None) -> Resultado:
        r = Resultado("Recta de mínimos cuadrados y validación" + ("" if self.transformacion == "lineal" else f" ({self.transformacion})"))
        r.paso(f"n = {self.n}; x̄ = {fmt(self.xm)}; ȳ = {fmt(self.ym)}; Σx² − nx̄² = {fmt(self.Sxx)}; Σyx − nȳx̄ = {fmt(self.Sxy)}.")
        r.paso(f"b1 = {fmt(self.b1)}; b0 = {fmt(self.b0)} → ŷ = {fmt(self.b0)} + ({fmt(self.b1)})·x.")
        r.paso(f"S = √((Σy² − b0Σy − b1Σyx)/(n−2)) = {fmt(self.S)}; Sb1 = {fmt(self.Sb1)}.")
        tc = self.b1 / self.Sb1
        crit = T(1 - alpha, self.n - 2)
        existe = abs(tc) > crit
        r.paso(f"Criterio 1 (existencia): H0 β1 = 0. tc = b1/Sb1 = {fmt(tc)}; |tc| {'>' if existe else '≤'} t(1−α; n−2) = {fmt(crit)} (fractil 1−α, según apunte).")
        r.paso(f"r = {fmt(self.r)} ({'|r| ≥ 0,7' if abs(self.r) >= 0.7 else '|r| < 0,7: relación débil'}).")
        r2 = self.r ** 2
        txt = f"Criterio 2 (fuerza): r² = {fmt(r2)}."
        if campo:
            txt += f" Mínimo para {campo}: {R2_MIN[campo]} → {'cumple' if r2 >= R2_MIN[campo] else 'no cumple'}."
        else:
            txt += " Mínimos: 0,4 social; 0,6 econometría; 0,8 procesos industriales; 0,9 cualquier campo."
        r.paso(txt)
        r.decision = (RECHAZA + ": existe relación lineal") if existe else NO_RECHAZA
        r.plantear("β1", "=", 0, f"α = {fmt(alpha)}; ν = n − 2 = {self.n - 2}")
        r.critico = f"tc = b1/Sb1 = {fmt(self.b1)}/{fmt(self.Sb1)} = {fmt(tc)}; t({fmt(1 - alpha, 3)}; {self.n - 2}) = {fmt(crit)}"
        r.cr = f"Si |tc| > {fmt(crit)} → R. H0"
        r.conclusion = ((f"Se rechaza H0: existe relación lineal; r = {fmt(self.r)}, r² = {fmt(r2)}"
                         + (" (relación fuerte)." if abs(self.r) >= 0.7 else " (relación débil: |r| < 0,7)."))
                        if existe else "No se rechaza H0: no se puede asegurar que exista relación lineal.")
        r.valores = {"b0": self.b0, "b1": self.b1, "S": self.S, "Sb1": self.Sb1, "r": self.r, "r2": r2, "tc": tc, "t_critico": crit}
        if self.transformacion == "doble_log":
            r.paso(f"Doble log: ŷ = e^b0·x^b1 = {fmt(math.exp(self.b0))}·x^{fmt(self.b1)}; b1 = elasticidad.")
            r.valores["beta0"] = math.exp(self.b0)
        elif self.transformacion == "log_lineal":
            r.paso(f"Log-lineal: ŷ = e^b0·(e^b1)^x; (e^b1 − 1)·100 = {fmt((math.exp(self.b1) - 1) * 100)} % por unidad de x.")
        elif self.transformacion == "lineal_log":
            r.paso(f"Lineal-log: b1/100 = {fmt(self.b1 / 100)} de cambio en y por 1 % de x.")
        return r

    def ic_rho(self, conf: float = 0.95) -> Resultado:
        a = alfa_de_conf(conf)
        z = 0.5 * math.log((1 + self.r) / (1 - self.r))
        d = Z(1 - a / 2) / math.sqrt(self.n - 3)
        back = lambda w: (math.exp(2 * w) - 1) / (math.exp(2 * w) + 1)
        A, B = back(z - d), back(z + d)
        r = Resultado("Intervalo para ρ (Fisher Z) y ρ²")
        r.paso(f"Z = ½ln((1+r)/(1−r)) = {fmt(z)}; ± Z(1−α/2)/√(n−3) = ± {fmt(d)} → [{fmt(z - d)}; {fmt(z + d)}].")
        r.paso(f"Volviendo con (e^{{2Z}} − 1)/(e^{{2Z}} + 1): ρ ∈ [{fmt(A)}; {fmt(B)}].")
        lo, hi = sorted((A * A, B * B)) if A * B > 0 else (0.0, max(A * A, B * B))
        r.paso(f"ρ² ∈ [{fmt(lo)}; {fmt(hi)}] (cuadrado de los límites).")
        r.valores = {"A": A, "B": B, "rho2_A": lo, "rho2_B": hi}
        r.conclusion = f"P({fmt(A)} ≤ ρ ≤ {fmt(B)}) = {nc(a)}\nP({fmt(lo)} ≤ ρ² ≤ {fmt(hi)}) = {nc(a)}"
        return r

    def ic_b1(self, conf: float = 0.95, unilateral: str | None = None) -> Resultado:
        """unilateral 'inferior' (valor mínimo de β1) o 'superior' (máximo): un solo límite con t(1−α; n−2)."""
        a = alfa_de_conf(conf)
        v = self.n - 2
        r = Resultado("Intervalo para β1")
        if unilateral:
            e = T(1 - a, v) * self.Sb1
            if unilateral == "inferior":
                r.paso(f"A = b1 − t({fmt(1 - a, 3)}; {v})·Sb1 = {fmt(self.b1)} − {fmt(T(1 - a, v))}·{fmt(self.Sb1)} = {fmt(self.b1 - e)}.")
                r.valores = {"A": self.b1 - e}
                r.conclusion = f"P(β1 ≥ {fmt(self.b1 - e)}) = {nc(a)}"
            else:
                r.paso(f"B = b1 + t({fmt(1 - a, 3)}; {v})·Sb1 = {fmt(self.b1)} + {fmt(T(1 - a, v))}·{fmt(self.Sb1)} = {fmt(self.b1 + e)}.")
                r.valores = {"B": self.b1 + e}
                r.conclusion = f"P(β1 ≤ {fmt(self.b1 + e)}) = {nc(a)}"
            return r
        e = T(1 - a / 2, v) * self.Sb1
        r.paso(f"b1 ± t({fmt(1 - a / 2, 3)}; {v})·Sb1 = {fmt(self.b1)} ± {fmt(e)} → [{fmt(self.b1 - e)}; {fmt(self.b1 + e)}].")
        r.valores = {"A": self.b1 - e, "B": self.b1 + e}
        r.conclusion = f"P({fmt(self.b1 - e)} ≤ β1 ≤ {fmt(self.b1 + e)}) = {nc(a)}"
        return r

    def ensayo_b1(self, beta10: float, caso: str, alpha: float = 0.05) -> Resultado:
        """caso 'I': H0 β1 ≤ β10; 'II': H0 β1 ≥ β10; 'III': H0 β1 = β10 (bilateral)."""
        caso = caso.upper()
        if caso not in ("I", "II", "III"):
            raise ValueError(f"caso debe ser 'I', 'II' o 'III' (se recibió {caso!r})")
        if caso == "III":
            v = self.n - 2
            q = T(1 - alpha / 2, v) * self.Sb1
            b1, b2 = beta10 - q, beta10 + q
            r = Resultado("Ensayo sobre β1 (caso III)")
            r.plantear("β1", "=", beta10, f"α = {fmt(alpha)}; ν = {v}")
            r.critico = (f"b1c = β10 ∓ t({fmt(1 - alpha / 2, 3)}; {v})·Sb1 = {fmt(beta10)} ∓ "
                         f"{fmt(T(1 - alpha / 2, v))}·{fmt(self.Sb1)} → {fmt(b1)}; {fmt(b2)}")
            r.cr = f"Si b1 < {fmt(b1)} o b1 > {fmt(b2)} → R. H0"
            r.decision = RECHAZA if (self.b1 < b1 or self.b1 > b2) else NO_RECHAZA
            r.paso(f"b1 = {fmt(self.b1)} → {r.decision}.")
            r.concluir()
            r.valores = {"b1c_inf": b1, "b1c_sup": b2, "b1": self.b1}
            return r
        q = T(1 - alpha, self.n - 2) * self.Sb1
        bc = beta10 + q if caso == "I" else beta10 - q
        rej = self.b1 > bc if caso == "I" else self.b1 < bc
        r = Resultado(f"Ensayo sobre β1 (caso {caso})")
        r.plantear("β1", "≤" if caso == "I" else "≥", beta10, f"α = {fmt(alpha)}; ν = {self.n - 2}")
        r.critico = (f"b1c = β10 {'+' if caso == 'I' else '−'} t({fmt(1 - alpha, 3)}; {self.n - 2})·Sb1 = {fmt(beta10)} "
                     f"{'+' if caso == 'I' else '−'} {fmt(T(1 - alpha, self.n - 2))}·{fmt(self.Sb1)} = {fmt(bc)}")
        r.cr = f"Si b1 {'>' if caso == 'I' else '<'} {fmt(bc)} → R. H0"
        r.decision = RECHAZA if rej else NO_RECHAZA
        r.paso(f"b1 = {fmt(self.b1)} → {r.decision}.")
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
    b1 = float((x * y).sum() / (x * x).sum())
    r = Resultado("Recta por el origen")
    r.paso(f"b1 = Σyx/Σx² = {fmt(b1)} (solo si por lógica b0 = 0; cuidado si los datos están lejos de 0).")
    r.valores = {"b1": b1}
    return r


def comparar_modelos(x, y) -> Resultado:
    """Ajusta lineal, doble log, log-lineal y lineal-log; se elige el de mayor |r|."""
    r = Resultado("Comparación de modelos linealizables")
    mejores = []
    for t in ("lineal", "doble_log", "log_lineal", "lineal_log"):
        try:
            m = Simple(x, y, transformacion=t)
            mejores.append((abs(m.r), t))
            r.paso(f"{t}: r = {fmt(m.r)}; b0 = {fmt(m.b0)}; b1 = {fmt(m.b1)}.")
        except ValueError:
            r.paso(f"{t}: no aplicable (valores ≤ 0).")
    r.valores = {"elegido": max(mejores)[1]}
    r.paso(f"Se elige el de mayor |r|: {max(mejores)[1]}.")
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
    r.paso(f"n = {n}; k = {k}. Exploratorio (DET > 0,1 y Cp/p < 5 descartan; R² ajustado alto, S² y PRESS bajos orientan):")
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
            r.paso(f"   {nom}: Cp/p = {fmt(cp / p)}; R² = {fmt(R2)}; R²aj = {fmt(R2a)}; S² = {fmt(scr / (n - p))}; PRESS = {fmt(press)}; DET = {fmt(det)}.")
    # Confirmatorio del modelo completo
    M, b, scr, MtMi, _ = _ajustar(Xa, y)
    p = k + 1
    R2 = 1 - scr / sct
    S = math.sqrt(scr / (n - p))
    Fc = (R2 / k) / ((1 - R2) / (n - p))
    R2aj = 1 - (1 - R2) * (n - 1) / (n - p)
    r.paso(f"Modelo completo: b = ({'; '.join(fmt(float(v)) for v in b)}); R² = {fmt(R2)}; R²aj = 1 − (1 − R²)(n − 1)/(n − p) = {fmt(R2aj)}.")
    r.paso(f"F global = (R²/k)/((1−R²)/(n−p)) = {fmt(Fc)} vs F(1−α; {k}; {n - p}) = {fmt(F(1 - alpha, k, n - p))} (no robusta según el apunte).")
    crit = T(1 - alpha, n - p)
    tind = {}
    for i in range(k):
        Sb = S * math.sqrt(MtMi[i + 1, i + 1])
        t = float(b[i + 1] / Sb)
        tind[nombres[i]] = t
        r.paso(f"{nombres[i]}: Sb = S·√C = {fmt(Sb)}; tc = {fmt(t)} → {'aporta' if abs(t) > crit else 'NO aporta: sacarla y reajustar'} (t(1−α; {n - p}) = {fmt(crit)}).")
    parciales = {}
    for i in range(k):
        ri2 = float(np.corrcoef(Xa[:, i], y)[0, 1] ** 2)
        parciales[nombres[i]] = 1 - (1 - R2) / (1 - ri2)
    r.paso("R² parciales según el apunte, R²xi = 1 − (1 − R²)/(1 − rᵢ²) con rᵢ² del modelo simple con xᵢ: "
           + "; ".join(f"{k_}: {fmt(v)}" for k_, v in parciales.items()) + ".")
    r.valores = {"b": [float(v) for v in b], "R2": R2, "R2aj": R2aj, "F": Fc, "t": tind, "parciales": parciales, "tabla": tabla}
    return r
