"""En el iPhone, el scipy de la app del celular devolvió nan en Fb(199/200; 0,8). Estos tests simulan
ese scipy roto (binomial y Poisson devuelven nan) y verifican que los resultados no cambian."""
import math

import numpy as np
import pytest
from scipy import stats as _st

from estad import bernoulli as b
from estad import chi2
from estad.core import Fb, Gb, Fp, Gp, binom_cola_exacta, poisson_cola_exacta


def _rotas(monkeypatch):
    nan_como = lambda f: (lambda *a, **k: np.full(np.shape(f(*a, **k)), np.nan) if np.ndim(f(*a, **k)) else np.nan)
    for dist, fn in ((_st.binom, "cdf"), (_st.binom, "sf"), (_st.poisson, "cdf"), (_st.poisson, "sf")):
        monkeypatch.setattr(dist, fn, nan_como(getattr(dist, fn)))


CASOS = [
    lambda: b.ensayo(0.8, "II", 0.01, 200, 140, 0.72, "pesimista"),   # el caso que falló en el iPhone
    lambda: b.ensayo(0.10, "I", 0.05, 100, 14, 0.12, "pesimista"),
    lambda: b.ensayo(0.3, "III", 0.05, 60, 25),
    lambda: b.plan_exacto(0.02, 0.05, 0.15, 0.10),
    lambda: b.plan_exacto(0.11, 0.16, 0.05, 0.01),
    lambda: b.n_normal(0.11, 0.16, 0.05, 0.01),
    lambda: b.intervalo(0, 10, 0.90),
    lambda: b.intervalo(7, 50, 0.95),
    lambda: chi2.ajuste_poisson([0, 1, 2, 3, 4], [30, 40, 20, 7, 3]),
]


def _numeros(res):
    return {k: v for k, v in res.valores.items() if isinstance(v, (int, float))}


@pytest.mark.parametrize("i", range(len(CASOS)))
def test_mismo_resultado_con_scipy_que_da_nan(i, monkeypatch):
    bien = CASOS[i]()
    _rotas(monkeypatch)
    con_respaldo = CASOS[i]()
    assert con_respaldo.decision == bien.decision
    for k, v in _numeros(bien).items():
        w = _numeros(con_respaldo)[k]
        assert not (isinstance(w, float) and math.isnan(w)), k
        assert w == pytest.approx(v, rel=1e-9, abs=1e-12), k


def test_caso_del_iphone():
    r = b.ensayo(0.8, "II", 0.01, 200, 140, 0.72, "pesimista")
    assert r["rc"] == 145
    assert r["beta"] == pytest.approx(0.4109, abs=1e-4)


def test_suma_exacta_igual_a_scipy():
    for n, p in ((200, 0.8), (50, 0.1), (1000, 0.02), (20, 0.5)):
        for r in range(0, n + 1, max(1, n // 40)):
            assert binom_cola_exacta(r, n, p, True) == pytest.approx(_st.binom.cdf(r, n, p), rel=1e-9, abs=1e-300)
            assert binom_cola_exacta(r, n, p, False) == pytest.approx(_st.binom.sf(r, n, p), rel=1e-9, abs=1e-300)
    for m in (0.5, 3, 25, 120):
        for r in range(0, int(3 * m) + 10):
            assert poisson_cola_exacta(r, m, True) == pytest.approx(_st.poisson.cdf(r, m), rel=1e-9, abs=1e-300)
            assert poisson_cola_exacta(r, m, False) == pytest.approx(_st.poisson.sf(r, m), rel=1e-9, abs=1e-300)


def test_funciones_del_apunte_con_scipy_roto(monkeypatch):
    esperado = (Fb(199, 200, 0.8), Gb(146, 200, 0.8), Fp(3, 2.5), Gp(4, 2.5))
    _rotas(monkeypatch)
    assert (Fb(199, 200, 0.8), Gb(146, 200, 0.8), Fp(3, 2.5), Gp(4, 2.5)) == pytest.approx(esperado, rel=1e-9)
