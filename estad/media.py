"""Tema I – Inferencia para la media poblacional μ."""
from __future__ import annotations

import math
import statistics as _s

from .core import (nc, NO_RECHAZA, RECHAZA, Phi, Resultado, T, Z, alfa_de_conf, arriba, fmt, iterar_n,
                   texto_criterio)


def describir(datos) -> tuple[float, float, int]:
    """x̄, S (cuasi desvío) y n de una lista de datos."""
    return _s.mean(datos), _s.stdev(datos), len(datos)


def _fc(N, n):
    return math.sqrt((N - n) / N) if N else 1.0


def _desvio(conocido, dato, n, N, fc, desv):
    """Texto del desvío del estimador con los números reemplazados: σx̄ = σ/√n (·√((N−n)/N)) = ..."""
    sim, base = ("σx̄", "σ") if conocido else ("Sx̄", "S")
    formula, nums = f"{base}/√n", f"{fmt(dato)}/√{n}"
    if N:
        formula += "·√((N−n)/N)"
        nums += f"·{fmt(fc)}"
    return f"{sim} = {formula} = {nums} = {fmt(desv)}"


def intervalo(xbar: float, n: int, conf: float = 0.95, sigma: float | None = None, S: float | None = None,
              N: int | None = None, unilateral: str | None = None) -> Resultado:
    """Intervalo de confianza para μ.

    sigma conocido → Z; si no, S → t(ν = n−1). N: población finita (factor √((N−n)/N)).
    unilateral: None (bilateral), 'inferior' (mínimo garantizado) o 'superior' (máximo).
    """
    a = alfa_de_conf(conf)
    p = 1 - a if unilateral else 1 - a / 2
    r = Resultado("Intervalo de confianza para μ")
    fc = _fc(N, n)
    if sigma is not None:
        q = Z(p)
        desv = sigma / math.sqrt(n) * fc
        r.paso(f"σ conocido → Normal. Z({fmt(p, 3)}) = {fmt(q)}.")
    else:
        q = T(p, n - 1)
        desv = S / math.sqrt(n) * fc
        r.paso(f"σ desconocido → t de Student con ν = {n - 1}: t({fmt(p, 3)}; {n - 1}) = {fmt(q)}.")
    if N:
        r.paso(f"Población finita: factor √((N−n)/N) = √(({N}−{n})/{N}) = {fmt(fc)}.")
    e = q * desv
    sim = "σx̄" if sigma is not None else "Sx̄"
    r.paso(f"Desvío del estimador: {_desvio(sigma is not None, sigma if sigma is not None else S, n, N, fc, desv)}; "
           f"error muestral e = {'Z' if sigma is not None else 't'}·{sim} = {fmt(q)}·{fmt(desv)} = {fmt(e)}.")
    nc_ = nc(a)
    if unilateral == "inferior":
        r.valores = {"A": xbar - e}
        r.paso(f"Un solo límite (mínimo garantizado): A = x̄ − e = {fmt(xbar - e)}.")
        r.conclusion = f"P(μ ≥ {fmt(xbar - e)}) = {nc_}"
    elif unilateral == "superior":
        r.valores = {"B": xbar + e}
        r.paso(f"Un solo límite (máximo): B = x̄ + e = {fmt(xbar + e)}.")
        r.conclusion = f"P(μ ≤ {fmt(xbar + e)}) = {nc_}"
    else:
        r.valores = {"A": xbar - e, "B": xbar + e, "e": e}
        r.paso(f"B; A = x̄ ± e = {fmt(xbar)} ± {fmt(e)} → A = {fmt(xbar - e)}; B = {fmt(xbar + e)}.")
        r.conclusion = f"P({fmt(xbar - e)} ≤ μ ≤ {fmt(xbar + e)}) = {nc_}"
    if N:
        r.valores.update({k + "_total": v * N for k, v in list(r.valores.items()) if k in ("A", "B")})
        r.paso("Total de la población τ = N·μ: multiplicar los límites por N.")
    return r


def n_para_error(e: float, conf: float = 0.95, sigma: float | None = None, S: float | None = None,
                 N: int | None = None, n_actual: int = 0) -> Resultado:
    """Tamaño de muestra para estimar μ con un error e."""
    a = alfa_de_conf(conf)
    r = Resultado("Tamaño de muestra para estimar μ")
    if sigma is not None:
        bruto = (Z(1 - a / 2) * sigma / e) ** 2
        ninf = arriba(bruto)
        r.paso(f"n∞ = (Z(1−α/2)·σ/e)² = ({fmt(Z(1 - a / 2))}·{fmt(sigma)}/{fmt(e)})² = {fmt(bruto)} → {ninf}.")
    else:
        ninf = iterar_n(lambda n: (T(1 - a / 2, n - 1) * S / e) ** 2)
        r.paso(f"σ desconocido: se itera n = (t(1−α/2; n−1)·S/e)² desde n = 100 hasta que se repite → {ninf}.")
    n = ninf
    if N:
        n = arriba(N * ninf / (N + ninf))
        r.paso(f"Población finita (n∞ ya redondeado arriba): n = N·n∞/(N + n∞) = {N}·{ninf}/{N + ninf} → {n}.")
    r.valores = {"n": n}
    if n_actual:
        r.valores["adicionales"] = max(0, n - n_actual)
        r.paso(f"Ya se tienen {n_actual} → faltan {max(0, n - n_actual)}.")
    return r


def ensayo(mu0: float, caso: str, alpha: float, n: int, sigma: float | None = None, S: float | None = None,
           xbar: float | None = None, N: int | None = None, criterio: str | None = None,
           mu1: float | None = None) -> Resultado:
    """Ensayo de hipótesis a priori para μ.

    caso: 'I' (H0: μ ≤ μ0, cola derecha), 'II' (H0: μ ≥ μ0, cola izquierda), 'III' (H0: μ = μ0, bilateral).
    Si se da mu1 y σ es conocido, calcula β y potencia.
    """
    caso = caso.upper()
    r = Resultado(f"Ensayo de hipótesis para μ (caso {caso})")
    if criterio:
        r.paso(texto_criterio(criterio))
    r.plantear("μ", {"I": "≤", "II": "≥", "III": "="}[caso], mu0, f"α = {fmt(alpha)}; n = {n}")
    fc = _fc(N, n)
    conocido = sigma is not None
    desv = (sigma if conocido else S) / math.sqrt(n) * fc
    fr = (lambda p: Z(p)) if conocido else (lambda p: T(p, n - 1))
    nom = lambda pr: f"Z({fmt(pr, 3)})" if conocido else f"t({fmt(pr, 3)}; {n - 1})"
    sim = "σx̄" if conocido else "Sx̄"
    r.paso(f"Desvío del estimador: {_desvio(conocido, sigma if conocido else S, n, N, fc, desv)}.")
    if caso == "III":
        q = fr(1 - alpha / 2)
        c1, c2 = mu0 - q * desv, mu0 + q * desv
        r.valores = {"xc1 (LIC)": c1, "xc2 (LSC)": c2}
        r.critico = f"x̄c1;2 = μ0 ∓ {nom(1 - alpha / 2)}·{sim} = {fmt(mu0)} ∓ {fmt(q)}·{fmt(desv)} → x̄c1 = {fmt(c1)}; x̄c2 = {fmt(c2)}"
        r.cr = f"Si x̄ < {fmt(c1)} o x̄ > {fmt(c2)} → R. H0"
        r.rd = f"Si el promedio de {n} observaciones queda fuera de [{fmt(c1)}; {fmt(c2)}], se rechaza H0."
        if xbar is not None:
            r.decision = RECHAZA if (xbar < c1 or xbar > c2) else NO_RECHAZA
    else:
        q = fr(1 - alpha)
        xc = mu0 + q * desv if caso == "I" else mu0 - q * desv
        r.valores = {"xc": xc}
        signo = "+" if caso == "I" else "−"
        r.critico = f"x̄c = μ0 {signo} {nom(1 - alpha)}·{sim} = {fmt(mu0)} {signo} {fmt(q)}·{fmt(desv)} = {fmt(xc)}"
        cr = ">" if caso == "I" else "<"
        r.cr = f"Si x̄ {cr} {fmt(xc)} → R. H0"
        r.rd = f"Si el promedio de {n} observaciones es {'mayor' if caso == 'I' else 'menor'} que {fmt(xc)}, se rechaza H0."
        if xbar is not None:
            rej = xbar > xc if caso == "I" else xbar < xc
            r.decision = RECHAZA if rej else NO_RECHAZA
    if xbar is not None:
        r.valores["xbar"] = xbar
        r.paso(f"Muestra: x̄ = {fmt(xbar)} → {r.decision}.")
        r.concluir()
    if mu1 is not None:
        if not conocido:
            r.paso("Con σ desconocido el apunte no desarrolla β ni potencia (t no central).")
        else:
            b = beta(mu0, caso, alpha, n, sigma, mu1, N)
            r.valores.update({"beta": b["beta"], "potencia": b["potencia"]})
            r.pasos.extend(b.pasos[-1:])
    return r


def beta(mu0: float, caso: str, alpha: float, n: int, sigma: float, mu1: float, N: int | None = None) -> Resultado:
    """β y potencia (σ conocido)."""
    caso = caso.upper()
    desv = sigma / math.sqrt(n) * _fc(N, n)
    r = Resultado("Error de tipo II")
    r.paso(f"Desvío del estimador: {_desvio(True, sigma, n, N, _fc(N, n), desv)}.")
    if caso == "I":
        xc = mu0 + Z(1 - alpha) * desv
        b = Phi((xc - mu1) / desv)
        txt = f"β = Φ((x̄c − μ1)/σx̄) = Φ(({fmt(xc)} − {fmt(mu1)})/{fmt(desv)}) = {fmt(b)}"
    elif caso == "II":
        xc = mu0 - Z(1 - alpha) * desv
        b = 1 - Phi((xc - mu1) / desv)
        txt = f"β = 1 − Φ((x̄c − μ1)/σx̄) = 1 − Φ(({fmt(xc)} − {fmt(mu1)})/{fmt(desv)}) = {fmt(b)}"
    else:
        q = Z(1 - alpha / 2)
        c1, c2 = mu0 - q * desv, mu0 + q * desv
        b = Phi((c2 - mu1) / desv) - Phi((c1 - mu1) / desv)
        txt = f"β = Φ((LSC − μ1)/σx̄) − Φ((LIC − μ1)/σx̄) = {fmt(b)}"
    r.valores = {"beta": b, "potencia": 1 - b}
    r.paso(f"{txt}; potencia 1 − β = {fmt(1 - b)}.")
    return r


def n_alfa_beta(mu0: float, mu1: float, sigma: float, alpha: float, beta_: float, caso: str = "auto") -> Resultado:
    """n para α y β dados (σ conocido). caso 'III' usa Z(1−α/2). Devuelve también x̄c."""
    caso = caso.upper()
    if caso == "AUTO":
        caso = "I" if mu1 > mu0 else "II"
    za = Z(1 - alpha / 2) if caso == "III" else Z(1 - alpha)
    zb = Z(1 - beta_)
    bruto = ((za + zb) * sigma / (mu1 - mu0)) ** 2
    n = arriba(bruto)
    r = Resultado("Tamaño de muestra para α y β")
    dif = fmt(mu1 - mu0) if mu1 > mu0 else f"({fmt(mu1 - mu0)})"
    r.paso(f"n = [(Z(1−α{'/2' if caso == 'III' else ''}) + Z(1−β))·σ/(μ1 − μ0)]² = [({fmt(za)} + {fmt(zb)})·{fmt(sigma)}/{dif}]² = {fmt(bruto)} → {n}.")
    e = ensayo(mu0, caso, alpha, n, sigma=sigma)
    r.valores = {"n": n, **e.valores}
    r.pasos.extend(e.pasos)
    r.paso(f"Valor crítico con n = {n}: {e.critico}.")
    return r


def alfa_posteriori(mu0: float, xbar: float, n: int, sigma: float | None = None, S: float | None = None,
                    N: int | None = None) -> Resultado:
    """α* (riesgo a posteriori): con qué riesgo se rechazaría H0 con la muestra obtenida."""
    desv = (sigma if sigma is not None else S) / math.sqrt(n) * _fc(N, n)
    z = abs(xbar - mu0) / desv
    a = 1 - (Phi(z) if sigma is not None else float(__import__("scipy.stats", fromlist=["t"]).t.cdf(z, n - 1)))
    r = Resultado("Riesgo a posteriori α*")
    r.valores = {"alfa*": a}
    conocido = sigma is not None
    r.paso(f"Desvío del estimador: {_desvio(conocido, sigma if conocido else S, n, N, _fc(N, n), desv)}.")
    r.paso(f"{'Z' if conocido else 't'} = |x̄ − μ0|/{'σx̄' if conocido else 'Sx̄'} = |{fmt(xbar)} − {fmt(mu0)}|/{fmt(desv)} = {fmt(z)}.")
    r.paso(f"α* = P(estimador más extremo que {fmt(xbar)} | μ0 = {fmt(mu0)}) = {fmt(a)}. Con α ≥ {fmt(a * 100, 2)} % se rechazaría H0.")
    return r
