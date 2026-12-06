"""α y β de los cálculos de n: error claro si α + β ≥ 1 (β confundido con la potencia) y aviso si β > 0,5."""
import pytest

from estad import bernoulli as b, comp_varianzas as cv, media as m, varianza as v


def test_beta_confundido_con_la_potencia_da_error_claro():
    # «detectarlo con probabilidad 0,9» cargado como β = 0,9: con α = 0,1 los Z se anulan y n daba 0.
    with pytest.raises(ValueError, match="β = 0,1"):
        m.n_alfa_beta(200, 184, 21, 0.1, 0.9, "II")
    for f in (lambda: v.n_alfa_beta(5, 8, 0.1, 0.9), lambda: cv.n_alfa_beta(1, 1.2, 0.2, 0.8),
              lambda: b.n_normal(0.05, 0.1, 0.1, 0.9), lambda: b.n_poisson(0.05, 0.1, 0.1, 0.9),
              lambda: b.plan_exacto(0.05, 0.1, 0.1, 0.9)):
        with pytest.raises(ValueError, match="α \\+ β"):
            f()
    with pytest.raises(ValueError, match="entre 0 y 1"):
        m.n_alfa_beta(200, 184, 21, 5, 0.1)


def test_con_beta_bien_cargado_da_el_resultado():
    r = m.n_alfa_beta(200, 184, 21, 0.1, 0.1, "II")
    assert r["n"] == 12 and r["xc"] == pytest.approx(192.231, abs=1e-3)
    assert not any(p.startswith("Ojo: β") for p in r.pasos)


def test_beta_grande_avisa_pero_calcula():
    r = m.n_alfa_beta(10, 11, 2.3, 0.05, 0.85)  # guía I-25: β = 0,85 es un dato real
    assert r["xc"] == pytest.approx(12.6751, abs=1e-3)
    assert any(p.startswith("Ojo: β = 0,85") for p in r.pasos)
