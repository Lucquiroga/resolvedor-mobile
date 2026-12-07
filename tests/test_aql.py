"""aql_ltpd en las dos direcciones: con el AQL calcula α y con el LTPD calcula β (guía III-13)."""
import pytest

from estad import bernoulli as b


def test_guia_III_13_con_el_aql_calcula_alfa():
    # Se revisan 100 y se rechaza si hay 9 o más; AQL 5 %; riesgo del comprador 15 %.
    r = b.aql_ltpd(100, 9, beta=0.15, p0=0.05)
    assert r["alfa"] == pytest.approx(0.0631, abs=1e-4)
    assert r["LTPD"] == pytest.approx(0.1183, abs=1e-4)
    assert any(p.startswith("Riesgo del proveedor (α)") for p in r.pasos)
    assert r.pasos[-1].startswith("Se interpreta: un lote con 5 % defectuoso se rechaza por error")


def test_con_el_ltpd_calcula_beta_y_vuelve_al_mismo_valor():
    ida = b.aql_ltpd(100, 9, 0.0631, 0.15)
    vuelta = b.aql_ltpd(100, 9, p0=ida["AQL"], p1=ida["LTPD"])
    assert vuelta["alfa"] == pytest.approx(0.0631) and vuelta["beta"] == pytest.approx(0.15)


def test_sin_riesgos_ni_calidades_avisa():
    with pytest.raises(ValueError, match="AQL"):
        b.aql_ltpd(100, 9)
