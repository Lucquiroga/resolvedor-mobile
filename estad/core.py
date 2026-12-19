"""Núcleo: distribuciones con la notación del apunte, redondeos y el objeto Resultado."""
from __future__ import annotations

import functools
import math
from dataclasses import dataclass, field

from scipy import stats as _st
from scipy.optimize import brentq

RECHAZA = "Se rechaza H0"
NO_RECHAZA = "No se rechaza H0 (no hay pruebas suficientes)"


# ---------------- Distribuciones (notación del apunte) ----------------
def Z(p: float) -> float:
    """Fractil de la Normal estándar: Z(p) tal que Φ(Z) = p."""
    return float(_st.norm.ppf(p))


def Phi(z: float) -> float:
    return float(_st.norm.cdf(z))


def T(p: float, v: float) -> float:
    return float(_st.t.ppf(p, v))


def Ft(x: float, v: float) -> float:
    return float(_st.t.cdf(x, v))


def C(p: float, v: float) -> float:
    """Fractil Chi-Cuadrado χ²(p; ν). Para ν > 150 el apunte usa ½(Zp + √(2ν−1))²; scipy es exacto."""
    return float(_st.chi2.ppf(p, v))


def C_aprox(p: float, v: float) -> float:
    """Aproximación del apunte para ν > 150."""
    return 0.5 * (Z(p) + math.sqrt(2 * v - 1)) ** 2


def nota_chi(p: float, v: float) -> str:
    """Con ν > 150, el valor que da la aproximación del apunte (las tablas llegan a 150); si no, ""."""
    if v <= 150:
        return ""
    return (f"Con la aproximación del apunte (ν > 150): χ²({fmt(p, 3)}; {v}) ≈ ½(Z({fmt(p, 3)}) + √(2ν−1))² = "
            f"½({fmt(Z(p))} + √{fmt(2 * v - 1)})² = {fmt(C_aprox(p, v))} (valor exacto: {fmt(C(p, v))}).")


def riesgos(alpha: float, beta: float) -> str:
    """Valida α y β de un cálculo de n. Error si no tienen sentido; aviso (o "") si β > 0,5."""
    for nom, x in (("α", alpha), ("β", beta)):
        if not 0 < x < 1:
            raise ValueError(f"{nom} = {fmt(x)} tiene que estar entre 0 y 1 (es un riesgo, ej. 0,05 o 0,10).")
    if alpha + beta >= 1 - 1e-12:
        raise ValueError(f"α + β = {fmt(alpha)} + {fmt(beta)} = {fmt(alpha + beta)} ≥ 1: con esos riesgos no existe un n "
                         f"que tenga sentido. β es el riesgo de NO detectar el cambio; si el enunciado dice «detectarlo "
                         f"con probabilidad {fmt(beta)}», esa es la potencia 1 − β, entonces β = {fmt(1 - beta)}.")
    if beta > 0.5:
        return (f"Ojo: β = {fmt(beta)} es mayor que 0,5. β es el riesgo de NO detectar el cambio; si el enunciado da "
                f"la probabilidad de detectarlo (potencia), β = 1 − esa probabilidad = {fmt(1 - beta)}.")
    return ""


def relacion_pedida(R=None, A=None, B=None, reduccion=None, lim: str = "σ", prima: bool = True):
    """R para los n por relación B/A: R cargado a mano, o la relación de un intervalo anterior (B/A), y si se pide
    «disminuir la relación un X %», R = (B/A)·(1 − X/100). reduccion acepta 0,30 o 30. Devuelve (R, texto)."""
    vacio = lambda x: x is None or x == ""
    a_, b_ = ("A'", "B'") if prima else ("A", "B")
    textos = []
    if not vacio(A) or not vacio(B):
        if vacio(A) or vacio(B):
            raise ValueError(f"Para usar el intervalo anterior cargá los dos límites, {a_} y {b_}.")
        if not vacio(R):
            raise ValueError(f"Cargá R o los límites {a_} y {b_} del intervalo anterior, no los dos.")
        if not 0 < A < B:
            raise ValueError(f"Los límites tienen que cumplir 0 < {a_} < {b_} (cargaste {fmt(A)} y {fmt(B)}).")
        R = B / A
        textos.append(f"Relación del intervalo anterior (límites de {lim}): {b_}/{a_} = {fmt(B)}/{fmt(A)} = {fmt(R)}.")
    if vacio(R):
        raise ValueError(f"Falta R: cargá la relación B/A pedida, o los límites {a_} y {b_} del intervalo anterior "
                         f"(y, si piden achicarla, la reducción).")
    if not vacio(reduccion):
        red = reduccion / 100 if reduccion >= 1 else reduccion
        if not 0 < red < 1:
            raise ValueError(f"La reducción va entre 0 y 1 (0,30 para un 30 %) o en porcentaje (30); cargaste {fmt(reduccion)}.")
        R0, R = R, R * (1 - red)
        textos.append(f"Se pide disminuir la relación un {fmt(red * 100)} %: R = {fmt(R0)}·(1 − {fmt(red)}) = {fmt(R)}.")
    if R <= 1:
        raise ValueError(f"R = {fmt(R)}: la relación B/A siempre es mayor que 1 (B es el límite más grande).")
    return R, " ".join(textos)


def de_datos(r, datos, xbar=None, n=None, S=None, usa_S: bool = True):
    """Con los datos crudos de la muestra calcula lo que no se cargó (x̄, n y, si hace falta, S) y lo muestra."""
    if datos is None or datos == "":
        return xbar, n, S
    crudos = datos if isinstance(datos, (list, tuple)) else [datos]
    malos = [x for x in crudos if isinstance(x, bool) or not isinstance(x, (int, float))]
    if malos:
        raise ValueError(f"En «datos» hay algo que no es un número: «{malos[0]}». Separá los valores con espacio o ;.")
    xs = [float(x) for x in crudos]
    k = len(xs)
    if k < 2:
        raise ValueError("En «datos» hacen falta al menos 2 valores (separados por espacio o ;).")
    if n is not None and int(n) != k:
        raise ValueError(f"Cargaste n = {fmt(n)} pero hay {k} datos: dejá n vacío o corregí los datos.")
    suma = sum(xs)
    m = suma / k
    sc = sum((x - m) ** 2 for x in xs)
    partes = [f"n = {k}"]
    if xbar is None:
        xbar = m
        partes.append(f"x̄ = Σx/n = {fmt(suma)}/{k} = {fmt(m)}")
    if usa_S and S is None:
        S = math.sqrt(sc / (k - 1))
        partes.append(f"S = √(Σ(x − x̄)²/(n − 1)) = √({fmt(sc)}/{k - 1}) = {fmt(S)}")
    r.paso("Con los datos de la muestra: " + "; ".join(partes) + ".")
    return xbar, k, S


def comprobar_n(r, n: int, f, objetivo: float, nombre: str, var: str = "n", minimo: int = 2) -> None:
    """Paso de comprobación: con el n redondeado, lo que n tenía que garantizar (error, β, relación) cumple el
    objetivo; y con n − 1 no (o se aclara que la fórmula es aproximada). f(k) → (valor, texto que termina en «= valor»)."""
    def dec(x):  # decimales necesarios para que x y el objetivo no se vean iguales
        d = 4
        while d < 8 and x != objetivo and fmt(x, d) == fmt(objetivo, d):
            d += 1
        return d
    v, txt = f(n)
    ok = v <= objetivo + 1e-12
    r.paso(f"Comprobación: con {var} = {n}, {txt} = {fmt(v, dec(v))} {'≤' if ok else '>'} {fmt(objetivo)} {'✓' if ok else '✗'}.")
    if not ok:
        k = n + 1
        while k <= 2 * n + 20 and f(k)[0] > objetivo + 1e-12:
            k += 1
        extra = (f" El primer {var} que cumple es {k} ({nombre} = {fmt(f(k)[0], dec(f(k)[0]))})." if k <= 2 * n + 20 else "")
        r.paso(f"La fórmula es aproximada y con {var} = {n} no se llega a {nombre} ≤ {fmt(objetivo)}.{extra}")
        return
    if n - 1 < minimo:
        return
    v1, _ = f(n - 1)
    if v1 > objetivo + 1e-12:
        r.paso(f"Con {var} = {n - 1} daría {nombre} = {fmt(v1, dec(v1))} > {fmt(objetivo)}: no alcanza, por eso {var} = {n}.")
    else:
        r.paso(f"Con {var} = {n - 1} también daría {nombre} = {fmt(v1, dec(v1))} ≤ {fmt(objetivo)}: la fórmula es aproximada; "
               f"se informa {var} = {n}, como da el cálculo del apunte.")


def Fchi(x: float, v: float) -> float:
    return float(_st.chi2.cdf(x, v))


def F(p: float, v1: float, v2: float) -> float:
    return float(_st.f.ppf(p, v1, v2))


def FF(x: float, v1: float, v2: float) -> float:
    return float(_st.f.cdf(x, v1, v2))


# Respaldo exacto de las acumuladas discretas. En el iPhone (Safari), el scipy de la app del celular
# devuelve nan en algunos casos (p. ej. Fb(199/200; 0,8)) que en la compu da bien. Si scipy devuelve
# algo que no es un número, se suma la misma cola término a término (C(n,k)·pᵏ·qⁿ⁻ᵏ o e⁻ᵐ·mᵏ/k!, con
# logaritmos para no desbordar). Es la misma probabilidad; donde scipy anda, se sigue usando scipy.

def _log_pmf_binom(k: int, n: int, p: float) -> float:
    if p <= 0.0:
        return 0.0 if k == 0 else -math.inf
    if p >= 1.0:
        return 0.0 if k == n else -math.inf
    return (math.lgamma(n + 1) - math.lgamma(k + 1) - math.lgamma(n - k + 1)
            + k * math.log(p) + (n - k) * math.log1p(-p))


@functools.lru_cache(maxsize=4096)
def _tablas_binom(n: int, p: float):
    """Para un (n, p): P(R ≤ k) y P(R > k) para k = 0..n, sumando cada cola desde su extremo."""
    import numpy as np
    pmf = np.array([math.exp(_log_pmf_binom(k, n, p)) for k in range(n + 1)])
    izq = np.minimum(np.cumsum(pmf), 1.0)
    der = np.minimum(np.concatenate((np.cumsum(pmf[::-1])[::-1][1:], [0.0])), 1.0)
    return izq, der


def binom_cola_exacta(r, n: int, p: float, izquierda: bool) -> float:
    """P(R ≤ r) si izquierda, si no P(R > r), sumando la binomial término a término."""
    n, r = int(n), math.floor(r)
    if r < 0:
        return 0.0 if izquierda else 1.0
    if r >= n:
        return 1.0 if izquierda else 0.0
    izq, der = _tablas_binom(n, float(p))
    return float(izq[r] if izquierda else der[r])


def poisson_cola_exacta(r, m: float, izquierda: bool) -> float:
    """P(R ≤ r) si izquierda, si no P(R > r), sumando la Poisson término a término."""
    r = math.floor(r)
    if m <= 0:
        return (1.0 if r >= 0 else 0.0) if izquierda else (0.0 if r >= 0 else 1.0)
    def t(k):
        return math.exp(-m + k * math.log(m) - math.lgamma(k + 1))
    if izquierda:
        return min(1.0, math.fsum(t(k) for k in range(0, r + 1))) if r >= 0 else 0.0
    if r < 0:
        return 1.0
    # cola derecha: se suma hasta que los términos ya no aportan (más allá de m + 40·√m son < 1e-300)
    tope = max(int(m + 40 * math.sqrt(m) + 60), r + 60)
    return min(1.0, math.fsum(t(k) for k in range(r + 1, tope + 1)))


def _con_respaldo(valor, respaldo, r, *args):
    """Devuelve el valor de scipy; donde no es un número finito, usa el respaldo exacto (escalar o array)."""
    import numpy as np
    v = np.asarray(valor, dtype=float)
    if np.all(np.isfinite(v)):
        return valor
    if v.ndim == 0:
        return respaldo(r, *args)
    v = v.copy()
    rr = np.broadcast_to(np.asarray(r), v.shape)
    for i in zip(*np.nonzero(~np.isfinite(v))):
        v[i] = respaldo(int(rr[i]), *args)
    return v


def binom_cdf(r, n, p):
    """P(R ≤ r), escalar o array (scipy, con respaldo exacto si da nan)."""
    return _con_respaldo(_st.binom.cdf(r, n, p), lambda k, n, p: binom_cola_exacta(k, n, p, True), r, n, p)


def binom_sf(r, n, p):
    """P(R > r), escalar o array (scipy, con respaldo exacto si da nan)."""
    return _con_respaldo(_st.binom.sf(r, n, p), lambda k, n, p: binom_cola_exacta(k, n, p, False), r, n, p)


def Fb(r: int, n: int, p: float) -> float:
    """Binomial acumulada izquierda: P(R ≤ r)."""
    return float(binom_cdf(r, n, p))


def Gb(r: int, n: int, p: float) -> float:
    """Binomial acumulada derecha: P(R ≥ r)."""
    return float(binom_sf(r - 1, n, p))


def Fp(r: int, m: float) -> float:
    return float(_con_respaldo(_st.poisson.cdf(r, m), lambda k, m: poisson_cola_exacta(k, m, True), r, m))


def Gp(r: int, m: float) -> float:
    return float(_con_respaldo(_st.poisson.sf(r - 1, m), lambda k, m: poisson_cola_exacta(k, m, False), r - 1, m))


def resolver_p(f, objetivo: float) -> float:
    """Busca p en (0,1) con f(p) = objetivo (f monótona)."""
    return float(brentq(lambda p: f(p) - objetivo, 1e-12, 1 - 1e-12, xtol=1e-14))


# ---------------- Convenciones ----------------
def arriba(x: float) -> int:
    """Tamaños de muestra: SIEMPRE al entero superior (con tolerancia numérica)."""
    return int(math.ceil(x - 1e-9))


def iterar_n(f, inicio: int = 100, max_iter: int = 100) -> int:
    """Iteración del apunte para n con t de Student: se repite hasta que n se estabiliza."""
    n = inicio
    vistos = []
    for _ in range(max_iter):
        nn = max(2, arriba(f(n)))
        if nn == n:
            return n
        if nn in vistos:  # ciclo entre dos valores: se toma el mayor (conservador)
            return max(nn, n)
        vistos.append(n)
        n = nn
    return n


def garcia(R: float, z_a: float, z_b: float | None = None, variante: str = "varianza") -> tuple[float, float]:
    """Ecuación de García. Devuelve (a, ν).

    - Estimación (z_b None): a = Z(1−α/2)(∛R + 1) / (2(∛R − 1))
    - Ensayo de varianzas (variante 'varianza'): a = (Z(1−α) + Z(1−β)·∛R) / (2(∛R − 1))
    - Aproximación de Poisson (variante 'poisson', fórmula del apunte):
      a = (Z(1−β) + Z(1−α)·∛R) / (2(∛R − 1))
    ν = (2/9)·(a + √(a² + 1))²
    """
    c = R ** (1 / 3)
    if z_b is None:
        a = z_a * (c + 1) / (2 * (c - 1))
    elif variante == "poisson":
        a = (z_b + z_a * c) / (2 * (c - 1))
    else:
        a = (z_a + z_b * c) / (2 * (c - 1))
    v = 2 / 9 * (a + math.sqrt(a * a + 1)) ** 2
    return a, v


def alfa_de_conf(conf: float) -> float:
    """Acepta 0.95 o 95."""
    return 1 - (conf / 100 if conf > 1 else conf)


# ---------------- Formato ----------------
def fmt(x, d: int = 4) -> str:
    if isinstance(x, bool) or x is None:
        return str(x)
    if isinstance(x, int):
        s = f"{x:,}".replace(",", ".")
        return s
    if isinstance(x, float):
        if not math.isfinite(x):
            return str(x)
        s = f"{x:,.{d}f}"
        ent, _, dec = s.partition(".")
        ent = ent.replace(",", ".")
        dec = dec.rstrip("0")
        return ent + ("," + dec if dec else "")
    return str(x)


def nc(alpha: float) -> str:
    """Nivel de confianza 1 − α con dos decimales, como se escribe en la hoja (0,90; 0,95)."""
    return f"{1 - alpha:.2f}".replace(".", ",")


_OPUESTO = {"≤": ">", "≥": "<", "=": "≠"}


@dataclass
class Resultado:
    """Resultado de un cálculo: valores numéricos, decisión y pasos redactados como en la guía.

    Además guarda las partes que se escriben en la hoja, como en los apuntes de clase:
    hipótesis (H0 y H1) con el riesgo, tablas (Foᵢ, P(kᵢ), Feᵢ, diferencias...), valor crítico,
    condición de rechazo (CR), regla de decisión (RD) y conclusión.
    """
    titulo: str
    valores: dict = field(default_factory=dict)
    decision: str | None = None
    pasos: list[str] = field(default_factory=list)
    hipotesis: list[str] = field(default_factory=list)
    riesgo: str = ""
    tablas: list[dict] = field(default_factory=list)
    critico: str = ""
    cr: str = ""
    rd: str = ""
    conclusion: str = ""

    def __getitem__(self, k):
        return self.valores[k]

    def paso(self, texto: str) -> "Resultado":
        self.pasos.append(texto)
        return self

    def plantear(self, parametro: str, signo: str, valor, riesgo: str = "") -> "Resultado":
        """H0) parámetro signo valor y H1) con el signo opuesto (≤ → >, ≥ → <, = → ≠)."""
        v = valor if isinstance(valor, str) else fmt(valor)
        self.hipotesis = [f"H0) {parametro} {signo} {v}", f"H1) {parametro} {_OPUESTO[signo]} {v}"]
        self.riesgo = riesgo
        return self

    def tabla(self, titulo: str, columnas: list[str], filas: list[list]) -> "Resultado":
        self.tablas.append({"titulo": titulo, "columnas": columnas,
                            "filas": [[c if isinstance(c, str) else fmt(c) for c in f] for f in filas]})
        return self

    def concluir(self) -> "Resultado":
        """Conclusión a partir de la decisión y de H1, como en los apuntes: «(no) se puede asegurar que …»."""
        h1 = self.hipotesis[1].split(") ", 1)[1] if len(self.hipotesis) > 1 else ""
        if self.decision and self.decision.startswith(RECHAZA):
            self.conclusion = f"Se rechaza H0: se puede asegurar que {h1}." if h1 else "Se rechaza H0."
        elif self.decision:
            self.conclusion = f"No se rechaza H0: no se puede asegurar que {h1}." if h1 else "No se rechaza H0."
        return self

    def __str__(self) -> str:
        lineas = [f"== {self.titulo} =="]
        if self.hipotesis:
            lineas.append("   ".join(self.hipotesis) + (f"   [{self.riesgo}]" if self.riesgo else ""))
        for t in self.tablas:
            lineas.append(f"{t['titulo']}:" if t["titulo"] else "")
            anchos = [max(len(str(x)) for x in col) for col in zip(t["columnas"], *t["filas"])]
            for fila in [t["columnas"], *t["filas"]]:
                lineas.append("  " + " | ".join(str(x).rjust(a) for x, a in zip(fila, anchos)))
        for i, p in enumerate(self.pasos, 1):
            lineas.append(f"{i}. {p}")
        for nombre, texto in (("Valor crítico", self.critico), ("CR", self.cr), ("RD", self.rd),
                              ("Conclusión", self.conclusion)):
            if texto:
                lineas.append(f"{nombre}: {texto}")
        if self.valores:
            lineas.append("Resultados: " + " · ".join(f"{k} = {fmt(v)}" for k, v in self.valores.items()
                                                       if not (isinstance(v, list) and v and isinstance(v[0], dict))))
        if self.decision:
            lineas.append(f"Decisión: {self.decision}")
        return "\n".join(lineas)


def texto_criterio(criterio: str | None) -> str:
    if criterio == "optimista":
        return "Criterio optimista (control / recepción): H0 supone que el proceso o lote está bien."
    if criterio == "pesimista":
        return "Criterio pesimista (inversión / cambio): H0 es lo contrario de lo que se quiere probar; si se rechaza, se invierte."
    return "Lo que se quiere probar va en H1."
