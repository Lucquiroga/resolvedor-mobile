"""Tema III – Inferencia en los procesos de Bernoulli (muestreo a la Binomial).

Regla del apunte: estimación y ensayo con la Binomial EXACTA; las aproximaciones
(Normal y Poisson) solo para calcular tamaños de muestra.
"""
from __future__ import annotations

import math

from .core import (riesgos, comprobar_n, nc, NO_RECHAZA, RECHAZA, C, F, Fb, Gb, Resultado, Z, alfa_de_conf, arriba, fmt, garcia,
                   resolver_p, texto_criterio)


def _datos(res, *pares):
    res.paso("Datos: " + "; ".join(t for t in pares if t) + ".")


def _pct(a):
    return fmt((1 - a) * 100, 2)


def _par(x):
    return f"({fmt(x)})" if x < 0 else fmt(x)


def intervalo(r: int, n: int, conf: float = 0.95, unilateral: str | None = None, r0_alfa: str = "apunte") -> Resultado:
    """IC exacto para p.

    r0_alfa: con r = 0, el apunte usa Fb(0/n;B) = α ('apunte'); la guía (III-3 b) usa α/2 ('guia').
    unilateral='superior': fracción máxima, Fb(r/n;B) = α. 'inferior': fracción mínima, Gb(r/n;A) = α.
    """
    a = alfa_de_conf(conf)
    res = Resultado("Intervalo de confianza exacto para p")
    if unilateral not in (None, "", "superior", "inferior"):
        raise ValueError(f"unilateral debe ser 'superior' o 'inferior' (se recibió {unilateral!r})")
    _datos(res, f"r = {r}", f"n = {n}", f"p̂ = r/n = {r}/{n} = {fmt(r / n)}", f"1 − α = {nc(a)} → α = {fmt(a)}")
    if unilateral == "inferior":
        A = resolver_p(lambda p: Gb(r, n, p), a) if r > 0 else 0.0
        res.paso(f"Se usa la binomial exacta. Se pide solo el mínimo → un solo límite con todo α: A es el p con el que "
                 f"sacar {r} éxitos o más tiene probabilidad α → Gb({r}/{n}; A) = {fmt(a)} → A = {fmt(A)}.")
        if 0 < r < n:
            fa = F(1 - a, 2 * n - 2 * r + 2, 2 * r)
            res.paso(f"Verificación con la F: F(1−α; 2(n−r+1); 2r) = F({fmt(1 - a, 3)}; {2 * n - 2 * r + 2}; {2 * r}) = "
                     f"{fmt(fa)} → A = 1/(1 + (n−r+1)/r·F) = 1/(1 + {n - r + 1}/{r}·{fmt(fa)}) = "
                     f"{fmt(1 / (1 + (n - r + 1) / r * fa))}.")
        res.valores = {"A": A}
        res.conclusion = f"P(p ≥ {fmt(A)}) = {nc(a)}"
        res.paso(f"Se interpreta: con {_pct(a)} % de confianza, la proporción de la población es como mínimo {fmt(A)}.")
        return res
    if unilateral == "superior":
        B = resolver_p(lambda p: Fb(r, n, p), a)
        res.paso(f"Se usa la binomial exacta. Se pide solo el máximo → un solo límite con todo α: B es el p con el que "
                 f"sacar {r} éxitos o menos tiene probabilidad α → Fb({r}/{n}; B) = {fmt(a)} → B = {fmt(B)}.")
        res.valores = {"B": B}
        res.conclusion = f"P(p ≤ {fmt(B)}) = {nc(a)}"
        res.paso(f"Se interpreta: con {_pct(a)} % de confianza, la proporción de la población es como máximo {fmt(B)}.")
        return res
    res.paso(f"Se usa la binomial exacta: cada límite es el valor de p con el que lo observado ({r} éxitos en {n}) "
             f"queda justo en una cola de probabilidad α/2 = {fmt(a / 2)}.")
    if r == 0:
        A = 0.0
        objetivo = a if r0_alfa == "apunte" else a / 2
        res.paso(f"r = 0 → A = 0 (no puede haber menos de 0 éxitos), y para B se usa "
                 f"{'α = ' + fmt(objetivo) + ', según el apunte' if r0_alfa == 'apunte' else 'α/2 = ' + fmt(objetivo) + ', como en la guía'}.")
    else:
        A = resolver_p(lambda p: Gb(r, n, p), a / 2)
        objetivo = a / 2
        res.paso(f"Límite inferior A: el p con el que sacar {r} éxitos o más tiene probabilidad α/2 → "
                 f"Gb({r}/{n}; A) = {fmt(a / 2)} → A = {fmt(A)}.")
    B = resolver_p(lambda p: Fb(r, n, p), objetivo)
    res.paso(f"Límite superior B: el p con el que sacar {r} éxitos o menos tiene probabilidad {fmt(objetivo)} → "
             f"Fb({r}/{n}; B) = {fmt(objetivo)} → B = {fmt(B)}.")
    if r > 0 and r < n:
        fa = F(1 - a / 2, 2 * n - 2 * r + 2, 2 * r)
        fb = F(1 - a / 2, 2 * r + 2, 2 * n - 2 * r)
        res.paso(f"Verificación con la F: F(1−α/2; 2(n−r+1); 2r) = F({fmt(1 - a / 2, 3)}; {2 * n - 2 * r + 2}; {2 * r}) = "
                 f"{fmt(fa)} → A = 1/(1 + (n−r+1)/r·F) = 1/(1 + {n - r + 1}/{r}·{fmt(fa)}) = "
                 f"{fmt(1 / (1 + (n - r + 1) / r * fa))}.")
        res.paso(f"F(1−α/2; 2(r+1); 2(n−r)) = F({fmt(1 - a / 2, 3)}; {2 * r + 2}; {2 * n - 2 * r}) = {fmt(fb)} → "
                 f"B = 1/(1 + (n−r)/((r+1)·F)) = 1/(1 + {n - r}/({r + 1}·{fmt(fb)})) = "
                 f"{fmt(1 / (1 + (n - r) / ((r + 1) * fb)))}.")
    res.valores = {"A": A, "B": B, "p_hat": r / n}
    res.conclusion = f"P({fmt(A)} ≤ p ≤ {fmt(B)}) = {nc(a)}"
    res.paso(f"Se interpreta: con {_pct(a)} % de confianza, la proporción de la población está entre {fmt(A)} y {fmt(B)}.")
    return res


def elegir_aproximacion(n: int, p: float) -> Resultado:
    """Normal, Poisson o criterio de Mermoz."""
    res = Resultado("Elección de la aproximación")
    normal = n * p > 10 and n * (1 - p) > 10
    poisson = p <= 0.005
    _datos(res, f"n = {n}", f"p = {fmt(p)}")
    res.paso(f"Condición para la Normal: np > 10 y n(1−p) > 10 → np = {n}·{fmt(p)} = {fmt(n * p)}; "
             f"n(1−p) = {n}·{fmt(1 - p)} = {fmt(n * (1 - p))} → {'se cumple' if normal else 'no se cumple'}.")
    res.paso(f"Condición para Poisson: p ≤ 0,005 → p = {fmt(p)} → {'se cumple' if poisson else 'no se cumple'}.")
    if normal != poisson:
        elec = "Normal" if normal else "Poisson"
        res.paso(f"Se cumple solo la condición de {elec} → se usa {elec}.")
    else:
        if p <= 0.5:
            n0 = 0.23 * (1 - p) ** 2 / p ** 3
            txt = f"n0 = 0,23·(1−p)²/p³ = 0,23·{fmt(1 - p)}²/{fmt(p)}³ = {fmt(n0)}"
        else:
            n0 = 0.23 * p ** 2 / (1 - p) ** 3
            txt = f"n0 = 0,23·p²/(1−p)³ = 0,23·{fmt(p)}²/{fmt(1 - p)}³ = {fmt(n0)}"
        elec = "Normal" if n > n0 else "Poisson"
        res.paso(f"Se cumplen las dos condiciones o ninguna → se decide con el criterio de Mermoz: {txt}.")
        res.paso(f"n = {n} {'>' if n > n0 else '<'} n0 = {fmt(n0)} → {elec}.")
        res.valores["n0"] = n0
    res.valores["aproximacion"] = elec
    return res


def n_estimar(e: float, conf: float = 0.95, p_hat: float = 0.5, n_actual: int = 0) -> Resultado:
    """n para estimar p con error e (aproximación Normal con n − 1): n = (Z/e)²·p̂(1−p̂) + 1."""
    a = alfa_de_conf(conf)
    z = Z(1 - a / 2)
    bruto = (Z(1 - a / 2) / e) ** 2 * p_hat * (1 - p_hat) + 1
    n = arriba(bruto)
    res = Resultado("Tamaño de muestra para estimar p (aproximación Normal)")
    _datos(res, f"e = {fmt(e)}", f"1 − α = {nc(a)} → α = {fmt(a)}", f"p̂ = {fmt(p_hat)}",
           f"ya se tienen {n_actual}" if n_actual else "")
    res.paso("Con la aproximación Normal (con n − 1, como en el apunte): e = Z(1−α/2)·√(p̂(1−p̂)/(n−1)) → "
             "despejando, n = (Z(1−α/2)/e)²·p̂(1−p̂) + 1.")
    res.paso(f"Cuantil: Z(1−α/2) = Z({fmt(1 - a / 2, 3)}) = {fmt(z)}; p̂(1−p̂) = {fmt(p_hat)}·{fmt(1 - p_hat)} = "
             f"{fmt(p_hat * (1 - p_hat))}.")
    res.paso(f"n = ({fmt(z)}/{fmt(e)})²·{fmt(p_hat * (1 - p_hat))} + 1 = {fmt((z / e) ** 2)}·{fmt(p_hat * (1 - p_hat))} + 1 = "
             f"{fmt(bruto)} → n siempre se redondea hacia arriba: {n}.")

    def err(k):
        v = z * math.sqrt(p_hat * (1 - p_hat) / (k - 1))
        return v, f"e = Z(1−α/2)·√(p̂(1−p̂)/(n−1)) = {fmt(z)}·√({fmt(p_hat * (1 - p_hat))}/{k - 1})"
    comprobar_n(res, n, err, e, "e")
    res.valores = {"n": n}
    if n_actual:
        res.valores["adicionales"] = n - n_actual
        res.paso(f"Ya se tienen {n_actual} → faltan {n} − {n_actual} = {n - n_actual}.")
    return res


def rc_exacto(n: int, p0: float, alpha: float, caso: str) -> int:
    if caso.upper() == "I":
        r = 0
        while Gb(r, n, p0) > alpha:
            r += 1
        return r
    r = n
    while r >= 0 and Fb(r, n, p0) > alpha:
        r -= 1
    return r


def _ensayo_bilateral(p0, alpha, n, r, p1, criterio) -> Resultado:
    """Caso III: α/2 en cada cola; rc1 con Fb(rc1) ≤ α/2 y rc2 con Gb(rc2) ≤ α/2."""
    rc1, rc2 = rc_exacto(n, p0, alpha / 2, "II"), rc_exacto(n, p0, alpha / 2, "I")
    res = Resultado("Ensayo exacto para p (caso III)")
    if criterio:
        res.paso(texto_criterio(criterio))
    res.plantear("p", "=", p0, f"α = {fmt(alpha)}; n = {n}")
    _datos(res, f"p0 = {fmt(p0)}", f"n = {n}", f"α = {fmt(alpha)}",
           f"r = {r} (p̂ = {fmt(r / n)})" if r is not None else "", f"p1 = {fmt(p1)}" if p1 is not None else "")
    res.paso(f"Caso III (H0 con =): se rechaza H0 si hay muy pocos o demasiados éxitos → α/2 = {fmt(alpha / 2)} "
             f"en cada cola. Se usa la binomial exacta con p = p0.")
    a1 = Fb(rc1, n, p0) if rc1 >= 0 else 0.0
    a2 = Gb(rc2, n, p0)
    res.paso(f"Cola izquierda: rc1 es el mayor r con Fb(r/{n}; {fmt(p0)}) ≤ α/2 → rc1 = {rc1} (Fb = {fmt(a1)}).")
    res.paso(f"Cola derecha: rc2 es el menor r con Gb(r/{n}; {fmt(p0)}) ≤ α/2 → rc2 = {rc2} (Gb = {fmt(a2)}).")
    res.paso(f"α real = {fmt(a1)} + {fmt(a2)} = {fmt(a1 + a2)} (con la binomial no se logra exactamente α).")
    res.critico = (f"Fb(rc1/{n}; {fmt(p0)}) ≤ α/2 → rc1 = {rc1} (Fb = {fmt(a1)}); "
                   f"Gb(rc2/{n}; {fmt(p0)}) ≤ α/2 → rc2 = {rc2} (Gb = {fmt(a2)})")
    res.cr = f"Si r ≤ {rc1} o r ≥ {rc2} → R. H0"
    res.rd = f"Si en una muestra de {n} hay {rc1} éxitos o menos, o {rc2} o más, se rechaza H0."
    res.valores = {"rc1": rc1, "rc2": rc2, "alfa_real": a1 + a2}
    if r is not None:
        res.decision = RECHAZA if (r <= rc1 or r >= rc2) else NO_RECHAZA
        if r <= rc1:
            cmp = f"r = {r} ≤ rc1 = {rc1} → cae en la zona de rechazo"
        elif r >= rc2:
            cmp = f"r = {r} ≥ rc2 = {rc2} → cae en la zona de rechazo"
        else:
            cmp = f"{rc1} < r = {r} < {rc2} → no cae en la zona de rechazo"
        res.paso(f"Muestra: {cmp} → {res.decision}.")
        res.concluir()
    if p1 is not None:
        f2 = Fb(rc2 - 1, n, p1)
        f1 = Fb(rc1, n, p1) if rc1 >= 0 else 0.0
        b = f2 - f1
        res.valores.update({"beta": b, "potencia": 1 - b})
        res.paso(f"β = probabilidad de NO rechazar H0 si en realidad p = p1 = {fmt(p1)}: β = P({rc1} < r < {rc2} | p1).")
        res.paso(f"β = Fb({rc2 - 1}/{n}; {fmt(p1)}) − Fb({rc1}/{n}; {fmt(p1)}) = {fmt(f2)} − {fmt(f1)} = {fmt(b)}; "
                 f"potencia 1 − β = {fmt(1 - b)}.")
    return res


def ensayo(p0: float, caso: str, alpha: float, n: int, r: int | None = None, p1: float | None = None,
           criterio: str | None = None) -> Resultado:
    """Ensayo exacto. caso 'I': H0 p ≤ p0 (rechazo si r ≥ rc); 'II': H0 p ≥ p0 (rechazo si r ≤ rc)."""
    caso = caso.upper()
    if caso not in ("I", "II", "III"):
        raise ValueError(f"caso debe ser 'I', 'II' o 'III' (se recibió {caso!r})")
    if caso == "III":
        return _ensayo_bilateral(p0, alpha, n, r, p1, criterio)
    rc = rc_exacto(n, p0, alpha, caso)
    res = Resultado(f"Ensayo exacto para p (caso {caso})")
    if criterio:
        res.paso(texto_criterio(criterio))
    res.plantear("p", "≤" if caso == "I" else "≥", p0, f"α = {fmt(alpha)}; n = {n}")
    _datos(res, f"p0 = {fmt(p0)}", f"n = {n}", f"α = {fmt(alpha)}",
           f"r = {r} (p̂ = {fmt(r / n)})" if r is not None else "", f"p1 = {fmt(p1)}" if p1 is not None else "")
    if caso == "I":
        ar = Gb(rc, n, p0)
        g_ant = Gb(rc - 1, n, p0)
        res.paso(f"Caso I (H0 con ≤): se rechaza H0 si aparecen muchos éxitos → rc es el menor r con "
                 f"Gb(r/{n}; {fmt(p0)}) ≤ α (probabilidad de r éxitos o más si p = p0). Se usa la binomial exacta.")
        res.paso(f"Búsqueda de rc: Gb({rc - 1}/{n}; {fmt(p0)}) = {fmt(g_ant)} > α = {fmt(alpha)} (no alcanza); "
                 f"Gb({rc}/{n}; {fmt(p0)}) = {fmt(ar)} ≤ α → rc = {rc}.")
        res.critico = (f"Gb(rc/{n}; {fmt(p0)}) ≤ α: Gb({rc - 1}/{n}; {fmt(p0)}) = {fmt(g_ant)}; "
                       f"Gb({rc}/{n}; {fmt(p0)}) = {fmt(ar)} → rc = {rc}")
        res.cr = f"Si r ≥ {rc} → R. H0"
        res.rd = f"Si en una muestra de {n} hay {rc} éxitos o más, se rechaza H0."
    else:
        ar = Fb(rc, n, p0)
        f_sig = Fb(rc + 1, n, p0)
        res.paso(f"Caso II (H0 con ≥): se rechaza H0 si aparecen pocos éxitos → rc es el mayor r con "
                 f"Fb(r/{n}; {fmt(p0)}) ≤ α (probabilidad de r éxitos o menos si p = p0). Se usa la binomial exacta.")
        res.paso(f"Búsqueda de rc: Fb({rc + 1}/{n}; {fmt(p0)}) = {fmt(f_sig)} > α = {fmt(alpha)} (se pasa); "
                 f"Fb({rc}/{n}; {fmt(p0)}) = {fmt(ar)} ≤ α → rc = {rc}.")
        res.critico = (f"Fb(rc/{n}; {fmt(p0)}) ≤ α: Fb({rc}/{n}; {fmt(p0)}) = {fmt(ar)}; "
                       f"Fb({rc + 1}/{n}; {fmt(p0)}) = {fmt(f_sig)} → rc = {rc}")
        res.cr = f"Si r ≤ {rc} → R. H0"
        res.rd = f"Si en una muestra de {n} hay {rc} éxitos o menos, se rechaza H0."
    res.paso(f"α real = {fmt(ar)} (con la binomial no se logra exactamente α; el real queda por debajo).")
    res.valores = {"rc": rc, "alfa_real": ar}
    if r is not None:
        rej = r >= rc if caso == "I" else r <= rc
        res.decision = RECHAZA if rej else NO_RECHAZA
        if caso == "I":
            cmp = (f"r = {r} ≥ rc = {rc} → cae en la zona de rechazo" if rej
                   else f"r = {r} < rc = {rc} → no cae en la zona de rechazo")
        else:
            cmp = (f"r = {r} ≤ rc = {rc} → cae en la zona de rechazo" if rej
                   else f"r = {r} > rc = {rc} → no cae en la zona de rechazo")
        res.paso(f"Muestra: {cmp} → {res.decision}.")
        res.concluir()
    if p1 is not None:
        b = Fb(rc - 1, n, p1) if caso == "I" else Gb(rc + 1, n, p1)
        res.valores.update({"beta": b, "potencia": 1 - b})
        if caso == "I":
            res.paso(f"β = probabilidad de NO rechazar H0 si en realidad p = p1 = {fmt(p1)}: P(r ≤ rc − 1) = "
                     f"Fb({rc - 1}/{n}; {fmt(p1)}) = {fmt(b)}; potencia 1 − β = {fmt(1 - b)}.")
        else:
            res.paso(f"β = probabilidad de NO rechazar H0 si en realidad p = p1 = {fmt(p1)}: P(r ≥ rc + 1) = "
                     f"Gb({rc + 1}/{n}; {fmt(p1)}) = {fmt(b)}; potencia 1 − β = {fmt(1 - b)}.")
    return res


def alfa_posteriori(p0: float, n: int, r: int, caso: str) -> Resultado:
    uno = caso.upper() == "I"
    a = Gb(r, n, p0) if uno else Fb(r, n, p0)
    res = Resultado("Riesgo a posteriori α*")
    res.valores = {"alfa*": a}
    _datos(res, f"p0 = {fmt(p0)}", f"n = {n}", f"r = {r}", f"caso {caso.upper()}")
    res.paso(f"α* es el riesgo más chico con el que se rechazaría H0 con esta muestra: la probabilidad, si p = p0, "
             f"de obtener {r} éxitos o {'más' if uno else 'menos'}.")
    res.paso(f"α* = {'Gb' if uno else 'Fb'}({r}/{n}; {fmt(p0)}) = {fmt(a)}.")
    res.paso(f"Con α ≥ {fmt(a * 100, 2)} % se rechazaría H0; con un α menor, no.")
    return res


def _cumple(n, rc, p0, p1, alpha, beta, caso):
    if caso == "I":
        return Gb(rc, n, p0) <= alpha and Fb(rc - 1, n, p1) <= beta
    return Fb(rc, n, p0) <= alpha and Gb(rc + 1, n, p1) <= beta


def plan_exacto(p0: float, p1: float, alpha: float, beta: float, criterio: str = "guia",
                n_desde: int = 1, n_hasta: int | None = None) -> Resultado:
    """Plan (n, rc) exacto que cumple α real ≤ α y β real ≤ β.

    criterio='guia' (por defecto): entre todos los (n, rc) que cumplen, el que minimiza |α real − α| + |β real − β|
      (la "solución óptima" de la guía; reproduce III-10, 11c, 12, 14, 16, 17, 22 y 26).
      Busca hasta n_hasta (por defecto 1,5 × el n mínimo + 50).
    criterio='minimo': el primer n que cumple.
    """
    aviso = riesgos(alpha, beta)
    import numpy as np
    from .core import binom_cdf, binom_sf
    caso = "I" if p1 > p0 else "II"
    res = Resultado(f"Plan de muestreo exacto (caso {caso})")
    n = max(1, n_desde)
    while True:
        rc = rc_exacto(n, p0, alpha, caso)
        if rc >= 0 and _cumple(n, rc, p0, p1, alpha, beta, caso):
            break
        n += 1
        if n > 200000:
            raise ValueError("No se encontró plan")
    n_min, rc_min = n, rc
    if criterio == "guia":
        tope = n_hasta or int(n_min * 1.5) + 50
        mejor = (float("inf"), n_min, rc_min)
        for nn in range(n_min, tope + 1):
            r = np.arange(0, nn + 1)
            if caso == "I":
                al = binom_sf(r - 1, nn, p0)      # Gb(r/n;p0)
                be = binom_cdf(r - 1, nn, p1)     # Fb(r−1/n;p1)
            else:
                al = binom_cdf(r, nn, p0)         # Fb(r/n;p0)
                be = binom_sf(r, nn, p1)          # Gb(r+1/n;p1)
            ok = (al <= alpha) & (be <= beta)
            if ok.any():
                d = np.where(ok, np.abs(al - alpha) + np.abs(be - beta), np.inf)
                i = int(np.argmin(d))
                if d[i] < mejor[0]:
                    mejor = (float(d[i]), nn, int(r[i]))
        _, n, rc = mejor
    _datos(res, f"p0 = {fmt(p0)}", f"p1 = {fmt(p1)}", f"α = {fmt(alpha)}", f"β = {fmt(beta)}")
    if aviso:
        res.paso(aviso)
    if caso == "I":
        a, b = Gb(rc, n, p0), Fb(rc - 1, n, p1)
        res.paso(f"p1 = {fmt(p1)} > p0 = {fmt(p0)} → caso I: se rechaza H0 si r ≥ rc.")
        res.paso(f"Se buscan n y rc que cumplan las dos condiciones a la vez: α real = Gb(rc/n; {fmt(p0)}) ≤ {fmt(alpha)} "
                 f"y β real = Fb(rc−1/n; {fmt(p1)}) ≤ {fmt(beta)}.")
        res.paso(f"Se prueba n = 1, 2, 3, …: para cada n se toma el rc exacto (el menor r con Gb ≤ α) y se mira si "
                 f"β real ≤ β. Primer n que cumple: n = {n_min}, rc = {rc_min}.")
    else:
        a, b = Fb(rc, n, p0), Gb(rc + 1, n, p1)
        res.paso(f"p1 = {fmt(p1)} < p0 = {fmt(p0)} → caso II: se rechaza H0 si r ≤ rc.")
        res.paso(f"Se buscan n y rc que cumplan las dos condiciones a la vez: α real = Fb(rc/n; {fmt(p0)}) ≤ {fmt(alpha)} "
                 f"y β real = Gb(rc+1/n; {fmt(p1)}) ≤ {fmt(beta)}.")
        res.paso(f"Se prueba n = 1, 2, 3, …: para cada n se toma el rc exacto (el mayor r con Fb ≤ α) y se mira si "
                 f"β real ≤ β. Primer n que cumple: n = {n_min}, rc = {rc_min}.")
    if criterio == "guia":
        res.paso(f"Solución óptima (α y β reales más próximos a los pedidos): n = {n}, rc = {rc} (α real = {fmt(a)}, β real = {fmt(b)}).")
    if caso == "I":
        res.paso(f"Verificación: α real = Gb({rc}/{n}; {fmt(p0)}) = {fmt(a)} ≤ {fmt(alpha)}; "
                 f"β real = Fb({rc - 1}/{n}; {fmt(p1)}) = {fmt(b)} ≤ {fmt(beta)}.")
    else:
        res.paso(f"Verificación: α real = Fb({rc}/{n}; {fmt(p0)}) = {fmt(a)} ≤ {fmt(alpha)}; "
                 f"β real = Gb({rc + 1}/{n}; {fmt(p1)}) = {fmt(b)} ≤ {fmt(beta)}.")
    res.paso(f"RD: revisar {n} unidades; rechazar H0 si r {'≥' if caso == 'I' else '≤'} {rc}.")
    res.valores = {"n": n, "rc": rc, "alfa_real": a, "beta_real": b, "n_minimo": n_min, "rc_minimo": rc_min}
    return res


def _comprobar_plan(res, n, rc, p0, p1, alpha, beta, caso):
    """Comprobación con la binomial exacta de un plan (n, rc) que salió de una aproximación."""
    if caso == "I":
        a, b = Gb(rc, n, p0), Fb(rc - 1, n, p1)
        ta, tb = f"Gb({rc}/{n}; {fmt(p0)})", f"Fb({rc - 1}/{n}; {fmt(p1)})"
    else:
        a, b = Fb(rc, n, p0), Gb(rc + 1, n, p1)
        ta, tb = f"Fb({rc}/{n}; {fmt(p0)})", f"Gb({rc + 1}/{n}; {fmt(p1)})"
    oka, okb = a <= alpha + 1e-12, b <= beta + 1e-12
    res.paso(f"Comprobación con la binomial exacta (n = {n}, rc = {rc}): α real = {ta} = {fmt(a)} "
             f"{'≤' if oka else '>'} {fmt(alpha)} {'✓' if oka else '✗'}; β real = {tb} = {fmt(b)} "
             f"{'≤' if okb else '>'} {fmt(beta)} {'✓' if okb else '✗'}.")
    if not (oka and okb):
        res.paso("La aproximación no alcanza con este n: el plan exacto (plan_exacto) da el n y rc que cumplen los dos riesgos.")
    return a, b


def n_normal(p0: float, p1: float, alpha: float, beta: float) -> Resultado:
    """n por aproximación Normal; luego rc exacto con ese n."""
    aviso = riesgos(alpha, beta)
    caso = "I" if p1 > p0 else "II"
    bruto = ((Z(1 - alpha) * math.sqrt(p0 * (1 - p0)) + Z(1 - beta) * math.sqrt(p1 * (1 - p1))) / (p1 - p0)) ** 2
    n = arriba(bruto)
    rc = rc_exacto(n, p0, alpha, caso)
    res = Resultado("Plan por aproximación Normal")
    za, zb = Z(1 - alpha), Z(1 - beta)
    s0, s1 = math.sqrt(p0 * (1 - p0)), math.sqrt(p1 * (1 - p1))
    _datos(res, f"p0 = {fmt(p0)}", f"p1 = {fmt(p1)}", f"α = {fmt(alpha)}", f"β = {fmt(beta)}")
    if aviso:
        res.paso(aviso)
    res.paso(f"p1 = {fmt(p1)} {'>' if caso == 'I' else '<'} p0 = {fmt(p0)} → caso {caso}: se rechaza H0 si "
             f"r {'≥' if caso == 'I' else '≤'} rc.")
    res.paso(f"Cuantiles: Z(1−α) = Z({fmt(1 - alpha, 3)}) = {fmt(za)}; Z(1−β) = Z({fmt(1 - beta, 3)}) = {fmt(zb)}.")
    res.paso(f"√(p0q0) = √({fmt(p0)}·{fmt(1 - p0)}) = {fmt(s0)}; √(p1q1) = √({fmt(p1)}·{fmt(1 - p1)}) = {fmt(s1)}.")
    res.paso(f"n = [(Z(1−α)√(p0q0) + Z(1−β)√(p1q1))/(p1 − p0)]² = [({fmt(za)}·{fmt(s0)} + {fmt(zb)}·{fmt(s1)})/"
             f"{_par(p1 - p0)}]² = {fmt(bruto)} → n siempre se redondea hacia arriba: {n}.")
    b = Fb(rc - 1, n, p1) if caso == "I" else Gb(rc + 1, n, p1)
    if caso == "I":
        res.paso(f"Con n = {n} se busca el rc exacto (binomial): rc = {rc}; β real = Fb({rc - 1}/{n}; {fmt(p1)}) = {fmt(b)}.")
    else:
        res.paso(f"Con n = {n} se busca el rc exacto (binomial): rc = {rc}; β real = Gb({rc + 1}/{n}; {fmt(p1)}) = {fmt(b)}.")
    _comprobar_plan(res, n, rc, p0, p1, alpha, beta, caso)
    res.valores = {"n": n, "rc": rc, "beta_real": b}
    return res


def n_poisson(p0: float, p1: float, alpha: float, beta: float, variante: str = "libro",
              redondeo_rc: str = "libro") -> Resultado:
    """n por aproximación de Poisson con la ecuación de García (apunte, Ensayos de Hipótesis, pp. 46‑47).

    variante='libro' (por defecto) usa la "a" que el apunte da para cada caso:
      caso I  (p1 > p0, R = p1/p0): a = (Z(1−β) + Z(1−α)·∛R) / (2(∛R − 1)); ν = 2·rc.
      caso II (p1 < p0, R = p0/p1): a = (Z(1−α) + Z(1−β)·∛R) / (2(∛R − 1)); ν = 2·rc + 2.
    ('poisson' o 'varianza' fuerzan una de las dos fórmulas para los dos casos.)
    redondeo_rc='libro': el apunte no dice cómo redondear rc; la guía (III‑11c, 17, 22a y 22b) toma
      rc = ⌊ν/2⌋ en el caso I y rc = ⌈(ν−2)/2⌉ en el caso II. Con ese ν se calcula n (el mayor de los dos)
      y después se informa el rc crítico para el n obtenido, como hace la guía.
    """
    aviso = riesgos(alpha, beta)
    caso = "I" if p1 > p0 else "II"
    R = p1 / p0 if caso == "I" else p0 / p1
    if variante == "libro":
        variante = "poisson" if caso == "I" else "varianza"
    aa, v = garcia(R, Z(1 - alpha), Z(1 - beta), variante=variante)
    if redondeo_rc == "libro":
        rd = math.floor if caso == "I" else math.ceil
    else:
        rd = math.ceil if redondeo_rc == "arriba" else (math.floor if redondeo_rc == "abajo" else round)
    res = Resultado(f"Plan por aproximación de Poisson (caso {caso})")
    formula = "(Z(1−β) + Z(1−α)·∛R)" if variante == "poisson" else "(Z(1−α) + Z(1−β)·∛R)"
    _datos(res, f"p0 = {fmt(p0)}", f"p1 = {fmt(p1)}", f"α = {fmt(alpha)}", f"β = {fmt(beta)}")
    if aviso:
        res.paso(aviso)
    if caso == "I":
        res.paso(f"p1 = {fmt(p1)} > p0 = {fmt(p0)} → caso I; R = p1/p0 = {fmt(p1)}/{fmt(p0)} = {fmt(R)}.")
    else:
        res.paso(f"p1 = {fmt(p1)} < p0 = {fmt(p0)} → caso II; R = p0/p1 = {fmt(p0)}/{fmt(p1)} = {fmt(R)}.")
    res.paso(f"Cuantiles: Z(1−α) = Z({fmt(1 - alpha, 3)}) = {fmt(Z(1 - alpha))}; Z(1−β) = Z({fmt(1 - beta, 3)}) = "
             f"{fmt(Z(1 - beta))}. Con Poisson, 2np ~ χ² y la ecuación de García da los grados de libertad ν.")
    res.paso(f"R = {fmt(R)}; a = {formula}/(2(∛R − 1)) = {fmt(aa)}; ν = (2/9)(a + √(a² + 1))² = {fmt(v)}.")
    if caso == "I":
        rcn = int(rd(v / 2))
        nu = 2 * rcn
        na, nb = C(alpha, nu) / (2 * p0), C(1 - beta, nu) / (2 * p1)
        res.paso(f"rc = ν/2 → {rcn}; ν = 2rc = {nu}. n = máx(χ²(α; ν)/(2p0), χ²(1−β; ν)/(2p1)) = máx({fmt(na)}, {fmt(nb)}).")
    else:
        rcn = int(rd((v - 2) / 2))
        nu = 2 * rcn + 2
        na, nb = C(1 - alpha, nu) / (2 * p0), C(beta, nu) / (2 * p1)
        res.paso(f"rc = (ν−2)/2 → {rcn}; ν = 2rc + 2 = {nu}. n = máx(χ²(1−α; ν)/(2p0), χ²(β; ν)/(2p1)) = máx({fmt(na)}, {fmt(nb)}).")
    n = arriba(max(na, nb))
    rc = rc_exacto(n, p0, alpha, caso)
    res.paso(f"n = {n}. Valor crítico para ese n: rc = {rc} (RD: rechazar H0 si r {'≥' if caso == 'I' else '≤'} {rc}).")
    _comprobar_plan(res, n, rc, p0, p1, alpha, beta, caso)
    res.valores = {"nu_garcia": v, "rc": rc, "n": n}
    return res


def aql_ltpd(n: int, rc: int, alpha: float | None = None, beta: float | None = None,
             p0: float | None = None, p1: float | None = None) -> Resultado:
    """Plan de caso I (n, rc): rechazar el lote si r ≥ rc. Funciona en las dos direcciones.

    Lado del proveedor: con α se busca el AQL (Gb(rc/n; p0) = α); con el AQL (p0), se calcula α = Gb(rc/n; p0).
    Lado del consumidor: con β se busca el LTPD (Fb(rc−1/n; p1) = β); con el LTPD (p1), se calcula β = Fb(rc−1/n; p1).
    """
    if alpha is None and p0 is None and beta is None and p1 is None:
        raise ValueError("Cargá α o el AQL (p0), y/o β o el LTPD (p1).")
    for nom, x in (("α", alpha), ("β", beta), ("AQL (p0)", p0), ("LTPD (p1)", p1)):
        if x is not None and not 0 < x < 1:
            raise ValueError(f"{nom} = {fmt(x)} tiene que estar entre 0 y 1 (ej. 0,05).")
    res = Resultado("AQL y LTPD de un plan")
    _datos(res, f"n = {n}", f"rc = {rc}", f"α = {fmt(alpha)}" if alpha is not None else "",
           f"β = {fmt(beta)}" if beta is not None else "", f"AQL = p0 = {fmt(p0)}" if p0 is not None else "",
           f"LTPD = p1 = {fmt(p1)}" if p1 is not None else "")
    res.paso(f"Plan de caso I: se revisan {n} unidades y se rechaza el lote si r ≥ {rc} (se acepta si r ≤ {rc - 1}).")
    res.valores = {}
    interp = []
    if p0 is not None:
        alpha = Gb(rc, n, p0)
        res.paso(f"Riesgo del proveedor (α): probabilidad de rechazar un lote bueno, con p = AQL = {fmt(p0)} → "
                 f"α = P(r ≥ {rc}) = Gb({rc}/{n}; {fmt(p0)}) = {fmt(alpha)}.")
        res.valores.update({"AQL": p0, "alfa": alpha})
    elif alpha is not None:
        p0 = resolver_p(lambda p: Gb(rc, n, p), alpha)
        res.paso(f"AQL (p0): el p con el que el plan rechaza con probabilidad α → Gb({rc}/{n}; p0) = {fmt(alpha)} → AQL = {fmt(p0)}.")
        res.valores["AQL"] = p0
    if p0 is not None:
        interp.append(f"un lote con {fmt(p0 * 100, 2)} % defectuoso se rechaza por error con probabilidad {fmt(alpha)} "
                      f"(riesgo del proveedor)")
    if p1 is not None:
        beta = Fb(rc - 1, n, p1)
        res.paso(f"Riesgo del consumidor (β): probabilidad de aceptar un lote malo, con p = LTPD = {fmt(p1)} → "
                 f"β = P(r ≤ {rc - 1}) = Fb({rc - 1}/{n}; {fmt(p1)}) = {fmt(beta)}.")
        res.valores.update({"LTPD": p1, "beta": beta})
    elif beta is not None:
        p1 = resolver_p(lambda p: Fb(rc - 1, n, p), beta)
        res.paso(f"LTPD (p1): el p con el que el plan acepta con probabilidad β → Fb({rc - 1}/{n}; p1) = {fmt(beta)} → LTPD = {fmt(p1)}.")
        res.valores["LTPD"] = p1
    if p1 is not None:
        interp.append(f"un lote con {fmt(p1 * 100, 2)} % defectuoso se acepta por error con probabilidad {fmt(beta)} "
                      f"(riesgo del consumidor)")
    res.paso("Se interpreta: " + "; ".join(interp) + ".")
    return res


def n_relacion(R: float, conf: float = 0.95, p_hat: float = 0.5, metodo: str = "normal") -> Resultado:
    """n para que la relación entre límites del intervalo de p sea R = B/A (guía III-15 d).

    metodo='normal': n = [(R + 1)·Z(1−α/2)/(R − 1)]²·(1/p̂ − 1) + 1
    metodo='poisson': si p̂ < 0,5, r = n·p̂ con R = χ²(1−α/2; 2r+2)/χ²(α/2; 2r);
      si p̂ ≥ 0,5 se trabaja con los fracasos: R = (2n − χ²(α/2; 2n(1−p̂)))/(2n − χ²(1−α/2; 2n(1−p̂)+2)).
      Se prueban valores de n hasta alcanzar R.
    """
    a = alfa_de_conf(conf)
    res = Resultado("Tamaño de muestra por relación entre límites (Bernoulli)")
    _datos(res, f"R = {fmt(R)} (relación B/A entre los límites del intervalo para p)", f"1 − α = {nc(a)} → α = {fmt(a)}",
           f"p̂ = {fmt(p_hat)}")
    if metodo == "normal":
        z = Z(1 - a / 2)
        bruto = ((R + 1) * Z(1 - a / 2) / (R - 1)) ** 2 * (1 / p_hat - 1) + 1
        n = arriba(bruto)
        res.paso("Con la aproximación Normal: n = [(R + 1)·Z(1−α/2)/(R − 1)]²·(1/p̂ − 1) + 1.")
        res.paso(f"Cuantil: Z(1−α/2) = Z({fmt(1 - a / 2, 3)}) = {fmt(z)}.")
        res.paso(f"n = [({fmt(R)} + 1)·{fmt(z)}/({fmt(R)} − 1)]²·(1/{fmt(p_hat)} − 1) + 1 = "
                 f"{fmt((R + 1) * z / (R - 1))}²·{fmt(1 / p_hat - 1)} + 1 = {fmt(bruto)} → n siempre se redondea hacia arriba: {n}.")

        def rel(k):
            e = z * math.sqrt(p_hat * (1 - p_hat) / (k - 1))
            v = (p_hat + e) / (p_hat - e) if p_hat > e else float("inf")
            return v, (f"e = Z(1−α/2)·√(p̂(1−p̂)/(n−1)) = {fmt(e)} y B/A = (p̂ + e)/(p̂ − e) = "
                       f"({fmt(p_hat)} + {fmt(e)})/({fmt(p_hat)} − {fmt(e)})")
        comprobar_n(res, n, rel, R, "B/A")
    elif p_hat < 0.5:
        r = 1
        while C(1 - a / 2, 2 * r + 2) / C(a / 2, 2 * r) > R:
            r += 1
        n = arriba(r / p_hat)
        res.paso(f"Poisson: menor r con χ²(1−α/2; 2r+2)/χ²(α/2; 2r) ≤ R → r = {r}; n = r/p̂ → {n}.")

        def rel(k):
            c1, c2 = C(1 - a / 2, 2 * k + 2), C(a / 2, 2 * k)
            return c1 / c2, f"B/A = χ²(1−α/2; {2 * k + 2})/χ²(α/2; {2 * k}) = {fmt(c1)}/{fmt(c2)}"
        comprobar_n(res, r, rel, R, "B/A", var="r", minimo=1)
    else:
        q = 1 - p_hat
        f = lambda n: (2 * n - C(a / 2, 2 * n * q)) / (2 * n - C(1 - a / 2, 2 * n * q + 2))
        lo = 2
        while not (2 * lo - C(1 - a / 2, 2 * lo * q + 2) > 0 and f(lo) > R):
            lo += 1
        hi = lo * 2
        while f(hi) > R:
            lo, hi = hi, hi * 2
        while hi - lo > 1:
            mid = (lo + hi) // 2
            if f(mid) > R:
                lo = mid
            else:
                hi = mid
        n = hi
        res.paso(f"Poisson con fracasos (p̂ ≥ 0,5): (2n − χ²(α/2; 2nq))/(2n − χ²(1−α/2; 2nq+2)) = R, probando n → {n}.")
        comprobar_n(res, n, lambda k: (f(k), f"B/A = (2n − χ²(α/2; 2nq))/(2n − χ²(1−α/2; 2nq+2))"),
                    R, "B/A", minimo=lo)
    res.valores = {"n": n}
    return res
