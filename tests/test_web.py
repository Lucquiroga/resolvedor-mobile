"""La app del celular (web/) usa JSON generados desde el paquete: tienen que estar al día."""
import json
import os
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "web"))

import generar  # noqa: E402

from estad import web  # noqa: E402


def test_json_de_la_app_al_dia():
    for nombre, texto in generar.contenidos().items():
        with open(os.path.join(RAIZ, "web", nombre), encoding="utf-8") as fh:
            assert fh.read() == texto + "\n", f"web/{nombre} está desactualizado: correr  python web/generar.py"


def test_examenes_cargados_en_el_formulario_dan_lo_mismo():
    """Cada problema guardado, cargado en el formulario como texto, da el mismo resultado que el YAML."""
    for ex in json.loads(web.examenes()):
        for p in ex["problemas"]:
            directo = json.loads(web.resolver_examen(ex["archivo"], p["indice"]))
            assert directo["ok"], (p["titulo"], directo)
            textos = [r["texto"] for r in directo["resultados"]]
            for c in p["cargas"]:
                r = json.loads(web.resolver(c["tema"], c["interno"], json.dumps(c["textos"])))
                assert r["ok"], (p["titulo"], c["interno"], r)
                assert r["resultados"][-1]["texto"] in textos, (p["titulo"], c["interno"])
