"""Tema I – Inferencia para la media poblacional μ."""
from __future__ import annotations

import math
import statistics as _s

from .core import (riesgos, comprobar_n, de_datos, nc, NO_RECHAZA, RECHAZA, Phi, Resultado, T, Z, alfa_de_conf, arriba, fmt, iterar_n,
                   texto_criterio)


def describir(datos) -> tuple[float, float, int]:
    """x̄, S (cuasi desvío) y n de una lista de datos."""
    return _s.mean(datos), _s.stdev(datos), len(datos)


def _fc(N, n):
    return math.sqrt((N - n) / N) if N else 1.0


def _par(x):
    """Número entre paréntesis si es negativo (para elevarlo al cuadrado o restarlo)."""
    return f"({fmt(x)})" if x < 0 else fmt(x)


def _pct(a):
    return fmt((1 - a) * 100, 2)


def _faltan(xbar, n, sigma, S, pide_xbar=True):
    if (pide_xbar and xbar is None) or n is None:
        raise ValueError("Falta x̄ y n: cargalos o cargá los datos de la muestra (se calculan solos).")
    if sigma is None and S is None:
        raise ValueError("Falta σ (si es conocido) o S: cargalo o cargá los datos de la muestra (S se calcula sola).")


def _datos(r, *pares):
    """Primer paso: los datos del problema, «Datos: x̄ = 52,3; n = 36; …»."""
    r.paso("Datos: " + "; ".join(t for t in pares if t) + ".")


def _pasos_desvio(r, conocido, dato, n, N, fc, desv):
    """Corrección por población finita (si hay N) y desvío del estimador con los números."""
    sim, base = ("σx̄", "σ") if conocido else ("Sx̄", "S")
    if N:
        r.paso(f"Población finita (N = {N}): el desvío se corrige con √((N−n)/N) = √(({N}−{n})/{N}) = {fmt(fc)}.")
        r.paso(f"Desvío del estimador: {sim} = {base}/√n·√((N−n)/N) = {fmt(dato)}/√{n}·{fmt(fc)} = "
               f"{fmt(dato)}/{fmt(math.sqrt(n))}·{fmt(fc)} = {fmt(desv)}.")
    else:
        r.paso(f"Desvío del estimador: {sim} = {base}/√n = {fmt(dato)}/√{n} = {fmt(dato)}/{fmt(math.sqrt(n))} = {fmt(desv)}.")


def _texto_distribucion(conocido, n):
    if conocido:
        return "σ es conocido → x̄ tiene distribución Normal: Z = (x̄ − μ)/σx̄ ~ N(0; 1)."
    return (f"σ es desconocido → se usa S y la t de Student con ν = n − 1 = {n - 1} grados de libertad: "
            f"t = (x̄ − μ)/Sx̄.")


def intervalo(xbar: float | None = None, n: int | None = None, conf: float = 0.95, sigma: float | None = None,
              S: float | None = None, N: int | None = None, unilateral: str | None = None,
              datos: list[float] | None = None) -> Resultado:
    """Intervalo de confianza para μ.

    sigma conocido → Z; si no, S → t(ν = n−1). N: población finita (factor √((N−n)/N)).
    unilateral: None (bilateral), 'inferior' (mínimo garantizado) o 'superior' (máximo).
    """
    a = alfa_de_conf(conf)
    p = 1 - a if unilateral else 1 - a / 2
    r = Resultado("Intervalo de confianza para μ")
    xbar, n, S = de_datos(r, datos, xbar, n, S, usa_S=sigma is None)
    _faltan(xbar, n, sigma, S)
    fc = _fc(N, n)
    conocido = sigma is not None
    dato = sigma if conocido else S
    _datos(r, f"x̄ = {fmt(xbar)}", f"n = {n}", f"σ = {fmt(sigma)}" if conocido else f"S = {fmt(S)}",
           f"N = {N}" if N else "", f"1 − α = {nc(a)} → α = {fmt(a)}")
    r.paso(_texto_distribucion(conocido, n))
    if conocido:
        q = Z(p)
        nq = f"Z({fmt(p, 3)})"
        tabla = "tabla Normal"
    else:
        q = T(p, n - 1)
        nq = f"t({fmt(p, 3)}; {n - 1})"
        tabla = "tabla t"
    desv = dato / math.sqrt(n) * fc
    if unilateral:
        lado = "el mínimo" if unilateral == "inferior" else "el máximo"
        r.paso(f"Se pide solo {lado} → un solo límite: todo α = {fmt(a)} en una cola. "
               f"Cuantil: {nq} = {fmt(q)} ({tabla}: deja {fmt(p, 3)} a la izquierda).")
    else:
        r.paso(f"Intervalo bilateral: α se reparte en las dos colas → α/2 = {fmt(a / 2)} en cada una. "
               f"Cuantil: {nq} = {fmt(q)} ({tabla}: deja {fmt(p, 3)} a la izquierda).")
    _pasos_desvio(r, conocido, dato, n, N, fc, desv)
    e = q * desv
    sim = "σx̄" if conocido else "Sx̄"
    r.paso(f"Error muestral: e = {nq}·{sim} = {fmt(q)}·{fmt(desv)} = {fmt(e)}.")
    nc_ = nc(a)
    if unilateral == "inferior":
        r.valores = {"A": xbar - e}
        r.paso(f"Límite inferior (mínimo garantizado): A = x̄ − e = {fmt(xbar)} − {fmt(e)} = {fmt(xbar - e)}.")
        r.conclusion = f"P(μ ≥ {fmt(xbar - e)}) = {nc_}"
        interp = f"con {_pct(a)} % de confianza, la media de la población es como mínimo {fmt(xbar - e)}."
    elif unilateral == "superior":
        r.valores = {"B": xbar + e}
        r.paso(f"Límite superior (máximo): B = x̄ + e = {fmt(xbar)} + {fmt(e)} = {fmt(xbar + e)}.")
        r.conclusion = f"P(μ ≤ {fmt(xbar + e)}) = {nc_}"
        interp = f"con {_pct(a)} % de confianza, la media de la población es como máximo {fmt(xbar + e)}."
    else:
        r.valores = {"A": xbar - e, "B": xbar + e, "e": e}
        r.paso(f"Límites: A = x̄ − e = {fmt(xbar)} − {fmt(e)} = {fmt(xbar - e)}; "
               f"B = x̄ + e = {fmt(xbar)} + {fmt(e)} = {fmt(xbar + e)}.")
        r.conclusion = f"P({fmt(xbar - e)} ≤ μ ≤ {fmt(xbar + e)}) = {nc_}"
        interp = (f"con {_pct(a)} % de confianza, la media de la población está entre "
                  f"{fmt(xbar - e)} y {fmt(xbar + e)}.")
    if N:
        r.valores.update({k + "_total": v * N for k, v in list(r.valores.items()) if k in ("A", "B")})
        tot = "; ".join(f"{k}·N = {fmt(r.valores[k])}·{N} = {fmt(r.valores[k + '_total'])}"
                        for k in ("A", "B") if k in r.valores)
        r.paso(f"Total de la población τ = N·μ: se multiplican los límites por N → {tot}.")
    r.paso("Se interpreta: " + interp)
    return r


def n_para_error(e: float, conf: float = 0.95, sigma: float | None = None, S: float | None = None,
                 N: int | None = None, n_actual: int = 0, datos: list[float] | None = None) -> Resultado:
    """Tamaño de muestra para estimar μ con un error e. Con los datos de una muestra previa, S y n_actual salen solos."""
    a = alfa_de_conf(conf)
    r = Resultado("Tamaño de muestra para estimar μ")
    if datos is not None and datos != "":
        _, k, S = de_datos(r, datos, 0.0, None, S, usa_S=sigma is None)
        n_actual = n_actual or k
    if sigma is None and S is None:
        raise ValueError("Falta σ (si es conocido) o S: cargalo o cargá los datos de la muestra (S se calcula sola).")
    _datos(r, f"e = {fmt(e)}", f"σ = {fmt(sigma)}" if sigma is not None else f"S = {fmt(S)}",
           f"N = {N}" if N else "", f"1 − α = {nc(a)} → α = {fmt(a)}",
           f"ya se tienen {n_actual}" if n_actual else "")
    if sigma is not None:
        z = Z(1 - a / 2)
        r.paso("Se busca el n que hace que el error muestral sea e: Z(1−α/2)·σ/√n = e → despejando, n = (Z(1−α/2)·σ/e)².")
        r.paso(f"Cuantil: Z(1 − α/2) = Z({fmt(1 - a / 2, 3)}) = {fmt(z)}.")
        bruto = (Z(1 - a / 2) * sigma / e) ** 2
        ninf = arriba(bruto)
        r.paso(f"n∞ = (Z(1−α/2)·σ/e)² = ({fmt(z)}·{fmt(sigma)}/{fmt(e)})² = {fmt(z * sigma / e)}² = {fmt(bruto)} "
               f"→ n siempre se redondea hacia arriba: {ninf}.")
    else:
        r.paso("Se busca el n que hace que el error muestral sea e: t(1−α/2; n−1)·S/√n = e → n = (t(1−α/2; n−1)·S/e)².")
        ninf = iterar_n(lambda n: (T(1 - a / 2, n - 1) * S / e) ** 2)
        r.paso(f"Como t depende de n (ν = n − 1), se itera: se empieza con n = 100, se calcula n = (t·S/e)² "
               f"con ese ν y se repite hasta que n no cambia → {ninf}.")
    n = ninf
    if N:
        n = arriba(N * ninf / (N + ninf))
        r.paso(f"Población finita (n∞ ya redondeado arriba): n = N·n∞/(N + n∞) = {N}·{ninf}/({N} + {ninf}) = "
               f"{fmt(N * ninf / (N + ninf))} → {n}.")

    def err(k):
        fc = _fc(N, k)
        cfc = f"·√(({N}−{k})/{N})" if N else ""
        ffc = f"·√((N−n)/N)" if N else ""
        if sigma is not None:
            q, est, d, dn = Z(1 - a / 2), "Z(1−α/2)", sigma, "σ"
        else:
            q, est, d, dn = T(1 - a / 2, k - 1), f"t(1−α/2; {k - 1})", S, "S"
        v = q * d / math.sqrt(k) * fc
        return v, f"e = {est}·{dn}/√n{ffc} = {fmt(q)}·{fmt(d)}/√{k}{cfc}"
    comprobar_n(r, n, err, e, "e")
    r.valores = {"n": n}
    if n_actual:
        r.valores["adicionales"] = max(0, n - n_actual)
        r.paso(f"Ya se tienen {n_actual} → faltan {n} − {n_actual} = {max(0, n - n_actual)}.")
    return r


def _texto_caso(caso, alpha, est="x̄", ref="μ0"):
    if caso == "I":
        return (f"Caso I (H0 con ≤): se rechaza H0 si {est} sale bastante mayor que {ref} → "
                f"zona de rechazo en la cola derecha, con todo α = {fmt(alpha)} en esa cola.")
    if caso == "II":
        return (f"Caso II (H0 con ≥): se rechaza H0 si {est} sale bastante menor que {ref} → "
                f"zona de rechazo en la cola izquierda, con todo α = {fmt(alpha)} en esa cola.")
    return (f"Caso III (H0 con =): se rechaza H0 si {est} se aleja de {ref} hacia cualquier lado → "
            f"dos zonas de rechazo, α/2 = {fmt(alpha / 2)} en cada cola.")


def _pasos_beta(mu0, caso, alpha, desv, mu1):
    """Pasos y valor de β (σ conocido). Mismas cuentas que antes: β = Φ(...) según el caso."""
    pasos = []
    if caso == "I":
        xc = mu0 + Z(1 - alpha) * desv
        z = (xc - mu1) / desv
        b = Phi(z)
        pasos.append(f"β = probabilidad de NO rechazar H0 cuando en realidad μ = μ1 = {fmt(mu1)}: β = P(x̄ ≤ x̄c | μ1).")
        pasos.append(f"z = (x̄c − μ1)/σx̄ = ({fmt(xc)} − {fmt(mu1)})/{fmt(desv)} = {fmt(z)}.")
        pasos.append(f"β = Φ({fmt(z)}) = {fmt(b)}; potencia 1 − β = {fmt(1 - b)}.")
    elif caso == "II":
        xc = mu0 - Z(1 - alpha) * desv
        z = (xc - mu1) / desv
        b = 1 - Phi(z)
        pasos.append(f"β = probabilidad de NO rechazar H0 cuando en realidad μ = μ1 = {fmt(mu1)}: β = P(x̄ ≥ x̄c | μ1).")
        pasos.append(f"z = (x̄c − μ1)/σx̄ = ({fmt(xc)} − {fmt(mu1)})/{fmt(desv)} = {fmt(z)}.")
        pasos.append(f"β = 1 − Φ({fmt(z)}) = 1 − {fmt(Phi(z))} = {fmt(b)}; potencia 1 − β = {fmt(1 - b)}.")
    else:
        q = Z(1 - alpha / 2)
        c1, c2 = mu0 - q * desv, mu0 + q * desv
        z1, z2 = (c1 - mu1) / desv, (c2 - mu1) / desv
        b = Phi(z2) - Phi(z1)
        pasos.append(f"β = probabilidad de NO rechazar H0 cuando en realidad μ = μ1 = {fmt(mu1)}: "
                     f"β = P(x̄c1 ≤ x̄ ≤ x̄c2 | μ1).")
        pasos.append(f"z1 = (x̄c1 − μ1)/σx̄ = ({fmt(c1)} − {fmt(mu1)})/{fmt(desv)} = {fmt(z1)}; "
                     f"z2 = (x̄c2 − μ1)/σx̄ = ({fmt(c2)} − {fmt(mu1)})/{fmt(desv)} = {fmt(z2)}.")
        pasos.append(f"β = Φ({fmt(z2)}) − Φ({fmt(z1)}) = {fmt(Phi(z2))} − {fmt(Phi(z1))} = {fmt(b)}; "
                     f"potencia 1 − β = {fmt(1 - b)}.")
    return pasos, b


def ensayo(mu0: float, caso: str, alpha: float, n: int | None = None, sigma: float | None = None,
           S: float | None = None, xbar: float | None = None, N: int | None = None, criterio: str | None = None,
           mu1: float | None = None, datos: list[float] | None = None) -> Resultado:
    """Ensayo de hipótesis a priori para μ.

    caso: 'I' (H0: μ ≤ μ0, cola derecha), 'II' (H0: μ ≥ μ0, cola izquierda), 'III' (H0: μ = μ0, bilateral).
    Si se da mu1 y σ es conocido, calcula β y potencia.
    """
    caso = caso.upper()
    r = Resultado(f"Ensayo de hipótesis para μ (caso {caso})")
    if criterio:
        r.paso(texto_criterio(criterio))
    xbar, n, S = de_datos(r, datos, xbar, n, S, usa_S=sigma is None)
    _faltan(xbar, n, sigma, S, pide_xbar=False)
    r.plantear("μ", {"I": "≤", "II": "≥", "III": "="}[caso], mu0, f"α = {fmt(alpha)}; n = {n}")
    fc = _fc(N, n)
    conocido = sigma is not None
    dato = sigma if conocido else S
    desv = dato / math.sqrt(n) * fc
    fr = (lambda p: Z(p)) if conocido else (lambda p: T(p, n - 1))
    nom = lambda pr: f"Z({fmt(pr, 3)})" if conocido else f"t({fmt(pr, 3)}; {n - 1})"
    sim = "σx̄" if conocido else "Sx̄"
    _datos(r, f"μ0 = {fmt(mu0)}", f"σ = {fmt(sigma)}" if conocido else f"S = {fmt(S)}", f"n = {n}",
           f"N = {N}" if N else "", f"α = {fmt(alpha)}", f"x̄ = {fmt(xbar)}" if xbar is not None else "",
           f"μ1 = {fmt(mu1)}" if mu1 is not None else "")
    r.paso(_texto_caso(caso, alpha))
    pr = 1 - alpha / 2 if caso == "III" else 1 - alpha
    q = fr(pr)
    r.paso(("σ conocido → Normal." if conocido else f"σ desconocido → t de Student con ν = n − 1 = {n - 1}.")
           + f" Cuantil: {nom(pr)} = {fmt(q)}.")
    _pasos_desvio(r, conocido, dato, n, N, fc, desv)
    if caso == "III":
        c1, c2 = mu0 - q * desv, mu0 + q * desv
        r.valores = {"xc1 (LIC)": c1, "xc2 (LSC)": c2}
        r.paso(f"Valores críticos (separan la zona de aceptación de las de rechazo): "
               f"x̄c1;2 = μ0 ∓ {nom(pr)}·{sim} = {fmt(mu0)} ∓ {fmt(q)}·{fmt(desv)} = {fmt(mu0)} ∓ {fmt(q * desv)} "
               f"→ x̄c1 = {fmt(c1)}; x̄c2 = {fmt(c2)}.")
        r.critico = f"x̄c1;2 = μ0 ∓ {nom(pr)}·{sim} = {fmt(mu0)} ∓ {fmt(q)}·{fmt(desv)} → x̄c1 = {fmt(c1)}; x̄c2 = {fmt(c2)}"
        r.cr = f"Si x̄ < {fmt(c1)} o x̄ > {fmt(c2)} → R. H0"
        r.rd = f"Si el promedio de {n} observaciones queda fuera de [{fmt(c1)}; {fmt(c2)}], se rechaza H0."
        if xbar is not None:
            r.decision = RECHAZA if (xbar < c1 or xbar > c2) else NO_RECHAZA
            if xbar < c1:
                cmp = f"x̄ = {fmt(xbar)} < x̄c1 = {fmt(c1)} → cae en la zona de rechazo"
            elif xbar > c2:
                cmp = f"x̄ = {fmt(xbar)} > x̄c2 = {fmt(c2)} → cae en la zona de rechazo"
            else:
                cmp = f"x̄ = {fmt(xbar)} está dentro de [{fmt(c1)}; {fmt(c2)}] → no cae en la zona de rechazo"
    else:
        signo = "+" if caso == "I" else "−"
        xc = mu0 + q * desv if caso == "I" else mu0 - q * desv
        r.valores = {"xc": xc}
        r.paso(f"Valor crítico (separa la zona de aceptación de la de rechazo): x̄c = μ0 {signo} {nom(pr)}·{sim} = "
               f"{fmt(mu0)} {signo} {fmt(q)}·{fmt(desv)} = {fmt(mu0)} {signo} {fmt(q * desv)} = {fmt(xc)}.")
        r.critico = f"x̄c = μ0 {signo} {nom(pr)}·{sim} = {fmt(mu0)} {signo} {fmt(q)}·{fmt(desv)} = {fmt(xc)}"
        cr = ">" if caso == "I" else "<"
        r.cr = f"Si x̄ {cr} {fmt(xc)} → R. H0"
        r.rd = f"Si el promedio de {n} observaciones es {'mayor' if caso == 'I' else 'menor'} que {fmt(xc)}, se rechaza H0."
        if xbar is not None:
            rej = xbar > xc if caso == "I" else xbar < xc
            r.decision = RECHAZA if rej else NO_RECHAZA
            if rej:
                cmp = f"x̄ = {fmt(xbar)} {cr} x̄c = {fmt(xc)} → cae en la zona de rechazo"
            else:
                cmp = f"x̄ = {fmt(xbar)} {'≤' if caso == 'I' else '≥'} x̄c = {fmt(xc)} → no cae en la zona de rechazo"
    if xbar is not None:
        r.valores["xbar"] = xbar
        r.paso(f"Muestra: {cmp} → {r.decision}.")
        r.concluir()
    if mu1 is not None:
        if not conocido:
            r.paso("Con σ desconocido el apunte no desarrolla β ni potencia (t no central).")
        else:
            pasos, b = _pasos_beta(mu0, caso, alpha, desv, mu1)
            r.valores.update({"beta": b, "potencia": 1 - b})
            r.pasos.extend(pasos)
    return r


def beta(mu0: float, caso: str, alpha: float, n: int, sigma: float, mu1: float, N: int | None = None) -> Resultado:
    """β y potencia (σ conocido)."""
    caso = caso.upper()
    fc = _fc(N, n)
    desv = sigma / math.sqrt(n) * fc
    r = Resultado("Error de tipo II")
    _datos(r, f"μ0 = {fmt(mu0)}", f"caso {caso}", f"α = {fmt(alpha)}", f"n = {n}", f"σ = {fmt(sigma)}",
           f"N = {N}" if N else "", f"μ1 = {fmt(mu1)}")
    _pasos_desvio(r, True, sigma, n, N, fc, desv)
    if caso == "III":
        q = Z(1 - alpha / 2)
        r.paso(f"Valores críticos: x̄c1;2 = μ0 ∓ Z({fmt(1 - alpha / 2, 3)})·σx̄ = {fmt(mu0)} ∓ {fmt(q)}·{fmt(desv)} "
               f"→ x̄c1 = {fmt(mu0 - q * desv)}; x̄c2 = {fmt(mu0 + q * desv)}.")
    elif caso in ("I", "II"):
        q = Z(1 - alpha)
        signo = "+" if caso == "I" else "−"
        xc = mu0 + q * desv if caso == "I" else mu0 - q * desv
        r.paso(f"Valor crítico: x̄c = μ0 {signo} Z({fmt(1 - alpha, 3)})·σx̄ = {fmt(mu0)} {signo} {fmt(q)}·{fmt(desv)} = {fmt(xc)}.")
    pasos, b = _pasos_beta(mu0, caso, alpha, desv, mu1)
    r.pasos.extend(pasos)
    r.valores = {"beta": b, "potencia": 1 - b}
    return r


def n_alfa_beta(mu0: float, mu1: float, sigma: float, alpha: float, beta_: float, caso: str = "auto") -> Resultado:
    """n para α y β dados (σ conocido). caso 'III' usa Z(1−α/2). Devuelve también x̄c."""
    aviso = riesgos(alpha, beta_)
    caso = caso.upper()
    auto = caso == "AUTO"
    if auto:
        caso = "I" if mu1 > mu0 else "II"
    za = Z(1 - alpha / 2) if caso == "III" else Z(1 - alpha)
    zb = Z(1 - beta_)
    bruto = ((za + zb) * sigma / (mu1 - mu0)) ** 2
    n = arriba(bruto)
    r = Resultado("Tamaño de muestra para α y β")
    _datos(r, f"μ0 = {fmt(mu0)}", f"μ1 = {fmt(mu1)}", f"σ = {fmt(sigma)}", f"α = {fmt(alpha)}", f"β = {fmt(beta_)}")
    if aviso:
        r.paso(aviso)
    if auto:
        r.paso(f"μ1 = {fmt(mu1)} {'>' if caso == 'I' else '<'} μ0 = {fmt(mu0)} → caso {caso} "
               f"(cola {'derecha' if caso == 'I' else 'izquierda'}).")
    else:
        r.paso(f"Caso {caso}.")
    pa = "1−α/2" if caso == "III" else "1−α"
    r.paso(f"Cuantiles: Z({pa}) = Z({fmt(1 - alpha / 2 if caso == 'III' else 1 - alpha, 3)}) = {fmt(za)}; "
           f"Z(1−β) = Z({fmt(1 - beta_, 3)}) = {fmt(zb)}.")
    r.paso(f"Se pide que el mismo x̄c deje α del lado de μ0 y β del lado de μ1: "
           f"x̄c = μ0 ± Z({pa})·σ/√n = μ1 ∓ Z(1−β)·σ/√n → despejando, n = [(Z({pa}) + Z(1−β))·σ/(μ1 − μ0)]².")
    dif = fmt(mu1 - mu0) if mu1 > mu0 else f"({fmt(mu1 - mu0)})"
    r.paso(f"n = [({fmt(za)} + {fmt(zb)})·{fmt(sigma)}/{dif}]² = {_par((za + zb) * sigma / (mu1 - mu0))}² = {fmt(bruto)} "
           f"→ n siempre se redondea hacia arriba: {n}.")
    e = ensayo(mu0, caso, alpha, n, sigma=sigma)
    r.valores = {"n": n, **e.valores}
    desv = sigma / math.sqrt(n)
    r.paso(f"Con n = {n}: σx̄ = σ/√n = {fmt(sigma)}/√{n} = {fmt(desv)}; {e.critico}.")

    def bet(k):
        d = sigma / math.sqrt(k)
        b = beta(mu0, caso, alpha, k, sigma, mu1)["beta"]
        if caso == "III":
            q = Z(1 - alpha / 2)
            c1, c2 = mu0 - q * d, mu0 + q * d
            return b, (f"x̄c1 = {fmt(c1)}, x̄c2 = {fmt(c2)} y β = Φ((x̄c2 − μ1)/σx̄) − Φ((x̄c1 − μ1)/σx̄) = "
                       f"Φ(({fmt(c2)} − {fmt(mu1)})/{fmt(d)}) − Φ(({fmt(c1)} − {fmt(mu1)})/{fmt(d)})")
        q = Z(1 - alpha)
        xc = mu0 + q * d if caso == "I" else mu0 - q * d
        f = "Φ" if caso == "I" else "1 − Φ"
        return b, f"x̄c = {fmt(xc)} y β = {f}((x̄c − μ1)/σx̄) = {f}(({fmt(xc)} − {fmt(mu1)})/{fmt(d)})"
    comprobar_n(r, n, bet, beta_, "β", minimo=1)
    return r


def alfa_posteriori(mu0: float, xbar: float | None = None, n: int | None = None, sigma: float | None = None,
                    S: float | None = None, N: int | None = None, datos: list[float] | None = None) -> Resultado:
    """α* (riesgo a posteriori): con qué riesgo se rechazaría H0 con la muestra obtenida."""
    r = Resultado("Riesgo a posteriori α*")
    xbar, n, S = de_datos(r, datos, xbar, n, S, usa_S=sigma is None)
    _faltan(xbar, n, sigma, S)
    conocido = sigma is not None
    dato = sigma if conocido else S
    fc = _fc(N, n)
    desv = dato / math.sqrt(n) * fc
    z = abs(xbar - mu0) / desv
    cdf = Phi(z) if conocido else float(__import__("scipy.stats", fromlist=["t"]).t.cdf(z, n - 1))
    a = 1 - cdf
    r.valores = {"alfa*": a}
    _datos(r, f"μ0 = {fmt(mu0)}", f"x̄ = {fmt(xbar)}", f"n = {n}", f"σ = {fmt(sigma)}" if conocido else f"S = {fmt(S)}",
           f"N = {N}" if N else "")
    r.paso(f"α* es el riesgo más chico con el que se rechazaría H0 con esta muestra: la probabilidad, si μ = μ0, "
           f"de obtener un x̄ tan alejado de μ0 como {fmt(xbar)}.")
    _pasos_desvio(r, conocido, dato, n, N, fc, desv)
    sim = "σx̄" if conocido else "Sx̄"
    est = "Z" if conocido else "t"
    r.paso(f"{est} = |x̄ − μ0|/{sim} = |{fmt(xbar)} − {fmt(mu0)}|/{fmt(desv)} = {fmt(z)}.")
    if conocido:
        r.paso(f"α* = 1 − Φ({fmt(z)}) = 1 − {fmt(cdf)} = {fmt(a)}.")
    else:
        r.paso(f"α* = 1 − Ft({fmt(z)}; {n - 1}) = 1 − {fmt(cdf)} = {fmt(a)}.")
    r.paso(f"Con α ≥ {fmt(a * 100, 2)} % se rechazaría H0; con un α menor, no.")
    return r
