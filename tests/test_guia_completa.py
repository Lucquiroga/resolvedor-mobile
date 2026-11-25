"""Resto de la Guía de Problemas 2026: los ejercicios con respuesta que no estaban en test_guia.py.

Cuando la guía redondea antes de seguir calculando, la tolerancia es mayor (se indica en cada caso).
Las erratas de la guía se comentan y el test verifica el valor que sale con las fórmulas del apunte.
"""
import math
import statistics as st

import pytest

from estad import bernoulli as b
from estad import chi2, comp_medias as cm, comp_varianzas as cv, media as m, regresion as rg, varianza as v
from estad.chi2 import media_desvio_agrupados
from estad.core import NO_RECHAZA, RECHAZA, Fb, Gb, Z, resolver_p

ap = lambda x, rel=2e-3: pytest.approx(x, rel=rel, abs=6e-4)


def desc(x):
    return st.mean(x), st.stdev(x), len(x)


# ---------------- Tema I ----------------
def test_I_3():
    x, S = media_desvio_agrupados([0, 1, 2, 3, 4, 5], [2, 4, 5, 6, 4, 2])
    assert x == ap(2.5217) and S == ap(1.4419)
    assert m.n_para_error(0.5, 0.95, sigma=1.2)["n"] == 23
    assert m.intervalo(x, 23, 0.95, sigma=1.2)["e"] == ap(0.4904)


def test_I_4_intervalo():
    x, S, n = m.describir([15.4, 18.5, 16.3, 19.2])
    r = m.intervalo(x, n, 0.95, S=S)
    assert r["A"] == ap(14.49613) and r["B"] == ap(20.20388)


def test_I_2_5_6_7():
    assert m.n_para_error(2, 0.99, sigma=5)["n"] == 42
    r = m.intervalo(15, 42, 0.99, sigma=5)
    assert r["A"] == ap(13.01) and r["B"] == ap(16.99)
    r = m.intervalo(38, 20, 0.95, sigma=4.2)
    assert r["A"] == ap(36.15) and r["B"] == ap(39.85)
    assert m.n_para_error(1, 0.95, sigma=4.2, n_actual=20)["adicionales"] == 48
    r = m.intervalo(48.5, 60, 0.90, S=42)
    assert r["A"] == ap(39.43) and r["B"] == ap(57.57)
    r = m.intervalo(214, 25, 0.95, S=math.sqrt(456))
    assert r["A"] == ap(205.18) and r["B"] == ap(222.82)


def test_I_8_10_11_12_13():
    assert m.ensayo(250, "II", 0.05, 10, sigma=15)["xc"] == ap(242.19)
    r = m.ensayo(11.2, "II", 0.05, 10, sigma=1.3, xbar=10.6, mu1=10.5)
    assert r.decision == NO_RECHAZA and r["potencia"] == ap(0.5231)
    assert m.n_alfa_beta(11.2, 10.5, 1.3, 0.05, 0.10)["n"] == 30
    r = m.ensayo(1, "I", 0.10, 10, sigma=0.1, xbar=1.06, mu1=1.05)
    assert r.decision == RECHAZA and r["beta"] == ap(0.3831, 4e-3)  # la guía redondea x̄c
    assert m.n_alfa_beta(1, 1.05, 0.1, 0.10, 0.10)["n"] == 27
    r = m.ensayo(2, "II", 0.05, 40, sigma=1.5, xbar=68 / 40, mu1=1.8)
    assert r.decision == NO_RECHAZA and r["potencia"] == ap(0.2113)
    assert m.ensayo(200, "II", 0.05, 5, sigma=23, xbar=180).decision == RECHAZA
    r = m.intervalo(180, 5, 0.80, sigma=23)
    assert r["A"] == ap(166.81) and r["B"] == ap(193.19)


def test_I_15_a_19():
    r = m.ensayo(12, "II", 0.05, 25, sigma=2, xbar=270 / 25, mu1=11)
    assert r.decision == RECHAZA and r["beta"] == ap(0.1963)
    assert m.n_alfa_beta(12, 11, 2, 0.05, 0.10)["n"] == 35
    r = m.n_alfa_beta(38, 37, 1.3, 0.10, 0.05)
    assert r["n"] == 15 and r["xc"] == ap(37.56, 1e-3)
    assert m.beta(38, "II", 0.10, 15, 1.3, 37.5)["potencia"] == ap(0.5824)
    r = m.n_alfa_beta(80, 75, 6, 0.05, 0.10)
    assert r["n"] == 13 and r["xc"] == ap(77.26)
    assert m.beta(80, "II", 0.05, 13, 6, 76)["potencia"] == ap(0.776)
    r = m.n_alfa_beta(280, 290, 20, 0.05, 0.15)
    assert r["n"] == 29 and r["xc"] == ap(286.11)
    assert m.beta(280, "I", 0.05, 29, 20, 285)["potencia"] == ap(0.3826)
    r = m.n_alfa_beta(1250, 1100, 180, 0.05, 0.10)
    assert r["n"] == 13 and r["xc"] == ap(1167.88)
    assert m.beta(1250, "II", 0.05, 13, 180, 1200)["potencia"] == ap(0.26)


def test_I_20_a_25():
    r = m.n_alfa_beta(4.5, 4.7, 0.3, 0.05, 0.01)
    assert r["n"] == 36 and r["xc"] == ap(4.59, 3e-3)  # la guía informa 4,59 (sale 4,5822)
    r = m.ensayo(250, "II", 0.01, 6, sigma=30, xbar=232, mu1=225)
    assert r.decision == NO_RECHAZA and r["beta"] == ap(0.6122)
    r = m.n_alfa_beta(30, 27, 5.5, 0.10, 0.05)
    assert r["n"] == 29 and r["xc"] == ap(28.69)
    r = m.n_alfa_beta(30, 32, 5.5, 0.05, 0.10)
    assert r["n"] == 65 and r["xc"] == ap(31.13)
    xc = m.ensayo(25, "II", 0.05, 10, sigma=2.2)["xc"]
    assert xc == ap(23.86) and xc - Z(0.99) * 2.2 / math.sqrt(10) == ap(22.23)
    assert m.n_alfa_beta(10, 11, 2.3, 0.05, 0.85)["xc"] == ap(12.6751)
    r = m.ensayo(128000, "I", 0.10, 4, sigma=12500, xbar=135000, mu1=140000)
    assert r["xc"] == ap(136009.70) and r.decision == NO_RECHAZA and r["beta"] == ap(0.2616)


def test_I_27_29_30_31_32():
    r = m.ensayo(2, "III", 0.10, 10, sigma=0.1, xbar=2.04, mu1=1.95)
    assert r["xc1 (LIC)"] == ap(1.9479) and r["xc2 (LSC)"] == ap(2.0521) and r.decision == NO_RECHAZA
    assert r["beta"] == ap(0.5259, 3e-3)  # la guía usa los límites redondeados 1,94 y 2,05
    assert m.ensayo(110, "I", 0.05, 50, S=10, xbar=120).decision == RECHAZA
    assert m.ensayo(100, "I", 0.10, 16, S=18, xbar=114).decision == RECHAZA
    ic = m.intervalo(114, 16, 0.90, S=18)
    assert ic["A"] == ap(106.11) and ic["B"] == ap(121.89)
    assert m.n_para_error(ic["e"] / 2, 0.90, S=18, n_actual=16)["adicionales"] == 43
    assert m.ensayo(1000, "I", 0.01, 100, S=923, xbar=1100).decision == NO_RECHAZA
    ic = m.intervalo(1100, 100, 0.90, S=923)
    assert ic["A"] == ap(946.74) and ic["B"] == ap(1253.26)
    assert m.n_para_error(ic["e"] / 2, 0.90, S=923)["n"] == 395
    assert m.ensayo(250, "III", 0.01, 20, S=15, xbar=280).decision == RECHAZA
    ic = m.intervalo(280, 20, 0.99, S=15)
    assert ic["A"] == ap(270.40) and ic["B"] == ap(289.60)
    assert m.n_para_error(0.7 * ic["e"], 0.99, S=15)["n"] == 37


def test_I_33_a_37():
    x, S = media_desvio_agrupados([9.65, 9.95, 10.25, 10.55, 10.85, 11.15], [4, 10, 35, 12, 8, 6])
    assert m.ensayo(10.25, "I", 0.05, 75, sigma=0.65, xbar=x).decision == NO_RECHAZA
    assert m.ensayo(10.25, "I", 0.05, 75, S=S, xbar=x).decision == RECHAZA
    assert m.alfa_posteriori(45, 47, 36, sigma=8, N=1200)["alfa*"] == ap(0.0639)
    ic = m.intervalo(47, 36, 0.90, sigma=8, N=1200)
    assert ic["A"] == ap(44.84) and ic["B"] == ap(49.16)
    assert ic["A_total"] == ap(53808.01) and ic["B_total"] == ap(58991.99)
    r = m.ensayo(360, "III", 0.05, 80, sigma=50)
    assert r["xc1 (LIC)"] == ap(349.04) and r["xc2 (LSC)"] == ap(370.96)
    assert m.beta(360, "III", 0.05, 20, 50, 360 * 1.08)["beta"] == ap(0.2690)
    r = m.ensayo(1, "I", 0.10, 9, S=0.15, xbar=1.1, N=1400)
    assert r["xc"] == ap(1.07, 3e-3) and r.decision == RECHAZA
    ic = m.intervalo(1.1, 9, 0.95, S=0.15, N=1400)
    assert ic["A"] == ap(0.985) and ic["B"] == ap(1.215)
    r = m.ensayo(5, "III", 0.05, 5, sigma=0.5)
    assert r["xc1 (LIC)"] == ap(4.56) and r["xc2 (LSC)"] == ap(5.44)
    assert m.beta(5, "III", 0.05, 5, 0.5, 5.25)["potencia"] == ap(0.2009)


# ---------------- Tema II ----------------
def test_II_1_2_3():
    x, S, n = m.describir([3.01, 3.05, 2.99, 2.99, 3.00, 3.02, 2.98, 2.99, 2.97, 3.02, 3.01, 2.97])
    r = v.intervalo(n, S, 0.95, sobre="varianza")
    assert r["A"] == ap(0.00027, 0.02) and r["B"] == ap(0.00158, 0.01)
    x, S, n = m.describir([25.4, 25.1, 24.9, 25.2, 25.0])
    r = v.intervalo(n, S, 0.90, sobre="varianza")
    assert r["A"] == ap(0.0155, 0.01) and r["B"] == ap(0.2083)
    r = v.intervalo(30, 200, 0.95)
    assert r["A'"] == ap(159.28) and r["B'"] == ap(268.87)


def test_II_4_6_7():
    r = v.intervalo(15, 120, 0.90)
    assert r["A'"] == ap(92.25) and r["B'"] == ap(175.17)
    assert v.n_relacion(r["B'"] / r["A'"] * 0.7, 0.90)["n"] == 69
    r = v.intervalo(20, 15, 0.95)
    assert r["A'"] == ap(11.40) and r["B'"] == ap(21.91)
    assert v.n_relacion(1.5, 0.95)["n"] == 49
    r = v.intervalo(20, 210, 0.95)
    assert r["A'"] == ap(159.70) and r["B'"] == ap(306.73)
    assert v.n_relacion(r["B'"] / r["A'"] * 0.7, 0.95, n_actual=20)["adicionales"] == 70


def test_II_8_9_10_11():
    x, S, n = m.describir([12.6, 11.9, 12.3, 12.8, 11.8, 11.7, 12.4, 12.1, 12.3, 12.0, 12.5, 12.9])
    r = v.intervalo(n, S, 0.90, sobre="varianza")
    assert r["A"] == ap(0.0834) and r["B"] == ap(0.3591)
    e = v.ensayo(0.09 ** 0.5, "I", 0.05, n, S=S, sigma1=0.11 ** 0.5)
    assert e.decision == NO_RECHAZA and e["potencia"] == ap(0.1375)
    e = v.ensayo(15, "I", 0.05, 10, S=18.2, sigma1=16)
    assert e["beta"] == ap(0.9054)
    r = v.intervalo(10, 18.2, 0.95)
    assert r["A'"] == ap(12.51) and r["B'"] == ap(33.23)
    assert v.ensayo(15, "II", 0.05, 20, S=12.5).decision == NO_RECHAZA
    assert v.intervalo(20, 12.5, 0.95, unilateral="superior")["B"] == ap(17.14)
    assert v.ensayo(20, "I", 0.10, 20, S=25).decision == RECHAZA
    r = v.intervalo(20, 25, 0.80)
    assert r["A'"] == ap(20.89) and r["B'"] == ap(31.93)


def test_II_13():
    x, S, n = m.describir([1.55, 1.50, 1.54, 1.57, 1.51, 1.52, 1.53, 1.52, 1.56])
    e = v.ensayo(0.015, "I", 0.05, n, S=S)
    assert e["Sc"] == ap(0.0209) and e.decision == RECHAZA
    em = m.ensayo(1.5, "I", 0.05, n, S=S, xbar=x)
    assert em["xc"] == ap(1.515, 3e-3) and em.decision == RECHAZA
    im = m.intervalo(x, n, 0.95, S=S)
    assert im["A"] == ap(1.51, 5e-3) and im["B"] == ap(1.55, 5e-3)
    r = v.intervalo(n, S, 0.95)
    assert r["A'"] == ap(0.0158) and r["B'"] == ap(0.0450, 3e-3)
    assert v.n_relacion(r["B'"] / r["A'"] * 0.4, 0.95)["n"] == 485


# ---------------- Tema III ----------------
def test_III_2_3a_4_5_6():
    r = b.intervalo(3, 25, 0.95)
    assert r["A"] == ap(0.0254, 5e-3) and r["B"] == ap(0.3122)
    r = b.intervalo(1, 10, 0.90)
    assert r["A"] == ap(0.0051, 0.02) and r["B"] == ap(0.3942)
    r = b.intervalo(60, 600, 0.95)
    assert r["A"] == ap(0.0771, 3e-3) and r["B"] == ap(0.1269, 3e-3)
    r = b.intervalo(198, 1000, 0.95)
    assert r["A"] == ap(0.1737) and r["B"] == ap(0.2241)
    r = b.intervalo(9, 30, 0.95)
    assert r["A"] == ap(0.1473) and r["B"] == ap(0.4940)


def test_III_7_9_19_25():
    assert b.ensayo(0.07, "I", 0.10, 1000, r=85).decision == RECHAZA
    e = b.ensayo(0.60, "I", 0.10, 500, r=325, p1=0.66)
    assert e.decision == RECHAZA and e["beta"] == ap(0.0724)
    assert b.ensayo(0.60, "I", 0.10, 500, p1=0.68)["potencia"] == ap(0.9922)
    e = b.ensayo(1 / 37, "I", 0.05, 1000, r=42, p1=0.05)
    assert e.decision == RECHAZA and e["potencia"] == ap(0.9789)
    assert b.ensayo(0.05, "II", 0.05, 160, r=2).decision == RECHAZA


def test_III_10_11_13_15():
    assert b.ensayo(0.05, "I", 0.20, 638, p1=0.06)["potencia"] == ap(0.6080)
    rn = b.n_normal(0.05, 0.07, 0.20, 0.10)
    assert (rn["n"], rn["rc"]) == (652, 38)
    assert b.ensayo(0.05, "I", 0.20, 652, p1=0.06)["potencia"] == ap(0.5966)
    assert b.ensayo(0.05, "I", 0.20, 638, r=round(0.052 * 638)).decision == NO_RECHAZA
    e = b.ensayo(0.12, "I", 0.05, 50, p1=0.14)
    assert e["rc"] == 11 and e["beta"] == ap(0.9176)
    assert b.n_normal(0.12, 0.14, 0.05, 0.5)["n"] == 715
    assert resolver_p(lambda p: Fb(8, 100, p), 0.15) == ap(0.1183)
    e = b.ensayo(0.70, "I", 0.05, 30, r=25)
    assert e["rc"] == 26 and e.decision == NO_RECHAZA
    assert b.alfa_posteriori(0.70, 30, 25, "I")["alfa*"] == ap(0.0766)
    assert b.ensayo(0.70, "I", 0.05, 100)["rc"] == 78
    r = b.intervalo(25, 30, 0.95)
    assert r["A"] == ap(0.6527) and r["B"] == ap(0.9436)


def test_III_14_16_17_18_26_normal():
    assert b.ensayo(0.14, "II", 0.01, 1043, p1=0.12)["beta"] == ap(0.6680)
    rn = b.n_normal(0.14, 0.10, 0.01, 0.05)
    assert (rn["n"], rn["rc"]) == (1058, 121)
    assert b.ensayo(0.14, "II", 0.01, 1058, p1=0.12)["beta"] == ap(0.6942)
    assert b.ensayo(0.12, "I", 0.01, 1675, p1=0.14)["potencia"] == ap(0.5527)
    rn = b.n_normal(0.12, 0.15, 0.01, 0.10)
    # La guía da CR: r ≥ 229 (coincide) pero calcula la potencia 0,5443 con rc = 228 (errata de la guía).
    assert (rn["n"], rn["rc"]) == (1637, 229)
    assert Gb(228, 1637, 0.14) == ap(0.5443)
    rn = b.n_normal(0.12, 0.14, 0.01, 0.10)
    assert (rn["n"], rn["rc"]) == (3604, 479)
    rn = b.n_normal(0.041, 0.025, 0.10, 0.5)
    assert (rn["n"], rn["rc"]) == (253, 5)
    rn = b.n_normal(0.06, 0.04, 0.01, 0.10)
    assert (rn["n"], rn["rc"]) == (1615, 74)
    assert b.ensayo(0.06, "II", 0.01, 1585, p1=0.05)["potencia"] == ap(0.2569)
    assert b.ensayo(0.06, "II", 0.01, 1615, p1=0.05)["potencia"] == ap(0.2403)
    rn = b.n_normal(0.01, 0.02, 0.01, 0.05)
    assert (rn["n"], rn["rc"]) == (2133, 34)


def test_III_16c_plan_exacto():
    r = b.plan_exacto(0.12, 0.14, 0.01, 0.10)
    assert (r["n"], r["rc"]) == (3667, 487)


def test_III_21_23_24():
    n = next(n for n in range(1, 500) if Fb(1, n + 1, 0.01) <= 0.95)
    assert n == 35 and Fb(1, n, 0.11) == ap(0.0902)
    assert Gb(5, 80, 0.055) == ap(0.4510)
    assert Fb(2, 40, 0.05) == ap(0.6767) and Fb(2, 40, 0.0625) == ap(0.5397)


# ---------------- Tema IV ----------------
def test_IV_1():
    a = cv.intervalo(3.6, 13, 5.4, 25, 0.90, sobre="varianza")
    assert a["A"] == ap(0.2035) and a["B"] == ap(1.1136)
    assert cv.n_relacion(a["B"] / a["A"] / 2, 0.90, sobre="varianza")["n"] == 45
    c = cv.intervalo(3.6, 13, 5.4, 25, 0.90)
    assert c["A'"] == ap(0.4511) and c["B'"] == ap(1.0553)
    assert cv.n_relacion(c["B'"] / c["A'"] / 2, 0.90)["n"] == 444


def test_IV_2e():
    d = cv.intervalo(0.06, 13, 0.084, 21, 0.90)
    assert cv.n_relacion(d["B'"] / d["A'"] / 2, 0.90)["n"] == 318


# ---------------- Tema V ----------------
def test_V_1():
    V = [6, 4, 5, 5, 6, 5, 5, 6, 4, 6, 7, 4]
    N = [2, 1, 2, 2, 1, 0, 3, 2, 1, 0, 1, 3]
    r = cm.comparar(*desc(V), *desc(N), "I", 0.01, conf=0.90)
    assert r["metodo"] == "amalgamado" and r["dc"] == ap(1.0064) and r.decision == RECHAZA
    assert r["A"] == ap(3.06) and r["B"] == ap(4.44)
    e = (r["B"] - r["A"]) / 2
    assert cm.n_para_error(e / 2, 0.90, S1=desc(V)[1], S2=desc(N)[1], n1=12, n2=12)["n"] == 45


def test_V_2_5_7():
    A = [1.5, 2.5, 3.5, 2.0, 3.0, 3.5]
    B = [2.5, 2.0, 4.5, 4.0, 3.5, 4.0]
    assert cm.comparar(*desc(B), *desc(A), "I", 0.05).decision == NO_RECHAZA
    r = cm.comparar(26.2, 2.8, 15, 25, 3.4, 15, "I", 0.05)
    assert r.decision == NO_RECHAZA and r["minimo_garantizado"] == ap(-0.73, 1e-2)
    assert cm.comparar(17.1, 1.43, 10, 15.2, 1.63, 10, "I", 0.05, h=1.10).decision == NO_RECHAZA


def test_V_3():
    r = cm.comparar(1470, 132, 4, 1208, 354, 16, "I", 0.05, conf=0.90)
    assert r["metodo"] == "welch" and r["nu"] == 14 and r["dc"] == ap(194.4494) and r.decision == RECHAZA
    assert r["A"] == ap(67.55) and r["B"] == ap(456.45)
    e = (r["B"] - r["A"]) / 2
    assert cm.n_para_error(e / 2, 0.90, S1=132, S2=354, metodo="welch")["n"] == 43
    assert cm.h_minimo(1470, 132, 4, 1208, 354, 16)["h"] == ap(1.0506)


def test_V_6():
    # La tabla del PDF está desalineada: la solución de la guía (x̄A = 1,53, x̄B = 1,93) usa las frecuencias así.
    xa, sa = media_desvio_agrupados([1.25 + 0.1 * i for i in range(7)], [8, 12, 14, 26, 19, 8, 3])
    xb, sb = media_desvio_agrupados([1.65 + 0.1 * i for i in range(7)], [8, 13, 14, 30, 10, 9, 6])
    assert xa == ap(1.53) and sa == ap(0.153022) and xb == ap(1.93) and sb == ap(0.162287)
    r = cm.comparar(xb, sb, 90, xa, sa, 90, "I", 0.05, delta0=0.1)
    assert r["metodo"] == "amalgamado" and r["dc"] == ap(0.1389) and r.decision == RECHAZA
    assert r["minimo_garantizado"] == ap(0.361124)
    r = cm.comparar(xb, sb, 90, xa, sa, 90, "I", 0.05, h=1.24)
    assert r["dc"] == ap(0.0438) and r["d"] == ap(0.0328) and r.decision == NO_RECHAZA
    assert cm.h_minimo(xb, sb, 90, xa, sa, 90)["h"] == ap(1.2329)


def test_V_9_10_11():
    J = [3.2, 2.8, 2.4, 3.6, 2.7]
    Vv = [2.5, 2.2, 3.7, 2.1, 2.9]
    r = cm.comparar(*desc(J), *desc(Vv), "I", 0.10, conf=0.80)
    assert r.decision == NO_RECHAZA and r["A"] == ap(-0.2397) and r["B"] == ap(0.7598)
    assert cm.comparar(642, 73, 4, 570, 45, 12, "I", 0.05, delta0=50).decision == NO_RECHAZA
    assert cm.comparar(642, 73, 4, 570, 45, 12, "I", 0.05, h=1.10).decision == NO_RECHAZA
    assert m.alfa_posteriori(580, 642, 4, S=73)["alfa*"] == ap(0.094, 5e-3)
    assert cm.comparar(20, 2.5, 5, 19.5, 3, 5, "I", 0.10, delta0=0.2).decision == NO_RECHAZA
    assert m.ensayo(19.5, "I", 0.10, 5, S=2.5, xbar=20).decision == NO_RECHAZA


def test_V_13_14_15_16_18():
    P = [164.65, 178.6, 188.2, 200.6, 188.5, 145.6, 130.25, 199.95, 160.9, 155.1, 131.15, 174.15, 129.75, 156.4]
    C = [165.2, 179.2, 189.2, 201.3, 189.2, 145.2, 131.15, 199.2, 161.2, 155.2, 133.15, 174.2, 130.1, 158.3]
    assert cm.apareadas(C, P, "I", 0.01).decision == RECHAZA
    assert cm.apareadas([14, 7, 21, 14, 23, 9, 14, 12], [12, 7, 18, 15, 20, 8, 13, 13], "I", 0.05).decision == NO_RECHAZA
    assert cm.comparar(6.3, 3.5, 10, 5.2, 3.1, 12, "I", 0.01).decision == NO_RECHAZA
    sin = [69.3, 75.4, 71.3, 69.5, 72.8, 73.7, 72.3, 70.4, 71.9, 69.7]
    con = [75.3, 76.7, 70.8, 72.7, 69.1]
    assert cm.comparar(*desc(con), *desc(sin), "I", 0.05).decision == NO_RECHAZA
    ca = [-0.01653, -0.15279, -1.12040, -0.89723, -0.25473, -0.07298]
    sa = [-0.01542, -0.08274, -0.77950, -0.59815, -0.18869, -0.06635]
    assert cm.apareadas(sa, ca, "I", 0.01).decision == NO_RECHAZA


def test_V_17_intervalo():
    a = [38, 32, 41, 35, 42, 32, 45, 37]
    p = [30, 32, 34, 37, 35, 26, 38, 32]
    r = cm.apareadas(a, p, "I", 0.05, delta0=2, conf=0.90)
    assert r["dc"] == ap(4.4741) and r.decision == RECHAZA
    assert r["A"] == ap(2.27, 5e-3) and r["B"] == ap(7.23, 5e-3)


def test_V_19():
    T = [[2.41, 3.16, 6.39, 8.27, 5.04, 4.91], [3.28, 3.95, 2.76, 2.56, 3.57, 5.69],
         [12.24, 11.22, 12.60, 9.00, 12.90, 16.50], [3.20, 4.52, 2.26, 2.26, 3.26, 3.26],
         [9.40, 6.40, 7.40, 9.90, 7.30, 8.00], [5.48, 5.91, 4.05, 5.74, 6.32, 5.21],
         [6.77, 7.36, 6.38, 7.13, 7.18, 5.70]]
    for k in range(3):  # 4 ºC, −20 ºC y −70 ºC, "a la luz de los datos"
        si, co = [f[2 * k] for f in T], [f[2 * k + 1] for f in T]
        caso = "I" if st.mean(c - s for c, s in zip(co, si)) > 0 else "II"
        assert cm.apareadas(co, si, caso, 0.05).decision == NO_RECHAZA


def test_V_20b_21():
    assert cm.h_minimo(9.97, 0.366, 655, 9.83, 0.3342, 599)["porcentaje"] == ap(1.09, 5e-3)
    A = [16.03, 16.01, 16.04, 15.96, 16.05, 15.98, 16.05, 16.02, 16.02, 15.99]
    B = [16.02, 16.03, 15.97, 16.04, 15.96, 16.02, 16.01, 16.01, 15.99, 16.00]
    r = cm.comparar(*desc(A), *desc(B), "I", 0.05)
    assert r["metodo"] == "amalgamado" and r["dc"] == ap(0.0217) and r.decision == NO_RECHAZA


# ---------------- Tema VI ----------------
def test_VI_3_a_9_contingencia():
    assert chi2.contingencia([[20, 230], [75, 425]], 0.01).decision == RECHAZA
    assert chi2.contingencia([[10, 176, 14], [16, 178, 6], [17, 174, 9], [8, 173, 19]]).decision == RECHAZA
    assert chi2.contingencia([[21, 279], [12, 288], [14, 286], [11, 289]]).decision == NO_RECHAZA
    assert chi2.contingencia([[450, 45, 5], [680, 80, 40], [320, 40, 40]], 0.01).decision == RECHAZA
    assert chi2.contingencia([[90, 460], [90, 360], [75, 405], [45, 275]]).decision == NO_RECHAZA
    assert chi2.contingencia([[36, 20, 28, 33, 16], [44, 30, 12, 17, 24]]).decision == RECHAZA
    r = chi2.contingencia([[32, 45, 23, 28], [14, 51, 15, 14], [14, 14, 12, 8]], 0.10)
    assert r["critico"] == ap(10.6446) and r.decision == RECHAZA


def test_VI_11_12():
    assert chi2.bondad_ajuste([42, 520, 438], [1 / 37, 18 / 37, 18 / 37]).decision == RECHAZA
    assert chi2.bondad_ajuste([16, 22, 24, 18], [0.25] * 4).decision == NO_RECHAZA


def test_VI_14_normal_apunte():
    # Apunte (Contrastes Chi-Cuadrado, pp. 101-104): se agregan las clases "≤ 20" y "> 90" con Fo = 0;
    # la de la izquierda queda como clase propia (Fe = 8,46 ≥ 5), así k = 7 y ν = 6.
    lim, fo = [30, 40, 50, 60, 70, 80], [6, 90, 232, 192, 66, 12, 2]
    a = chi2.ajuste_continuo(lim, fo, "normal", params={"mu": 45, "sigma": 11.4}, extremos=[20, 90])
    assert a["k"] == 7 and a["nu"] == 6 and a["chi2"] == ap(96.131, 3e-3) and a.decision == RECHAZA
    bb = chi2.ajuste_continuo(lim, fo, "normal", marcas=[25, 35, 45, 55, 65, 75, 85])
    assert bb["nu"] == 3 and bb["chi2"] == ap(9.5963, 3e-3) and bb.decision == RECHAZA


def test_VI_15_gumbel_weibull():
    lim, fo = [15, 30, 45, 60, 75, 90], [8, 40, 30, 25, 18, 15, 7]
    mk = [7.5, 22.5, 37.5, 52.5, 67.5, 82.5, 97.5]
    assert chi2.ajuste_continuo(lim, fo, "gumbel_min", 0.01, marcas=mk).decision == RECHAZA
    gmax = chi2.ajuste_continuo(lim, fo, "gumbel_max", 0.01, marcas=mk)
    wei = chi2.ajuste_continuo(lim, fo, "weibull", 0.01, marcas=mk)
    assert gmax.decision == NO_RECHAZA and wei.decision == NO_RECHAZA
    assert wei["chi2"] < gmax["chi2"]  # Weibull ajusta mejor


def test_VI_16_17_18_19():
    assert chi2.ajuste_poisson(list(range(11)), [26, 62, 120, 145, 131, 101, 61, 27, 9, 1, 1]).decision == NO_RECHAZA
    r = chi2.ajuste_continuo([100, 200, 300, 400, 500, 600], [18, 34, 28, 12, 4, 2, 2], "lognormal",
                             marcas=[50, 150, 250, 350, 450, 550, 1000])
    assert r["nu"] == 3 and r["chi2"] == ap(3.2192, 3e-3) and r.decision == NO_RECHAZA
    lim = [500, 600, 700, 800, 1000, 1200, 1500, 2000, 3000]
    fo = [59, 34, 26, 20, 21, 15, 11, 10, 12, 6]
    mk = [450, 550, 650, 750, 900, 1100, 1350, 1750, 2500, 4000]
    assert chi2.ajuste_continuo(lim, fo, "pareto", marcas=mk, theta=400).decision == NO_RECHAZA
    lim = [40, 80, 120, 160, 200, 240, 280]
    fo = [38, 105, 120, 96, 80, 43, 15, 3]
    assert chi2.ajuste_continuo(lim, fo, "weibull", marcas=[20 + 40 * i for i in range(8)]).decision == NO_RECHAZA


def test_VI_20():
    lim = [12, 14, 16, 18, 20, 22, 24, 26]
    fo = [2, 6, 13, 18, 30, 22, 16, 5, 1]
    mk = [11 + 2 * i for i in range(9)]
    xa, sa = media_desvio_agrupados(mk, fo)
    mkb = [13 + 2 * i for i in range(8)]
    fb = [8, 18, 32, 57, 39, 26, 13, 10]
    xb, sb = media_desvio_agrupados(mkb, fb)
    assert xa == ap(19.0531) and sa == ap(3.2892) and xb == ap(19.7685) and sb == ap(3.3479)
    r = cm.comparar(xb, sb, 203, xa, sa, 113, "I", 0.05)
    assert r["metodo"] == "amalgamado" and r["dc"] == ap(0.6442) and r.decision == RECHAZA
    bb = chi2.ajuste_continuo(lim, fo, "normal", params={"mu": 20, "sigma": 2.5}, extremos=[10, 28])
    assert bb["nu"] == 5 and bb["chi2"] == ap(39.1307, 3e-3) and bb.decision == RECHAZA
    c = chi2.ajuste_continuo(lim, fo, "normal", marcas=mk)
    assert c["nu"] == 4 and c["chi2"] == ap(2.1333, 3e-3) and c.decision == NO_RECHAZA
    ic = b.intervalo(8, 203, 0.95)
    assert ic["A"] == ap(0.0171, 5e-3) and ic["B"] == ap(0.0762)


# ---------------- Tema VII ----------------
def test_VII_1_3_4():
    s = rg.Simple([3.0402, 2.9819, 3.0934, 3.8050, 5.4230], [8.014, 7.891, 8.207, 8.310, 8.450])
    a = s.ajuste()
    i = s.intervalo_y(5.401, 0.90, prediccion=True)
    assert i["y0"] == ap(8.488544) and a["r"] == ap(0.8372) and a.decision.startswith(RECHAZA)
    assert i["A"] == ap(8.028998) and i["B"] == ap(8.94809)
    s = rg.Simple([2] * 5 + [3] * 5 + [4] * 5, [5, 8, 8, 7, 9, 7, 9, 8, 9, 10, 10, 11, 10, 12, 9])
    assert s.b0 == ap(4.3) and s.b1 == ap(1.5) and s.r == ap(0.7285)
    f = [18.4, 29.7, -12.3, 10.8, 23.6, -16.2, 5.8, 7.2, 7.7, -8.8]
    bo = [12.9, 9.1, -13.1, 20.1, 7.7, -11.4, 0.1, 10.8, 15.6, -17.4]
    s = rg.Simple(bo, f)
    ic = s.ic_b1(0.95)
    assert s.b0 == ap(3.5504) and s.b1 == ap(0.8836) and ic["A"] == ap(0.2712) and ic["B"] == ap(1.4960)


def test_VII_5b_prediccion_individual():
    s = rg.Simple(n=10, sx=97, sy=21.16, sxx=1169, syy=48.68, sxy=180.9326)
    assert s.intervalo_y(5, 0.90, prediccion=True, unilateral="inferior")["A"] == ap(1.9981314)


def test_VII_7():
    x = [6, 13, 27, 15, 9, 11, 21, 14, 12]
    y = [49, 93, 159, 115, 66, 90, 139, 98, 88]
    s = rg.Simple(x, y)
    i = s.intervalo_y(17, 0.90)
    assert s.b0 == ap(24.7125) and s.b1 == ap(5.2702) and i["A"] == ap(109.39) and i["B"] == ap(119.23)
    assert rg.por_origen(x, y)["b1"] == ap(6.7470)
    d = rg.Simple(x, y, transformacion="doble_log")
    i = d.intervalo_y(17, 0.90)
    assert d.b0 == ap(2.4851) and d.b1 == ap(0.8026) and math.exp(d.b0) == ap(12.0026)
    assert i["A"] == ap(111.59) and i["B"] == ap(121.88)


def test_VII_8():
    ven = [526, 421, 581, 630, 412, 560, 434, 443, 590, 570, 346, 672]
    an = [6, 3, 6, 9, 3, 9, 6, 3, 9, 6, 3, 9]
    s = rg.Simple(an, ven)
    a = s.ajuste()
    assert s.b0 == ap(307.92) and s.b1 == ap(34.58) and s.r == ap(0.8738) and a["r2"] == ap(0.7636)
    ro = s.ic_rho(0.90)
    assert ro["A"] == ap(0.6645) and ro["B"] == ap(0.9561)
    assert ro["rho2_A"] == ap(0.4415) and ro["rho2_B"] == ap(0.914)
    assert s.ensayo_b1(20, "I").decision == RECHAZA
    ib = s.ic_b1(0.90)
    assert ib["A"] == ap(23.55) and ib["B"] == ap(45.62)
    f = s.intervalo_y(6, 0.90)
    assert f["A"] == ap(488.40) and f["B"] == ap(542.44)
    g = s.intervalo_y(6, 0.90, prediccion=True)
    assert g["A"] == ap(418) and g["B"] == ap(613)
    assert rg.por_origen(an, ven)["b1"] == ap(78.5714)


def test_VII_9_10_11():
    t = [6.5, 6.0, 6.5, 7.5, 8.5, 9.5, 10.0, 9.0]
    lic = [2165, 2984, 2780, 1940, 1750, 1535, 962, 1310]
    s = rg.Simple(t, lic)
    g = s.intervalo_y(8.5, 0.95, prediccion=True)
    assert s.b0 == ap(5344.2197) and s.b1 == ap(-430.3584) and s.r == ap(-0.9401)
    assert g["A"] == ap(1014, 3e-3) and g["B"] == ap(2358, 3e-3)
    s = rg.Simple(t, lic, transformacion="log_lineal")
    g = s.intervalo_y(8.5, 0.95, prediccion=True)
    assert s.b0 == ap(9.3623) and s.b1 == ap(-0.2341) and math.exp(s.b1) == ap(0.7913)
    assert g["A"] == ap(1108, 3e-3) and g["B"] == ap(2285, 3e-3)
    c = [23000, 15588, 12994, 10071, 7820, 6940, 5859, 5063, 5002, 3085, 3075, 2719, 2620, 805]
    p = [81807, 46210, 62641, 57305, 39287, 41464, 60726, 20324, 34318, 17278, 11653, 16055, 8921, 2016]
    s = rg.Simple(p, c)
    ro = s.ic_rho(0.95)
    assert s.r == ap(0.8567) and ro["A"] == ap(0.5978) and ro["B"] == ap(0.9538)
    assert s.ajuste().decision.startswith(RECHAZA)
    d = rg.Simple(p, c, transformacion="doble_log")
    assert d.r == ap(0.9297) and d.b0 == ap(0.3926) and math.exp(d.b0) == ap(1.4808) and d.b1 == ap(0.8087)
    d = rg.Simple([110, 568, 245, 324, 76], [0.70, 2.41, 1.19, 1.53, 0.53], transformacion="doble_log")
    assert d.b0 == ap(-3.8635) and d.b1 == ap(0.743) and math.exp(d.b0) == ap(0.0210) and d.r == ap(0.9987)


def test_VII_12():
    s = rg.Simple([6, 9, 10, 12, 14, 15, 18, 22, 26, 28, 33, 35], [70, 68, 66, 55, 52, 50, 48, 44, 40, 37, 35, 30])
    a = s.ajuste()
    assert s.r == ap(-0.9624) and a["r2"] == ap(0.9261) and s.Sb1 == ap(0.1179)
    ro = s.ic_rho(0.95)
    assert ro["rho2_A"] == ap(0.7528) and ro["rho2_B"] == ap(0.9795)
    e = s.ensayo_b1(-1, "II")
    assert e["b1c"] == ap(-1.2136) and e.decision == RECHAZA
    ib = s.ic_b1(0.95)
    assert ib["A"] == ap(-1.5824) and ib["B"] == ap(-1.0572)
    f = s.intervalo_y(10, 0.95)
    assert f["A"] == ap(58.0671) and f["B"] == ap(64.8554)
    g = s.intervalo_y(10, 0.95, prediccion=True)
    assert g["A"] == ap(52.3667) and g["B"] == ap(70.5557)


def test_VII_13_r2():
    x = [8, 15, 16.5, 20, 20, 27.5, 30, 30, 35, 38, 40, 45, 50, 50, 55, 55, 59, 65]
    y = [22.8, 27.2, 23.7, 17.1, 21.5, 18.6, 16.1, 20.4, 13.4, 18.5, 12.4, 13.2, 11.4, 10.3, 14.1, 9.7, 12, 6.8]
    s = rg.Simple(x, y)
    ro = s.ic_rho(0.95)
    assert s.r == ap(-0.8964) and s.r ** 2 == ap(0.8035)
    assert ro["rho2_A"] == ap(0.5455) and ro["rho2_B"] == ap(0.9237)


# ---------------- Tema VIII ----------------
def test_VIII_2():
    X1 = [24.81, 15.71, 14.58, 34.04, 27.09, 49.70, 20.37, 25.75, 36.09, 28.05]
    X2 = [46, 35, 135, 11, 57, 14, 12, 96, 32, 45]
    Y = [43.127, 16.653, 92.322, 38.084, 61.939, 92.376, 24.373, 74.029, 70.772, 68.749]
    r = rg.multiple([X1, X2], Y)
    assert r["b"][0] == ap(-40.2208) and r["b"][1] == ap(2.3931) and r["b"][2] == ap(0.6702)
    assert r["R2"] == ap(0.9073)
    # Errata de la guía: informa R²aj = 0,8957, que sale con (n−1)/(n−k). El apunte (p. 119) usa
    # (n−1)/(n−p), como la propia tabla del VIII-1: R²aj = 0,8808.
    assert r["R2aj"] == ap(0.8808)
    assert r["parciales"]["x1"] == ap(0.8877) and r["parciales"]["x2"] == ap(0.8738)


def test_VIII_3():
    X = [[165, 175, 180, 200, 195, 183], [64, 68, 68, 72, 70, 68], [25, 40, 30, 42, 28, 45]]
    Y = [15, 25, 17, 30, 25, 32]
    r = rg.multiple(X, Y)
    assert r["b"] == [ap(40.4622), ap(0.647), ap(-2.3392), ap(0.7138)]
    from estad.core import F
    assert r["F"] < F(0.95, 3, 2)  # el modelo completo no es adecuado en forma global
    tab = {t["modelo"]: t for t in r["tabla"]}
    assert tab["x1+x3"]["R2aj"] > tab["x1+x2+x3"]["R2aj"] - 0.03 and tab["x1+x3"]["Cp/p"] < 5
    s = rg.Simple(X[2], Y)
    assert s.b0 == ap(-0.6408) and s.b1 == ap(0.7040)


def test_VIII_5_6_7():
    r = rg.multiple([[5, 5, 5, 5.26, 5.26, 5.26, 5.51, 5.51, 5.51], [3, 4.23, 5.57] * 3],
                    [64.36, 61.92, 60.68, 63.76, 63.5, 62.64, 69.04, 63.88, 64.75])
    assert r["b"] == [ap(32.1281), ap(6.9785), ap(-1.1660)]
    Y = [240, 236, 290, 274, 301, 316, 300, 296, 267, 276, 288, 261]
    X = [[25, 31, 45, 60, 65, 72, 80, 84, 75, 60, 50, 38], [24, 21, 24, 25, 25, 26, 25, 25, 24, 25, 25, 23],
         [91, 90, 88, 87, 91, 94, 87, 86, 88, 91, 90, 89], [100, 95, 110, 88, 94, 99, 97, 96, 110, 105, 100, 98]]
    r = rg.multiple(X, Y)
    descartados = {t["modelo"] for t in r["tabla"] if t["Cp/p"] >= 5}
    assert descartados == {"x3", "x4", "x3+x4"}
    s = rg.Simple(X[1], Y)
    assert s.b0 == ap(-90.1607) and s.b1 == ap(15.1607)
    D7 = [[6.9, 38.4, 6.1, 220, 235], [14.4, 40.3, 4.8, 231, 307], [7.4, 40, 6.1, 217, 212], [8.5, 31.8, 0.2, 316, 365],
          [8, 40.8, 3.5, 210, 218], [2.8, 41.3, 1.8, 267, 235], [5, 38.1, 1.2, 274, 285], [12.2, 50.8, 8.6, 190, 205],
          [10, 32.2, 5.2, 236, 267], [15.2, 38.4, 6.1, 220, 300], [26.8, 40.3, 4.8, 213, 367], [14, 32.2, 2.4, 284, 351],
          [14.7, 31.8, 0.2, 316, 379], [6.4, 41.3, 1.8, 267, 275], [17.6, 38.1, 1.2, 274, 365], [22.3, 50.8, 8.6, 190, 275],
          [24.8, 32.2, 5.2, 236, 360], [26, 38.4, 6.1, 220, 365], [34.9, 40.3, 4.8, 231, 395], [18.2, 40, 6.1, 217, 272]]
    y = [f[0] for f in D7]
    r = rg.multiple([[f[3] for f in D7], [f[4] for f in D7]], y)
    assert r["b"] == [ap(15.9557), ap(-0.1827), ap(0.1424)]


def test_VIII_4_candidatos():
    filas = """947 18.69 15.65 45.01 58.21|1407 19.43 23.51 39.69 46.31|1452 19.24 24.23 43.16 46.63|1553 22.64 22.20 35.76 45.85
    |989 16.54 23.56 41.20 55.14|1162 21.44 23.65 35.56 54.24|1466 19.53 24.45 40.18 47.20|1656 23.97 19.39 44.11 43.82
    |1254 21.45 23.84 35.41 51.01|1336 20.34 26.50 34.21 49.06|1097 17.03 23.46 32.45 53.23|1266 21.03 26.99 38.19 51.78
    |1401 20.49 19.87 41.35 46.69|1223 20.45 23.03 43.59 53.57|1216 18.81 22.62 42.20 52.98|1334 18.28 21.87 41.50 47.44
    |1155 21.41 20.47 41.20 54.68|1453 25.11 22.59 37.02 48.74|1278 21.04 26.27 38.66 53.22|1153 17.99 28.22 44.18 53.37
    |1225 18.73 29.39 34.77 51.06|1237 18.49 26.58 37.55 50.66|1327 22.08 24.88 37.07 50.72|1229 14.28 26.27 35.80 48.24
    |1205 17.74 23.61 37.36 49.92|1221 20.54 26.58 35.40 53.58|1138 18.25 13.77 51.32 51.38|1295 19.09 25.62 39.54 50.13
    |1391 21.25 20.63 40.72 48.67|1372 21.62 22.71 36.22 48.19"""
    M = [list(map(float, f.split())) for f in filas.split("|")]
    r = rg.multiple([[f[i] for f in M] for i in range(1, 5)], [f[0] for f in M])
    quedan = {t["modelo"] for t in r["tabla"] if t["Cp/p"] < 5}
    assert quedan == {"x1+x2+x3+x4", "x1+x2+x4", "x1+x4", "x1+x3+x4"}
