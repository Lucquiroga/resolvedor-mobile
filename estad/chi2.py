"""Tema VI – Contrastes Chi-Cuadrado: consistencia, independencia y bondad de ajuste.

Siempre cola derecha: se rechaza H0 si χ²c > χ²(1−α; ν). Fe ≥ 5 (si no, amalgamar) y n ≥ 60.
"""
from __future__ import annotations

import math
import statistics as _s

import numpy as np
from scipy import stats as _st
from scipy.optimize import brentq
from scipy.special import gamma as _G

from .core import NO_RECHAZA, RECHAZA, C, Resultado, fmt

EULER = 0.5772156649


def contingencia(tabla: list[list[float]], alpha: float = 0.05, tipo: str = "independencia") -> Resultado:
    """Tabla de contingencia (independencia) o prueba de consistencia (k proporciones). Mismo cálculo."""
    O = np.array(tabla, dtype=float)
    tot = O.sum()
    E = O.sum(1, keepdims=True) * O.sum(0, keepdims=True) / tot
    x2 = float(((O - E) ** 2 / E).sum())
    v = (O.shape[0] - 1) * (O.shape[1] - 1)
    crit = C(1 - alpha, v)
    r = Resultado("Prueba de " + ("independencia" if tipo == "independencia" else "consistencia"))
    r.paso("H0: " + ("las clasificaciones son independientes." if tipo == "independencia" else "las proporciones son iguales en todos los grupos."))
    r.paso("Fe = total fila × total columna / total:\n   " + "\n   ".join(" | ".join(fmt(float(x), 2) for x in fila) for fila in E))
    if E.min() < 5:
        r.paso(f"Atención: hay Fe < 5 (mínima {fmt(float(E.min()), 2)}); el apunte pide amalgamar categorías.")
    if tot < 60:
        r.paso(f"Atención: n = {fmt(tot)} < 60.")
    r.paso(f"χ²c = Σ(Fo − Fe)²/Fe = {fmt(x2)}; ν = (f−1)(c−1) = {v}; χ²(1−α; ν) = {fmt(crit)}.")
    r.decision = RECHAZA if x2 > crit else NO_RECHAZA
    r.paso(f"{r.decision}.")
    r.valores = {"chi2": x2, "nu": v, "critico": crit}
    return r


def amalgamar(obs: list[float], esp: list[float], etiquetas: list[str] | None = None, minimo: float = 5.0):
    """Une clases con Fe < mínimo con la vecina (desde las colas hacia el centro)."""
    o, e = list(map(float, obs)), list(map(float, esp))
    et = list(etiquetas) if etiquetas else [str(i + 1) for i in range(len(o))]
    cambio = True
    while cambio and len(e) > 1:
        cambio = False
        i = min(range(len(e)), key=lambda k: e[k])
        if e[i] < minimo:
            j = i + 1 if i == 0 else (i - 1 if i == len(e) - 1 else (i - 1 if e[i - 1] <= e[i + 1] else i + 1))
            a, b = sorted((i, j))
            o[a:b + 1] = [o[a] + o[b]]
            e[a:b + 1] = [e[a] + e[b]]
            et[a:b + 1] = [f"{et[a]}+{et[b]}"]
            cambio = True
    return o, e, et


def bondad_ajuste(observadas: list[float], probabilidades: list[float], p_estimados: int = 0, alpha: float = 0.05,
                  etiquetas: list[str] | None = None, modelo: str = "el modelo propuesto") -> Resultado:
    """Bondad de ajuste con probabilidades por clase (deben sumar 1: usar colas abiertas en las clases extremas)."""
    n = float(sum(observadas))
    esp = [n * p for p in probabilidades]
    r = Resultado("Bondad de ajuste")
    r.paso(f"H0: los datos siguen {modelo}. n = {fmt(n)}.")
    o, e, et = amalgamar(observadas, esp, etiquetas)
    if len(o) < len(observadas):
        r.paso(f"Se amalgamaron clases con Fe < 5 → quedan k = {len(o)} clases: {', '.join(et)}.")
    r.paso("Fo / Fe: " + "; ".join(f"{t}: {fmt(a, 2)}/{fmt(b, 2)}" for t, a, b in zip(et, o, e)))
    x2 = sum((a - b) ** 2 / b for a, b in zip(o, e))
    v = len(o) - 1 - p_estimados
    crit = C(1 - alpha, v)
    r.paso(f"χ²c = {fmt(x2)}; ν = k − 1 − p = {len(o)} − 1 − {p_estimados} = {v}; χ²(1−α; ν) = {fmt(crit)}.")
    if n < 60:
        r.paso(f"Atención: n = {fmt(n)} < 60.")
    r.decision = RECHAZA if x2 > crit else NO_RECHAZA
    r.paso(f"{r.decision}." + (" El modelo es un buen candidato." if x2 <= crit else " Los datos no siguen el modelo."))
    if x2 < C(alpha, v):
        r.paso(f"χ²c < χ²(α; ν) = {fmt(C(alpha, v))}: según el apunte, se pone en duda la veracidad de los datos.")
    r.valores = {"chi2": x2, "nu": v, "critico": crit, "k": len(o)}
    return r


# ---------- Probabilidades por clase para los modelos ----------
def probs_discreto(valores: list[int], pmf, sf) -> list[float]:
    """Probabilidades para valores enteros consecutivos; la última clase es "≥ último"."""
    p = [pmf(v) for v in valores[:-1]]
    p.append(sf(valores[-1] - 1))
    return p


def probs_poisson(valores: list[int], m: float) -> list[float]:
    return probs_discreto(valores, lambda x: _st.poisson.pmf(x, m), lambda x: _st.poisson.sf(x, m))


def probs_binomial(valores: list[int], n: int, p: float) -> list[float]:
    return probs_discreto(valores, lambda x: _st.binom.pmf(x, n, p), lambda x: _st.binom.sf(x, n, p))


def distribucion(modelo: str, **par):
    """Devuelve una función de distribución acumulada F(x) para los modelos del Apéndice A."""
    m = modelo.lower()
    if m == "normal":
        return lambda x: _st.norm.cdf(x, par["mu"], par["sigma"])
    if m in ("lognormal", "log-normal"):
        return lambda x: _st.norm.cdf((math.log(x) - par["m"]) / par["D"]) if x > 0 else 0.0
    if m == "exponencial":
        return lambda x: 1 - math.exp(-par["lam"] * x) if x > 0 else 0.0
    if m == "gamma":
        return lambda x: _st.gamma.cdf(x, par["r"], scale=1 / par["lam"])
    if m == "pareto":
        return lambda x: 1 - (par["theta"] / x) ** par["b"] if x > par["theta"] else 0.0
    if m == "gumbel_max":
        return lambda x: math.exp(-math.exp(-(x - par["theta"]) / par["beta"]))
    if m == "gumbel_min":
        return lambda x: 1 - math.exp(-math.exp((x - par["theta"]) / par["beta"]))
    if m == "weibull":
        return lambda x: 1 - math.exp(-(x / par["delta"]) ** par["beta"]) if x > 0 else 0.0
    if m == "uniforme":
        return lambda x: min(1.0, max(0.0, (x - par["a"]) / (par["b"] - par["a"])))
    raise ValueError(f"Modelo desconocido: {modelo}")


def probs_continuo(limites: list[float], cdf) -> list[float]:
    """Clases definidas por límites internos: (−∞, L1], (L1, L2], …, (Lk, +∞)."""
    F_ = [cdf(x) for x in limites]
    return [F_[0]] + [F_[i] - F_[i - 1] for i in range(1, len(F_))] + [1 - F_[-1]]


def momentos(modelo: str, xbar: float, S: float, theta: float | None = None) -> tuple[dict, int]:
    """Estimadores por momentos del Apéndice A. Devuelve (parámetros, cantidad estimada p)."""
    m = modelo.lower()
    if m == "normal":
        return {"mu": xbar, "sigma": S}, 2
    if m in ("lognormal", "log-normal"):
        cv2 = (S / xbar) ** 2
        return {"m": math.log(xbar / math.sqrt(1 + cv2)), "D": math.sqrt(math.log(1 + cv2))}, 2
    if m == "exponencial":
        return {"lam": 1 / xbar}, 1
    if m == "gamma":
        return {"lam": xbar / S ** 2, "r": xbar ** 2 / S ** 2}, 2
    if m == "pareto":
        return {"theta": theta, "b": xbar / (xbar - theta)}, 1
    if m in ("gumbel_max", "gumbel_min"):
        b = S * math.sqrt(6) / math.pi
        return {"beta": b, "theta": xbar - b * EULER if m == "gumbel_max" else xbar + b * EULER}, 2
    if m == "weibull":
        cv2 = (S / xbar) ** 2
        beta = brentq(lambda k: _G(1 + 2 / k) / _G(1 + 1 / k) ** 2 - 1 - cv2, 0.05, 50)
        return {"beta": beta, "delta": xbar / _G(1 + 1 / beta)}, 2
    if m == "poisson":
        return {"m": xbar}, 1
    raise ValueError(modelo)


def media_desvio_agrupados(marcas: list[float], frecuencias: list[float]) -> tuple[float, float]:
    n = sum(frecuencias)
    xm = sum(x * f for x, f in zip(marcas, frecuencias)) / n
    S = math.sqrt(sum(f * (x - xm) ** 2 for x, f in zip(marcas, frecuencias)) / (n - 1))
    return xm, S


def ajuste_poisson(valores: list[int], frecuencias: list[int], alpha: float = 0.05) -> Resultado:
    """Ajuste a Poisson estimando m = x̄ (p = 1). La última clase se toma como '≥ último valor'."""
    n = sum(frecuencias)
    m = sum(v * f for v, f in zip(valores, frecuencias)) / n
    r = bondad_ajuste(frecuencias, probs_poisson(valores, m), 1, alpha, [str(v) for v in valores], f"una Poisson con m̂ = {fmt(m)}")
    r.pasos.insert(0, f"m̂ = x̄ = {fmt(m)} (1 parámetro estimado).")
    r.valores["m"] = m
    return r


def ajuste_continuo(limites: list[float], frecuencias: list[float], modelo: str, alpha: float = 0.05,
                    params: dict | None = None, datos: list[float] | None = None, marcas: list[float] | None = None,
                    theta: float | None = None) -> Resultado:
    """Ajuste a un modelo continuo. Si no se dan params, se estiman por momentos (con datos crudos o marcas de clase)."""
    p_est = 0
    if params is None:
        if datos is not None:
            xb, S = _s.mean(datos), _s.stdev(datos)
        else:
            xb, S = media_desvio_agrupados(marcas, frecuencias)
        params, p_est = momentos(modelo, xb, S, theta)
    cdf = distribucion(modelo, **params)
    et = [f"≤ {fmt(limites[0])}"] + [f"{fmt(a)}–{fmt(b)}" for a, b in zip(limites, limites[1:])] + [f"> {fmt(limites[-1])}"]
    r = bondad_ajuste(frecuencias, probs_continuo(limites, cdf), p_est, alpha, et,
                      f"una {modelo} con " + ", ".join(f"{k} = {fmt(v)}" for k, v in params.items()))
    r.valores.update(params)
    return r
