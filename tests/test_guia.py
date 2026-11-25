"""Cada test reproduce un ejercicio de la Guía de Problemas 2026 y compara con la respuesta publicada."""
import pytest

from estad import bernoulli as b
from estad import chi2, comp_medias as cm, comp_varianzas as cv, media as m, regresion as rg, varianza as v
from estad.core import NO_RECHAZA, RECHAZA

ap = lambda x, rel=2e-3: pytest.approx(x, rel=rel, abs=6e-4)


# ---------------- Tema I ----------------
def test_I_1():
    r = m.intervalo(246, 10, 0.90, sigma=15)
    assert r["A"] == ap(238.19) and r["B"] == ap(253.81)
    assert m.n_para_error(5, 0.90, sigma=15, n_actual=10)["adicionales"] == 15


def test_I_4():
    x, S, n = m.describir([15.4, 18.5, 16.3, 19.2])
    assert m.n_para_error(1, 0.95, S=S)["n"] == 15


def test_I_9():
    r = m.ensayo(4, "II", 0.05, 5, sigma=0.15, xbar=3.904, mu1=3.85)
    assert r["xc"] == ap(3.8897) and r.decision == NO_RECHAZA
    assert r["beta"] == ap(0.2775, 3e-3)
    assert m.n_alfa_beta(4, 3.85, 0.15, 0.05, 0.10)["n"] == 9


def test_I_14():
    r = m.n_alfa_beta(580, 522, 72, 0.05, 0.10)
    assert r["n"] == 14 and r["xc"] == ap(548.34)
    p = m.beta(580, "II", 0.05, 14, 72, 551)["potencia"]
    assert p == ap(0.4452) and (1 - p) ** 2 == ap(0.3078)


def test_I_26():
    r = m.n_alfa_beta(11.5, 11.6, 0.1, 0.10, 0.05, caso="III")
    assert r["n"] == 11
    assert m.beta(11.5, "III", 0.10, 11, 0.1, 11.46)["potencia"] == ap(0.3766)


def test_I_28():
    x, S, n = m.describir([607, 725, 784, 790, 810])
    assert m.ensayo(700, "I", 0.01, 5, S=S, xbar=x).decision == NO_RECHAZA
    ic = m.intervalo(x, 5, 0.95, S=S)
    assert ic["A"] == ap(640.81202) and ic["B"] == ap(845.58798)
    assert m.n_para_error(ic["e"] / 2, 0.95, S=S, n_actual=5)["adicionales"] == 8


def test_I_34_d_redondeo_poblacion_finita():
    # error nuevo = 30 % del error del punto b (σ = 8, n = 36, N = 1200, 90 %)
    e_old = m.intervalo(47, 36, 0.90, sigma=8, N=1200)["e"]
    assert m.n_para_error(0.3 * e_old, 0.90, sigma=8, N=1200, n_actual=36)["adicionales"] == 272


def test_I_36():
    assert m.n_para_error(0.01, 0.95, S=0.15, N=1400)["n"] == 536


# ---------------- Tema II ----------------
def test_II_5():
    x, S, n = m.describir([37.6, 38.4, 38.8, 37.9])
    r = v.intervalo(4, S, 0.90)
    assert r["A'"] == ap(0.3293) and r["B'"] == ap(1.5521)
    assert v.n_relacion(2, 0.90, n_actual=4)["adicionales"] == 10


def test_II_8():
    assert v.n_alfa_beta(0.09 ** 0.5, 0.11 ** 0.5, 0.05, 0.05)["n"] == 540


def test_II_9():
    r = v.ensayo(15, "I", 0.05, 10, S=18.2, sigma1=16)
    assert r["Sc"] == ap(20.5664) and r.decision == NO_RECHAZA
    assert v.n_alfa_beta(15, 16, 0.05, 0.10)["n"] == 1025


def test_II_12():
    r = v.ensayo(5, "I", 0.05, 10, sigma1=8)
    assert r["Sc"] == ap(6.86) and r["beta"] == ap(0.3222)
    assert v.n_alfa_beta(5, 8, 0.05, 0.05)["n"] == 27


# ---------------- Tema III ----------------
def test_III_1():
    r = b.intervalo(150, 600, 0.90)
    assert r["A"] == ap(0.2210) and r["B"] == ap(0.2808)
    assert b.n_estimar(0.01, 0.90, 0.25)["n"] == 5074


def test_III_3b_r0_apunte_y_guia():
    assert b.intervalo(0, 10, 0.90)["B"] == ap(0.2057)          # apunte: α
    assert b.intervalo(0, 10, 0.90, r0_alfa="guia")["B"] == ap(0.2589)  # guía: α/2


def test_III_8():
    r = b.intervalo(14, 100, 0.90)
    assert r["A"] == ap(0.0866, 3e-3) and r["B"] == ap(0.2102)
    assert b.n_estimar(0.02, 0.90, 0.14)["n"] == 816
    e = b.ensayo(0.10, "I", 0.05, 100, r=14, p1=0.12)
    assert e["rc"] == 16 and e.decision == NO_RECHAZA and e["potencia"] == ap(0.1415, 3e-3)


def test_III_12_normal():
    r = b.n_normal(0.11, 0.16, 0.05, 0.01)
    assert r["n"] == 749 and r["rc"] == 98


def test_III_13():
    assert b.ensayo(0.05, "I", 1, 100)["rc"] >= 0
    from estad.core import Gb
    assert Gb(9, 100, 0.05) == ap(0.0631, 3e-3)


def test_III_20_aql_ltpd():
    r = b.aql_ltpd(10, 1, 0.05, 0.10)
    assert r["AQL"] == ap(0.0051, 0.02) and r["LTPD"] == ap(0.2057)


def test_III_11c_poisson():
    # Apunte p. 46: caso I, a = (Z(1−β) + Z(1−α)·∛R)/(2(∛R − 1)); la guía toma rc = ⌊ν/2⌋.
    assert b.n_poisson(0.12, 0.14, 0.05, 0.5)["n"] == 855


@pytest.mark.parametrize("ref,p0,p1,alpha,beta,esperado", [
    ("III-10", 0.05, 0.07, 0.20, 0.10, (638, 37)),
    ("III-11c", 0.12, 0.14, 0.05, 0.50, (755, None)),
    ("III-12", 0.11, 0.16, 0.05, 0.01, (739, 96)),
    ("III-14", 0.14, 0.10, 0.01, 0.05, (1043, 120)),
    ("III-16", 0.12, 0.15, 0.01, 0.10, (1675, 233)),
    ("III-17", 0.041, 0.025, 0.10, 0.50, (226, 5)),
    ("III-22a", 0.015, 0.04, 0.05, 0.10, (353, 10)),
    ("III-22b", 0.02, 0.05, 0.15, 0.10, (218, 7)),
    ("III-26", 0.01, 0.02, 0.01, 0.05, (2258, 35)),
])
def test_planes_exactos_guia(ref, p0, p1, alpha, beta, esperado):
    r = b.plan_exacto(p0, p1, alpha, beta)
    assert r["n"] == esperado[0] and (esperado[1] is None or r["rc"] == esperado[1])


@pytest.mark.xfail(reason="Errata probable de la guía: informa 1.585/73, pero 1.561/72 y 1.562/72 también cumplen α y β "
                          "y tienen n menor. El apunte no define el criterio de 'solución óptima' y ningún criterio "
                          "probado reproduce los 10 planes de la guía a la vez.")
def test_III_18_plan_exacto():
    r = b.plan_exacto(0.06, 0.04, 0.01, 0.10)
    assert (r["n"], r["rc"]) == (1585, 73)


def test_III_15d_relacion_limites():
    ic = b.intervalo(25, 30, 0.95)
    R = ic["B"] / ic["A"] * 0.7
    assert b.n_relacion(R, 0.95, 25 / 30)["n"] == 22255
    assert b.n_relacion(R, 0.95, 25 / 30, metodo="poisson")["n"] == pytest.approx(26909, rel=5e-4)


@pytest.mark.parametrize("ref,p0,p1,alpha,beta,esperado", [
    ("III-17", 0.041, 0.025, 0.10, 0.50, (227, 5)),
    ("III-22a", 0.015, 0.04, 0.05, 0.10, (325, 10)),
    ("III-22b", 0.02, 0.05, 0.15, 0.10, (186, 7)),
])
def test_planes_poisson_guia(ref, p0, p1, alpha, beta, esperado):
    # La "a" de García cambia según el caso (apunte, Ensayos, pp. 46-47); rc informado = crítico para el n final.
    r = b.n_poisson(p0, p1, alpha, beta)
    assert (r["n"], r["rc"]) == esperado


# ---------------- Tema IV ----------------
def test_IV_2():
    r = cv.ensayo(0.06, 13, 0.084, 21, "II", 0.10, phi0=0.8, phi1=0.7)
    assert r["jc"] == ap(0.5574) and r.decision == NO_RECHAZA and r["beta"] == ap(0.7897)
    assert cv.n_alfa_beta(0.8, 0.7, 0.10, 0.05)["n"] == 483
    ic = cv.intervalo(0.06, 13, 0.084, 21, 0.90)
    assert ic["A'"] == ap(0.4733) and ic["B'"] == ap(1.1392)


def test_IV_3():
    r = cv.ensayo(18, 50, 12, 50, "I", 0.05, phi1=1.2)
    assert r["jc"] == ap(1.2678) and r.decision == RECHAZA and r["beta"] == ap(0.649, 3e-3)
    assert cv.n_alfa_beta(1, 1.2, 0.05, 0.10)["n"] == 260
    ic = cv.intervalo(18, 50, 12, 50, 0.90)
    assert ic["A'"] == ap(1.1832) and ic["B'"] == ap(1.9017)
    assert cv.n_relacion(1.5, 0.90)["n"] == 68


def test_IV_4():
    r = cv.ensayo(132, 4, 354, 16, "II", 0.10, phi0=0.88, phi1=0.7)
    assert r["potencia"] == ap(0.1779, 3e-3)
    assert cv.n_alfa_beta(0.88, 0.7, 0.10, 0.10)["n"] == 128


def test_IV_5():
    assert cv.n_alfa_beta(1, 0.7, 0.05, 0.01)["n"] == 127
    assert cv.n_alfa_beta(1, 0.8, 0.05, 0.10)["n"] == 174


def test_IV_5b_potencia():
    # Errata de la guía: informa 1−β = 0,1972, que es β. Con la fórmula del apunte (p. 54),
    # β = 1 − FF(φ0²·F(α)/φ1²) = 0,1972 y la potencia es 0,8028 (coherente con n = 174 del punto c).
    r = cv.ensayo(1, 127, 1, 127, "II", 0.05, phi0=1, phi1=0.8)
    assert r["beta"] == ap(0.1972) and r["potencia"] == ap(0.8028)
    assert r["jc"] == ap(0.8632)


# ---------------- Tema V ----------------
def test_V_4():
    a = cm.comparar(5.25, 0.63, 10, 4.2, 0.58, 10, "I", 0.05, delta0=0.5)
    assert a["metodo"] == "amalgamado" and a["dc"] == ap(0.9696) and a.decision == RECHAZA
    bb = cm.comparar(4.2, 0.58, 10, 5.25, 0.63, 10, "II", 0.05, h=0.9)
    assert bb["d"] == ap(-0.525) and bb["dc"] == ap(-0.4467) and bb.decision == RECHAZA


def test_V_8():
    a = cm.comparar(8.5, 1.2, 21, 7.6, 1.25, 61, "I", 0.05, delta0=0.45)
    assert a["dc"] == ap(0.9711) and a.decision == NO_RECHAZA and a["minimo_garantizado"] == ap(0.3788, 3e-3)
    c = cm.comparar(8.5, 1.2, 21, 7.6, 1.25, 61, "I", 0.05, h=1.1)
    assert c.decision == NO_RECHAZA
    assert cm.h_minimo(8.5, 1.2, 21, 7.6, 1.25, 61)["porcentaje"] == ap(4.90, 5e-3)


def test_V_10_y_20_metodo_por_F():
    assert cm.comparar(642, 73, 4, 570, 45, 12, "I", 0.05, delta0=50)["metodo"] == "amalgamado"
    assert cm.comparar(9.97, 0.366, 655, 9.83, 0.3342, 599, "I", 0.10)["metodo"] == "welch"


def test_V_12():
    r = cm.apareadas([86, 87, 56, 93, 84, 93, 75, 79], [80, 79, 58, 91, 77, 82, 74, 66], "I", 0.05, delta0=2, conf=0.90)
    assert r["dc"] == ap(5.4295) and r.decision == RECHAZA
    assert r["A"] == ap(2.32, 3e-3) and r["B"] == ap(9.18, 3e-3)


def test_V_17():
    a = [38, 32, 41, 35, 42, 32, 45, 37]
    p = [30, 32, 34, 37, 35, 26, 38, 32]
    r = cm.apareadas(a, p, "I", 0.05, delta0=2, conf=0.90)
    e = (r["B"] - r["A"]) / 2
    assert cm.n_para_error(e / 3, 0.90, Sd=r["Sd"], metodo="apareadas")["n"] == 57


# ---------------- Tema VI ----------------
def test_VI_2():
    r = chi2.contingencia([[10, 22], [20, 12]], 0.02, "consistencia")
    assert r["chi2"] == ap(6.2745) and r.decision == RECHAZA


def test_VI_10():
    r = chi2.bondad_ajuste([14, 6, 6, 13, 16, 5], [1 / 6] * 6)
    assert r["chi2"] == ap(11.8) and r["nu"] == 5 and r.decision == RECHAZA


def test_VI_13():
    r = chi2.bondad_ajuste([85, 65, 50], [0.4, 0.4, 0.2])
    assert r["chi2"] == ap(5.625) and r.decision == NO_RECHAZA


def test_VI_1():
    r = chi2.contingencia([[35, 37], [165, 263], [300, 500]])
    assert r["chi2"] == ap(3.4476) and r.decision == NO_RECHAZA


# ---------------- Tema VII ----------------
def test_VII_2():
    s = rg.Simple([0.8, 0.75, 0.6, 0.92, 0.86], [36.4, 32.1, 32.3, 40.3, 37.1])
    a = s.ajuste()
    assert a["r"] == ap(0.8816) and a.decision.startswith(RECHAZA)
    assert s.intervalo_y(0.8, 0.90, prediccion=True, unilateral="inferior")["A"] == ap(32.594)


def test_VII_5_sumas():
    s = rg.Simple(n=10, sx=97, sy=21.16, sxx=1169, syy=48.68, sxy=180.9326)
    assert s.ensayo_b1(-0.07, "II").decision == NO_RECHAZA


def test_VII_6():
    s = rg.Simple([5, 7.2, 6.3, 4.2, 5.4, 6.8], [72, 79, 73, 59, 67, 69])
    e = s.ensayo_b1(2.5, "I")
    assert e["b1c"] == ap(6.3323) and e.decision == NO_RECHAZA
    i = s.intervalo_y(0, 0.95)
    assert i["A"] == ap(13.4885) and i["B"] == ap(72.4836)


def test_VII_11_doble_log():
    s = rg.Simple([110, 568, 245, 324, 76], [0.7, 2.41, 1.19, 1.53, 0.53], transformacion="doble_log")
    assert s.intervalo_y(450, 0.95, prediccion=True, unilateral="superior")["B"] == ap(2.1728)


def test_VII_13():
    x = [8, 15, 16.5, 20, 20, 27.5, 30, 30, 35, 38, 40, 45, 50, 50, 55, 55, 59, 65]
    y = [22.8, 27.2, 23.7, 17.1, 21.5, 18.6, 16.1, 20.4, 13.4, 18.5, 12.4, 13.2, 11.4, 10.3, 14.1, 9.7, 12, 6.8]
    s = rg.Simple(x, y)
    assert s.b0 == ap(26.8212) and s.b1 == ap(-0.2938, 3e-3)
    rho = s.ic_rho(0.95)
    assert rho["A"] == ap(-0.96105) and rho["B"] == ap(-0.73858)
    assert s.ensayo_b1(-0.25, "II").decision == NO_RECHAZA
    f = s.intervalo_y(10, 0.95)
    assert f["A"] == ap(21.4769) and f["B"] == ap(26.2905)
    g = s.intervalo_y(10, 0.95, prediccion=True)
    assert g["A"] == ap(18.0109) and g["B"] == ap(29.7565)
    assert s.ic_b1(0.95)["A"] == ap(-0.3708, 3e-3)


def test_VII_13e_limite_superior():
    # Errata de la guía: informa "entre −0,2937 y −0,3708", pero −0,2937 es b1. El intervalo es b1 ± e,
    # simétrico: −0,3708 = b1 − e, así que el otro límite es b1 + e = −0,2168.
    x = [8, 15, 16.5, 20, 20, 27.5, 30, 30, 35, 38, 40, 45, 50, 50, 55, 55, 59, 65]
    y = [22.8, 27.2, 23.7, 17.1, 21.5, 18.6, 16.1, 20.4, 13.4, 18.5, 12.4, 13.2, 11.4, 10.3, 14.1, 9.7, 12, 6.8]
    ic = rg.Simple(x, y).ic_b1(0.95)
    assert ic["A"] == ap(-0.3708, 3e-3) and ic["B"] == ap(-0.2168, 3e-3)


# ---------------- Tema VIII ----------------
def test_VIII_1():
    y = [4, 18, 14, 18, 26, 26, 21, 30, 28, 36, 65, 62, 40]
    x1 = [61, 175, 111, 124, 130, 173, 169, 169, 160, 244, 257, 333, 199]
    x2 = [13, 21, 24, 23, 64, 38, 33, 61, 39, 71, 112, 88, 54]
    r = rg.multiple([x1, x2], y)
    assert r["b"][0] == ap(-7.3507) and r["b"][1] == ap(0.1127, 3e-3) and r["b"][2] == ap(0.349, 3e-3)
    tab = {t["modelo"]: t for t in r["tabla"]}
    assert tab["x1"]["Cp/p"] == ap(12.48, 3e-3) and tab["x2"]["Cp/p"] == ap(7.71, 3e-3)
    assert tab["x1+x2"]["DET"] == ap(0.3689, 3e-3)
    assert r["parciales"]["x1"] == ap(0.7055, 3e-3) and r["parciales"]["x2"] == ap(0.5904, 3e-3)
