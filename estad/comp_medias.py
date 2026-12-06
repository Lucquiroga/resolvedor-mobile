"""Tema V – Comparación de dos medias: σ conocidos, amalgamado, Welch, apareadas y versión porcentual (h)."""
from __future__ import annotations

import math
import statistics as _s

from scipy.optimize import brentq

from .comp_varianzas import prueba_F_previa
from .core import comprobar_n, nc, NO_RECHAZA, RECHAZA, Resultado, T, Z, alfa_de_conf, fmt, iterar_n


def nu_welch(S1, n1, S2, n2, h=1.0) -> int:
    a, b = S1 ** 2 / n1, h ** 2 * S2 ** 2 / n2
    return int(math.floor((a + b) ** 2 / (a ** 2 / (n1 - 1) + b ** 2 / (n2 - 1))))


def S_amalgamado(S1, n1, S2, n2) -> float:
    return math.sqrt(((n1 - 1) * S1 ** 2 + (n2 - 1) * S2 ** 2) / (n1 + n2 - 2))


_AVISO_III = ("Caso III (bilateral): α/2 en cada cola. Ojo: si la pregunta es «¿existen diferencias?», "
              "el profesor la plantea a la luz de los datos (caso I o II según el signo de d).")


def _signo(caso: str) -> str:
    """Signo de H0 según el caso; rechaza casos desconocidos en vez de tomarlos como II."""
    try:
        return {"I": "≤", "II": "≥", "III": "="}[caso]
    except KeyError:
        raise ValueError(f"caso debe ser 'I', 'II' o 'III' (se recibió {caso!r})") from None


def _desvio(metodo, S1, n1, S2, n2, h, sigma1, sigma2):
    """Devuelve (σd, ν o None si es Z, texto)."""
    if metodo == "conocidos":
        s = math.sqrt(sigma1 ** 2 / n1 + h ** 2 * sigma2 ** 2 / n2)
        return s, None, f"σd = √(σ1²/n1 + h²σ2²/n2) = {fmt(s)} (Normal)."
    if metodo == "amalgamado":
        Sa = S_amalgamado(S1, n1, S2, n2)
        s = Sa * math.sqrt(1 / n1 + h ** 2 / n2)
        v = n1 + n2 - 2
        return s, v, f"Sa = √(((n1−1)S1² + (n2−1)S2²)/(n1+n2−2)) = {fmt(Sa)}; σd = Sa·√(1/n1 + h²/n2) = {fmt(s)}; ν = {v}."
    s = math.sqrt(S1 ** 2 / n1 + h ** 2 * S2 ** 2 / n2)
    v = nu_welch(S1, n1, S2, n2, h)
    return s, v, f"Welch: σd = √(S1²/n1 + h²S2²/n2) = {fmt(s)}; ν de Welch (entero inferior) = {v}."


def comparar(x1: float, S1: float | None, n1: int, x2: float, S2: float | None, n2: int, caso: str | None = None,
             alpha: float | None = None, delta0: float = 0.0, h: float | None = None, metodo: str = "auto",
             sigma1: float | None = None, sigma2: float | None = None, conf: float | None = None,
             unilateral: str | None = None) -> Resultado:
    """Muestras independientes.

    conf: nivel de confianza del intervalo de δ. unilateral='superior' da la diferencia MÁXIMA esperada
    (d + cuantil(conf)·σd); 'inferior' da la mínima garantizada.

    Sin h: δ = μ1 − μ2, H0 δ ≤ δ0 (caso I) o δ ≥ δ0 (caso II).
    Con h: δ* = μ1 − h·μ2, H0 δ* ≤ 0 (caso I) o δ* ≥ 0 (caso II) ("μ1 supera en un X % a μ2" → h = 1 + X/100).
    metodo: 'auto' (prueba F previa al 10 %), 'amalgamado', 'welch' o 'conocidos' (con sigma1 y sigma2).
    Si se da conf y NO se dan caso ni alpha, solo se estima (no se hace el ensayo).
    Si no se da ninguno, el ensayo usa caso I y α = 0,05.
    """
    solo_estimar = conf is not None and caso is None and alpha is None
    caso = (caso or "I").upper()
    alpha = 0.05 if alpha is None else alpha
    hh = 1.0 if h is None else h
    r = Resultado("Comparación de medias (muestras independientes)" + (" – estimación" if solo_estimar else ""))
    if sigma1 is not None and sigma2 is not None:
        metodo = "conocidos"
    if metodo == "auto":
        f = prueba_F_previa(S1, n1, S2, n2)
        r.pasos.extend(f.pasos)
        metodo = f["metodo"]
        r.valores["j2_previa"] = f["j2"]
    sd, v, txt = _desvio(metodo, S1, n1, S2, n2, hh, sigma1, sigma2)
    r.paso(txt)
    q = (lambda p: Z(p)) if v is None else (lambda p: T(p, v))
    d = x1 - hh * x2
    signo = _signo(caso)
    if solo_estimar:
        r.paso(f"d = x̄1 − {'' if h is None else fmt(hh) + '·'}x̄2 = {fmt(d)}.")
        r.valores.update({"metodo": metodo, "sd": sd, "nu": v if v is not None else "Z", "d": d})
    elif h is None:
        r.plantear("μ1 − μ2", signo, delta0, f"α = {fmt(alpha)}")
        r.paso(f"δ = μ1 − μ2; d = x̄1 − x̄2 = {fmt(x1)} − {fmt(x2)} = {fmt(d)}.")
    else:
        delta0 = 0.0
        r.plantear(f"μ1 − {fmt(hh)}·μ2", signo, 0, f"α = {fmt(alpha)}")
        r.paso(f"δ* = μ1 − {fmt(hh)}·μ2; d* = x̄1 − h·x̄2 = {fmt(x1)} − {fmt(hh)}·{fmt(x2)} = {fmt(d)}.")
    if not solo_estimar:
        pr = 1 - alpha / 2 if caso == "III" else 1 - alpha
        cuantil = f"{'Z' if v is None else 't'}({fmt(pr, 3)}{'' if v is None else '; ' + str(v)})"
        if caso == "III":
            dc1, dc2 = delta0 - q(pr) * sd, delta0 + q(pr) * sd
            rej = d < dc1 or d > dc2
            r.critico = f"dc1; dc2 = δ0 ∓ {cuantil}·σd = {fmt(delta0)} ∓ {fmt(q(pr))}·{fmt(sd)} → dc1 = {fmt(dc1)}; dc2 = {fmt(dc2)}"
            r.cr = f"Si d < {fmt(dc1)} o d > {fmt(dc2)} → R. H0"
            r.rd = f"Si la diferencia muestral d queda fuera de [{fmt(dc1)}; {fmt(dc2)}], se rechaza H0."
            r.paso(_AVISO_III)
            dc = (dc1, dc2)
        else:
            dc = delta0 + q(pr) * sd if caso == "I" else delta0 - q(pr) * sd
            rej = d > dc if caso == "I" else d < dc
            r.critico = f"dc = δ0 {'+' if caso == 'I' else '−'} {cuantil}·σd = {fmt(delta0)} {'+' if caso == 'I' else '−'} {fmt(q(pr))}·{fmt(sd)} = {fmt(dc)}"
            r.cr = f"Si d {'>' if caso == 'I' else '<'} {fmt(dc)} → R. H0"
            r.rd = f"Si la diferencia muestral d es {'mayor' if caso == 'I' else 'menor'} que {fmt(dc)}, se rechaza H0."
        r.decision = RECHAZA if rej else NO_RECHAZA
        r.paso(f"d = {fmt(d)} → {r.decision}.")
        r.concluir()
        r.valores.update({"metodo": metodo, "sd": sd, "nu": v if v is not None else "Z", "d": d})
        if caso == "III":
            r.valores.update({"dc1": dc[0], "dc2": dc[1]})
        else:
            r.valores["dc"] = dc
        lim = d - q(1 - alpha) * sd
        r.valores["minimo_garantizado"] = lim
        r.paso(f"Diferencia mínima que se puede garantizar con {fmt((1 - alpha) * 100, 2)} %: d − cuantil·σd = {fmt(lim)}.")
    if conf is not None:
        a = alfa_de_conf(conf)
        if unilateral:
            e = q(1 - a) * sd
            if unilateral == "superior":
                r.valores["maximo"] = d + e
                r.paso(f"Diferencia máxima esperada ({fmt((1 - a) * 100, 2)} %, un solo límite): d + cuantil(1−α)·σd = {fmt(d)} + {fmt(e)} = {fmt(d + e)}.")
                r.conclusion += f"\nEstimación: P(δ ≤ {fmt(d + e)}) = {nc(a)} (diferencia máxima)"
            else:
                r.valores["minimo"] = d - e
                r.paso(f"Diferencia mínima ({fmt((1 - a) * 100, 2)} %, un solo límite): d − cuantil(1−α)·σd = {fmt(d)} − {fmt(e)} = {fmt(d - e)}.")
                r.conclusion += f"\nEstimación: P(δ ≥ {fmt(d - e)}) = {nc(a)} (diferencia mínima)"
        else:
            e = q(1 - a / 2) * sd
            r.valores.update({"A": d - e, "B": d + e})
            r.paso(f"IC del {fmt((1 - a) * 100, 2)} %: B; A = d ± cuantil(1−α/2)·σd = {fmt(d)} ± {fmt(e)} → [{fmt(d - e)}; {fmt(d + e)}].")
            r.conclusion += f"\nEstimación: P({fmt(d - e)} ≤ δ ≤ {fmt(d + e)}) = {nc(a)}"
    r.conclusion = r.conclusion.strip()
    return r


def comparar_agrupados(marcas: list[float], frec1: list[float], frec2: list[float], caso: str | None = None,
                       alpha: float | None = None, delta0: float = 0.0, h: float | None = None, metodo: str = "auto",
                       conf: float | None = None, unilateral: str | None = None) -> Resultado:
    """Igual que comparar(), pero a partir de una tabla de frecuencias con las mismas marcas de clase.
    Calcula x̄ y S (cuasi desvío) de cada población con las marcas de clase."""
    def desc(f):
        n = sum(f)
        x = sum(m * k for m, k in zip(marcas, f)) / n
        S = math.sqrt(sum(k * (m - x) ** 2 for m, k in zip(marcas, f)) / (n - 1))
        return x, S, int(n)
    x1, S1, n1 = desc(frec1)
    x2, S2, n2 = desc(frec2)
    r = comparar(x1, S1, n1, x2, S2, n2, caso=caso, alpha=alpha, delta0=delta0, h=h, metodo=metodo,
                 conf=conf, unilateral=unilateral)
    r.pasos.insert(0, f"Con marcas de clase: población 1 → n = {n1}, x̄ = {fmt(x1)}, S = {fmt(S1)}; población 2 → n = {n2}, x̄ = {fmt(x2)}, S = {fmt(S2)}.")
    r.valores.update({"x1": x1, "S1": S1, "n1": n1, "x2": x2, "S2": S2, "n2": n2})
    return r


def apareadas(a: list[float], b: list[float], caso: str | None = None, alpha: float | None = None, delta0: float = 0.0,
              h: float | None = None, conf: float | None = None, unilateral: str | None = None) -> Resultado:
    """Muestras apareadas: dᵢ = aᵢ − h·bᵢ (h = 1 si no se indica).
    Si se da conf y NO se dan caso ni alpha, solo se estima. unilateral: 'inferior' (mínimo) o 'superior' (máximo)."""
    solo_estimar = conf is not None and caso is None and alpha is None
    caso = (caso or "I").upper()
    alpha = 0.05 if alpha is None else alpha
    hh = 1.0 if h is None else h
    d = [x - hh * y for x, y in zip(a, b)]
    n = len(d)
    dm, Sd = _s.mean(d), _s.stdev(d)
    sd = Sd / math.sqrt(n)
    v = n - 1
    r = Resultado("Comparación de medias (muestras apareadas)" + (" – estimación" if solo_estimar else ""))
    if h is not None:
        delta0 = 0.0
    if not solo_estimar:
        r.plantear("δ" if h is None else "δ*", _signo(caso), delta0,
                   f"α = {fmt(alpha)}; n = {n}; ν = {v}")
    r.tabla("Diferencias por unidad", ["i", "x1", "x2", "dᵢ = x1 − x2" if h is None else f"dᵢ = x1 − {fmt(hh)}·x2"],
            [[i, x, y, di] for i, (x, y, di) in enumerate(zip(a, b, d), 1)])
    r.paso(f"d̄ = Σdᵢ/n = {fmt(dm)}; Sd = √(Σ(dᵢ − d̄)²/(n−1)) = {fmt(Sd)}; σd = Sd/√n = {fmt(sd)}; ν = n − 1 = {v}.")
    r.valores = {"d_media": dm, "Sd": Sd}
    if not solo_estimar:
        pr = 1 - alpha / 2 if caso == "III" else 1 - alpha
        tq = T(pr, v)
        if caso == "III":
            dc1, dc2 = delta0 - tq * sd, delta0 + tq * sd
            rej = dm < dc1 or dm > dc2
            r.critico = (f"d̄c1; d̄c2 = δ0 ∓ t({fmt(pr, 3)}; {v})·Sd/√n = {fmt(delta0)} ∓ {fmt(tq)}·{fmt(Sd)}/√{n}"
                         f" → d̄c1 = {fmt(dc1)}; d̄c2 = {fmt(dc2)}")
            r.cr = f"Si d̄ < {fmt(dc1)} o d̄ > {fmt(dc2)} → R. H0"
            r.rd = f"Si el promedio de las {n} diferencias queda fuera de [{fmt(dc1)}; {fmt(dc2)}], se rechaza H0."
            r.paso(_AVISO_III)
        else:
            dc = delta0 + tq * sd if caso == "I" else delta0 - tq * sd
            rej = dm > dc if caso == "I" else dm < dc
            r.critico = (f"d̄c = δ0 {'+' if caso == 'I' else '−'} t({fmt(pr, 3)}; {v})·Sd/√n = {fmt(delta0)} "
                         f"{'+' if caso == 'I' else '−'} {fmt(tq)}·{fmt(Sd)}/√{n} = {fmt(dc)}")
            r.cr = f"Si d̄ {'>' if caso == 'I' else '<'} {fmt(dc)} → R. H0"
            r.rd = f"Si el promedio de las {n} diferencias es {'mayor' if caso == 'I' else 'menor'} que {fmt(dc)}, se rechaza H0."
        r.decision = RECHAZA if rej else NO_RECHAZA
        r.paso(f"d̄ = {fmt(dm)} → {r.decision}.")
        r.concluir()
        r.valores.update({"minimo_garantizado": dm - T(1 - alpha, v) * sd})
        if caso == "III":
            r.valores.update({"dc1": dc1, "dc2": dc2})
        else:
            r.valores["dc"] = dc
    if conf is not None:
        al = alfa_de_conf(conf)
        if unilateral:
            e = T(1 - al, v) * sd
            if unilateral == "superior":
                r.valores["maximo"] = dm + e
                r.paso(f"Diferencia máxima ({fmt((1 - al) * 100, 2)} %, un solo límite): d̄ + t(1−α; {v})·Sd/√n = {fmt(dm)} + {fmt(e)} = {fmt(dm + e)}.")
                r.conclusion += f"\nEstimación: P(δ ≤ {fmt(dm + e)}) = {nc(al)} (diferencia máxima)"
            else:
                r.valores["minimo"] = dm - e
                r.paso(f"Diferencia mínima ({fmt((1 - al) * 100, 2)} %, un solo límite): d̄ − t(1−α; {v})·Sd/√n = {fmt(dm)} − {fmt(e)} = {fmt(dm - e)}.")
                r.conclusion += f"\nEstimación: P(δ ≥ {fmt(dm - e)}) = {nc(al)} (diferencia mínima)"
        else:
            e = T(1 - al / 2, v) * sd
            r.valores.update({"A": dm - e, "B": dm + e})
            r.paso(f"IC: B; A = d̄ ± t(1−α/2; {v})·Sd/√n = {fmt(dm)} ± {fmt(e)} → [{fmt(dm - e)}; {fmt(dm + e)}].")
            r.conclusion += f"\nEstimación: P({fmt(dm - e)} ≤ δ ≤ {fmt(dm + e)}) = {nc(al)}"
    r.conclusion = r.conclusion.strip()
    return r


def h_minimo(x1: float, S1: float, n1: int, x2: float, S2: float, n2: int, alpha: float = 0.05,
             metodo: str = "auto", sigma1=None, sigma2=None) -> Resultado:
    """Porcentaje mínimo garantizado: h tal que d* = d*c (caso I). Con Welch, ν se recalcula con cada h."""
    r = Resultado("Porcentaje mínimo que se puede garantizar")
    if sigma1 is not None and sigma2 is not None:
        metodo = "conocidos"
    if metodo == "auto":
        f = prueba_F_previa(S1, n1, S2, n2)
        r.pasos.extend(f.pasos)
        metodo = f["metodo"]

    def g(h):
        sd, v, _ = _desvio(metodo, S1, n1, S2, n2, h, sigma1, sigma2)
        q = Z(1 - alpha) if v is None else T(1 - alpha, v)
        return (x1 - h * x2) - q * sd

    h = brentq(g, 1e-9, x1 / x2 if x2 else 10, xtol=1e-12)
    r.paso(f"Se busca h con x̄1 − h·x̄2 = cuantil(1−α)·σd*(h) ({metodo}) → h = {fmt(h, 6)}.")
    r.paso(f"Porcentaje mínimo: (h − 1)·100 = {fmt((h - 1) * 100)} %.")
    r.valores = {"h": h, "porcentaje": (h - 1) * 100}
    return r


def n_para_error(e: float, conf: float = 0.95, S1: float | None = None, S2: float | None = None,
                 Sd: float | None = None, metodo: str = "amalgamado", n1: int | None = None, n2: int | None = None) -> Resultado:
    """n (igual en ambas) para un error e. metodo: 'amalgamado' (S1, S2, n1, n2 para Sa), 'welch' o 'apareadas' (Sd)."""
    a = alfa_de_conf(conf)
    r = Resultado("Tamaño de muestra para comparar medias")
    if metodo == "apareadas":
        n = iterar_n(lambda n: (T(1 - a / 2, n - 1) * Sd / e) ** 2)
        r.paso(f"n = (t(1−α/2; n−1)·Sd/e)², iterando → {n}.")
    elif metodo == "amalgamado":
        Sa = S_amalgamado(S1, n1, S2, n2) if n1 else math.sqrt((S1 ** 2 + S2 ** 2) / 2)
        n = iterar_n(lambda n: 2 * (T(1 - a / 2, 2 * n - 2) * Sa / e) ** 2)
        r.paso(f"Sa = {fmt(Sa)}. n = 2(t(1−α/2; 2n−2)·Sa/e)², iterando → {n}.")
    else:
        n = iterar_n(lambda n: (T(1 - a / 2, nu_welch(S1, n, S2, n)) / e) ** 2 * (S1 ** 2 + S2 ** 2))
        r.paso(f"n = (t(1−α/2; ν Welch)/e)²·(S1² + S2²), recalculando ν en cada iteración → {n}.")

    def err(k):
        if metodo == "apareadas":
            t = T(1 - a / 2, k - 1)
            return t * Sd / math.sqrt(k), f"e = t(1−α/2; {k - 1})·Sd/√n = {fmt(t)}·{fmt(Sd)}/√{k}"
        if metodo == "amalgamado":
            t = T(1 - a / 2, 2 * k - 2)
            return t * Sa * math.sqrt(2 / k), f"e = t(1−α/2; {2 * k - 2})·Sa·√(2/n) = {fmt(t)}·{fmt(Sa)}·√(2/{k})"
        nu = nu_welch(S1, k, S2, k)
        t = T(1 - a / 2, nu)
        return (t * math.sqrt((S1 ** 2 + S2 ** 2) / k),
                f"e = t(1−α/2; {nu})·√((S1² + S2²)/n) = {fmt(t)}·√(({fmt(S1 ** 2)} + {fmt(S2 ** 2)})/{k})")
    comprobar_n(r, n, err, e, "e")
    r.valores = {"n": n}
    return r
