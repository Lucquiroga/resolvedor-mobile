"""Asistente de planteo (estad/planteo.py): el árbol es coherente y lleva al caso que dicen las convenciones."""
from estad import meta, planteo


def _resultados():
    nodos = planteo.arbol()["nodos"]
    for id_, n in nodos.items():
        for op in n["opciones"]:
            if "fin" in op:
                yield id_, op["fin"]


def test_arbol_sin_cabos_sueltos():
    nodos = planteo.arbol()["nodos"]
    alcanzados, pendientes = set(), ["inicio"]
    while pendientes:
        i = pendientes.pop()
        if i in alcanzados:
            continue
        alcanzados.add(i)
        assert nodos[i]["pregunta"] and nodos[i]["opciones"], i
        for op in nodos[i]["opciones"]:
            assert op["texto"], i
            assert ("ir" in op) != ("fin" in op), (i, op["texto"])
            if "ir" in op:
                assert op["ir"] in nodos, (i, op["ir"])
                pendientes.append(op["ir"])
    assert alcanzados == set(nodos), set(nodos) - alcanzados


def test_cada_resultado_abre_un_calculo_que_existe_con_campos_validos():
    for nodo, fin in _resultados():
        t = planteo.MODULOS.index(fin["modulo"])
        _, items = meta.funciones(t)
        assert fin["interno"] in [interno for _, interno in items], (nodo, fin["interno"])
        params, _ = meta.parametros(t, fin["interno"])
        nombres = {p.name for p in params}
        fn = fin["interno"].split("→ ")[-1]
        for k, v in fin["cargar"].items():
            assert k in nombres, (nodo, fin["interno"], k)
            ops = meta.OPCIONES_FUNCION.get((fn, k)) or meta.OPCIONES.get(k)
            assert not ops or v == "" or v in ops, (nodo, fin["interno"], k, v)


def _por_textos(*fragmentos):
    """Recorre eligiendo en cada pregunta la opción que contiene el fragmento."""
    nodos = planteo.arbol()["nodos"]
    actual, elecciones = "inicio", []
    for frag in fragmentos:
        ks = [k for k, op in enumerate(nodos[actual]["opciones"]) if frag in op["texto"]]
        assert len(ks) == 1, (actual, frag)
        elecciones.append(ks[0])
        op = nodos[actual]["opciones"][ks[0]]
        if "fin" in op:
            break
        actual = op["ir"]
    camino, fin = planteo.recorrer(elecciones)
    assert fin is not None
    return camino, fin


def test_control_optimista_contenido_neto_es_caso_II():
    _, fin = _por_textos("MEDIDOS de una sola", "promedio", "aconsejar", "Control de calidad", "MENOR")
    assert (fin["modulo"], fin["interno"]) == ("media", "ensayo")
    assert fin["cargar"] == {"caso": "II", "criterio": "optimista"}
    assert fin["planteo"][0].startswith("H0) μ ≥ μ0")


def test_inversion_pesimista_rinde_mas_es_caso_I():
    _, fin = _por_textos("MEDIDOS de una sola", "promedio", "aconsejar", "Inversión", "MAYOR")
    assert fin["cargar"] == {"caso": "I", "criterio": "pesimista"}
    assert fin["planteo"][0].startswith("H0) μ ≤ μ0")


def test_maquina_mas_pareja_es_caso_II_pesimista():
    _, fin = _por_textos("MEDIDOS de una sola", "variabilidad", "más pareja", "Inversión", "MENOR")
    assert (fin["modulo"], fin["interno"]) == ("varianza", "ensayo")
    assert fin["cargar"] == {"caso": "II", "criterio": "pesimista"}


def test_a_la_luz_de_los_datos_sin_criterio():
    _, fin = _por_textos("CONTEOS", "cumple / mejoró", "Ya tenés la muestra", "MAYOR")
    assert (fin["modulo"], fin["interno"]) == ("bernoulli", "ensayo")
    assert fin["cargar"] == {"caso": "I", "criterio": ""}


def test_existen_diferencias_en_medias():
    camino, fin = _por_textos("DOS grupos", "mayor promedio", "x̄, S y n", "Existen diferencias")
    assert (fin["modulo"], fin["interno"]) == ("comp_medias", "comparar")
    assert fin["cargar"]["caso"] == "I"
    assert any("MAYOR promedio" in c for c in fin["consejos"])
    assert all(op["porque"] for op in camino)


def test_disminuyo_un_porcentaje_es_caso_II_con_h():
    _, fin = _por_textos("DOS grupos", "mayor promedio", "misma unidad", "disminuyó")
    assert (fin["modulo"], fin["interno"]) == ("comp_medias", "apareadas")
    assert fin["cargar"]["caso"] == "II"
    assert any("1 − X/100" in c for c in fin["consejos"])


def test_diferencia_minima_solo_estima():
    _, fin = _por_textos("DOS grupos", "mayor promedio", "tabla de frecuencias", "MÍNIMA")
    assert fin["cargar"] == {"caso": "", "alpha": "", "unilateral": "inferior"}


def test_media_poblacional_conocida_va_al_tema_I():
    camino, fin = _por_textos("DOS grupos", "mayor promedio", "POBLACIONAL", "MÍNIMO")
    assert fin["modulo"] == "media"
    assert "Tema I" in camino[-2]["porque"]


def test_chi2_consistencia_y_regresion():
    _, fin = _por_textos("doble entrada", "VARIAS muestras")
    assert fin["cargar"] == {"tipo": "consistencia"}
    _, fin = _por_textos("Pares (x, y)", "UN caso individual")
    assert fin["interno"] == "simple → intervalo_y" and fin["cargar"] == {"prediccion": "si"}


def test_asistente_en_la_terminal():
    respuestas = iter(["1", "1", "0", "1", "6", "1", "1"])
    salida = []
    planteo.recorrer_consola(entrada=lambda _: next(respuestas), salida=salida.append)
    texto = "\n".join(salida)
    assert "Cálculo: Ensayo de hipótesis" in texto
    assert "H0) μ ≤ μ0" in texto and "caso = I" in texto
