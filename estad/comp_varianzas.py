"""Tema IV – Comparación de varianzas (φ² = σ1²/σ2²) o desvíos (φ = σ1/σ2) con F de Fisher-Snedecor."""
from __future__ import annotations

import math

from .core import riesgos, relacion_pedida, comprobar_n, nc, NO_RECHAZA, RECHAZA, F, FF, Resultado, T, alfa_de_conf, arriba, fmt


def intervalo(S1: float, n1: int, S2: float, n2: int, conf: float = 0.95, sobre: str = "desvio") -> Resultado:
    a = alfa_de_conf(conf)
    v1, v2 = n1 - 1, n2 - 1
    j2 = S1 ** 2 / S2 ** 2
    A = j2 / F(1 - a / 2, v1, v2)
    B = j2 / F(a / 2, v1, v2)
    r = Resultado(f"Intervalo para {'σ1/σ2' if sobre == 'desvio' else 'σ1²/σ2²'}")
    r.paso(f"j² = S1²/S2² = {fmt(j2)}; ν1 = {v1}, ν2 = {v2}.")
    r.paso(f"A = j²/F(1−α/2; ν1; ν2) = {fmt(j2)}/{fmt(F(1 - a / 2, v1, v2))} = {fmt(A)}; B = j²/F(α/2; ν1; ν2) = {fmt(j2)}/{fmt(F(a / 2, v1, v2))} = {fmt(B)}.")
    if sobre == "desvio":
        r.paso(f"Para desvíos: A' = {fmt(math.sqrt(A))}; B' = {fmt(math.sqrt(B))}.")
        r.valores = {"A'": math.sqrt(A), "B'": math.sqrt(B)}
        r.conclusion = f"P({fmt(math.sqrt(A))} ≤ σ1/σ2 ≤ {fmt(math.sqrt(B))}) = {nc(a)}"
    else:
        r.valores = {"A": A, "B": B}
        r.conclusion = f"P({fmt(A)} ≤ σ1²/σ2² ≤ {fmt(B)}) = {nc(a)}"
    return r


def ensayo(S1: float, n1: int, S2: float, n2: int, caso: str, alpha: float, phi0: float = 1.0,
           sobre: str = "desvio", phi1: float | None = None) -> Resultado:
    """caso 'I': H0 φ ≤ φ0 (rechazo si j > jc); 'II': H0 φ ≥ φ0 (rechazo si j < jc).
    phi0 y phi1 se expresan como relación de desvíos si sobre='desvio' (o de varianzas si 'varianza')."""
    caso = caso.upper()
    if caso not in ("I", "II", "III"):
        raise ValueError(f"caso debe ser 'I', 'II' o 'III' (se recibió {caso!r})")
    v1, v2 = n1 - 1, n2 - 1
    f02 = phi0 ** 2 if sobre == "desvio" else phi0
    j2 = S1 ** 2 / S2 ** 2
    r = Resultado(f"Ensayo de comparación de {'desvíos' if sobre == 'desvio' else 'varianzas'} (caso {caso})")
    r.plantear("σ1/σ2" if sobre == "desvio" else "σ1²/σ2²", {"I": "≤", "II": "≥", "III": "="}[caso], phi0,
               f"α = {fmt(alpha)}; ν1 = {v1}; ν2 = {v2}")
    if caso == "III":
        p1, p2 = alpha / 2, 1 - alpha / 2
        jc1, jc2b = f02 * F(p1, v1, v2), f02 * F(p2, v1, v2)
        r.critico = (f"jc1² = φ0²·F({fmt(p1, 3)}; {v1}; {v2}) = {fmt(jc1)}; "
                     f"jc2² = φ0²·F({fmt(p2, 3)}; {v1}; {v2}) = {fmt(jc2b)}")
        r.cr = f"Si j² < {fmt(jc1)} o j² > {fmt(jc2b)} → R. H0"
        r.rd = f"Si la relación S1²/S2² de las muestras queda fuera de [{fmt(jc1)}; {fmt(jc2b)}], se rechaza H0."
        rej = j2 < jc1 or j2 > jc2b
        r.paso("Caso III (bilateral): α/2 en cada cola.")
    else:
        p = 1 - alpha if caso == "I" else alpha
        jc2 = f02 * F(p, v1, v2)
        r.critico = (f"jc² = φ0²·F({fmt(p, 3)}; {v1}; {v2}) = {fmt(f02)}·{fmt(F(p, v1, v2))} = {fmt(jc2)}"
                     + (f" → jc = {fmt(math.sqrt(jc2))}" if sobre == "desvio" else ""))
        r.cr = f"Si j² {'>' if caso == 'I' else '<'} {fmt(jc2)} → R. H0"
        r.rd = f"Si la relación S1²/S2² de las muestras es {'mayor' if caso == 'I' else 'menor'} que {fmt(jc2)}, se rechaza H0."
        rej = j2 > jc2 if caso == "I" else j2 < jc2
    r.decision = RECHAZA if rej else NO_RECHAZA
    r.paso(f"j² = S1²/S2² = {fmt(j2)} (j = {fmt(math.sqrt(j2))}) → {r.decision}.")
    r.concluir()
    if caso == "III":
        r.valores = {"jc1_2": jc1, "jc2_2": jc2b, "j": math.sqrt(j2), "j2": j2}
        if phi1 is not None:
            r.paso("β para el caso III no está implementado (el apunte lo calcula para casos I y II).")
        return r
    r.valores = {"jc": math.sqrt(jc2), "jc2": jc2, "j": math.sqrt(j2), "j2": j2}
    if phi1 is not None:
        f12 = phi1 ** 2 if sobre == "desvio" else phi1
        x = f02 / f12 * F(p, v1, v2)
        b = FF(x, v1, v2) if caso == "I" else 1 - FF(x, v1, v2)
        r.valores.update({"beta": b, "potencia": 1 - b})
        r.paso(f"β = {'' if caso == 'I' else '1 − '}FF((φ0²/φ1²)·F) = {'' if caso == 'I' else '1 − '}FF({fmt(x)}) = {fmt(b)}; potencia = {fmt(1 - b)}.")
    return r


def prueba_F_previa(S1: float, n1: int, S2: float, n2: int, alpha: float = 0.10) -> Resultado:
    """Paso previo a comparar medias: H0 σ_mayor ≤ σ_menor, S mayor arriba, α = 10 %."""
    if S1 >= S2:
        Sb, nb, Ss, ns, et = S1, n1, S2, n2, ("1", "2")
    else:
        Sb, nb, Ss, ns, et = S2, n2, S1, n1, ("2", "1")
    j2 = Sb ** 2 / Ss ** 2
    Fc = F(1 - alpha, nb - 1, ns - 1)
    r = Resultado("Prueba F previa (igualdad de varianzas)")
    r.paso(f"H0: σ{et[0]} ≤ σ{et[1]} (S mayor arriba), α = {fmt(alpha)}.")
    r.paso(f"j² = {fmt(Sb)}²/{fmt(Ss)}² = {fmt(j2)}; F(1−α; {nb - 1}; {ns - 1}) = {fmt(Fc)}.")
    rej = j2 > Fc
    r.decision = RECHAZA if rej else NO_RECHAZA
    metodo = "welch" if rej else "amalgamado"
    r.paso(f"{r.decision} → varianzas {'distintas: Welch' if rej else 'iguales: S amalgamado'}.")
    r.valores = {"j2": j2, "F": Fc, "metodo": metodo}
    return r


def _iter_nu(f, inicio=10.0):
    v = inicio
    for _ in range(500):
        nv = f(v)
        if abs(nv - v) < 1e-9:
            break
        v = nv
    return v


def n_alfa_beta(phi0: float, phi1: float, alpha: float, beta: float, sobre: str = "desvio", n_actual: int = 0) -> Resultado:
    """n igual en ambas poblaciones para α y β (iterando con t)."""
    aviso = riesgos(alpha, beta)
    f02 = phi0 ** 2 if sobre == "desvio" else phi0
    f12 = phi1 ** 2 if sobre == "desvio" else phi1
    R = f12 / f02 if f12 > f02 else f02 / f12
    rr = math.sqrt(R)
    v = _iter_nu(lambda v: 4 * rr * (T(1 - alpha, v) + T(1 - beta, v) * rr) * (T(1 - alpha, v) * rr + T(1 - beta, v)) / (R - 1) ** 2)
    n = arriba(v + 1)
    r = Resultado("Tamaño de muestra para α y β (comparación de varianzas)")
    if aviso:
        r.paso(aviso)
    r.paso(f"R = {fmt(R)} (> 1). ν = 4√R(t(1−α;ν) + t(1−β;ν)√R)(t(1−α;ν)√R + t(1−β;ν))/(R−1)², iterando → ν = {fmt(v)}.")
    r.paso(f"n = ν + 1 → {n} en cada población.")

    def bet(k):
        nu = k - 1
        f = F(1 - alpha, nu, nu)
        b = FF(f / R, nu, nu)
        return b, f"β = FF(F(1−α; {nu}; {nu})/R; {nu}; {nu}) = FF({fmt(f)}/{fmt(R)}) = FF({fmt(f / R)})"
    comprobar_n(r, n, bet, beta, "β")
    r.valores = {"nu": v, "n": n}
    if n_actual:
        r.valores["adicionales"] = n - n_actual
    return r


def n_relacion(R: float | None = None, conf: float = 0.95, sobre: str = "desvio", n_actual: int = 0,
               A: float | None = None, B: float | None = None, reduccion: float | None = None) -> Resultado:
    """n igual en ambas para que el intervalo tenga relación B/A = R (R de desvíos si sobre='desvio').
    En vez de R se pueden cargar los límites A y B del intervalo anterior y, si piden achicar la relación
    (ej. «a la mitad» → 0,5), la reducción: R = (B/A)·(1 − reducción)."""
    R, txt_R = relacion_pedida(R, A, B, reduccion, "φ" if sobre == "desvio" else "φ²", sobre == "desvio")
    a = alfa_de_conf(conf)
    Rv = R ** 2 if sobre == "desvio" else R
    rr = math.sqrt(Rv)
    v = _iter_nu(lambda v: 4 * T(1 - a / 2, v) ** 2 * rr / (rr - 1) ** 2)
    n = arriba(v + 1)
    r = Resultado("Tamaño de muestra por relación entre límites (comparación de varianzas)")
    if txt_R:
        r.paso(txt_R)
    r.paso(f"R = {fmt(Rv)} (para φ²). ν = 4t²(1−α/2; ν)√R/(√R − 1)², iterando → {fmt(v)}; n = {n}.")

    def rel(k):
        nu = k - 1
        f1, f2 = F(1 - a / 2, nu, nu), F(a / 2, nu, nu)
        return f1 / f2, f"B/A (para φ²) = F(1−α/2; {nu}; {nu})/F(α/2; {nu}; {nu}) = {fmt(f1)}/{fmt(f2)}"
    comprobar_n(r, n, rel, Rv, "B/A")
    r.valores = {"nu": v, "n": n}
    if n_actual:
        r.valores["adicionales"] = n - n_actual
    return r
