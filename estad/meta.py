"""Metadatos de los cálculos, compartidos por la interfaz de escritorio (gui.py) y la app web (web.py).

Nombres, símbolos, opciones de los desplegables y ayudas de cada parámetro, más la lectura de los campos
de texto y la ejecución de un cálculo. No importa tkinter. La app del celular usa estos datos a través de web/catalogo.json y web/firmas.json.
"""
from __future__ import annotations

import inspect

from . import regresion
from .__main__ import TEMAS, _valor

METODOS_SIMPLE = ["ajuste", "ic_rho", "ic_b1", "ensayo_b1", "intervalo_y"]

# Valores posibles de los parámetros de texto (el desplegable igual deja escribir otra cosa).
OPCIONES = {
    "caso": ["I", "II", "III"],
    "unilateral": ["", "superior", "inferior"],
    "metodo": ["auto", "amalgamado", "welch", "conocidos"],
    "modelo": ["normal", "lognormal", "exponencial", "gamma", "pareto", "gumbel_max", "gumbel_min", "weibull", "uniforme"],
    "criterio": ["", "optimista", "pesimista"],
    "r0_alfa": ["apunte", "guia"],
    "sobre": ["desvio", "varianza"],
    "tipo": ["independencia", "consistencia"],
    "transformacion": ["lineal", "doble_log", "log_lineal", "lineal_log"],
    "variante": ["poisson", "varianza"],
    "redondeo_rc": ["arriba", "abajo", "normal"],
    "campo": ["", "social", "econometria", "industrial", "cualquiera"],
    "prediccion": ["no", "si"],
}
OPCIONES_FUNCION = {
    ("n_para_error", "metodo"): ["amalgamado", "welch", "apareadas"],
    ("n_relacion", "metodo"): ["normal", "poisson"],
}

# Ayudas que dependen del cálculo (tienen prioridad sobre AYUDA).
AYUDA_FUNCION = {
    ("aql_ltpd", "alpha"): "Riesgo del proveedor. Vacío si te dan el AQL (p0): lo calcula",
    ("aql_ltpd", "beta"): "Riesgo del consumidor. Vacío si te dan el LTPD (p1): lo calcula",
    ("aql_ltpd", "p0"): "AQL (calidad aceptable, ej. 0,05). Si lo cargás, calcula α",
    ("aql_ltpd", "p1"): "LTPD (lote «malo», ej. 0,12). Si lo cargás, calcula β",
    ("aql_ltpd", "rc"): "Se rechaza si r ≥ rc («se acepta si r ≤ c» → rc = c + 1)",
    ("n_relacion", "R"): "La relación B/A pedida, tal cual el enunciado (con sobre = desvio se eleva sola). Temas II y IV: o dejala vacía y cargá A y B",
    ("n_relacion", "A"): "«Disminuir la relación anterior»: límite inferior del intervalo anterior (de σ o de φ si sobre = desvio)",
    ("n_relacion", "B"): "Límite superior del intervalo anterior (el mismo intervalo que A)",
    ("n_relacion", "reduccion"): "Cuánto se achica la relación: 30 % → 0,30 (o 30); «a la mitad» → 0,5. Vacío = la misma",
}


def ayuda(fn: str, param: str) -> str:
    return AYUDA_FUNCION.get((fn, param)) or AYUDA.get(param, "")


AYUDA = {
    "caso": "I: H0 con ≤ (querés probar MAYOR) · II: H0 con ≥ (querés probar MENOR) · III: bilateral",
    "alpha": "Riesgo / nivel de significación, ej. 0,05",
    "beta": "Riesgo β, ej. 0,10",
    "beta_": "Riesgo β, ej. 0,10",
    "conf": "Nivel de confianza: 0,95 o 95. En comparación de medias: con conf y SIN caso ni α, solo estima",
    "h": "«Supera en X %» → 1 + X/100 (ej. 1,01). Vacío = diferencia común",
    "delta0": "Diferencia de la H0 (vacío = 0)",
    "unilateral": "Solo si piden el MÁXIMO (superior) o el MÍNIMO (inferior)",
    "metodo": "auto = hace la prueba F previa y elige amalgamado o Welch",
    "marcas": "Marcas de clase separadas por espacio",
    "frec1": "Frecuencias de la población 1 (si falta una clase, 0)",
    "frec2": "Frecuencias de la población 2 (si falta una clase, 0)",
    "frecuencias": "Frecuencias observadas de cada clase",
    "limites": "Todos los límites de la tabla (100 150 … 350) o solo los internos",
    "extremos": "Límite inferior de la 1.ª clase y superior de la última (vacío: se deducen de las marcas)",
    "params": "Dejar vacío: estima los parámetros por momentos",
    "p_estimados": "Solo si cargaste params calculados con estos datos: cuántos (Normal 2, Exponencial 1)",
    "datos": "Datos crudos separados por espacio. Temas I y II: si los cargás, x̄, n y S se calculan solos. Chi²: vacío si cargaste marcas",
    "criterio": "Control o recepción → optimista · inversión → pesimista",
    "r": "Cantidad de éxitos (lo que se cuenta)",
    "n": "Tamaño de la muestra",
    "p0": "Proporción de la H0, ej. 0,07",
    "p1": "Proporción alternativa (solo para calcular β)",
    "tabla": "Filas separadas por ;  ej. 10 22; 20 12",
    "x": "Valores de x separados por espacio",
    "y": "Valores de y separados por espacio",
    "X": "Una fila por variable, separadas por ;",
    "sigma": "σ poblacional (vacío si es desconocido)",
    "S": "Desvío muestral S",
    "N": "Tamaño de la población (vacío si es infinita)",
    "theta": "Solo para Pareto",
    "campo": "Para el r² mínimo: social 0,4 · econometría 0,6 · industrial 0,8 · cualquiera 0,9",
    "e": "Error máximo admitido",
}

# Notación del apunte para cada parámetro (lo que se ve como etiqueta del campo).
SIMBOLOS = {
    "alpha": "α", "beta": "β", "beta_": "β", "conf": "1 − α", "caso": "Caso",
    "mu0": "μ0", "mu1": "μ1", "sigma": "σ", "sigma0": "σ0", "sigma1": "σ1", "sigma2": "σ2",
    "xbar": "x̄", "x1": "x̄1", "x2": "x̄2", "S": "S", "S1": "S1", "S2": "S2", "Sd": "Sd",
    "n": "n", "n1": "n1", "n2": "n2", "N": "N", "n_actual": "n actual", "e": "e",
    "phi0": "φ0", "phi1": "φ1", "delta0": "δ0", "h": "h", "R": "R",
    "A": "A (intervalo anterior)", "B": "B (intervalo anterior)", "reduccion": "Reducción de la relación",
    "p0": "p0", "p1": "p1", "p_hat": "p̂", "p": "p", "r": "r", "rc": "rc",
    "beta10": "β10", "x0": "x0", "theta": "θ", "prediccion": "¿Predicción?",
    "unilateral": "Un solo límite", "metodo": "Método", "modelo": "Modelo", "criterio": "Criterio",
    "sobre": "Sobre", "tipo": "Tipo", "transformacion": "Transformación", "campo": "Campo (r² mín.)",
    "marcas": "Marcas de clase (xᵢ)", "frec1": "Frecuencias 1 (Foᵢ)", "frec2": "Frecuencias 2 (Foᵢ)",
    "frecuencias": "Frecuencias (Foᵢ)", "observadas": "Observadas (Foᵢ)", "probabilidades": "P(kᵢ)",
    "p_estimados": "p (estimados)", "limites": "Límites", "extremos": "Extremos", "valores": "Valores de r",
    "params": "Parámetros", "datos": "Datos", "tabla": "Tabla (Foᵢⱼ)", "etiquetas": "Etiquetas",
    "x": "x", "y": "y", "X": "X (x1; x2; …)", "nombres": "Nombres",
    "sx": "Σx", "sy": "Σy", "sxx": "Σx²", "syy": "Σy²", "sxy": "Σyx",
    "r0_alfa": "Si r = 0, usar", "variante": "Variante de «a»", "redondeo_rc": "Redondeo de rc",
    "n_desde": "n desde", "n_hasta": "n hasta",
}

# Nombre de cada cálculo en el desplegable.
NOMBRES_CALCULO = {
    "intervalo": "Intervalo de confianza",
    "n_para_error": "Tamaño de muestra n para un error e",
    "ensayo": "Ensayo de hipótesis",
    "beta": "Error de tipo II (β) y potencia (1 − β)",
    "n_alfa_beta": "Tamaño de muestra n para α y β",
    "alfa_posteriori": "Riesgo a posteriori α*",
    "n_relacion": "Tamaño de muestra n por relación entre límites R",
    "elegir_aproximacion": "Elegir aproximación (Normal, Poisson, Mermoz)",
    "n_estimar": "Tamaño de muestra n para estimar p con error e",
    "plan_exacto": "Plan de muestreo exacto (n; rc)",
    "n_normal": "Plan por aproximación Normal (n; rc)",
    "n_poisson": "Plan por aproximación de Poisson (n; rc)",
    "aql_ltpd": "AQL (p0) y LTPD (p1) de un plan",
    "prueba_F_previa": "Prueba F previa (σ1 = σ2)",
    "comparar": "Comparar μ1 y μ2 (con x̄ y S)",
    "comparar_agrupados": "Comparar μ1 y μ2 (tabla de frecuencias)",
    "apareadas": "Comparar μ1 y μ2 (muestras apareadas)",
    "h_minimo": "Porcentaje mínimo garantizado (h)",
    "contingencia": "Tabla de contingencia (independencia o consistencia)",
    "bondad_ajuste": "Bondad de ajuste con P(kᵢ) dadas",
    "ajuste_poisson": "Ajuste al modelo de Poisson",
    "ajuste_continuo": "Ajuste a un modelo continuo",
    "simple → ajuste": "Simple: recta ŷ = b0 + b1·x y validación",
    "simple → ic_rho": "Simple: intervalo para ρ y ρ²",
    "simple → ic_b1": "Simple: intervalo para β1",
    "simple → ensayo_b1": "Simple: ensayo sobre β1",
    "simple → intervalo_y": "Simple: intervalo para y (media o predicción)",
    "comparar_modelos": "Comparar modelos linealizables",
    "por_origen": "Recta por el origen (b0 = 0)",
    "multiple": "Regresión múltiple",
}

# Notación del apunte para los valores calculados.
VALORES = {
    "A'": "A' (desvío)", "B'": "B' (desvío)", "A_total": "A · N (total)", "B_total": "B · N (total)",
    "e": "e (error)", "xc": "x̄c", "xc1 (LIC)": "x̄c1 (LIC)", "xc2 (LSC)": "x̄c2 (LSC)", "xbar": "x̄",
    "beta": "β", "potencia": "1 − β", "alfa*": "α*", "alfa_real": "α real", "beta_real": "β real",
    "Sc2": "Sc²", "jc2": "jc²", "j2": "j²", "j2_previa": "j² (F previa)",
    "sd": "σd", "nu": "ν", "nu_garcia": "ν (García)", "d_media": "d̄",
    "minimo_garantizado": "mínimo garantizado", "maximo": "máximo", "minimo": "mínimo",
    "x1": "x̄1", "x2": "x̄2", "p_hat": "p̂", "porcentaje": "% mínimo", "metodo": "método",
    "chi2": "χ²c", "critico": "χ²(1−α; ν)", "k": "k (clases)", "mu": "μ", "sigma": "σ", "lam": "λ",
    "theta": "θ", "delta": "δ",
    "r2": "r²", "t_critico": "t(1−α; n−2)",
    "rho2_A": "ρ² A", "rho2_B": "ρ² B", "y0": "ŷ0", "R2": "R²", "R2aj": "R² ajustado",
    "n_minimo": "n mínimo", "rc_minimo": "rc mínimo",
}

# Solo estos datos se arrastran de un cálculo a otro (p. ej. del 1 a al 1 c). Las opciones (caso, h, conf,
# unilateral…) no: si se arrastraran, un cálculo podría cambiar sin que se note.
DATOS = {"marcas", "frec1", "frec2", "frecuencias", "limites", "extremos", "datos", "x", "y", "X", "tabla", "valores",
         "observadas", "nombres", "n1", "n2", "x1", "x2", "S1", "S2"}


def firma(func):
    return [p for n, p in inspect.signature(func).parameters.items() if n != "self"]


def funciones(tema: int):
    """[(nombre visible, nombre interno)] de los cálculos del tema (índice 0..6 de TEMAS)."""
    _, mod, funcs = list(TEMAS.values())[tema]
    items = []
    for f in funcs:
        for interno in ([f"simple → {m}" for m in METODOS_SIMPLE] if f == "simple" else [f]):
            items.append((NOMBRES_CALCULO.get(interno, interno), interno))
    return mod, items


def parametros(tema: int, interno: str):
    """Devuelve [parámetros] del cálculo y la función principal (para el docstring)."""
    mod, _ = funciones(tema)
    if interno.startswith("simple → "):
        metodo = getattr(regresion.Simple, interno.split("→ ")[1])
        return firma(regresion.Simple.__init__) + firma(metodo), metodo
    f = getattr(mod, interno)
    return firma(f), f


def leer(params, textos: dict) -> dict:
    """Convierte lo escrito en cada campo ({nombre: texto}) en los argumentos de la función."""
    args = {}
    for p in params:
        txt = textos.get(p.name, "")
        if isinstance(p.default, bool):
            v = _valor(txt)
            if v is not None:
                args[p.name] = bool(v)
            continue
        v = _valor(txt)
        if v is None:
            if p.default is inspect._empty:
                raise ValueError(f"Falta completar «{SIMBOLOS.get(p.name, p.name)}».")
            continue
        if isinstance(p.default, str) or p.name in OPCIONES:
            # Texto libre: «un dado equilibrado (uniforme)» va entero, no partido en una lista por los espacios.
            v = txt.strip() if isinstance(v, list) else str(v)
        args[p.name] = v
    return args


def resolver(tema: int, interno: str, textos: dict) -> list:
    """Resuelve el cálculo con lo escrito en los campos. Devuelve la lista de Resultado a mostrar."""
    mod, _ = funciones(tema)
    if interno.startswith("simple → "):
        metodo = interno.split("→ ")[1]
        modelo = regresion.Simple(**leer(firma(regresion.Simple.__init__), textos))
        args = leer(firma(getattr(regresion.Simple, metodo)), textos)
        if metodo == "ajuste":
            return [modelo.ajuste(**args)]
        return [modelo.ajuste(), getattr(modelo, metodo)(**args)]
    f = getattr(mod, interno)
    return [f(**leer(firma(f), textos))]
