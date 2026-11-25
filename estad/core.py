"""Núcleo: distribuciones con la notación del apunte, redondeos y el objeto Resultado."""
from __future__ import annotations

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


def Fchi(x: float, v: float) -> float:
    return float(_st.chi2.cdf(x, v))


def F(p: float, v1: float, v2: float) -> float:
    return float(_st.f.ppf(p, v1, v2))


def FF(x: float, v1: float, v2: float) -> float:
    return float(_st.f.cdf(x, v1, v2))


def Fb(r: int, n: int, p: float) -> float:
    """Binomial acumulada izquierda: P(R ≤ r)."""
    return float(_st.binom.cdf(r, n, p))


def Gb(r: int, n: int, p: float) -> float:
    """Binomial acumulada derecha: P(R ≥ r)."""
    return float(_st.binom.sf(r - 1, n, p))


def Fp(r: int, m: float) -> float:
    return float(_st.poisson.cdf(r, m))


def Gp(r: int, m: float) -> float:
    return float(_st.poisson.sf(r - 1, m))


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


@dataclass
class Resultado:
    """Resultado de un cálculo: valores numéricos, decisión y pasos redactados como en la guía."""
    titulo: str
    valores: dict = field(default_factory=dict)
    decision: str | None = None
    pasos: list[str] = field(default_factory=list)

    def __getitem__(self, k):
        return self.valores[k]

    def paso(self, texto: str) -> "Resultado":
        self.pasos.append(texto)
        return self

    def __str__(self) -> str:
        lineas = [f"== {self.titulo} =="]
        for i, p in enumerate(self.pasos, 1):
            lineas.append(f"{i}. {p}")
        if self.valores:
            lineas.append("Resultados: " + " · ".join(f"{k} = {fmt(v)}" for k, v in self.valores.items()))
        if self.decision:
            lineas.append(f"Decisión: {self.decision}")
        return "\n".join(lineas)


def texto_criterio(criterio: str | None) -> str:
    if criterio == "optimista":
        return "Criterio optimista (control / recepción): H0 supone que el proceso o lote está bien."
    if criterio == "pesimista":
        return "Criterio pesimista (inversión / cambio): H0 es lo contrario de lo que se quiere probar; si se rechaza, se invierte."
    return "Lo que se quiere probar va en H1."
