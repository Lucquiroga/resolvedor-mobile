"""Comprobación de n en todos los tamaños de muestra, y García del caso II de σ con los Z invertidos (apunte)."""
from estad import bernoulli as b, comp_medias as cm, comp_varianzas as cv, media as m, varianza as v
from estad.core import C, Fchi


def _comprobacion(r):
    return [p for p in r.pasos if p.startswith("Comprobación")]


def test_guia_I_9_d_muestra_la_comprobacion():
    r = m.n_alfa_beta(4, 3.85, 0.15, 0.05, 0.10)
    assert r["n"] == 9
    assert _comprobacion(r) == ["Comprobación: con n = 9, x̄c = 3,9178 y β = 1 − Φ((x̄c − μ1)/σx̄) = "
                                "1 − Φ((3,9178 − 3,85)/0,05) = 0,0877 ≤ 0,1 ✓."]
    assert r.pasos[-1] == "Con n = 8 daría β = 0,1183 > 0,1: no alcanza, por eso n = 9."


def test_todos_los_tamanos_de_muestra_tienen_comprobacion():
    casos = [m.n_para_error(5, 0.9, sigma=15), m.n_para_error(2, 0.95, S=8, N=500),
             v.n_relacion(2, 0.9), v.n_alfa_beta(5, 8, 0.05, 0.05),
             b.n_estimar(0.01, 0.9, 0.25), b.n_normal(0.05, 0.1, 0.05, 0.1), b.n_poisson(0.01, 0.03, 0.05, 0.10),
             b.n_relacion(2, 0.95, 0.1), b.n_relacion(2, 0.95, 0.1, "poisson"),
             cv.n_alfa_beta(1, 1.2, 0.05, 0.10), cv.n_relacion(2, 0.9),
             cm.n_para_error(1, 0.95, Sd=3, metodo="apareadas"), cm.n_para_error(1, 0.95, S1=3, S2=2.5, n1=10, n2=12),
             cm.n_para_error(1, 0.95, S1=3, S2=5, metodo="welch")]
    for r in casos:
        assert len(_comprobacion(r)) == 1, r.titulo


def test_decimales_suficientes_cuando_el_error_queda_justo():
    r = b.n_estimar(0.01, 0.9, 0.25)
    assert "= 0,0099999 ≤ 0,01 ✓" in _comprobacion(r)[0]


def test_garcia_caso_II_de_sigma_con_los_Z_invertidos():
    # σ0 = 8 → σ1 = 5: la «a» del caso I daba 21 (β real 0,1148 > 0,10); con la del caso II del apunte, 22.
    r = v.n_alfa_beta(8, 5, 0.05, 0.10)
    assert r["n"] == 22
    beta = lambda k: 1 - Fchi(C(0.05, k - 1) * 64 / 25, k - 1)
    assert beta(22) <= 0.10 < beta(21)
    assert any("caso II, el apunte invierte los Z" in p for p in r.pasos)
