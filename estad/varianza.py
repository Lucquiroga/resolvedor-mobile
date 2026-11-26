"""Tema II – Inferencia sobre la varianza σ² o el desvío σ (Chi-Cuadrado)."""
from __future__ import annotations

import math

from .core import (nc, NO_RECHAZA, RECHAZA, C, Fchi, Resultado, Z, alfa_de_conf, arriba, fmt, garcia,
                   texto_criterio)


def intervalo(n: int, S: float, conf: float = 0.95, sobre: str = "desvio", unilateral: str | None = None) -> Resultado:
    """IC para σ² (sobre='varianza') o σ (sobre='desvio'). unilateral='superior' da el máximo."""
    a = alfa_de_conf(conf)
    v = n - 1
    r = Resultado(f"Intervalo de confianza para {'σ' if sobre == 'desvio' else 'σ²'}")
    r.paso(f"(n−1)S²/σ² ~ χ² con ν = {v}. S² = {fmt(S * S)}.")
    if unilateral not in (None, "", "superior", "inferior"):
        raise ValueError(f"unilateral debe ser 'superior' o 'inferior' (se recibió {unilateral!r})")
    if unilateral == "inferior":
        A = v * S * S / C(1 - a, v)
        r.paso(f"Un solo límite: A = (n−1)S²/χ²(1−α; ν) = {fmt(v * S * S)}/{fmt(C(1 - a, v))} = {fmt(A)}.")
        r.valores = {"A": math.sqrt(A) if sobre == "desvio" else A}
        r.conclusion = f"P({'σ' if sobre == 'desvio' else 'σ²'} ≥ {fmt(r.valores['A'])}) = {nc(a)}"
        return r
    if unilateral == "superior":
        B = v * S * S / C(a, v)
        r.paso(f"Un solo límite: B = (n−1)S²/χ²(α; ν) = {fmt(v * S * S)}/{fmt(C(a, v))} = {fmt(B)}.")
        r.valores = {"B": math.sqrt(B) if sobre == "desvio" else B}
        r.conclusion = f"P({'σ' if sobre == 'desvio' else 'σ²'} ≤ {fmt(r.valores['B'])}) = {nc(a)}"
    else:
        A = v * S * S / C(1 - a / 2, v)
        B = v * S * S / C(a / 2, v)
        r.paso(f"A = (n−1)S²/χ²(1−α/2; ν) = {fmt(v * S * S)}/{fmt(C(1 - a / 2, v))} = {fmt(A)}.")
        r.paso(f"B = (n−1)S²/χ²(α/2; ν) = {fmt(v * S * S)}/{fmt(C(a / 2, v))} = {fmt(B)}.")
        if sobre == "desvio":
            r.paso(f"Para σ: A' = √A = {fmt(math.sqrt(A))}; B' = √B = {fmt(math.sqrt(B))}.")
            r.valores = {"A'": math.sqrt(A), "B'": math.sqrt(B)}
            r.conclusion = f"P({fmt(math.sqrt(A))} ≤ σ ≤ {fmt(math.sqrt(B))}) = {nc(a)}"
        else:
            r.valores = {"A": A, "B": B}
            r.conclusion = f"P({fmt(A)} ≤ σ² ≤ {fmt(B)}) = {nc(a)}"
    return r


def n_relacion(R: float, conf: float = 0.95, sobre: str = "desvio", n_actual: int = 0) -> Resultado:
    """n para que B/A = R. Si sobre='desvio', R es la relación entre los límites de σ (se eleva al cuadrado)."""
    a = alfa_de_conf(conf)
    Rv = R * R if sobre == "desvio" else R
    aa, v = garcia(Rv, Z(1 - a / 2))
    n = arriba(v + 1)
    r = Resultado("Tamaño de muestra por relación entre límites (García)")
    if sobre == "desvio":
        r.paso(f"R' = {fmt(R)} para σ → R = R'² = {fmt(Rv)} para σ².")
    r.paso(f"a = Z(1−α/2)(∛R + 1)/(2(∛R − 1)) = {fmt(aa)}; ν = (2/9)(a + √(a²+1))² = {fmt(v)}.")
    r.paso(f"n = ν + 1 = {fmt(v + 1)} → {n}.")
    r.valores = {"nu": v, "n": n}
    if n_actual:
        r.valores["adicionales"] = n - n_actual
        r.paso(f"Adicionales: {n} − {n_actual} = {n - n_actual}.")
    return r


def ensayo(sigma0: float, caso: str, alpha: float, n: int, S: float | None = None,
           sigma1: float | None = None, criterio: str | None = None) -> Resultado:
    """Ensayo a priori sobre σ. caso 'I': H0 σ ≤ σ0 (rechazo si S > Sc); 'II': H0 σ ≥ σ0 (rechazo si S < Sc)."""
    caso = caso.upper()
    if caso not in ("I", "II", "III"):
        raise ValueError(f"caso debe ser 'I', 'II' o 'III' (se recibió {caso!r})")
    v = n - 1
    r = Resultado(f"Ensayo de hipótesis para σ (caso {caso})")
    if criterio:
        r.paso(texto_criterio(criterio))
    if caso == "III":
        c1, c2 = C(alpha / 2, v), C(1 - alpha / 2, v)
        S1c2, S2c2 = c1 * sigma0 ** 2 / v, c2 * sigma0 ** 2 / v
        r.plantear("σ²", "=", sigma0 ** 2, f"α = {fmt(alpha)}; n = {n}; ν = {v}")
        r.paso("Caso III (bilateral): α/2 en cada cola.")
        r.critico = (f"S1c² = σ0²·χ²({fmt(alpha / 2, 3)}; {v})/(n−1) = {fmt(S1c2)}; "
                     f"S2c² = σ0²·χ²({fmt(1 - alpha / 2, 3)}; {v})/(n−1) = {fmt(S2c2)}")
        r.cr = f"Si S² < {fmt(S1c2)} o S² > {fmt(S2c2)} → R. H0"
        r.rd = f"Si en {n} observaciones la varianza muestral queda fuera de [{fmt(S1c2)}; {fmt(S2c2)}], se rechaza H0."
        r.valores = {"S1c2": S1c2, "S2c2": S2c2}
        if S is not None:
            r.decision = RECHAZA if (S * S < S1c2 or S * S > S2c2) else NO_RECHAZA
            r.paso(f"Muestra: S² = {fmt(S * S)} (S = {fmt(S)}) → {r.decision}.")
            r.concluir()
        if sigma1 is not None:
            b = Fchi(v * S2c2 / sigma1 ** 2, v) - Fchi(v * S1c2 / sigma1 ** 2, v)
            r.valores.update({"beta": b, "potencia": 1 - b})
            r.paso(f"β = Fχ²((n−1)S2c²/σ1²) − Fχ²((n−1)S1c²/σ1²) = {fmt(b)}; potencia = {fmt(1 - b)}.")
        return r
    p = 1 - alpha if caso == "I" else alpha
    Sc2 = C(p, v) * sigma0 ** 2 / v
    Sc = math.sqrt(Sc2)
    r.plantear("σ²", "≤" if caso == "I" else "≥", sigma0 ** 2, f"α = {fmt(alpha)}; n = {n}; ν = {v}")
    r.critico = f"Sc² = σ0²·χ²({fmt(p, 3)}; {v})/(n−1) = {fmt(sigma0 ** 2)}·{fmt(C(p, v))}/{v} = {fmt(Sc2)} (Sc = {fmt(Sc)})"
    r.cr = f"Si S² {'>' if caso == 'I' else '<'} {fmt(Sc2)} → R. H0"
    r.rd = f"Si en {n} observaciones la varianza muestral es {'mayor' if caso == 'I' else 'menor'} que {fmt(Sc2)}, se rechaza H0."
    r.valores = {"Sc": Sc, "Sc2": Sc2}
    if S is not None:
        rej = S > Sc if caso == "I" else S < Sc
        r.decision = RECHAZA if rej else NO_RECHAZA
        r.paso(f"Muestra: S² = {fmt(S * S)} (S = {fmt(S)}) → {r.decision}.")
        r.concluir()
    if sigma1 is not None:
        x = v * Sc2 / sigma1 ** 2
        b = Fchi(x, v) if caso == "I" else 1 - Fchi(x, v)
        r.valores.update({"beta": b, "potencia": 1 - b})
        r.paso(f"β = {'' if caso == 'I' else '1 − '}Fχ²((n−1)Sc²/σ1²; ν) = {'' if caso == 'I' else '1 − '}Fχ²({fmt(x)}; {v}) = {fmt(b)}; potencia = {fmt(1 - b)}.")
    return r


def n_alfa_beta(sigma0: float, sigma1: float, alpha: float, beta: float, n_actual: int = 0) -> Resultado:
    """n por α y β (García, variante de ensayos). El caso sale de comparar σ1 con σ0."""
    caso = "I" if sigma1 > sigma0 else "II"
    R = (sigma1 / sigma0) ** 2 if caso == "I" else (sigma0 / sigma1) ** 2
    aa, v = garcia(R, Z(1 - alpha), Z(1 - beta))
    n = arriba(v + 1)
    r = Resultado("Tamaño de muestra para α y β (García)")
    r.paso(f"Caso {caso}: R = {'σ1²/σ0²' if caso == 'I' else 'σ0²/σ1²'} = {fmt(R)}.")
    r.paso(f"a = (Z(1−α) + Z(1−β)·∛R)/(2(∛R − 1)) = {fmt(aa)}; ν = {fmt(v)}; n = ν + 1 → {n}.")
    r.valores = {"R": R, "nu": v, "n": n}
    if n_actual:
        r.valores["adicionales"] = n - n_actual
    e = ensayo(sigma0, caso, alpha, n)
    r.valores["Sc"] = e["Sc"]
    r.paso(f"Con n = {n}: Sc = {fmt(e['Sc'])}.")
    return r
