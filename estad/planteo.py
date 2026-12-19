"""Asistente de planteo: preguntas cortas sobre el enunciado → tema, cálculo, caso y H0, con el porqué.

El árbol se arma acá (una sola fuente) y `web/generar.py` lo escribe en `web/planteo.json` para la app del
celular. El menú (`python -m estad planteo`) y la interfaz gráfica lo recorren con `recorrer_consola` y
`arbol()`. Sigue las convenciones del apunte de Dopazo: criterio optimista (control/recepción), pesimista
(inversión) y «a la luz de los datos»; caso I = H0 con ≤, caso II = H0 con ≥, caso III = bilateral.

Cada nodo: {"pregunta", "ayuda", "opciones": [{"texto", "porque", "ir": id} | {"texto", "porque", "fin": resultado}]}.
Cada resultado: {"modulo", "interno", "planteo": [...], "cargar": {parámetro: texto}, "consejos": [...]}.
"""
from __future__ import annotations

MODULOS = ["media", "varianza", "bernoulli", "comp_varianzas", "comp_medias", "chi2", "regresion"]

_N: dict[str, dict] = {}


def _nodo(id_, pregunta, opciones, ayuda=""):
    assert id_ not in _N, id_
    _N[id_] = {"pregunta": pregunta, "ayuda": ayuda, "opciones": opciones}


def _ir(texto, destino, porque=""):
    return {"texto": texto, "porque": porque, "ir": destino}


def _fin(texto, porque, modulo, interno, planteo=(), cargar=None, consejos=()):
    return {"texto": texto, "porque": porque, "fin": {
        "modulo": modulo, "interno": interno, "planteo": list(planteo),
        "cargar": dict(cargar or {}), "consejos": list(consejos)}}


# ---------- consejos que se repiten ----------
SIGMA_O_S = ("¿σ o S? Si el enunciado da el desvío poblacional («registros históricos», «σ conocido», «puede "
             "considerarse poblacional») cargá `sigma` y se usa Z. Si solo tenés el desvío de la muestra, cargá `S` "
             "y se usa t con ν = n − 1.")
LOTE_N = "Si es un lote o población chica («un lote de 500 piezas»), cargá `N`: el desvío se corrige con √((N − n)/N)."
DATOS_SUELTOS = ("Si te dan los datos sueltos, cargalos en `datos` y dejá x̄, n y S vacíos: se calculan solos. "
                 "Con una tabla de frecuencias, sacá x̄ y S con `chi2.media_desvio_agrupados(marcas, frec)` (Python).")
N_ARRIBA = "El n siempre se redondea hacia arriba. Si ya tenés una muestra, cargá `n_actual` para ver cuántos más hacen falta."
SOBRE = "Cargá `sobre: desvio` si el enunciado habla de σ, o `sobre: varianza` si habla de σ²."

# Parámetro de cada tema: símbolo, valor de referencia y ejemplos para las preguntas de dirección.
PARAM = {
    "media": {"th": "μ", "th0": "μ0", "nombre": "la media",
              "mayor_malo": "impurezas, consumo, tiempo de espera, peso de más",
              "menor_malo": "contenido neto, resistencia, duración, rendimiento",
              "mayor_bueno": "rinde, produce o dura más", "menor_bueno": "cuesta, consume o tarda menos"},
    "varianza": {"th": "σ²", "th0": "σ0²", "nombre": "la variabilidad",
                 "mayor_malo": "la variabilidad supera lo permitido por la especificación",
                 "menor_malo": "hace falta cierta dispersión mínima (es raro)",
                 "mayor_bueno": "más dispersión conviene (es raro)", "menor_bueno": "la máquina o el método nuevo es más parejo"},
    "bernoulli": {"th": "p", "th0": "p0", "nombre": "la proporción",
                  "mayor_malo": "porcentaje de defectuosos, de fallas, de reclamos",
                  "menor_malo": "porcentaje de aprobados, de clientes satisfechos, de piezas buenas",
                  "mayor_bueno": "la campaña aumenta el porcentaje de interesados o de compradores",
                  "menor_bueno": "el método nuevo baja el porcentaje de defectuosos"},
}


def _hip(tema, caso):
    th, th0 = PARAM[tema]["th"], PARAM[tema]["th0"]
    return {"I": f"H0) {th} ≤ {th0}   H1) {th} > {th0}",
            "II": f"H0) {th} ≥ {th0}   H1) {th} < {th0}",
            "III": f"H0) {th} = {th0}   H1) {th} ≠ {th0}"}[caso]


COLA = {"I": "Zona de rechazo en la cola derecha, con todo α (se rechaza si el estimador sale muy grande).",
        "II": "Zona de rechazo en la cola izquierda, con todo α (se rechaza si el estimador sale muy chico).",
        "III": "Dos zonas de rechazo, α/2 en cada cola."}


def _criterio(pref, tema, interno, con_criterio, extra=(), cargar_extra=None, etiqueta=""):
    """Agrega los nodos «¿desde qué punto de vista?» y «¿en qué dirección?» y devuelve el id de entrada."""
    P = PARAM[tema]
    th, th0 = P["th"], P["th0"]
    tit = f" ({etiqueta})" if etiqueta else ""

    def fin(texto, porque, caso, crit, lineas):
        cargar = {"caso": caso, **(cargar_extra or {})}
        if con_criterio:
            cargar["criterio"] = crit
        return _fin(texto, porque, tema, interno,
                    [_hip(tema, caso)] + lineas + [COLA[caso]], cargar, list(extra))

    _nodo(f"{pref}_dir_opt", f"Control o recepción: ¿qué sería NO cumplir?{tit}", [
        fin(f"Que {th} real sea MAYOR que {th0} (ej.: {P['mayor_malo']})",
            f"Con criterio optimista H0 supone que se cumple: {th} ≤ {th0}. Se rechaza solo si la muestra da "
            f"un valor bastante mayor.", "I", "optimista",
            ["Criterio optimista (control o recepción): H0 supone que el proceso o el lote cumple."]),
        fin(f"Que {th} real sea MENOR que {th0} (ej.: {P['menor_malo']})",
            f"Con criterio optimista H0 supone que se cumple: {th} ≥ {th0}. Se rechaza solo si la muestra da "
            f"un valor bastante menor.", "II", "optimista",
            ["Criterio optimista (control o recepción): H0 supone que el proceso o el lote cumple."]),
    ], "Pensá qué te preocupa detectar: eso va en H1. H0 es «está todo bien».")
    _nodo(f"{pref}_dir_pes", f"Inversión o cambio: ¿qué tendría que pasar para que convenga?{tit}", [
        fin(f"Que {th} sea MAYOR que {th0} (ej.: {P['mayor_bueno']})",
            f"Con criterio pesimista H0 supone que no conviene: {th} ≤ {th0}. Solo se invierte si la muestra "
            f"prueba que es mayor.", "I", "pesimista",
            ["Criterio pesimista (inversión): H0 supone que no conviene; lo que hay que probar va en H1."]),
        fin(f"Que {th} sea MENOR que {th0} (ej.: {P['menor_bueno']})",
            f"Con criterio pesimista H0 supone que no conviene: {th} ≥ {th0}. Solo se invierte si la muestra "
            f"prueba que es menor.", "II", "pesimista",
            ["Criterio pesimista (inversión): H0 supone que no conviene; lo que hay que probar va en H1."]),
    ], "Lo que justificaría gastar plata o cambiar va en H1: hay que probarlo.")
    _nodo(f"{pref}_dir_luz", f"«A la luz de los datos»: ¿cómo salió la muestra respecto de {th0}?{tit}", [
        fin("El estimador de la muestra salió MAYOR que el valor de referencia",
            "A la luz de los datos se ensaya unilateral en la dirección que muestran los datos: H1 dice «mayor».",
            "I", "", ["«A la luz de los datos»: unilateral hacia donde apunta la muestra."]),
        fin("Salió MENOR que el valor de referencia",
            "A la luz de los datos se ensaya unilateral en la dirección que muestran los datos: H1 dice «menor».",
            "II", "", ["«A la luz de los datos»: unilateral hacia donde apunta la muestra."]),
    ], "Compará x̄, S² o p̂ = r/n con el valor del enunciado.")
    igual = fin("Tiene que ser exactamente igual a un valor (una medida de ajuste o calibración) y se plantea antes de muestrear",
                "Igualdad planteada a priori → caso III (bilateral). El apunte dice que en varianzas y proporciones "
                "casi nunca tiene sentido.", "III", "", ["Bilateral a priori: se rechaza si se aleja para cualquier lado."])
    _nodo(f"{pref}_crit", f"¿Desde qué punto de vista se plantea el ensayo?{tit}", [
        _ir("Control de calidad o recepción: «¿se acepta el lote?», «¿cumple la especificación?», «¿hay que detener "
            "o ajustar el proceso?»", f"{pref}_dir_opt",
            "Control o recepción → criterio optimista: H0 supone que cumple."),
        _ir("Inversión, cambio o mejora: «¿conviene comprar / cambiar / adoptar…?», «¿se justifica…?», «¿se recomienda "
            "lanzar…?»", f"{pref}_dir_pes",
            "Inversión → criterio pesimista: H0 supone que no conviene."),
        _ir("Ya tenés la muestra y preguntan «¿se puede afirmar…?», «a la luz de los datos», «¿existen diferencias?» "
            "sin control ni inversión", f"{pref}_dir_luz",
            "Sin criterio claro y con la muestra a la vista → «a la luz de los datos»."),
        igual,
        _ir("No me doy cuenta", f"{pref}_crit_ayuda", "El criterio sale de qué pasa si el ensayo da que sí."),
    ], "Releé el contexto del enunciado: quién decide y qué está en juego.")
    _nodo(f"{pref}_crit_ayuda", f"Pensá qué pasa si la respuesta es «sí»{tit}", [
        _ir("Hay que gastar plata o cambiar algo (comprar, reemplazar, invertir, adoptar un método nuevo)",
            f"{pref}_dir_pes", "Si el «sí» implica invertir o cambiar → criterio pesimista: hay que probarlo."),
        _ir("Se revisa algo que ya existe para ver si cumple (un lote que llega, una máquina o un proceso que ya funciona)",
            f"{pref}_dir_opt", "Si se controla algo que ya está → criterio optimista: se supone que cumple."),
        _ir("Nada de eso: solo preguntan si con esta muestra se puede afirmar algo", f"{pref}_dir_luz",
            "Sin decisión de por medio → «a la luz de los datos», unilateral hacia donde apunta la muestra."),
        igual,
    ], "El criterio sale del contexto: quién decide y qué hace si el ensayo da que sí.")
    return f"{pref}_crit"


def _armar():
    _N.clear()

    # ---------------- Tema I: media ----------------
    m_ens = _criterio("m_ens", "media", "ensayo", True, [SIGMA_O_S, LOTE_N, DATOS_SUELTOS])
    m_beta = _criterio("m_beta", "media", "beta", False,
                       ["El ensayo es el mismo del que te piden β: elegí el caso igual que para el ensayo. "
                        "Cargá `mu1` (el valor real supuesto). β necesita σ conocido: con σ desconocido el apunte no lo desarrolla."],
                       etiqueta="para calcular β")
    _nodo("media_obj", "¿Qué te piden sobre la media?", [
        _fin("Estimar entre qué valores está la media (límites de confianza)",
             "«Estimar» o «entre qué valores» → intervalo bilateral: α/2 en cada cola.",
             "media", "intervalo", ["P(A ≤ μ ≤ B) = 1 − α, con A y B = x̄ ∓ e."], {"unilateral": ""}, [SIGMA_O_S, LOTE_N]),
        _fin("El valor MÍNIMO que se puede garantizar",
             "«Como mínimo» → un solo límite (inferior): todo α en una cola, cuantil 1 − α.",
             "media", "intervalo", ["P(μ ≥ A) = 1 − α."], {"unilateral": "inferior"}, [SIGMA_O_S, LOTE_N]),
        _fin("El valor MÁXIMO (como mucho, a lo sumo)",
             "«Como máximo» → un solo límite (superior): todo α en una cola, cuantil 1 − α.",
             "media", "intervalo", ["P(μ ≤ B) = 1 − α."], {"unilateral": "superior"}, [SIGMA_O_S, LOTE_N]),
        _fin("Estimar el TOTAL de un lote (la suma de todos los valores)",
             "El total es N·μ: se estima la media con población finita y se multiplican los límites por N.",
             "media", "intervalo", ["P(N·A ≤ τ ≤ N·B) = 1 − α."], {"unilateral": ""},
             ["Cargá `N`. Mirá `A_total` y `B_total`.", SIGMA_O_S]),
        _fin("¿Cuántos datos hacen falta para un error de ±e?",
             "El error es la semiamplitud del intervalo: se despeja n de e = Z·σ/√n (o t·S/√n, iterando).",
             "media", "n_para_error", ["n = (Z(1−α/2)·σ/e)², hacia arriba."], {}, [N_ARRIBA, SIGMA_O_S, LOTE_N]),
        _ir("¿Se puede afirmar / asegurar / aconsejar algo sobre la media? (ensayo)", m_ens,
            "«¿Se puede asegurar…?» → ensayo de hipótesis a priori (valor crítico x̄c)."),
        _ir("La probabilidad de detectar (o de no detectar) si la media real fuera μ1 (β y potencia)", m_beta,
            "β = probabilidad de no rechazar H0 cuando es falsa; depende del caso del ensayo."),
        _fin("¿Qué n hace falta para detectar μ1 con probabilidad 1 − β?",
             "Se igualan los dos valores críticos (desde μ0 con α y desde μ1 con β) y se despeja n.",
             "media", "n_alfa_beta", ["n = [(Z(1−α) + Z(1−β))·σ/(μ1 − μ0)]², hacia arriba."], {},
             [N_ARRIBA, "`caso: auto` elige I o II según μ1 > μ0 o μ1 < μ0; si el ensayo es bilateral, cargá `caso: III`."]),
        _fin("¿Con qué riesgo se podría afirmar lo que muestra la muestra? (α* a posteriori)",
             "α* es la probabilidad de obtener un x̄ tan extremo si H0 fuera cierta.",
             "media", "alfa_posteriori", ["Se rechazaría H0 con cualquier α mayor que α*."], {}, [SIGMA_O_S]),
    ], "Buscá el verbo de la pregunta: estimar, cuántos, ¿se puede asegurar?, probabilidad de detectar…")

    # ---------------- Tema II: varianza ----------------
    v_ens = _criterio("v_ens", "varianza", "ensayo", True,
                      ["El ensayo es sobre σ²: cargá σ0 y S, el programa los eleva al cuadrado.",
                       "Si te piden β, cargá además `sigma1`."])
    _nodo("var_obj", "¿Qué te piden sobre la variabilidad?", [
        _fin("Estimar entre qué valores está la varianza o el desvío",
             "Intervalo bilateral con la Chi-Cuadrado: (n−1)S²/σ² ~ χ² con ν = n − 1.",
             "varianza", "intervalo", ["A = (n−1)S²/χ²(1−α/2; ν); B = (n−1)S²/χ²(α/2; ν)."], {"unilateral": ""}, [SOBRE]),
        _fin("El desvío o la varianza MÁXIMA (con riesgo α)",
             "«Máximo» → un solo límite superior: B = (n−1)S²/χ²(α; ν).",
             "varianza", "intervalo", ["P(σ² ≤ B) = 1 − α."], {"unilateral": "superior"}, [SOBRE]),
        _fin("El desvío o la varianza MÍNIMA",
             "«Mínimo» → un solo límite inferior: A = (n−1)S²/χ²(1−α; ν).",
             "varianza", "intervalo", ["P(σ² ≥ A) = 1 − α."], {"unilateral": "inferior"}, [SOBRE]),
        _fin("¿Cuántos datos para que el límite superior sea R veces el inferior?",
             "Con varianzas la precisión se mide con la relación R = B/A; ν sale de la ecuación de García.",
             "varianza", "n_relacion", ["ν = (2/9)(a + √(a² + 1))²; n = ν + 1, hacia arriba."], {},
             ["Si R es sobre el desvío, cargá `sobre: desvio` y el programa lo eleva al cuadrado.",
              "Si piden disminuir un X % la relación del intervalo anterior, dejá R vacío y cargá `A`, `B` y `reduccion`.",
              N_ARRIBA]),
        _ir("¿La variabilidad supera lo permitido? ¿Es más pareja? (ensayo)", v_ens,
            "«¿Se puede asegurar…?» sobre σ → ensayo con la Chi-Cuadrado (valor crítico Sc²)."),
        _fin("¿Qué n hace falta para detectar σ1 con probabilidad 1 − β?",
             "Se usa García con a = (Z(1−α) + Z(1−β)·∛R)/(2(∛R − 1)) y R = σ1²/σ0² (o al revés).",
             "varianza", "n_alfa_beta", ["n = ν + 1, hacia arriba."], {}, [N_ARRIBA]),
    ], "Variabilidad, dispersión, uniformidad, «más parejo» → todo es sobre σ o σ².")

    # ---------------- una muestra medida ----------------
    _nodo("una_param", "¿La pregunta es sobre el promedio o sobre la variabilidad?", [
        _ir("Sobre el promedio (o «un X % más» de algo que se mide)", "media_obj",
            "Valores medidos y pregunta sobre el promedio → Tema I (media)."),
        _ir("Sobre la variabilidad, el desvío o lo «parejo» de los valores", "var_obj",
            "Valores medidos y pregunta sobre la dispersión → Tema II (varianza)."),
    ])

    v_beta = _criterio("v_beta", "varianza", "ensayo", True,
                       ["Cargá `sigma1` (el desvío real supuesto) además de σ0, n y α: el resultado trae β y la potencia.",
                        "El ensayo es el mismo del que te piden β: elegí el caso igual que para el ensayo."],
                       etiqueta="para calcular β")

    # ---------------- Tema III: Bernoulli ----------------
    b_beta = _criterio("b_beta", "bernoulli", "ensayo", True,
                       ["Cargá `p1` (la proporción real supuesta) además de p0, n y α: el resultado trae β y la potencia.",
                        "El ensayo es el mismo del que te piden β: elegí el caso igual que para el ensayo."],
                       etiqueta="para calcular β")
    b_ens = _criterio("b_ens", "bernoulli", "ensayo", True,
                      ["Cargá `r` (cuántos cumplen) y `n`. Si piden β, cargá `p1`.",
                       "«Aumento de 3 puntos» es p1 = p0 + 0,03, no p0·1,03."])
    b_post = _criterio("b_post", "bernoulli", "alfa_posteriori", False,
                       ["α* = Gb(r/n; p0) en el caso I o Fb(r/n; p0) en el caso II."], etiqueta="para α*")
    _nodo("bern_plan", "¿Cómo te piden armar el plan de muestreo (n y rc para α y β)?", [
        _fin("Exacto, con la binomial (o no dice nada)",
             "Se buscan n y rc que cumplan a la vez Gb(rc/n; p0) ≤ α y Fb(rc − 1/n; p1) ≤ β.",
             "bernoulli", "plan_exacto", ["H0) p ≤ p0 (AQL, riesgo del proveedor α)   H1) p = p1 (LTPD, riesgo del comprador β)."],
             {}, ["«Se acepta si r ≤ c» significa rc = c + 1."]),
        _fin("Por aproximación Normal",
             "n = [(Z(1−α)√(p0q0) + Z(1−β)√(p1q1))/(p1 − p0)]² y después rc exacto con ese n.",
             "bernoulli", "n_normal", [], {}, [N_ARRIBA]),
        _fin("Por aproximación de Poisson",
             "Se usa García con R = p1/p0 para hallar rc y después n = máx de las dos ecuaciones (apunte, pp. 46-47).",
             "bernoulli", "n_poisson", [], {}, [N_ARRIBA]),
    ])
    _nodo("bern_obj", "¿Qué te piden sobre la proporción?", [
        _fin("Estimar el porcentaje (entre qué valores está p)",
             "Intervalo exacto con la binomial: Gb(r/n; A) = α/2 y Fb(r/n; B) = α/2.",
             "bernoulli", "intervalo", ["P(A ≤ p ≤ B) = 1 − α."], {"unilateral": ""},
             ["Si piden el porcentaje de los que NO cumplen, cargá r = n − (los que cumplen)."]),
        _fin("El porcentaje MÁXIMO (fracción defectuosa máxima)",
             "«Máximo» → un solo límite superior: Fb(r/n; B) = α.",
             "bernoulli", "intervalo", ["P(p ≤ B) = 1 − α."], {"unilateral": "superior"}),
        _fin("El porcentaje MÍNIMO",
             "«Mínimo» → un solo límite inferior: Gb(r/n; A) = α.",
             "bernoulli", "intervalo", ["P(p ≥ A) = 1 − α."], {"unilateral": "inferior"}),
        _fin("¿Cuántas unidades para un error de ±e?",
             "Para calcular n se usa la aproximación Normal: e = Z·√(p̂(1−p̂)/(n−1)).",
             "bernoulli", "n_estimar", ["n = (Z(1−α/2)/e)²·p̂(1−p̂) + 1, hacia arriba."], {},
             ["Si no hay p̂ (muestra piloto), usá p_hat = 0,5: da el n más grande.", N_ARRIBA]),
        _fin("¿Cuántas unidades para que el límite superior sea R veces el inferior?",
             "Precisión medida con R = B/A, por la Normal o por Poisson.",
             "bernoulli", "n_relacion", [], {}, [N_ARRIBA]),
        _fin("¿Qué aproximación corresponde (Normal o Poisson)?",
             "Normal si np > 10 y n(1−p) > 10; Poisson si p ≤ 0,005; si se cumplen las dos o ninguna, Mermoz.",
             "bernoulli", "elegir_aproximacion", [], {}, ["En un ensayo, usá el menor entre p0 y p1."]),
        _ir("¿Se puede afirmar que el porcentaje cumple / mejoró / es mayor? (ensayo)", b_ens,
            "Ensayo exacto con la binomial: se busca rc con Gb(rc/n; p0) ≤ α (caso I) o Fb(rc/n; p0) ≤ α (caso II)."),
        _ir("¿Con qué riesgo se podría afirmar? (α* a posteriori)", b_post,
            "α* es la probabilidad binomial de un r tan extremo si H0 fuera cierta."),
        _ir("Armar un plan de muestreo: cuántos revisar y con cuántos defectuosos rechazar", "bern_plan",
            "Plan = (n, rc) que cumple α para p0 (AQL) y β para p1 (LTPD)."),
        _fin("Te dan un plan (n, c) y preguntan el AQL, el LTPD o los riesgos α y β",
             "α = Gb(rc/n; AQL) y β = Fb(rc − 1/n; LTPD): con el riesgo se busca la calidad, y con la calidad, el riesgo.",
             "bernoulli", "aql_ltpd", [], {}, ["«Se acepta si r ≤ c» → rc = c + 1."]),
    ], "Se cuenta cuántos cumplen algo → proporción p = r/n.")

    # ---------------- Tema IV: comparación de varianzas ----------------
    _nodo("cv_obj", "¿Qué te piden sobre las dos variabilidades?", [
        _fin("¿Se pueden suponer varianzas iguales? (paso previo a comparar medias)",
             "Prueba F con α = 10 % y el S mayor en el numerador: si se rechaza, Welch; si no, amalgamado.",
             "comp_varianzas", "prueba_F_previa", ["H0) σmayor ≤ σmenor   H1) σmayor > σmenor   (α = 0,10)."], {},
             ["En Comparar medias con `metodo: auto` esta prueba se hace sola."]),
        _fin("¿Una es más pareja (menos variable) que la otra?",
             "Lo que se quiere probar va en H1. Con la población 1 = la que sospechás MÁS variable, queda siempre caso I.",
             "comp_varianzas", "ensayo", ["H0) σ1 ≤ σ2   H1) σ1 > σ2   (φ = σ1/σ2, φ0 = 1).", COLA["I"]],
             {"caso": "I", "phi0": "1"},
             ["Población 1 = la de mayor S (o la que querés probar más variable). Si se rechaza, la 2 es más pareja.",
              "j²/φ² ~ F(ν1; ν2), con los grados del numerador primero."]),
        _fin("El desvío de una supera al de la otra en más de un X %",
             "«Supera en X %» → φ0 = 1 + X/100 y caso I.",
             "comp_varianzas", "ensayo", ["H0) σ1 ≤ φ0·σ2   H1) σ1 > φ0·σ2.", COLA["I"]], {"caso": "I"},
             ["Población 1 = la que supera. Cargá `phi0` = 1 + X/100 (ej. 20 % → 1,2)."]),
        _fin("El desvío de una es menor que el de la otra en más de un X %",
             "«Menor en X %» → φ0 = 1 − X/100 y caso II.",
             "comp_varianzas", "ensayo", ["H0) σ1 ≥ φ0·σ2   H1) σ1 < φ0·σ2.", COLA["II"]], {"caso": "II"},
             ["Población 1 = la que querés probar menor (ej. la propuesta). Cargá `phi0` = 1 − X/100 (ej. 20 % → 0,8)."]),
        _fin("Estimar la relación entre los desvíos (o las varianzas)",
             "Intervalo con la F: A = j²/F(1−α/2; ν1; ν2), B = j²/F(α/2; ν1; ν2).",
             "comp_varianzas", "intervalo", [], {}, [SOBRE]),
        _fin("La probabilidad de detectar si la relación real fuera φ1 (β)",
             "β se calcula sobre el mismo ensayo: elegí el caso como en el ensayo y cargá `phi1`.",
             "comp_varianzas", "ensayo", [], {}, ["Cargá `phi1`. El caso es el del ensayo (casi siempre I)."]),
        _fin("¿Qué n (igual en las dos) para α y β?",
             "García con R = φ1²/φ0², como en el Tema II.",
             "comp_varianzas", "n_alfa_beta", [], {}, [N_ARRIBA]),
        _fin("¿Qué n (igual en las dos) para que B/A = R?",
             "Precisión del intervalo de φ medida con la relación entre límites.",
             "comp_varianzas", "n_relacion", [], {},
             ["Si piden achicar la relación de un intervalo anterior («a la mitad»), dejá R vacío y cargá `A`, `B` y "
              "`reduccion` (a la mitad → 0,5).", N_ARRIBA]),
    ], "φ = σ1/σ2 es el parámetro y j = S1/S2 su estimador.")

    # ---------------- Tema V: comparación de medias ----------------
    def cm(f, desc):
        nodo = f"cm_obj_{f}"
        base = [f"Datos: {desc}."]
        pob = "Población 1 = la de MAYOR promedio en la muestra."
        ops = [
            _fin("¿Existen diferencias? ¿Cuál es mayor? (ya viste los datos)",
                 "A la luz de los datos: unilateral hacia donde apuntan los promedios. Poniendo como población 1 "
                 "la de mayor promedio, siempre es caso I.",
                 "comp_medias", f, ["H0) δ = μ1 − μ2 ≤ 0   H1) δ > 0.", COLA["I"]], {"caso": "I", "conf": ""},
                 [pob, "Si d sale negativo, invertiste las poblaciones: cambialas y volvé a resolver."] + base),
            _fin("Probar que una es mayor que la otra (inversión o mejora planteada antes)",
                 "Lo que se quiere probar va en H1: población 1 = la que querés probar mayor → caso I.",
                 "comp_medias", f, ["H0) μ1 ≤ μ2   H1) μ1 > μ2.", COLA["I"]], {"caso": "I", "conf": ""},
                 ["Población 1 = la que querés probar que es mayor (ej. el método nuevo)."] + base),
            _fin("Probar que una supera a la otra en AL MENOS X unidades",
                 "La diferencia de la H0 deja de ser 0: δ0 = X.",
                 "comp_medias", f, ["H0) μ1 − μ2 ≤ δ0   H1) μ1 − μ2 > δ0.", COLA["I"]], {"caso": "I", "conf": ""},
                 ["Población 1 = la que supera. Cargá `delta0` = X."] + base),
            _fin("Probar que una supera a la otra en más de un X %",
                 "Comparación porcentual: δ* = μ1 − h·μ2 con h = 1 + X/100.",
                 "comp_medias", f, ["H0) μ1 ≤ h·μ2   H1) μ1 > h·μ2.", COLA["I"]], {"caso": "I", "conf": ""},
                 ["Población 1 = la que supera. Cargá `h` = 1 + X/100 (ej. 1 % → 1,01)."] + base),
            _fin("Probar que una es menor que la otra en más de un X % (disminuyó más de un X %)",
                 "δ* = μ1 − h·μ2 con h = 1 − X/100 y la población 1 = la que bajó → caso II.",
                 "comp_medias", f, ["H0) μ1 ≥ h·μ2   H1) μ1 < h·μ2.", COLA["II"]], {"caso": "II", "conf": ""},
                 ["Población 1 = la que disminuyó (ej. después). Cargá `h` = 1 − X/100 (ej. 30 % → 0,70)."] + base),
            _fin("¿Son iguales? (planteado a priori, antes de ver los datos)",
                 "Igualdad a priori → caso III, α/2 por cola.",
                 "comp_medias", f, ["H0) μ1 = μ2   H1) μ1 ≠ μ2.", COLA["III"]], {"caso": "III", "conf": ""}, base),
            _fin("Estimar la diferencia (entre qué valores)",
                 "Solo estimación: con `conf` y SIN caso ni α el programa no ensaya.",
                 "comp_medias", f, ["P(A ≤ μ1 − μ2 ≤ B) = 1 − α."], {"caso": "", "alpha": "", "unilateral": ""},
                 ["«De B respecto de A» → población 1 = B.", "Cargá `conf`."] + base),
            _fin("La diferencia MÍNIMA esperada o garantizada",
                 "«Mínima» → un solo límite inferior, cuantil 1 − α.",
                 "comp_medias", f, ["P(μ1 − μ2 ≥ A) = 1 − α."], {"caso": "", "alpha": "", "unilateral": "inferior"},
                 ["«De B respecto de A» → población 1 = B. Cargá `conf`.",
                  "Si el mínimo da negativo, se lee al revés: B podría estar por debajo de A."] + base),
            _fin("La diferencia MÁXIMA esperada",
                 "«Máxima» → un solo límite superior, cuantil 1 − α.",
                 "comp_medias", f, ["P(μ1 − μ2 ≤ B) = 1 − α."], {"caso": "", "alpha": "", "unilateral": "superior"},
                 ["«De B respecto de A» → población 1 = B. Cargá `conf`."] + base),
        ]
        if f == "comparar":
            ops.append(_fin("El porcentaje mínimo que se puede garantizar («supera en al menos un ...%»)",
                            "Se busca el h que deja d* justo en el valor crítico (caso I).",
                            "comp_medias", "h_minimo", [], {}, ["Población 1 = la mayor."]))
        ops.append(_fin("¿Cuántos datos (iguales en los dos grupos) para un error e?",
                        "Se despeja n del error de la diferencia, iterando con t.",
                        "comp_medias", "n_para_error", [], {"metodo": "apareadas"} if f == "apareadas" else {},
                        [N_ARRIBA, "Con grupos independientes, `metodo` amalgamado o welch según la prueba F."]))
        _nodo(nodo, "¿Qué te piden sobre los dos promedios?", ops,
              "δ = μ1 − μ2. La prueba F previa (amalgamado o Welch) se hace sola.")
        return nodo

    _nodo("cm_datos", "¿Cómo vienen los datos de los dos grupos?", [
        _ir("x̄, S y n de cada grupo", cm("comparar", "x̄, S y n de cada grupo → «Comparar μ1 y μ2 (con x̄ y S)»"),
            "Con los resúmenes de cada muestra → Comparar con x̄ y S."),
        _ir("Una tabla de frecuencias con las mismas clases para los dos grupos",
            cm("comparar_agrupados", "marcas de clase y frecuencias de cada grupo → «tabla de frecuencias»"),
            "Tabla común → el programa saca x̄ y S de cada grupo."),
        _ir("La misma unidad medida dos veces o en pareja (misma persona antes/después, misma pieza con dos métodos)",
            cm("apareadas", "los dos valores de cada unidad, en el mismo orden → «muestras apareadas»"),
            "Mismo individuo → muestras apareadas: se trabaja con las diferencias dᵢ y ν = n − 1."),
        _ir("Uno de los grupos tiene la media POBLACIONAL conocida (un valor histórico, no una muestra)", "media_obj",
            "Si una media es poblacional, no es una comparación: es un ensayo del Tema I con μ0 = ese valor."),
    ], "Si cada dato de un grupo tiene su «pareja» en el otro (misma unidad), son apareadas.")
    _nodo("dos_tipo", "¿La pregunta es sobre los promedios o sobre la variabilidad?", [
        _ir("Cuál tiene mayor promedio, o cuánto más (unidades o %)", "cm_datos",
            "Dos muestras medidas y pregunta sobre el promedio → Tema V."),
        _ir("Cuál es más pareja, o la relación entre los desvíos", "cv_obj",
            "Dos muestras medidas y pregunta sobre la dispersión → Tema IV (F de Fisher)."),
    ])

    # ---------------- Tema VI: Chi-Cuadrado ----------------
    chi_cons = ["Condiciones: Fe ≥ 5 en cada celda o clase (si no, se amalgama) y n ≥ 60.",
                "Siempre cola derecha: se rechaza H0 si χ²obs > χ²(1−α; ν)."]
    _nodo("cont_tipo", "¿Qué representa la tabla?", [
        _fin("UNA muestra clasificada por dos características (¿hay relación entre A y B?, ¿las fallas dependen del turno?)",
             "Una sola muestra con dos clasificaciones → prueba de independencia.",
             "chi2", "contingencia", ["H0) Las dos características son independientes.", "ν = (R − 1)(C − 1)."],
             {"tipo": "independencia"}, ["Cargá la tabla de valores observados, una fila por renglón."] + chi_cons),
        _fin("VARIAS muestras o grupos (turnos, procedimientos) y cuántos de cada uno caen en cada categoría",
             "Varias poblaciones con la misma clasificación → prueba de consistencia (¿las proporciones son iguales?).",
             "chi2", "contingencia", ["H0) Las proporciones son las mismas en todos los grupos.", "ν = (R − 1)(C − 1)."],
             {"tipo": "consistencia"},
             ["«¿Existen diferencias en el porcentaje de piezas con X?» → tabla con X / sin X, una columna por grupo."] + chi_cons),
    ])
    _nodo("ajuste_tipo", "¿Con qué modelo te piden comparar?", [
        _fin("Con probabilidades que da el enunciado (patrón histórico, dado equilibrado, reparto uniforme)",
             "Las probabilidades no se estiman con los datos → p = 0 y ν = k − 1.",
             "chi2", "bondad_ajuste", ["H0) Los datos siguen el modelo dado.", "ν = k − 1 − p con p = 0."],
             {"p_estimados": "0"}, chi_cons),
        _fin("Con una Poisson (conteos por unidad de tiempo o espacio: reclamos por día, fallas por metro)",
             "Se estima λ = x̄ con los datos → p = 1.",
             "chi2", "ajuste_poisson", ["H0) Los datos siguen una Poisson.", "ν = k − 1 − 1."], {},
             ["En `valores` el último es «o más»."] + chi_cons),
        _fin("Con una Binomial (cuántos defectuosos hay en muestras de tamaño fijo)",
             "Se estima p̂ = Σ(r·f)/(n·Σf) → p = 1. Las probabilidades se calculan con esa binomial.",
             "chi2", "bondad_ajuste", ["H0) Los datos siguen una Binomial.", "ν = k − 1 − 1."], {"p_estimados": "1"},
             ["Calculá las probabilidades P(r) de la Binomial(n, p̂) y cargalas en `probabilidades` "
              "(o usá Python: ver la guía, Tema VI)."] + chi_cons),
        _fin("Con un modelo continuo (Normal, Gamma, Exponencial, Log-normal, Weibull…) y datos en intervalos",
             "Los parámetros se estiman por momentos con los datos agrupados → p = cantidad de parámetros.",
             "chi2", "ajuste_continuo", ["H0) Los datos siguen el modelo elegido.", "ν = k − 1 − p (Normal y Gamma p = 2; Exponencial p = 1)."],
             {}, ["Cargá todos los límites de la tabla, o solo los internos y las marcas: el programa agrega las "
                  "clases de las colas con Fo = 0 (apunte, VI-14).", "Si el enunciado da los parámetros, cargalos en `params` (p = 0)."] + chi_cons),
    ], "Bondad de ajuste: H0 dice que los datos siguen el modelo; si no se rechaza, el modelo es un buen candidato.")

    # ---------------- Temas VII y VIII: regresión ----------------
    _nodo("reg_tipo", "¿Qué te piden sobre la relación entre x e y?", [
        _fin("La recta, si existe relación, si el modelo es válido",
             "Primero se ajusta y se valida: existencia (|tc| > t(1−α; n−2) y |r| ≥ 0,7) y r² mínimo según el campo.",
             "regresion", "simple → ajuste", ["H0) β1 = 0 (no hay relación lineal)   H1) β1 ≠ 0."], {},
             ["Cargá `campo`: social 0,4 · econometría 0,6 · industrial 0,8 · cualquiera 0,9.",
              "Las demás consultas «Simple: …» usan la misma recta: cargá x e y una vez."]),
        _fin("Cuánto aumenta y por cada unidad de x (estimar la pendiente β1)",
             "Intervalo para β1: b1 ∓ t(1−α/2; n−2)·Sb1.",
             "regresion", "simple → ic_b1", [], {"unilateral": ""}, ["Si piden la influencia mínima o máxima, cargá `unilateral`."]),
        _fin("Probar que la pendiente supera un valor («cada $1 aumenta las ventas en más de 2,5»)",
             "Ensayo sobre β1 con valor crítico b1c = β10 + t(1−α; n−2)·Sb1.",
             "regresion", "simple → ensayo_b1", ["H0) β1 ≤ β10   H1) β1 > β10.", COLA["I"]], {"caso": "I"},
             ["Cargá `beta10` = el valor del enunciado. Si hay que probar que es menor, caso II."]),
        _fin("Estimar la correlación poblacional ρ",
             "Intervalo con la transformación Z de Fisher.",
             "regresion", "simple → ic_rho", [], {}),
        _fin("El valor MEDIO de y para un x dado («ventas medias si se gastan 6»)",
             "Intervalo para la ley promedio (sin el «1 +» dentro de la raíz).",
             "regresion", "simple → intervalo_y", [], {"prediccion": "no"}, ["Cargá `x0`. «Mínimo» o «máximo» → `unilateral`."]),
        _fin("El valor de UN caso individual («las ventas de un mes», «una pieza»)",
             "Intervalo de predicción: más ancho, lleva «1 +» dentro de la raíz.",
             "regresion", "simple → intervalo_y", [], {"prediccion": "si"}, ["Cargá `x0`. «Mínimo» o «máximo» → `unilateral`."]),
        _fin("Qué modelo ajusta mejor (lineal, doble log, log-lineal…)",
             "Se ajustan los modelos linealizables y se elige el de mayor |r|.",
             "regresion", "comparar_modelos", [], {}),
        _fin("Una recta que pase por el origen (b0 = 0)", "Modelo sin ordenada al origen.",
             "regresion", "por_origen", [], {}),
        _fin("Varias x: qué variables explican y, qué modelo elegir", "Regresión múltiple: exploratorio (DET, Cp/p) y confirmatorio (t individuales).",
             "regresion", "multiple", [], {}, ["Cargá `X` con una fila por variable.",
                                                "Descartan: DET ≤ 0,1 o Cp/p ≥ 5. Decide la t de cada variable."]),
    ])

    # ---------------- inicio ----------------
    _nodo("datos", "¿Cómo son los datos del problema?", [
        _ir("Valores MEDIDOS de una sola muestra (kg, horas, ppm, litros…)", "una_param",
            "Una muestra de valores que se miden → Tema I (promedio) o Tema II (variabilidad)."),
        _ir("CONTEOS: cuántos de n cumplen algo (defectuosos, interesados, fallados)", "bern_obj",
            "Se cuenta r de n → proporción p: Tema III (Bernoulli)."),
        _ir("Valores medidos de DOS grupos (dos máquinas, dos procedimientos, antes y después)", "dos_tipo",
            "Dos muestras medidas → Tema IV (varianzas) o Tema V (medias)."),
        _ir("Una tabla de conteos de doble entrada (filas × columnas)", "cont_tipo",
            "Conteos cruzados → Chi-Cuadrado de independencia o de consistencia (Tema VI)."),
        _ir("Frecuencias por clase o categoría, y preguntan si siguen un modelo o un patrón", "ajuste_tipo",
            "«¿Se ajusta a…?», «¿sigue una…?» → bondad de ajuste con Chi-Cuadrado (Tema VI)."),
        _ir("Pares (x, y), o varias x y una y", "reg_tipo",
            "Relación entre variables → regresión (Temas VII y VIII)."),
    ], "Mirá los DATOS, no la pregunta. «Porcentaje» de algo que se mide (ppm, kg) sigue siendo un promedio; "
       "«porcentaje» de unidades que cumplen algo es una proporción.")
    _por_pregunta(m_ens, m_beta, v_ens, v_beta, b_ens, b_beta, b_post)
    return _N


def _dos_grupos(id_, objetivo, porque, planteo, cargar, consejos=()):
    """Nodo «¿cómo vienen los datos de los dos grupos?» que termina en el mismo pedido para cada forma."""
    formas = [("x̄, S y n de cada grupo", "comparar", {}),
              ("Una tabla de frecuencias con las mismas clases para los dos grupos", "comparar_agrupados", {}),
              ("La misma unidad medida dos veces (antes/después, misma pieza con dos métodos): apareadas", "apareadas", {})]
    _nodo(id_, f"{objetivo}: ¿cómo vienen los datos de los dos grupos?", [
        _fin(texto, porque, "comp_medias", f, planteo, {**cargar, **extra}, list(consejos))
        for texto, f, extra in formas
    ], "Si cada dato de un grupo tiene su «pareja» en el otro (misma unidad), son apareadas.")
    return id_


def _por_pregunta(m_ens, m_beta, v_ens, v_beta, b_ens, b_beta, b_post):
    """Entrada por lo que pregunta el enunciado. Hay caminos redundantes a propósito: varias formas de describir
    la misma pregunta llevan al mismo cálculo, para no tener que adivinar dónde entra."""
    POB1 = "«De B respecto de A» → población 1 = B. Cargá `conf` (sin caso ni α: solo estima)."

    # ---- estimar (intervalo bilateral) ----
    dif_est = _dos_grupos("q_est_dif", "Estimar la diferencia de promedios",
                          "Solo estimación: con `conf` y SIN caso ni α el programa no ensaya.",
                          ["P(A ≤ μ1 − μ2 ≤ B) = 1 − α."], {"caso": "", "alpha": "", "unilateral": ""}, [POB1])
    _nodo("q_estimar", "¿Qué hay que estimar?", [
        _fin("El promedio o valor medio de algo que se mide (kg, horas, litros, ppm…)",
             "«Estimar» o «entre qué valores» → intervalo bilateral: α/2 en cada cola.",
             "media", "intervalo", ["P(A ≤ μ ≤ B) = 1 − α, con A y B = x̄ ∓ e."], {"unilateral": ""}, [SIGMA_O_S, LOTE_N]),
        _fin("El TOTAL de un lote (la suma de todos los valores, ej. kg totales del lote)",
             "El total es N·μ: se estima la media con población finita y se multiplican los límites por N.",
             "media", "intervalo", ["P(N·A ≤ τ ≤ N·B) = 1 − α."], {"unilateral": ""},
             ["Cargá `N`. Mirá `A_total` y `B_total`.", SIGMA_O_S]),
        _fin("Un porcentaje o proporción (defectuosos, interesados, hogares que…)",
             "Intervalo exacto con la binomial: Gb(r/n; A) = α/2 y Fb(r/n; B) = α/2.",
             "bernoulli", "intervalo", ["P(A ≤ p ≤ B) = 1 − α."], {"unilateral": ""},
             ["Si piden el porcentaje de los que NO cumplen, cargá r = n − (los que cumplen)."]),
        _fin("El desvío o la varianza (la variabilidad)",
             "Intervalo bilateral con la Chi-Cuadrado: (n−1)S²/σ² ~ χ² con ν = n − 1.",
             "varianza", "intervalo", ["A = (n−1)S²/χ²(1−α/2; ν); B = (n−1)S²/χ²(α/2; ν)."], {"unilateral": ""}, [SOBRE]),
        _ir("La diferencia entre los promedios de DOS grupos", dif_est,
            "Dos grupos y «estimar la diferencia» → intervalo para δ = μ1 − μ2 (Tema V)."),
        _fin("La relación entre los desvíos (o las varianzas) de DOS grupos",
             "Intervalo con la F: A = j²/F(1−α/2; ν1; ν2), B = j²/F(α/2; ν1; ν2).",
             "comp_varianzas", "intervalo", [], {}, [SOBRE]),
        _fin("Cuánto cambia y por cada unidad de x (la pendiente)",
             "Intervalo para β1: b1 ∓ t(1−α/2; n−2)·Sb1.", "regresion", "simple → ic_b1", [], {"unilateral": ""}),
        _fin("La correlación poblacional ρ", "Intervalo con la transformación Z de Fisher.",
             "regresion", "simple → ic_rho", [], {}),
        _fin("El valor MEDIO de y para un x dado («ventas medias si se gastan 6»)",
             "Intervalo para la ley promedio (sin el «1 +» dentro de la raíz).",
             "regresion", "simple → intervalo_y", [], {"prediccion": "no"}, ["Cargá `x0`."]),
        _fin("El valor de y de UN caso individual («las ventas de un mes», «una pieza»)",
             "Intervalo de predicción: más ancho, lleva «1 +» dentro de la raíz.",
             "regresion", "simple → intervalo_y", [], {"prediccion": "si"}, ["Cargá `x0`."]),
    ], "Si piden solo el máximo o solo el mínimo, volvé y elegí «el valor MÁXIMO o MÍNIMO».")

    # ---- máximo o mínimo (un solo límite) ----
    dif_min = _dos_grupos("q_dif_min", "Diferencia MÍNIMA de promedios", "«Mínima» → un solo límite inferior, cuantil 1 − α.",
                          ["P(μ1 − μ2 ≥ A) = 1 − α."], {"caso": "", "alpha": "", "unilateral": "inferior"},
                          [POB1, "Si el mínimo da negativo, se lee al revés: B podría estar por debajo de A."])
    dif_max = _dos_grupos("q_dif_max", "Diferencia MÁXIMA de promedios", "«Máxima» → un solo límite superior, cuantil 1 − α.",
                          ["P(μ1 − μ2 ≤ B) = 1 − α."], {"caso": "", "alpha": "", "unilateral": "superior"}, [POB1])
    _nodo("q_limite", "¿El máximo o el mínimo de qué?", [
        _fin("El promedio MÍNIMO que se puede garantizar («como mínimo», «al menos»)",
             "«Como mínimo» → un solo límite (inferior): todo α en una cola, cuantil 1 − α.",
             "media", "intervalo", ["P(μ ≥ A) = 1 − α."], {"unilateral": "inferior"}, [SIGMA_O_S, LOTE_N]),
        _fin("El promedio MÁXIMO («como mucho», «a lo sumo», «no supera»)",
             "«Como máximo» → un solo límite (superior): todo α en una cola, cuantil 1 − α.",
             "media", "intervalo", ["P(μ ≤ B) = 1 − α."], {"unilateral": "superior"}, [SIGMA_O_S, LOTE_N]),
        _fin("El TOTAL mínimo o máximo de un lote",
             "Un solo límite de la media con población finita, multiplicado por N.",
             "media", "intervalo", ["P(τ ≥ N·A) = 1 − α (mínimo) o P(τ ≤ N·B) = 1 − α (máximo)."], {},
             ["Cargá `N` y en `unilateral` elegí inferior (mínimo) o superior (máximo). Mirá `A_total` o `B_total`.", SIGMA_O_S]),
        _fin("El porcentaje MÁXIMO (fracción defectuosa máxima)", "«Máximo» → un solo límite superior: Fb(r/n; B) = α.",
             "bernoulli", "intervalo", ["P(p ≤ B) = 1 − α."], {"unilateral": "superior"}),
        _fin("El porcentaje MÍNIMO", "«Mínimo» → un solo límite inferior: Gb(r/n; A) = α.",
             "bernoulli", "intervalo", ["P(p ≥ A) = 1 − α."], {"unilateral": "inferior"}),
        _fin("El desvío o la varianza MÁXIMA", "«Máximo» → un solo límite superior: B = (n−1)S²/χ²(α; ν).",
             "varianza", "intervalo", ["P(σ² ≤ B) = 1 − α."], {"unilateral": "superior"}, [SOBRE]),
        _fin("El desvío o la varianza MÍNIMA", "«Mínimo» → un solo límite inferior: A = (n−1)S²/χ²(1−α; ν).",
             "varianza", "intervalo", ["P(σ² ≥ A) = 1 − α."], {"unilateral": "inferior"}, [SOBRE]),
        _ir("La diferencia MÍNIMA entre los promedios de dos grupos", dif_min,
            "«Diferencia mínima garantizada» → un solo límite inferior para δ = μ1 − μ2."),
        _ir("La diferencia MÁXIMA entre los promedios de dos grupos", dif_max,
            "«Diferencia máxima» → un solo límite superior para δ = μ1 − μ2."),
        _fin("El porcentaje mínimo en que un grupo supera al otro («supera en al menos un …%»)",
             "Se busca el h que deja d* justo en el valor crítico (caso I).", "comp_medias", "h_minimo", [], {},
             ["Población 1 = la mayor."]),
        _fin("La pendiente mínima o máxima (cuánto cambia y por unidad de x, como mínimo)",
             "Un solo límite para β1, cuantil 1 − α.", "regresion", "simple → ic_b1", [], {},
             ["Cargá `unilateral`: inferior (mínimo) o superior (máximo)."]),
        _fin("El valor de y mínimo o máximo para un x dado",
             "Un solo límite del intervalo de y: para la media (sin «1 +») o para un caso (con «1 +»).",
             "regresion", "simple → intervalo_y", [], {},
             ["Cargá `x0`, `unilateral` y `prediccion`: no = valor medio, si = un caso individual."]),
    ], "«Como mínimo», «al menos», «garantizar» → mínimo. «Como mucho», «a lo sumo», «no supera» → máximo.")

    # ---- ensayo ----
    _nodo("q_ensayo", "¿Sobre qué es la afirmación?", [
        _ir("Sobre el promedio de algo que se mide (kg, horas, litros…), comparado con un valor del enunciado", m_ens,
            "Una media contra un valor de referencia → ensayo del Tema I (valor crítico x̄c)."),
        _ir("Sobre un porcentaje o proporción (defectuosos, interesados…)", b_ens,
            "Una proporción contra un valor de referencia → ensayo exacto con la binomial (Tema III)."),
        _ir("Sobre la variabilidad: «¿supera la tolerancia?», «¿es más pareja?», desvío, varianza", v_ens,
            "Un desvío contra un valor de referencia → ensayo con la Chi-Cuadrado (Tema II)."),
        _ir("Comparar los promedios de DOS grupos: «¿cuál es mayor?», «¿supera en X?», «¿bajó un X %?», «¿existen diferencias?»",
            "cm_datos", "Dos muestras medidas y pregunta sobre el promedio → Tema V."),
        _ir("Comparar la variabilidad de DOS grupos: «¿cuál es más pareja?», «¿el desvío bajó más de un X %?»",
            "cv_obj", "Dos muestras medidas y pregunta sobre la dispersión → Tema IV (F de Fisher)."),
        _fin("Sobre la pendiente: «cada $1 aumenta las ventas en más de 2,5»",
             "Ensayo sobre β1 con valor crítico b1c = β10 + t(1−α; n−2)·Sb1.",
             "regresion", "simple → ensayo_b1", ["H0) β1 ≤ β10   H1) β1 > β10.", COLA["I"]], {"caso": "I"},
             ["Cargá `beta10` = el valor del enunciado. Si hay que probar que es menor, caso II."]),
        _fin("Si existe relación entre x e y, si la recta sirve",
             "Existencia: |tc| > t(1−α; n−2) y |r| ≥ 0,7; fuerza: r² mínimo según el campo.",
             "regresion", "simple → ajuste", ["H0) β1 = 0 (no hay relación lineal)   H1) β1 ≠ 0."], {},
             ["Cargá `campo`: social 0,4 · econometría 0,6 · industrial 0,8 · cualquiera 0,9."]),
        _ir("Si los datos siguen un modelo o un patrón, o si dos características son independientes", "q_chi",
            "«¿Se ajusta a…?», «¿son independientes?» → Chi-Cuadrado (Tema VI)."),
    ], "Buscá qué se compara: un promedio, un porcentaje, un desvío, dos grupos o una recta.")

    # ---- tamaño de muestra ----
    _nodo("q_n", "¿Para qué hace falta ese n?", [
        _fin("Para estimar un PROMEDIO con un error de ±e",
             "El error es la semiamplitud del intervalo: se despeja n de e = Z·σ/√n (o t·S/√n, iterando).",
             "media", "n_para_error", ["n = (Z(1−α/2)·σ/e)², hacia arriba."], {}, [N_ARRIBA, SIGMA_O_S, LOTE_N]),
        _fin("Para estimar un PORCENTAJE con un error de ±e",
             "Para calcular n se usa la aproximación Normal: e = Z·√(p̂(1−p̂)/(n−1)).",
             "bernoulli", "n_estimar", ["n = (Z(1−α/2)/e)²·p̂(1−p̂) + 1, hacia arriba."], {},
             ["Si no hay p̂ (muestra piloto), usá p_hat = 0,5: da el n más grande.", N_ARRIBA]),
        _fin("Para que el límite superior del intervalo del DESVÍO o la VARIANZA sea R veces el inferior",
             "Con varianzas la precisión se mide con la relación R = B/A; ν sale de la ecuación de García.",
             "varianza", "n_relacion", ["ν = (2/9)(a + √(a² + 1))²; n = ν + 1, hacia arriba."], {},
             ["Cargá R tal como lo da el enunciado y elegí `sobre`: desvio (el programa lo eleva) o varianza.", N_ARRIBA]),
        _fin("Para DISMINUIR un X % la relación del intervalo de σ (o σ²) que ya calculaste",
             "La relación nueva es R = (B/A)·(1 − X/100), con los límites del intervalo anterior; después, García.",
             "varianza", "n_relacion", ["R = (B'/A')·(1 − X/100); ν = (2/9)(a + √(a² + 1))²; n = ν + 1."], {},
             ["Dejá R vacío y cargá `A` y `B` (los límites que te dio el intervalo) y `reduccion` (30 % → 0,30).",
              "Si preguntan cuántos MÁS, cargá `n_actual` con el n que ya tenías.", N_ARRIBA]),
        _fin("Para que el límite superior del intervalo de un PORCENTAJE sea R veces el inferior",
             "Precisión medida con R = B/A, por la Normal o por Poisson.", "bernoulli", "n_relacion", [], {}, [N_ARRIBA]),
        _fin("Para detectar que el PROMEDIO cambió a μ1 (con α y β, o «con probabilidad 1 − β»)",
             "Se igualan los dos valores críticos (desde μ0 con α y desde μ1 con β) y se despeja n.",
             "media", "n_alfa_beta", ["n = [(Z(1−α) + Z(1−β))·σ/(μ1 − μ0)]², hacia arriba."], {},
             [N_ARRIBA, "«Detectarlo con probabilidad 0,9» es 1 − β = 0,9 → β = 0,10."]),
        _fin("Para detectar que el DESVÍO cambió a σ1 (con α y β)",
             "García con R = σ1²/σ0² (caso I) o σ0²/σ1² (caso II, con los Z invertidos como en el apunte).",
             "varianza", "n_alfa_beta", ["n = ν + 1, hacia arriba."], {}, [N_ARRIBA]),
        _ir("Un plan de muestreo de recepción: cuántas revisar y con cuántas defectuosas rechazar", "bern_plan",
            "Plan = (n, rc) que cumple α para p0 (AQL) y β para p1 (LTPD)."),
        _fin("Para estimar la diferencia de promedios de DOS grupos con un error e",
             "Se despeja n del error de la diferencia, iterando con t.", "comp_medias", "n_para_error", [], {},
             [N_ARRIBA, "`metodo`: amalgamado o welch (grupos independientes, según la prueba F) o apareadas."]),
        _fin("DOS grupos: n (igual en los dos) para detectar una relación de desvíos φ1 (α y β)",
             "García con R = φ1²/φ0², iterando con t.", "comp_varianzas", "n_alfa_beta", [], {}, [N_ARRIBA]),
        _fin("DOS grupos: n (igual en los dos) para que el intervalo de φ tenga B/A = R",
             "Precisión del intervalo de φ medida con la relación entre límites.",
             "comp_varianzas", "n_relacion", [], {},
             ["Si piden achicar la relación de un intervalo anterior («a la mitad»), dejá R vacío y cargá `A`, `B` y "
              "`reduccion` (a la mitad → 0,5).", N_ARRIBA]),
    ], "Si preguntan «¿cuántos MÁS?», es el mismo cálculo: cargá `n_actual` con los que ya tenés.")

    # ---- β, potencia, curva OC ----
    _nodo("q_beta", "¿La probabilidad de detectar (o de no detectar) qué?", [
        _ir("Que el PROMEDIO real es otro valor μ1 (también para la curva OC o de potencia)", m_beta,
            "β = probabilidad de no rechazar H0 cuando es falsa; depende del caso del ensayo."),
        _ir("Que el PORCENTAJE real es otro valor p1", b_beta,
            "β = Fb(rc − 1/n; p1) en el caso I o Gb(rc + 1/n; p1) en el caso II."),
        _ir("Que el DESVÍO real es otro valor σ1", v_beta,
            "β se calcula con la Chi-Cuadrado y el Sc² del ensayo."),
        _fin("Que la relación entre los desvíos de DOS grupos es φ1",
             "β se calcula sobre el mismo ensayo: elegí el caso como en el ensayo y cargá `phi1`.",
             "comp_varianzas", "ensayo", [], {}, ["Cargá `phi1`. El caso es el del ensayo (casi siempre I)."]),
        _fin("En un plan de recepción: el riesgo de aceptar un lote malo (LTPD) o de rechazar uno bueno (AQL)",
             "α = Gb(rc/n; AQL) y β = Fb(rc − 1/n; LTPD).", "bernoulli", "aql_ltpd", [], {},
             ["Cargá `p0` (AQL) para obtener α y/o `p1` (LTPD) para obtener β."]),
    ], "β = probabilidad de NO detectar; la potencia 1 − β es la de detectar. Si piden «detectar con probabilidad 0,9», β = 0,10.")

    # ---- α* ----
    _nodo("q_post", "¿Con qué riesgo se podría afirmar algo sobre…?", [
        _fin("Un PROMEDIO (con la muestra ya tomada)",
             "α* es la probabilidad de obtener un x̄ tan extremo si H0 fuera cierta.",
             "media", "alfa_posteriori", ["Se rechazaría H0 con cualquier α mayor que α*."], {}, [SIGMA_O_S]),
        _ir("Un PORCENTAJE (con la muestra ya tomada)", b_post,
            "α* es la probabilidad binomial de un r tan extremo si H0 fuera cierta."),
    ])

    # ---- Chi-Cuadrado ----
    nodos = _N
    chi = [op for op in nodos["cont_tipo"]["opciones"]] + [op for op in nodos["ajuste_tipo"]["opciones"]]
    _nodo("q_chi", "¿Qué te dan y qué preguntan?", chi,
          "Tabla de doble entrada → independencia o consistencia. Una sola fila de frecuencias → bondad de ajuste.")

    # ---- plan de recepción ----
    _nodo("q_plan", "¿Qué te piden del plan de muestreo?", [
        _ir("Armarlo: cuántas revisar (n) y con cuántas defectuosas rechazar (rc), dados AQL, LTPD, α y β", "bern_plan",
            "Plan = (n, rc) que cumple α para p0 (AQL) y β para p1 (LTPD)."),
        _fin("Te dan el plan (n, c) y el AQL o el LTPD, y preguntan el riesgo del proveedor (α) o del comprador (β)",
             "α = Gb(rc/n; AQL) y β = Fb(rc − 1/n; LTPD).", "bernoulli", "aql_ltpd", [], {},
             ["Cargá `p0` (AQL) para obtener α y/o `p1` (LTPD) para obtener β. «Se acepta si r ≤ c» → rc = c + 1."]),
        _fin("Te dan el plan (n, c) y los riesgos α y β, y preguntan el AQL o el LTPD",
             "Se busca p0 con Gb(rc/n; p0) = α y p1 con Fb(rc − 1/n; p1) = β.", "bernoulli", "aql_ltpd", [], {},
             ["Cargá `alpha` y/o `beta`. «Se acepta si r ≤ c» → rc = c + 1."]),
        _fin("Qué aproximación corresponde para calcular n (Normal o Poisson)",
             "Normal si np > 10 y n(1−p) > 10; Poisson si p ≤ 0,005; si se cumplen las dos o ninguna, Mermoz.",
             "bernoulli", "elegir_aproximacion", [], {}, ["En un ensayo, usá el menor entre p0 y p1."]),
    ], "AQL = p0 (calidad aceptable, riesgo α del proveedor); LTPD = p1 (lote malo, riesgo β del comprador).")

    # ---- inicio: por la pregunta ----
    _nodo("inicio", "¿Qué te piden? Elegí lo que más se parezca a la pregunta del enunciado", [
        _ir("Estimar: «entre qué valores», «estimar», «intervalo de confianza», «límites de confianza»", "q_estimar",
            "«Estimar» → intervalo de confianza bilateral."),
        _ir("Un valor MÁXIMO o MÍNIMO: «como mínimo», «garantizar», «a lo sumo», «no supera»", "q_limite",
            "Solo el máximo o solo el mínimo → un solo límite, cuantil 1 − α."),
        _ir("Afirmar o decidir algo: «¿se puede asegurar…?», «¿conviene…?», «¿se acepta el lote?», «¿existen diferencias?», "
            "«¿cumple…?»", "q_ensayo", "Decidir con un riesgo α → ensayo de hipótesis a priori."),
        _ir("Un tamaño de muestra: «¿cuántos datos / unidades / meses… hacen falta?», «¿cuántos más?»", "q_n",
            "«¿Cuántos?» → tamaño de muestra, siempre redondeado hacia arriba."),
        _ir("Una probabilidad de detectar o de NO detectar un cambio (β, potencia, curva OC)", "q_beta",
            "β = probabilidad de aceptar H0 cuando es falsa."),
        _ir("Un plan de muestreo de recepción: AQL, LTPD, riesgo del proveedor o del comprador", "q_plan",
            "Recepción por atributos → plan (n, rc) con la binomial (Tema III)."),
        _ir("«¿Con qué riesgo se podría afirmar…?» con la muestra ya tomada (α* a posteriori)", "q_post",
            "α* = probabilidad de un resultado tan extremo si H0 fuera cierta."),
        _ir("Si los datos «se ajustan a» o «siguen» un modelo, o si dos características son independientes", "q_chi",
            "Frecuencias comparadas con un modelo o tablas cruzadas → Chi-Cuadrado (Tema VI)."),
        _ir("Una relación entre variables: la recta, la correlación, predecir y para un x", "reg_tipo",
            "Pares (x, y) → regresión (Temas VII y VIII)."),
        _ir("No sé: guiame por cómo son los datos", "datos",
            "Cuando la pregunta no alcanza, el tipo de datos (medidos, contados, dos grupos, tabla, pares) dice el tema."),
    ], "Hay varios caminos al mismo cálculo: elegí el que te resulte más claro. Si nada encaja, empezá por los datos.")


def arbol() -> dict:
    """El árbol completo: {"inicio": "inicio", "modulos": [...], "nodos": {id: nodo}}."""
    return {"inicio": "inicio", "modulos": MODULOS, "nodos": _armar()}


def recorrer(elecciones: list[int]) -> tuple[list[dict], dict | None]:
    """Sigue las opciones elegidas (índices desde 0). Devuelve (camino de opciones, resultado o None)."""
    nodos = _armar()
    actual, camino = "inicio", []
    for k in elecciones:
        op = nodos[actual]["opciones"][k]
        camino.append(op)
        if "fin" in op:
            return camino, op["fin"]
        actual = op["ir"]
    return camino, None


def texto_resultado(camino: list[dict], fin: dict) -> str:
    """El resultado en texto plano (menú y interfaz de escritorio)."""
    from .meta import TEMAS, funciones  # import tardío: meta importa los módulos de cálculo
    i = MODULOS.index(fin["modulo"])
    nombre_tema = list(TEMAS.values())[i][0]
    _, items = funciones(i)
    visible = next((v for v, interno in items if interno == fin["interno"]), fin["interno"])
    out = [f"Tema: {nombre_tema}", f"Cálculo: {visible}"]
    if fin["planteo"]:
        out += ["", "Planteo:"] + [f"  {x}" for x in fin["planteo"]]
    porques = [op["porque"] for op in camino if op.get("porque")]
    if porques:
        out += ["", "Por qué:"] + [f"  {k}. {x}" for k, x in enumerate(porques, 1)]
    cargar = {k: v for k, v in fin["cargar"].items()}
    if cargar:
        out += ["", "Cargá:"] + [f"  {k} = {v if v != '' else '(vacío)'}" for k, v in cargar.items()]
    if fin["consejos"]:
        out += ["", "Ojo:"] + [f"  • {x.replace('`', '')}" for x in fin["consejos"]]
    return "\n".join(out)


def recorrer_consola(entrada=input, salida=print) -> None:
    """Asistente en la terminal: `python -m estad planteo`."""
    nodos = _armar()
    pila, camino = ["inicio"], []
    salida("== Asistente de planteo ==  (0 = volver, q = salir)")
    while True:
        n = nodos[pila[-1]]
        salida("\n" + n["pregunta"])
        if n["ayuda"]:
            salida(f"  ({n['ayuda']})")
        for k, op in enumerate(n["opciones"], 1):
            salida(f"  {k}) {op['texto']}")
        r = entrada("> ").strip().lower()
        if r in ("q", "salir"):
            return
        if r == "0":
            if len(pila) > 1:
                pila.pop()
                camino.pop()
            continue
        if not r.isdigit() or not 1 <= int(r) <= len(n["opciones"]):
            salida("Elegí un número de la lista.")
            continue
        op = n["opciones"][int(r) - 1]
        camino.append(op)
        if "fin" in op:
            salida("\n" + texto_resultado(camino, op["fin"]))
            return
        pila.append(op["ir"])
