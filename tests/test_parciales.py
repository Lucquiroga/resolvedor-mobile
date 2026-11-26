"""Parciales y finales resueltos (carpeta «2-Estadistica Aplicada» del drive de la cátedra).

Cada test usa el enunciado real y compara con lo que escribió el alumno en la hoja corregida.
Donde el alumno se equivocó (marcado por el profesor o error de cuentas), se verifica el valor correcto
y se deja anotado el error.
"""
import pytest

from estad import bernoulli as b
from estad import chi2, comp_medias as cm, comp_varianzas as cv, media, regresion, varianza
from estad.core import NO_RECHAZA, RECHAZA


def ap(x, tol=2e-3):
    return pytest.approx(x, rel=tol, abs=tol)


# ---------------- 2.º parcial 04/11/19 (tema 1) ----------------
def test_2p_2019_comparacion_h_103():
    """μA > 1,03·μB con datos agrupados. La resolución con h² dentro de la raíz da dc = 10,8729."""
    r = cm.comparar_agrupados([175, 225, 275, 325, 375], [7, 41, 55, 16, 9], [5, 48, 30, 8, 7],
                              caso="I", alpha=0.05, h=1.03)
    assert r["j2_previa"] == ap(1.011) and r["metodo"] == "amalgamado"
    assert r["d"] == ap(2.4652) and r["dc"] == ap(10.8729) and r.decision == NO_RECHAZA


def test_2p_2019_bernoulli():
    assert b.ensayo(0.07, "I", 0.10, 95, r=9).decision == NO_RECHAZA
    assert b.alfa_posteriori(0.07, 95, 9, "I")["alfa*"] == ap(0.2204)
    r = b.intervalo(86, 95, 0.95)
    assert r["A"] == ap(0.8278) and r["B"] == ap(0.9558)


# ---------------- 2.º parcial 06/11/17 (tema 2) ----------------
def test_2p_2017():
    r = cm.comparar_agrupados([125, 175, 225, 275, 325], [17, 51, 45, 16, 9], [15, 30, 50, 38, 17],
                              caso="II", alpha=0.10)
    assert r["j2_previa"] == ap(1.1786) and r["metodo"] == "amalgamado" and r.decision == RECHAZA
    assert b.ensayo(0.05, "I", 0.10, 105, r=7)["rc"] == 9
    i = b.intervalo(7, 105, 0.95)
    assert i["A"] == ap(0.0272) and i["B"] == ap(0.1325)


# ---------------- 2.º parcial 2015 ----------------
def test_2p_2015_contingencia():
    """El alumno sumó mal (63,96); los Eᵢⱼ coinciden y el χ² correcto es 64,505."""
    r = chi2.contingencia([[317, 289, 301, 278, 321, 494], [6483, 5911, 6399, 5922, 6579, 6706]], 0.05)
    assert r["chi2"] == ap(64.505) and r["nu"] == 5 and r["critico"] == ap(11.0705) and r.decision == RECHAZA


def test_2p_2015_gumbel_con_todos_los_limites():
    """β = 37,50 como el alumno; θ = x̄ − β·C = 195,15 (el alumno sumó: 237,68)."""
    r = chi2.ajuste_continuo([100, 150, 200, 250, 300, 350], [7, 41, 55, 16, 9], "gumbel_max")
    assert r["beta"] == ap(37.5071) and r["theta"] == ap(195.1472)


# ---------------- 1.er parcial 27/09/16 ----------------
def test_1p_2016_tema2():
    i = media.intervalo(81.595, 20, 0.99, S=1.26)
    assert i["A"] == ap(80.789) and i["B"] == ap(82.401)
    v = varianza.intervalo(20, 1.26, 0.95)
    assert v["A'"] == ap(0.9582) and v["B'"] == ap(1.8402)
    n = media.n_alfa_beta(3.95, 2.75, 1.85, 0.01, 0.05)
    assert n["n"] == 38 and n["xc"] == ap(3.2518)
    assert media.beta(3.95, "II", 0.01, 38, 1.85, 2.3)["beta"] == ap(0.0008, 2e-4)


def test_1p_2016_tema1():
    n = media.n_alfa_beta(4.1, 2.8, 1.25, 0.01, 0.05)
    assert n["n"] == 15 and n["xc"] == ap(3.3492)
    assert media.beta(4.1, "II", 0.01, 15, 1.25, 3)["beta"] == ap(0.1396)
    e = media.ensayo(80, "I", 0.01, 20, S=1.78268, xbar=81.71)
    assert e["xc"] == ap(81.01) and e.decision == RECHAZA
    i = media.intervalo(81.71, 20, 0.95, S=1.78268)
    assert i["A"] == ap(80.88) and i["B"] == ap(82.54)


# ---------------- Final previo 15/11/16 ----------------
def test_final_2016_ej1():
    assert media.ensayo(11.85, "II", 0.01, 20, S=0.5763, xbar=11.195)["xc"] == ap(11.5227)
    v = varianza.intervalo(20, 0.5763, 0.99)
    assert v["A'"] == ap(0.4044) and v["B'"] == ap(0.96022)
    n = varianza.n_relacion(0.65 * v["B'"] / v["A'"], 0.99, n_actual=20)
    assert n["n"] == 73 and n["adicionales"] == 53


def test_final_2016_ej2_comparacion_y_gumbel():
    r = cm.comparar(29, 5.138, 110, 21, 5.0502, 100, caso="I", alpha=0.05, h=1.30)
    assert r["j2_previa"] == ap(1.03507) and r["d"] == ap(1.7) and r["dc"] == ap(1.357) and r.decision == RECHAZA
    g = chi2.ajuste_continuo([10, 15, 20, 25, 30, 35], [15, 20, 50, 10, 5], "gumbel_max")
    assert g["beta"] == ap(3.93762) and g["theta"] == ap(18.7272)
    assert g["chi2"] == ap(27.17) and g["nu"] == 2 and g.decision == RECHAZA
    i = b.intervalo(2, 110, 0.95)
    assert i["A"] == ap(0.0022095, 1e-4) and i["B"] == ap(0.064137)


def test_final_2016_ej3_regresion():
    """El alumno centró el intervalo en ȳ = 38,1; va centrado en ŷ(3,5) = 40,008 (mismo ancho ±4,21)."""
    s = regresion.Simple(n=10, sx=32.2, sy=381, sxx=115.2, syy=15301, sxy=1305.3)
    a = s.ajuste(0.05)
    assert a["b0"] == ap(16.1561) and a["b1"] == ap(6.8149) and a["r"] == ap(0.8255) and a["tc"] == ap(4.1369)
    i = s.intervalo_y(3.5, 0.95)
    assert (i["B"] - i["A"]) / 2 == ap(4.213) and i["y0"] == ap(40.008)


# ---------------- Final 21/12/15 ----------------
def test_final_2015_regresion():
    s = regresion.Simple(n=9, sx=61, sy=715.6, sxx=524.42, syy=58451.38, sxy=4479.25)
    a = s.ajuste(0.05)
    assert a["b0"] == ap(102.165) and a["b1"] == ap(-3.342) and a["r"] == ap(-0.8934) and abs(a["tc"]) == ap(5.2613)
    assert s.ic_rho(0.95).conclusion.endswith("= 0,95")
    # «influencia mínima»: un solo límite con ν = n − 2 = 7 (el alumno usó ν = 8 → −4,52)
    assert s.ic_b1(0.95, unilateral="inferior")["A"] == ap(-4.5459)


def test_final_2015_comparacion_y_normal():
    """El alumno hizo la F previa al 5 %; con el 10 % del profesor da Welch. Misma decisión."""
    r = cm.comparar(12.57, 1.361, 198, 11.857, 1.498, 285, caso="I", alpha=0.05, h=1.03)
    assert r["metodo"] == "welch" and r["d"] == ap(0.35729) and r.decision == RECHAZA
    g = chi2.ajuste_continuo([9, 10, 11, 12, 13, 14, 15, 16], [5, 18, 45, 58, 43, 20, 9], "normal")
    assert g["chi2"] == ap(0.998) and g["nu"] == 4 and g.decision == NO_RECHAZA
    # Con μ y σ cargados a mano hay que decir cuántos se estimaron
    g2 = chi2.ajuste_continuo([9, 10, 11, 12, 13, 14, 15, 16], [5, 18, 45, 58, 43, 20, 9], "normal",
                              params={"mu": 12.57, "sigma": 1.361}, p_estimados=2)
    assert g2["nu"] == 4


def test_final_2015_ej3():
    assert media.ensayo(1.65, "II", 0.05, 12, S=0.3286, xbar=1.4933)["xc"] == ap(1.479)
    i = media.intervalo(1.4933, 12, 0.90, S=0.3286)
    assert i["A"] == ap(1.323) and i["B"] == ap(1.663)
    v = varianza.intervalo(12, 0.3286, 0.90)
    assert v["A'"] == ap(0.2457) and v["B'"] == ap(0.5095)


# ---------------- Casos que antes fallaban en silencio ----------------
def test_caso_III_es_bilateral_en_todos_los_ensayos():
    r = cm.comparar_agrupados([125, 175, 225, 275, 325], [7, 41, 55, 16, 9], [5, 40, 48, 8, 7], caso="III")
    assert r.hipotesis[0].endswith("= 0") and r["dc1"] == ap(-12.085) and r["dc2"] == ap(12.085)
    a = cm.apareadas([10, 14, 11, 12, 11, 12, 12, 10, 11, 11], [9, 10, 12, 11, 10, 9, 10, 5, 8, 9], caso="III")
    assert a["dc2"] == ap(1.2367) and a.decision == RECHAZA
    assert cv.ensayo(48.1, 128, 45.5, 108, "III", 0.10)["jc2_2"] == ap(1.3618)
    assert varianza.ensayo(2, "III", 0.05, 20, S=2.9)["S2c2"] == ap(6.9163)
    e = b.ensayo(0.1, "III", 0.05, 100, r=18)
    assert (e["rc1"], e["rc2"]) == (4, 17) and e.decision == RECHAZA
    s = regresion.Simple(n=9, sx=61, sy=715.6, sxx=524.42, syy=58451.38, sxy=4479.25)
    assert s.ensayo_b1(0, "III", 0.05)["b1c_sup"] == ap(1.502)
    with pytest.raises(ValueError):
        cm.comparar(1, 1, 10, 1, 1, 10, caso="IV")


def test_unilateral_inferior_ya_no_se_ignora():
    """Verificado contra el Excel de fórmulas (hoja TEMA 3): A = 0,0738 y B = 0,0974 con F(1−α)."""
    assert b.intervalo(85, 1000, 0.90, unilateral="inferior")["A"] == ap(0.0738)
    assert b.intervalo(85, 1000, 0.90, unilateral="superior")["B"] == ap(0.0974)
    assert varianza.intervalo(20, 1.26, 0.95, unilateral="inferior")["A"] == ap(1.0003)


def test_limites_mal_cargados_avisan():
    with pytest.raises(ValueError, match="límites"):
        chi2.ajuste_continuo([100, 150, 200], [7, 41, 55, 16, 9], "normal")
