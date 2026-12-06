"""Temas I y II con los datos crudos: x̄, n y S se calculan solos (guía I-28 y II-5)."""
import pytest

from estad import media as m, varianza as v
from estad.core import NO_RECHAZA

I28 = [607, 725, 784, 790, 810]


def test_guia_I_28_desde_los_datos():
    r = m.ensayo(700, "I", 0.01, datos=I28)
    assert r.decision == NO_RECHAZA and r["xc"] == pytest.approx(838.18, abs=0.01)
    assert r.pasos[0] == ("Con los datos de la muestra: n = 5; x̄ = Σx/n = 3.716/5 = 743,2; "
                          "S = √(Σ(x − x̄)²/(n − 1)) = √(27.198,8/4) = 82,4603.")
    r = m.intervalo(conf=0.95, datos=I28)
    assert r["A"] == pytest.approx(640.81, abs=0.01) and r["B"] == pytest.approx(845.59, abs=0.01)
    r = m.n_para_error(r["e"] / 2, 0.95, datos=I28)
    assert r["n"] == 13 and r["adicionales"] == 8
    assert m.alfa_posteriori(700, datos=I28)["alfa*"] == pytest.approx(
        m.alfa_posteriori(700, 743.2, 5, S=82.46029348).valores["alfa*"], rel=1e-6)


def test_lo_cargado_a_mano_manda_sobre_los_datos():
    r = m.intervalo(743.2, conf=0.95, sigma=80, datos=I28)  # σ conocido: S no hace falta y no se calcula
    assert "S =" not in r.pasos[0] and "x̄" not in r.pasos[0]


def test_guia_II_5_desde_los_datos():
    r = v.intervalo(conf=0.90, datos=[37.6, 38.4, 38.8, 37.9])
    assert r["A'"] == pytest.approx(0.3293, abs=1e-4) and r["B'"] == pytest.approx(1.5521, abs=1e-4)


def test_errores_claros():
    with pytest.raises(ValueError, match="Falta σ"):
        m.intervalo(743.2, 5)
    with pytest.raises(ValueError, match="hay 5 datos"):
        m.intervalo(n=4, conf=0.95, datos=I28)
    with pytest.raises(ValueError, match="al menos 2"):
        v.intervalo(conf=0.9, datos=[3.0])
