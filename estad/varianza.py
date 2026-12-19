"""Tema II – Inferencia sobre la varianza σ² o el desvío σ (Chi-Cuadrado)."""
from __future__ import annotations

import math

from .core import (riesgos, relacion_pedida, comprobar_n, de_datos, nc, NO_RECHAZA, RECHAZA, C, Fchi, Resultado, Z, alfa_de_conf, arriba, fmt, garcia, nota_chi,
                   texto_criterio)


def _datos(r, *pares):
    r.paso("Datos: " + "; ".join(t for t in pares if t) + ".")


def _nota(r, p, v):
    t = nota_chi(p, v)
    if t:
        r.paso(t)


def _pct(a):
    return fmt((1 - a) * 100, 2)


def intervalo(n: int | None = None, S: float | None = None, conf: float = 0.95, sobre: str = "desvio",
              unilateral: str | None = None, datos: list[float] | None = None) -> Resultado:
    """IC para σ² (sobre='varianza') o σ (sobre='desvio'). unilateral='superior' da el máximo.
    Con los datos crudos, n y S se calculan solos."""
    a = alfa_de_conf(conf)
    par = "σ" if sobre == "desvio" else "σ²"
    r = Resultado(f"Intervalo de confianza para {par}")
    _, n, S = de_datos(r, datos, None, n, S)
    if n is None or S is None:
        raise ValueError("Falta n y S: cargalos o cargá los datos de la muestra (se calculan solos).")
    v = n - 1
    _datos(r, f"n = {n}", f"S = {fmt(S)}", f"1 − α = {nc(a)} → α = {fmt(a)}", f"se pide el intervalo para {par}")
    r.paso(f"Para la varianza se usa la Chi-Cuadrado: (n−1)S²/σ² ~ χ² con ν = n − 1 = {v} grados de libertad.")
    r.paso(f"S² = {fmt(S)}² = {fmt(S * S)}; (n−1)S² = {v}·{fmt(S * S)} = {fmt(v * S * S)}.")
    if unilateral not in (None, "", "superior", "inferior"):
        raise ValueError(f"unilateral debe ser 'superior' o 'inferior' (se recibió {unilateral!r})")
    if unilateral == "inferior":
        q = C(1 - a, v)
        A = v * S * S / q
        r.paso(f"Se pide solo el mínimo → un solo límite, todo α en una cola. Cuantil: χ²(1−α; ν) = "
               f"χ²({fmt(1 - a, 3)}; {v}) = {fmt(q)}.")
        _nota(r, 1 - a, v)
        r.paso(f"A = (n−1)S²/χ²(1−α; ν) = {fmt(v * S * S)}/{fmt(q)} = {fmt(A)}.")
        r.valores = {"A": math.sqrt(A) if sobre == "desvio" else A}
        if sobre == "desvio":
            r.paso(f"Para σ se saca la raíz: √A = √{fmt(A)} = {fmt(math.sqrt(A))}.")
        r.conclusion = f"P({par} ≥ {fmt(r.valores['A'])}) = {nc(a)}"
        r.paso(f"Se interpreta: con {_pct(a)} % de confianza, {par} es como mínimo {fmt(r.valores['A'])}.")
        return r
    if unilateral == "superior":
        q = C(a, v)
        B = v * S * S / q
        r.paso(f"Se pide solo el máximo → un solo límite, todo α en una cola. Cuantil: χ²(α; ν) = "
               f"χ²({fmt(a, 3)}; {v}) = {fmt(q)}.")
        _nota(r, a, v)
        r.paso(f"B = (n−1)S²/χ²(α; ν) = {fmt(v * S * S)}/{fmt(q)} = {fmt(B)}.")
        r.valores = {"B": math.sqrt(B) if sobre == "desvio" else B}
        if sobre == "desvio":
            r.paso(f"Para σ se saca la raíz: √B = √{fmt(B)} = {fmt(math.sqrt(B))}.")
        r.conclusion = f"P({par} ≤ {fmt(r.valores['B'])}) = {nc(a)}"
        r.paso(f"Se interpreta: con {_pct(a)} % de confianza, {par} es como máximo {fmt(r.valores['B'])}.")
    else:
        q1, q2 = C(a / 2, v), C(1 - a / 2, v)
        A = v * S * S / q2
        B = v * S * S / q1
        r.paso(f"Intervalo bilateral: α/2 = {fmt(a / 2)} en cada cola → cuantiles χ²(α/2; ν) = χ²({fmt(a / 2, 3)}; {v}) = "
               f"{fmt(q1)} y χ²(1−α/2; ν) = χ²({fmt(1 - a / 2, 3)}; {v}) = {fmt(q2)}.")
        _nota(r, a / 2, v)
        _nota(r, 1 - a / 2, v)
        r.paso(f"A = (n−1)S²/χ²(1−α/2; ν) = {fmt(v * S * S)}/{fmt(q2)} = {fmt(A)} "
               f"(el cuantil más grande da el límite inferior).")
        r.paso(f"B = (n−1)S²/χ²(α/2; ν) = {fmt(v * S * S)}/{fmt(q1)} = {fmt(B)}.")
        if sobre == "desvio":
            r.paso(f"Para σ se saca la raíz de cada límite: A' = √A = √{fmt(A)} = {fmt(math.sqrt(A))}; "
                   f"B' = √B = √{fmt(B)} = {fmt(math.sqrt(B))}.")
            r.valores = {"A'": math.sqrt(A), "B'": math.sqrt(B)}
            r.conclusion = f"P({fmt(math.sqrt(A))} ≤ σ ≤ {fmt(math.sqrt(B))}) = {nc(a)}"
            r.paso(f"Se interpreta: con {_pct(a)} % de confianza, el desvío de la población está entre "
                   f"{fmt(math.sqrt(A))} y {fmt(math.sqrt(B))}.")
        else:
            r.valores = {"A": A, "B": B}
            r.conclusion = f"P({fmt(A)} ≤ σ² ≤ {fmt(B)}) = {nc(a)}"
            r.paso(f"Se interpreta: con {_pct(a)} % de confianza, la varianza de la población está entre "
                   f"{fmt(A)} y {fmt(B)}.")
    return r


def n_relacion(R: float | None = None, conf: float = 0.95, sobre: str = "desvio", n_actual: int = 0,
               A: float | None = None, B: float | None = None, reduccion: float | None = None) -> Resultado:
    """n para que B/A = R. Si sobre='desvio', R es la relación entre los límites de σ (se eleva al cuadrado).
    En vez de R se pueden cargar los límites A y B del intervalo anterior y, si piden «disminuir la relación un X %»,
    la reducción (0,30 o 30): R = (B/A)·(1 − X/100)."""
    R, txt_R = relacion_pedida(R, A, B, reduccion, "σ" if sobre == "desvio" else "σ²", sobre == "desvio")
    a = alfa_de_conf(conf)
    Rv = R * R if sobre == "desvio" else R
    z = Z(1 - a / 2)
    aa, v = garcia(Rv, z)
    n = arriba(v + 1)
    c = Rv ** (1 / 3)
    r = Resultado("Tamaño de muestra por relación entre límites (García)")
    _datos(r, f"R = {fmt(R)} (relación B/A entre los límites de {'σ' if sobre == 'desvio' else 'σ²'})",
           f"1 − α = {nc(a)} → α = {fmt(a)}", f"ya se tienen {n_actual}" if n_actual else "")
    if txt_R:
        r.paso(txt_R)
    r.paso("En el intervalo para σ², B/A = χ²(1−α/2; ν)/χ²(α/2; ν): se busca el ν que da esa relación "
           "con la ecuación de García.")
    if sobre == "desvio":
        r.paso(f"R' = {fmt(R)} es para σ → para σ² se eleva al cuadrado: R = R'² = {fmt(R)}² = {fmt(Rv)}.")
    r.paso(f"Cuantil: Z(1−α/2) = Z({fmt(1 - a / 2, 3)}) = {fmt(z)}; ∛R = ∛{fmt(Rv)} = {fmt(c)}.")
    r.paso(f"a = Z(1−α/2)(∛R + 1)/(2(∛R − 1)) = {fmt(z)}·({fmt(c)} + 1)/(2·({fmt(c)} − 1)) = {fmt(aa)}.")
    r.paso(f"ν = (2/9)(a + √(a²+1))² = (2/9)({fmt(aa)} + {fmt(math.sqrt(aa * aa + 1))})² = {fmt(v)}.")
    r.paso(f"n = ν + 1 = {fmt(v + 1)} → n siempre se redondea hacia arriba: {n}.")

    def rel(k):
        c1, c2 = C(1 - a / 2, k - 1), C(a / 2, k - 1)
        return c1 / c2, (f"B/A{' (para σ²)' if sobre == 'desvio' else ''} = χ²(1−α/2; {k - 1})/χ²(α/2; {k - 1}) = "
                         f"{fmt(c1)}/{fmt(c2)}")
    comprobar_n(r, n, rel, Rv, "B/A")
    r.valores = {"nu": v, "n": n}
    if n_actual:
        r.valores["adicionales"] = n - n_actual
        r.paso(f"Adicionales: {n} − {n_actual} = {n - n_actual}.")
    return r


def _texto_caso(caso, alpha):
    if caso == "I":
        return (f"Caso I (H0 con ≤): se rechaza H0 si S² sale bastante mayor que σ0² → zona de rechazo en la "
                f"cola derecha, con todo α = {fmt(alpha)} en esa cola.")
    if caso == "II":
        return (f"Caso II (H0 con ≥): se rechaza H0 si S² sale bastante menor que σ0² → zona de rechazo en la "
                f"cola izquierda, con todo α = {fmt(alpha)} en esa cola.")
    return (f"Caso III (H0 con =): se rechaza H0 si S² se aleja de σ0² hacia cualquier lado → "
            f"α/2 = {fmt(alpha / 2)} en cada cola.")


def ensayo(sigma0: float, caso: str, alpha: float, n: int | None = None, S: float | None = None,
           sigma1: float | None = None, criterio: str | None = None, datos: list[float] | None = None) -> Resultado:
    """Ensayo a priori sobre σ. caso 'I': H0 σ ≤ σ0 (rechazo si S > Sc); 'II': H0 σ ≥ σ0 (rechazo si S < Sc)."""
    caso = caso.upper()
    if caso not in ("I", "II", "III"):
        raise ValueError(f"caso debe ser 'I', 'II' o 'III' (se recibió {caso!r})")
    r = Resultado(f"Ensayo de hipótesis para σ (caso {caso})")
    if criterio:
        r.paso(texto_criterio(criterio))
    _, n, S = de_datos(r, datos, None, n, S)
    if n is None:
        raise ValueError("Falta n: cargalo o cargá los datos de la muestra (n y S se calculan solos).")
    v = n - 1
    s0 = sigma0 ** 2
    _datos(r, f"σ0 = {fmt(sigma0)} → σ0² = {fmt(s0)}", f"n = {n}", f"α = {fmt(alpha)}",
           f"S = {fmt(S)} → S² = {fmt(S * S)}" if S is not None else "",
           f"σ1 = {fmt(sigma1)}" if sigma1 is not None else "")
    r.paso(_texto_caso(caso, alpha))
    r.paso(f"Si H0 es cierta con σ = σ0: (n−1)S²/σ0² ~ χ² con ν = n − 1 = {v} → el valor crítico de S² sale de "
           f"Sc² = σ0²·χ²/(n−1).")
    if caso == "III":
        c1, c2 = C(alpha / 2, v), C(1 - alpha / 2, v)
        S1c2, S2c2 = c1 * s0 / v, c2 * s0 / v
        r.plantear("σ²", "=", s0, f"α = {fmt(alpha)}; n = {n}; ν = {v}")
        r.paso(f"Cuantiles: χ²({fmt(alpha / 2, 3)}; {v}) = {fmt(c1)}; χ²({fmt(1 - alpha / 2, 3)}; {v}) = {fmt(c2)}.")
        _nota(r, alpha / 2, v)
        _nota(r, 1 - alpha / 2, v)
        r.paso(f"S1c² = {fmt(s0)}·{fmt(c1)}/{v} = {fmt(S1c2)}; S2c² = {fmt(s0)}·{fmt(c2)}/{v} = {fmt(S2c2)}.")
        r.critico = (f"S1c² = σ0²·χ²({fmt(alpha / 2, 3)}; {v})/(n−1) = {fmt(S1c2)}; "
                     f"S2c² = σ0²·χ²({fmt(1 - alpha / 2, 3)}; {v})/(n−1) = {fmt(S2c2)}")
        r.cr = f"Si S² < {fmt(S1c2)} o S² > {fmt(S2c2)} → R. H0"
        r.rd = f"Si en {n} observaciones la varianza muestral queda fuera de [{fmt(S1c2)}; {fmt(S2c2)}], se rechaza H0."
        r.valores = {"S1c2": S1c2, "S2c2": S2c2}
        if S is not None:
            S2 = S * S
            r.decision = RECHAZA if (S2 < S1c2 or S2 > S2c2) else NO_RECHAZA
            if S2 < S1c2:
                cmp = f"S² = {fmt(S2)} < S1c² = {fmt(S1c2)} → cae en la zona de rechazo"
            elif S2 > S2c2:
                cmp = f"S² = {fmt(S2)} > S2c² = {fmt(S2c2)} → cae en la zona de rechazo"
            else:
                cmp = f"S² = {fmt(S2)} está dentro de [{fmt(S1c2)}; {fmt(S2c2)}] → no cae en la zona de rechazo"
            r.paso(f"Muestra: {cmp} → {r.decision}.")
            r.concluir()
        if sigma1 is not None:
            x1, x2 = v * S1c2 / sigma1 ** 2, v * S2c2 / sigma1 ** 2
            b = Fchi(x2, v) - Fchi(x1, v)
            r.valores.update({"beta": b, "potencia": 1 - b})
            r.paso(f"β = probabilidad de NO rechazar H0 si en realidad σ = σ1 = {fmt(sigma1)}: "
                   f"β = P(S1c² ≤ S² ≤ S2c² | σ1).")
            r.paso(f"(n−1)S1c²/σ1² = {v}·{fmt(S1c2)}/{fmt(sigma1 ** 2)} = {fmt(x1)}; "
                   f"(n−1)S2c²/σ1² = {v}·{fmt(S2c2)}/{fmt(sigma1 ** 2)} = {fmt(x2)}.")
            r.paso(f"β = Fχ²({fmt(x2)}; {v}) − Fχ²({fmt(x1)}; {v}) = {fmt(Fchi(x2, v))} − {fmt(Fchi(x1, v))} = "
                   f"{fmt(b)}; potencia 1 − β = {fmt(1 - b)}.")
        return r
    p = 1 - alpha if caso == "I" else alpha
    q = C(p, v)
    Sc2 = q * s0 / v
    Sc = math.sqrt(Sc2)
    r.plantear("σ²", "≤" if caso == "I" else "≥", s0, f"α = {fmt(alpha)}; n = {n}; ν = {v}")
    r.paso(f"Cuantil: χ²({'1−α' if caso == 'I' else 'α'}; ν) = χ²({fmt(p, 3)}; {v}) = {fmt(q)}.")
    _nota(r, p, v)
    r.paso(f"Valor crítico: Sc² = σ0²·χ²({fmt(p, 3)}; {v})/(n−1) = {fmt(s0)}·{fmt(q)}/{v} = {fmt(Sc2)} "
           f"→ Sc = √{fmt(Sc2)} = {fmt(Sc)}.")
    r.critico = f"Sc² = σ0²·χ²({fmt(p, 3)}; {v})/(n−1) = {fmt(s0)}·{fmt(q)}/{v} = {fmt(Sc2)} (Sc = {fmt(Sc)})"
    r.cr = f"Si S² {'>' if caso == 'I' else '<'} {fmt(Sc2)} → R. H0"
    r.rd = f"Si en {n} observaciones la varianza muestral es {'mayor' if caso == 'I' else 'menor'} que {fmt(Sc2)}, se rechaza H0."
    r.valores = {"Sc": Sc, "Sc2": Sc2}
    if S is not None:
        rej = S > Sc if caso == "I" else S < Sc
        r.decision = RECHAZA if rej else NO_RECHAZA
        if rej:
            cmp = f"S² = {fmt(S * S)} {'>' if caso == 'I' else '<'} Sc² = {fmt(Sc2)} → cae en la zona de rechazo"
        else:
            cmp = f"S² = {fmt(S * S)} {'≤' if caso == 'I' else '≥'} Sc² = {fmt(Sc2)} → no cae en la zona de rechazo"
        r.paso(f"Muestra: {cmp} → {r.decision}.")
        r.concluir()
    if sigma1 is not None:
        x = v * Sc2 / sigma1 ** 2
        b = Fchi(x, v) if caso == "I" else 1 - Fchi(x, v)
        r.valores.update({"beta": b, "potencia": 1 - b})
        r.paso(f"β = probabilidad de NO rechazar H0 si en realidad σ = σ1 = {fmt(sigma1)}: "
               f"β = P(S² {'≤' if caso == 'I' else '≥'} Sc² | σ1).")
        r.paso(f"(n−1)Sc²/σ1² = {v}·{fmt(Sc2)}/{fmt(sigma1 ** 2)} = {fmt(x)}.")
        if caso == "I":
            r.paso(f"β = Fχ²({fmt(x)}; {v}) = {fmt(b)}; potencia 1 − β = {fmt(1 - b)}.")
        else:
            r.paso(f"β = 1 − Fχ²({fmt(x)}; {v}) = 1 − {fmt(Fchi(x, v))} = {fmt(b)}; potencia 1 − β = {fmt(1 - b)}.")
    return r


def n_alfa_beta(sigma0: float, sigma1: float, alpha: float, beta: float, n_actual: int = 0) -> Resultado:
    """n por α y β (García, variante de ensayos). El caso sale de comparar σ1 con σ0."""
    aviso = riesgos(alpha, beta)
    caso = "I" if sigma1 > sigma0 else "II"
    R = (sigma1 / sigma0) ** 2 if caso == "I" else (sigma0 / sigma1) ** 2
    za, zb = Z(1 - alpha), Z(1 - beta)
    # Apunte (Ensayos, pp. 38 y 40): en el caso II se invierten los Z de la «a» de García.
    aa, v = garcia(R, za, zb) if caso == "I" else garcia(R, zb, za)
    n = arriba(v + 1)
    c = R ** (1 / 3)
    r = Resultado("Tamaño de muestra para α y β (García)")
    _datos(r, f"σ0 = {fmt(sigma0)}", f"σ1 = {fmt(sigma1)}", f"α = {fmt(alpha)}", f"β = {fmt(beta)}",
           f"ya se tienen {n_actual}" if n_actual else "")
    if aviso:
        r.paso(aviso)
    if caso == "I":
        r.paso(f"σ1 = {fmt(sigma1)} > σ0 = {fmt(sigma0)} → caso I. R = σ1²/σ0² = {fmt(sigma1 ** 2)}/{fmt(sigma0 ** 2)} = {fmt(R)}.")
    else:
        r.paso(f"σ1 = {fmt(sigma1)} < σ0 = {fmt(sigma0)} → caso II. R = σ0²/σ1² = {fmt(sigma0 ** 2)}/{fmt(sigma1 ** 2)} = {fmt(R)}.")
    r.paso(f"Cuantiles: Z(1−α) = Z({fmt(1 - alpha, 3)}) = {fmt(za)}; Z(1−β) = Z({fmt(1 - beta, 3)}) = {fmt(zb)}; "
           f"∛R = ∛{fmt(R)} = {fmt(c)}.")
    if caso == "I":
        r.paso(f"Ecuación de García (caso I): a = (Z(1−α) + Z(1−β)·∛R)/(2(∛R − 1)) = ({fmt(za)} + {fmt(zb)}·{fmt(c)})/"
               f"(2·({fmt(c)} − 1)) = {fmt(aa)}.")
    else:
        r.paso(f"Ecuación de García (caso II, el apunte invierte los Z): a = (Z(1−β) + Z(1−α)·∛R)/(2(∛R − 1)) = "
               f"({fmt(zb)} + {fmt(za)}·{fmt(c)})/(2·({fmt(c)} − 1)) = {fmt(aa)}.")
    r.paso(f"ν = (2/9)(a + √(a²+1))² = {fmt(v)}; n = ν + 1 = {fmt(v + 1)} → n siempre se redondea hacia arriba: {n}.")
    r.valores = {"R": R, "nu": v, "n": n}
    if n_actual:
        r.valores["adicionales"] = n - n_actual
        r.paso(f"Ya se tienen {n_actual} → faltan {n} − {n_actual} = {n - n_actual}.")
    e = ensayo(sigma0, caso, alpha, n)
    r.valores["Sc"] = e["Sc"]
    r.paso(f"Con n = {n}: {e.critico}.")

    def bet(k):
        nu = k - 1
        if caso == "I":
            x = C(1 - alpha, nu) * sigma0 ** 2 / sigma1 ** 2
            b = Fchi(x, nu)
            return b, (f"β = Fχ²(χ²(1−α; {nu})·σ0²/σ1²; {nu}) = Fχ²({fmt(C(1 - alpha, nu))}·{fmt(sigma0 ** 2)}/"
                       f"{fmt(sigma1 ** 2)}; {nu}) = Fχ²({fmt(x)}; {nu})")
        x = C(alpha, nu) * sigma0 ** 2 / sigma1 ** 2
        b = 1 - Fchi(x, nu)
        return b, (f"β = 1 − Fχ²(χ²(α; {nu})·σ0²/σ1²; {nu}) = 1 − Fχ²({fmt(C(alpha, nu))}·{fmt(sigma0 ** 2)}/"
                   f"{fmt(sigma1 ** 2)}; {nu}) = 1 − Fχ²({fmt(x)}; {nu})")
    comprobar_n(r, n, bet, beta, "β")
    return r
