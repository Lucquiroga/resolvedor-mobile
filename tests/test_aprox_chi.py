"""Chi² con ν > 150: el cálculo usa el valor exacto y la resolución agrega la aproximación del apunte."""
from estad import core, varianza


def test_aprox_apunte_nu_200():
    # ½(1,6449 + √399)² = 233,7087; el exacto (scipy y Probability Distributions) da 233,9943.
    assert abs(core.C_aprox(0.95, 200) - 233.7087) < 1e-3
    assert abs(core.C(0.95, 200) - 233.9943) < 1e-3
    assert core.nota_chi(0.95, 150) == ""


def test_nota_en_la_resolucion():
    r = varianza.ensayo(2, "I", 0.05, 201, S=2.2)
    texto = str(r)
    assert "aproximación del apunte" in texto and "233,7087" in texto
    assert abs(r.valores["Sc2"] - 4 * core.C(0.95, 200) / 200) < 1e-9
