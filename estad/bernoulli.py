"""Tema III – Inferencia en los procesos de Bernoulli (muestreo a la Binomial).

Regla del apunte: estimación y ensayo con la Binomial EXACTA; las aproximaciones
(Normal y Poisson) solo para calcular tamaños de muestra.
"""
from __future__ import annotations

import math

from .core import (nc, NO_RECHAZA, RECHAZA, C, F, Fb, Gb, Resultado, Z, alfa_de_conf, arriba, fmt, garcia,
                   resolver_p, texto_criterio)


def intervalo(r: int, n: int, conf: float = 0.95, unilateral: str | None = None, r0_alfa: str = "apunte") -> Resultado:
    """IC exacto para p.

    r0_alfa: con r = 0, el apunte usa Fb(0/n;B) = α ('apunte'); la guía (III-3 b) usa α/2 ('guia').
    unilateral='superior': fracción máxima, Fb(r/n;B) = α. 'inferior': fracción mínima, Gb(r/n;A) = α.
    """
    a = alfa_de_conf(conf)
    res = Resultado("Intervalo de confianza exacto para p")
    if unilateral not in (None, "", "superior", "inferior"):
        raise ValueError(f"unilateral debe ser 'superior' o 'inferior' (se recibió {unilateral!r})")
    if unilateral == "inferior":
        A = resolver_p(lambda p: Gb(r, n, p), a) if r > 0 else 0.0
        res.paso(f"Un solo límite: Gb({r}/{n}; A) = {fmt(a)} → A = {fmt(A)}.")
        if 0 < r < n:
            fa = F(1 - a, 2 * n - 2 * r + 2, 2 * r)
            res.paso(f"Verificación con F: A = 1/(1 + (n−r+1)/r·F(1−α)) = 1/(1 + {n - r + 1}/{r}·{fmt(fa)}) = "
                     f"{fmt(1 / (1 + (n - r + 1) / r * fa))}.")
        res.valores = {"A": A}
        res.conclusion = f"P(p ≥ {fmt(A)}) = {nc(a)}"
        return res
    if unilateral == "superior":
        B = resolver_p(lambda p: Fb(r, n, p), a)
        res.paso(f"Un solo límite: Fb({r}/{n}; B) = {fmt(a)} → B = {fmt(B)}.")
        res.valores = {"B": B}
        res.conclusion = f"P(p ≤ {fmt(B)}) = {nc(a)}"
        return res
    if r == 0:
        A = 0.0
        objetivo = a if r0_alfa == "apunte" else a / 2
        res.paso(f"r = 0 → A = 0 y Fb(0/{n}; B) = {fmt(objetivo)} ({'α, según apunte' if r0_alfa == 'apunte' else 'α/2, como en la guía'}).")
    else:
        A = resolver_p(lambda p: Gb(r, n, p), a / 2)
        objetivo = a / 2
        res.paso(f"Gb({r}/{n}; A) = α/2 = {fmt(a / 2)} → A = {fmt(A)}.")
    B = resolver_p(lambda p: Fb(r, n, p), objetivo)
    res.paso(f"Fb({r}/{n}; B) = {fmt(objetivo)} → B = {fmt(B)}.")
    if r > 0 and r < n:
        fa = F(1 - a / 2, 2 * n - 2 * r + 2, 2 * r)
        fb = F(1 - a / 2, 2 * r + 2, 2 * n - 2 * r)
        res.paso(f"Verificación con F: A = 1/(1 + (n−r+1)/r·{fmt(fa)}) = {fmt(1 / (1 + (n - r + 1) / r * fa))}; "
                 f"B = 1/(1 + (n−r)/((r+1)·{fmt(fb)})) = {fmt(1 / (1 + (n - r) / ((r + 1) * fb)))}.")
    res.valores = {"A": A, "B": B, "p_hat": r / n}
    res.conclusion = f"P({fmt(A)} ≤ p ≤ {fmt(B)}) = {nc(a)}"
    return res


def elegir_aproximacion(n: int, p: float) -> Resultado:
    """Normal, Poisson o criterio de Mermoz."""
    res = Resultado("Elección de la aproximación")
    normal = n * p > 10 and n * (1 - p) > 10
    poisson = p <= 0.005
    res.paso(f"np = {fmt(n * p)}; n(1−p) = {fmt(n * (1 - p))}; p = {fmt(p)}.")
    if normal != poisson:
        elec = "Normal" if normal else "Poisson"
        res.paso(f"Se cumple solo la condición de {elec}.")
    else:
        n0 = 0.23 * (1 - p) ** 2 / p ** 3 if p <= 0.5 else 0.23 * p ** 2 / (1 - p) ** 3
        elec = "Normal" if n > n0 else "Poisson"
        res.paso(f"Se cumplen ambas o ninguna → Mermoz: n0 = {fmt(n0)}; n {'>' if n > n0 else '<'} n0 → {elec}.")
        res.valores["n0"] = n0
    res.valores["aproximacion"] = elec
    return res


def n_estimar(e: float, conf: float = 0.95, p_hat: float = 0.5, n_actual: int = 0) -> Resultado:
    """n para estimar p con error e (aproximación Normal con n − 1): n = (Z/e)²·p̂(1−p̂) + 1."""
    a = alfa_de_conf(conf)
    bruto = (Z(1 - a / 2) / e) ** 2 * p_hat * (1 - p_hat) + 1
    n = arriba(bruto)
    res = Resultado("Tamaño de muestra para estimar p (aproximación Normal)")
    res.paso(f"n = (Z(1−α/2)/e)²·p̂(1−p̂) + 1 = ({fmt(Z(1 - a / 2))}/{fmt(e)})²·{fmt(p_hat * (1 - p_hat))} + 1 = {fmt(bruto)} → {n}.")
    res.valores = {"n": n}
    if n_actual:
        res.valores["adicionales"] = n - n_actual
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
    res.paso("Caso III (bilateral): α/2 en cada cola.")
    a1 = Fb(rc1, n, p0) if rc1 >= 0 else 0.0
    a2 = Gb(rc2, n, p0)
    res.critico = (f"Fb(rc1/{n}; {fmt(p0)}) ≤ α/2 → rc1 = {rc1} (Fb = {fmt(a1)}); "
                   f"Gb(rc2/{n}; {fmt(p0)}) ≤ α/2 → rc2 = {rc2} (Gb = {fmt(a2)})")
    res.cr = f"Si r ≤ {rc1} o r ≥ {rc2} → R. H0"
    res.rd = f"Si en una muestra de {n} hay {rc1} éxitos o menos, o {rc2} o más, se rechaza H0."
    res.valores = {"rc1": rc1, "rc2": rc2, "alfa_real": a1 + a2}
    if r is not None:
        res.decision = RECHAZA if (r <= rc1 or r >= rc2) else NO_RECHAZA
        res.paso(f"Muestra: r = {r} (p̂ = {fmt(r / n)}) → {res.decision}.")
        res.concluir()
    if p1 is not None:
        b = Fb(rc2 - 1, n, p1) - (Fb(rc1, n, p1) if rc1 >= 0 else 0.0)
        res.valores.update({"beta": b, "potencia": 1 - b})
        res.paso(f"β = Fb({rc2 - 1}/{n}; {fmt(p1)}) − Fb({rc1}/{n}; {fmt(p1)}) = {fmt(b)}; potencia = {fmt(1 - b)}.")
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
    if caso == "I":
        ar = Gb(rc, n, p0)
        res.critico = (f"Gb(rc/{n}; {fmt(p0)}) ≤ α: Gb({rc - 1}/{n}; {fmt(p0)}) = {fmt(Gb(rc - 1, n, p0))}; "
                       f"Gb({rc}/{n}; {fmt(p0)}) = {fmt(ar)} → rc = {rc}")
        res.cr = f"Si r ≥ {rc} → R. H0"
        res.rd = f"Si en una muestra de {n} hay {rc} éxitos o más, se rechaza H0."
    else:
        ar = Fb(rc, n, p0)
        res.critico = (f"Fb(rc/{n}; {fmt(p0)}) ≤ α: Fb({rc}/{n}; {fmt(p0)}) = {fmt(ar)}; "
                       f"Fb({rc + 1}/{n}; {fmt(p0)}) = {fmt(Fb(rc + 1, n, p0))} → rc = {rc}")
        res.cr = f"Si r ≤ {rc} → R. H0"
        res.rd = f"Si en una muestra de {n} hay {rc} éxitos o menos, se rechaza H0."
    res.valores = {"rc": rc, "alfa_real": ar}
    if r is not None:
        rej = r >= rc if caso == "I" else r <= rc
        res.decision = RECHAZA if rej else NO_RECHAZA
        res.paso(f"Muestra: r = {r} (p̂ = {fmt(r / n)}) → {res.decision}.")
        res.concluir()
    if p1 is not None:
        b = Fb(rc - 1, n, p1) if caso == "I" else Gb(rc + 1, n, p1)
        res.valores.update({"beta": b, "potencia": 1 - b})
        res.paso(f"β = {'Fb(' + str(rc - 1) if caso == 'I' else 'Gb(' + str(rc + 1)}/{n}; {fmt(p1)}) = {fmt(b)}; potencia = {fmt(1 - b)}.")
    return res


def alfa_posteriori(p0: float, n: int, r: int, caso: str) -> Resultado:
    a = Gb(r, n, p0) if caso.upper() == "I" else Fb(r, n, p0)
    res = Resultado("Riesgo a posteriori α*")
    res.valores = {"alfa*": a}
    res.paso(f"α* = {'Gb' if caso.upper() == 'I' else 'Fb'}({r}/{n}; {fmt(p0)}) = {fmt(a)}.")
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
    import numpy as np
    from scipy import stats as _st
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
                al = _st.binom.sf(r - 1, nn, p0)      # Gb(r/n;p0)
                be = _st.binom.cdf(r - 1, nn, p1)     # Fb(r−1/n;p1)
            else:
                al = _st.binom.cdf(r, nn, p0)         # Fb(r/n;p0)
                be = _st.binom.sf(r, nn, p1)          # Gb(r+1/n;p1)
            ok = (al <= alpha) & (be <= beta)
            if ok.any():
                d = np.where(ok, np.abs(al - alpha) + np.abs(be - beta), np.inf)
                i = int(np.argmin(d))
                if d[i] < mejor[0]:
                    mejor = (float(d[i]), nn, int(r[i]))
        _, n, rc = mejor
    if caso == "I":
        a, b = Gb(rc, n, p0), Fb(rc - 1, n, p1)
        res.paso(f"Se buscan n y rc con Gb(rc/n; {fmt(p0)}) ≤ {fmt(alpha)} y Fb(rc−1/n; {fmt(p1)}) ≤ {fmt(beta)}.")
    else:
        a, b = Fb(rc, n, p0), Gb(rc + 1, n, p1)
        res.paso(f"Se buscan n y rc con Fb(rc/n; {fmt(p0)}) ≤ {fmt(alpha)} y Gb(rc+1/n; {fmt(p1)}) ≤ {fmt(beta)}.")
    res.paso(f"Primer n que cumple: n = {n_min}, rc = {rc_min}.")
    if criterio == "guia":
        res.paso(f"Solución óptima (α y β reales más próximos a los pedidos): n = {n}, rc = {rc} (α real = {fmt(a)}, β real = {fmt(b)}).")
    res.paso(f"RD: revisar {n} unidades; rechazar H0 si r {'≥' if caso == 'I' else '≤'} {rc}.")
    res.valores = {"n": n, "rc": rc, "alfa_real": a, "beta_real": b, "n_minimo": n_min, "rc_minimo": rc_min}
    return res


def n_normal(p0: float, p1: float, alpha: float, beta: float) -> Resultado:
    """n por aproximación Normal; luego rc exacto con ese n."""
    caso = "I" if p1 > p0 else "II"
    bruto = ((Z(1 - alpha) * math.sqrt(p0 * (1 - p0)) + Z(1 - beta) * math.sqrt(p1 * (1 - p1))) / (p1 - p0)) ** 2
    n = arriba(bruto)
    rc = rc_exacto(n, p0, alpha, caso)
    res = Resultado("Plan por aproximación Normal")
    res.paso(f"n = [(Z(1−α)√(p0q0) + Z(1−β)√(p1q1))/(p1 − p0)]² = {fmt(bruto)} → {n}.")
    res.paso(f"rc exacto con n = {n}: {rc}.")
    b = Fb(rc - 1, n, p1) if caso == "I" else Gb(rc + 1, n, p1)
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
    res.valores = {"nu_garcia": v, "rc": rc, "n": n}
    return res


def aql_ltpd(n: int, rc: int, alpha: float, beta: float) -> Resultado:
    """Para un plan (n, rc) de caso I: AQL con Gb(rc/n;p0) = α y LTPD con Fb(rc−1/n;p1) = β."""
    p0 = resolver_p(lambda p: Gb(rc, n, p), alpha)
    p1 = resolver_p(lambda p: Fb(rc - 1, n, p), beta)
    res = Resultado("AQL y LTPD de un plan")
    res.paso(f"Gb({rc}/{n}; p0) = {fmt(alpha)} → AQL = {fmt(p0)}.")
    res.paso(f"Fb({rc - 1}/{n}; p1) = {fmt(beta)} → LTPD = {fmt(p1)}.")
    res.valores = {"AQL": p0, "LTPD": p1}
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
    if metodo == "normal":
        bruto = ((R + 1) * Z(1 - a / 2) / (R - 1)) ** 2 * (1 / p_hat - 1) + 1
        n = arriba(bruto)
        res.paso(f"n = [(R + 1)·Z(1−α/2)/(R − 1)]²·(1/p̂ − 1) + 1 = {fmt(bruto)} → {n}.")
    elif p_hat < 0.5:
        r = 1
        while C(1 - a / 2, 2 * r + 2) / C(a / 2, 2 * r) > R:
            r += 1
        n = arriba(r / p_hat)
        res.paso(f"Poisson: menor r con χ²(1−α/2; 2r+2)/χ²(α/2; 2r) ≤ R → r = {r}; n = r/p̂ → {n}.")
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
    res.valores = {"n": n}
    return res
