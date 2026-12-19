"""n_relacion con los límites del intervalo anterior y la reducción pedida («disminuir un 30 % la relación»)."""
import pytest

from estad import comp_varianzas as cv
from estad import varianza as v


def test_varianza_con_limites_y_reduccion_da_lo_mismo_que_R_a_mano():
    d = [1.26, 1.98, 1.26, 1.32, 1.97, 1.25, 1.31, 1.27, 1.74, 1.44, 1.13, 1.99]
    ic = v.intervalo(conf=0.90, datos=d)
    A, B = ic["A'"], ic["B'"]
    a_mano = v.n_relacion(B / A * 0.7, 0.90, n_actual=12)
    for red in (0.30, 30):
        r = v.n_relacion(conf=0.90, n_actual=12, A=A, B=B, reduccion=red)
        assert r["n"] == a_mano["n"] == 41
        assert r["adicionales"] == 29
        assert any("disminuir la relación un 30 %" in p for p in r.pasos)


def test_sin_reduccion_usa_la_relacion_del_intervalo():
    assert v.n_relacion(A=1, B=2, conf=0.90)["n"] == v.n_relacion(2, 0.90)["n"]


def test_comp_varianzas_a_la_mitad():
    assert cv.n_relacion(A=1, B=6, reduccion=0.5, conf=0.90)["n"] == cv.n_relacion(3, 0.90)["n"]


@pytest.mark.parametrize("kw, texto", [
    ({}, "Falta R"),
    ({"A": 1}, "los dos límites"),
    ({"R": 2, "A": 1, "B": 2}, "no los dos"),
    ({"A": 2, "B": 1}, "0 < A' < B'"),
    ({"R": 2, "reduccion": -5}, "La reducción"), ({"R": 2, "reduccion": 100}, "La reducción"),
    ({"R": 0.9}, "mayor que 1"),
])
def test_errores_claros(kw, texto):
    with pytest.raises(ValueError, match=texto.replace("(", r"\(")):
        v.n_relacion(**kw)
