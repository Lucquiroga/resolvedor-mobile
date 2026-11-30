"""Interfaz gráfica: elegís tema y cálculo, cargás los datos y muestra lo que va en la hoja del examen.

Se abre con `python -m estad gui` o ejecutando este archivo (botón Run de IntelliJ).
"""
from __future__ import annotations

import inspect
import os
import sys
import tkinter as tk
import unicodedata
from tkinter import messagebox, ttk

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    from estad import regresion
    from estad.__main__ import TEMAS, _valor
    from estad.core import RECHAZA, fmt
else:
    from . import regresion
    from .__main__ import TEMAS, _valor
    from .core import RECHAZA, fmt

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
    "datos": "Datos crudos (vacío si cargaste marcas)",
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

COLOR_FONDO = "#f4f5f7"
COLOR_HOJA = "#ffffff"


def _ancho(texto: str) -> int:
    """Ancho visible (los acentos combinados, como la barra de x̄, no ocupan lugar)."""
    return sum(0 if unicodedata.combining(c) else 1 for c in texto)


def _firma(func):
    return [p for n, p in inspect.signature(func).parameters.items() if n != "self"]


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Estadística Aplicada – resolvedor")
        self.geometry("1280x780")
        self.minsize(980, 600)
        self.configure(bg=COLOR_FONDO)
        self.memoria: dict[str, dict[str, str]] = {}  # lo cargado en cada cálculo
        self.datos: dict[str, str] = {}  # datos compartidos entre cálculos (ver DATOS)
        self.actual = ""
        self.campos: dict[str, tk.Widget] = {}
        self.texto_plano = ""
        self._estilos()
        self._armar()
        self.bind("<Control-Return>", lambda e: self.resolver())
        self.tema.current(0)
        self._cambiar_tema()

    # ---------- armado ----------
    def _estilos(self):
        s = ttk.Style(self)
        if "vista" in s.theme_names():
            s.theme_use("vista")
        s.configure("TLabel", background=COLOR_FONDO, font=("Segoe UI", 10))
        s.configure("TFrame", background=COLOR_FONDO)
        s.configure("Campo.TLabel", font=("Segoe UI", 10, "bold"))
        s.configure("Ayuda.TLabel", foreground="#6b7280", font=("Segoe UI", 9))
        s.configure("Doc.TLabel", foreground="#374151", font=("Segoe UI", 9, "italic"))
        s.configure("Titulo.TLabel", font=("Segoe UI", 12, "bold"))
        s.configure("Accent.TButton", font=("Segoe UI", 10, "bold"))

    def _armar(self):
        arriba = ttk.Frame(self, padding=(12, 10))
        arriba.pack(fill="x")
        ttk.Label(arriba, text="Tema", style="Campo.TLabel").pack(side="left")
        self.tema = ttk.Combobox(arriba, state="readonly", width=36, values=[n for n, _, _ in TEMAS.values()])
        self.tema.pack(side="left", padx=(6, 18))
        self.tema.bind("<<ComboboxSelected>>", lambda e: self._cambiar_tema())
        ttk.Label(arriba, text="Cálculo", style="Campo.TLabel").pack(side="left")
        self.calculo = ttk.Combobox(arriba, state="readonly", width=50)
        self.calculo.pack(side="left", padx=6)
        self.calculo.bind("<<ComboboxSelected>>", lambda e: self._armar_formulario())

        panel = ttk.PanedWindow(self, orient="horizontal")
        panel.pack(fill="both", expand=True, padx=12, pady=(0, 12))

        # Izquierda: formulario con scroll
        izq = ttk.Frame(panel)
        panel.add(izq, weight=2)
        self.doc = ttk.Label(izq, style="Doc.TLabel", wraplength=470, justify="left")
        self.doc.pack(fill="x", pady=(0, 6))
        cont = ttk.Frame(izq)
        cont.pack(fill="both", expand=True)
        self.lienzo = tk.Canvas(cont, bg=COLOR_FONDO, highlightthickness=0)
        barra = ttk.Scrollbar(cont, orient="vertical", command=self.lienzo.yview)
        self.form = ttk.Frame(self.lienzo)
        self.form.bind("<Configure>", lambda e: self.lienzo.configure(scrollregion=self.lienzo.bbox("all")))
        self.lienzo.create_window((0, 0), window=self.form, anchor="nw")
        self.lienzo.configure(yscrollcommand=barra.set)
        self.lienzo.pack(side="left", fill="both", expand=True)
        barra.pack(side="right", fill="y")
        self.lienzo.bind_all("<MouseWheel>", self._rueda)
        botones = ttk.Frame(izq, padding=(0, 8, 0, 0))
        botones.pack(fill="x")
        ttk.Button(botones, text="Resolver  (Ctrl+Enter)", style="Accent.TButton", command=self.resolver).pack(side="left")
        ttk.Button(botones, text="Limpiar campos", command=self._limpiar).pack(side="left", padx=8)

        # Derecha: la hoja
        der = ttk.Frame(panel)
        panel.add(der, weight=3)
        cab = ttk.Frame(der)
        cab.pack(fill="x")
        ttk.Label(cab, text="Lo que va en la hoja", style="Titulo.TLabel").pack(side="left")
        ttk.Button(cab, text="Copiar", command=self._copiar).pack(side="right")
        marco = tk.Frame(der, bg="#d1d5db", bd=0)
        marco.pack(fill="both", expand=True, pady=(6, 0))
        self.hoja = tk.Text(marco, wrap="word", bg=COLOR_HOJA, relief="flat", padx=18, pady=14,
                            font=("Segoe UI", 11), spacing1=2, spacing3=4, cursor="arrow")
        sb = ttk.Scrollbar(marco, orient="vertical", command=self.hoja.yview)
        self.hoja.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        self.hoja.pack(fill="both", expand=True, padx=1, pady=1)
        t = self.hoja
        t.tag_configure("titulo", font=("Segoe UI", 13, "bold"), foreground="#111827", spacing1=8, spacing3=8)
        t.tag_configure("num", foreground="#9ca3af", font=("Segoe UI", 11, "bold"))
        t.tag_configure("h0", foreground="#1d4ed8", font=("Segoe UI", 11, "bold"))
        t.tag_configure("cr", foreground="#b45309", font=("Segoe UI", 11, "bold"))
        t.tag_configure("sub", font=("Segoe UI", 10, "bold"), foreground="#6b7280", spacing1=10)
        t.tag_configure("valor", font=("Consolas", 10), foreground="#374151")
        t.tag_configure("rechaza", background="#fee2e2", foreground="#991b1b", font=("Segoe UI", 12, "bold"),
                        lmargin1=6, lmargin2=6, rmargin=6, spacing1=8, spacing3=8)
        t.tag_configure("norechaza", background="#dcfce7", foreground="#166534", font=("Segoe UI", 12, "bold"),
                        lmargin1=6, lmargin2=6, rmargin=6, spacing1=8, spacing3=8)
        t.tag_configure("vacio", foreground="#9ca3af", font=("Segoe UI", 11, "italic"))
        t.tag_configure("hip", foreground="#1d4ed8", font=("Segoe UI", 12, "bold"), lmargin1=8)
        t.tag_configure("riesgo", foreground="#6b7280", font=("Segoe UI", 11))
        t.tag_configure("tabla", font=("Consolas", 10), foreground="#111827", lmargin1=8, spacing1=0, spacing3=0)
        t.tag_configure("tabla_tit", font=("Segoe UI", 10, "bold"), foreground="#374151", spacing1=8)
        t.tag_configure("etq", foreground="#b45309", font=("Segoe UI", 11, "bold"))
        t.tag_configure("crit", foreground="#b45309", font=("Segoe UI", 11))
        t.tag_configure("rd", foreground="#374151", font=("Segoe UI", 11, "italic"))
        t.tag_configure("estima", background="#dbeafe", foreground="#1e3a8a", font=("Segoe UI", 12, "bold"),
                        lmargin1=6, lmargin2=6, rmargin=6, spacing1=8, spacing3=8)
        self._mostrar_vacio()

    def _rueda(self, e):
        w = self.winfo_containing(e.x_root, e.y_root)
        if w is not None and str(w).startswith(str(self.lienzo)):
            self.lienzo.yview_scroll(int(-e.delta / 120), "units")

    # ---------- formulario ----------
    def _funciones(self):
        _, mod, funcs = list(TEMAS.values())[self.tema.current()]
        items = []
        for f in funcs:
            for interno in ([f"simple → {m}" for m in METODOS_SIMPLE] if f == "simple" else [f]):
                items.append((NOMBRES_CALCULO.get(interno, interno), interno))
        return mod, items

    def _interno(self):
        """Nombre interno del cálculo elegido en el desplegable."""
        _, items = self._funciones()
        return dict(items).get(self.calculo.get(), self.calculo.get())

    def _cambiar_tema(self):
        _, items = self._funciones()
        self.calculo.configure(values=[t for t, _ in items])
        self.calculo.current(0)
        self._armar_formulario()

    def _parametros(self):
        """Devuelve [(nombre, parámetro)] del cálculo elegido y la función principal (para el docstring)."""
        mod, _ = self._funciones()
        nombre = self._interno()
        if nombre.startswith("simple → "):
            metodo = getattr(regresion.Simple, nombre.split("→ ")[1])
            return _firma(regresion.Simple.__init__) + _firma(metodo), metodo
        f = getattr(mod, nombre)
        return _firma(f), f

    def _guardar_memoria(self):
        if not self.actual:
            return
        valores = {n: w.get() for n, w in self.campos.items()}
        self.memoria[self.actual] = valores
        self.datos.update({n: v for n, v in valores.items() if n in DATOS and v.strip()})

    def _armar_formulario(self):
        self._guardar_memoria()
        for w in self.form.winfo_children():
            w.destroy()
        self.campos = {}
        params, func = self._parametros()
        self.actual = f"{self.tema.current()}|{self._interno()}"
        propios = self.memoria.get(self.actual, {})
        doc = inspect.getdoc(func) or ""
        self.doc.configure(text=doc)
        fn = self._interno().split("→ ")[-1]
        fila = 0
        for p in params:
            obligatorio = p.default is inspect._empty
            defecto = "" if obligatorio or p.default is None else str(p.default)
            if isinstance(p.default, bool):
                defecto = "si" if p.default else "no"
            etiqueta = SIMBOLOS.get(p.name, p.name) + (" *" if obligatorio else "")
            ttk.Label(self.form, text=etiqueta, style="Campo.TLabel").grid(row=fila, column=0, sticky="w", padx=(0, 10), pady=(6, 0))
            ops = OPCIONES_FUNCION.get((fn, p.name)) or OPCIONES.get(p.name)
            if ops:
                w = ttk.Combobox(self.form, values=ops, width=40)
            else:
                w = ttk.Entry(self.form, width=43)
            w.grid(row=fila, column=1, sticky="we", pady=(6, 0))
            if p.name in propios:
                previo = propios[p.name]
            elif p.name in DATOS:
                previo = self.datos.get(p.name, defecto)
            else:
                previo = defecto
            w.insert(0, previo)
            self.campos[p.name] = w
            fila += 1
            if p.name in AYUDA:
                ttk.Label(self.form, text=AYUDA[p.name], style="Ayuda.TLabel", wraplength=360, justify="left").grid(
                    row=fila, column=1, sticky="w")
                fila += 1
        self.form.columnconfigure(1, weight=1)
        self.lienzo.yview_moveto(0)
        if self.campos:
            next(iter(self.campos.values())).focus_set()

    def _limpiar(self):
        self.memoria.clear()
        self.datos.clear()
        self.campos = {}
        self._armar_formulario()

    def _leer(self, params):
        args = {}
        for p in params:
            txt = self.campos[p.name].get()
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
                v = str(v) if not isinstance(v, list) else v
            args[p.name] = v
        return args

    # ---------- resolver ----------
    def resolver(self):
        try:
            mod, _ = self._funciones()
            nombre = self._interno()
            if nombre.startswith("simple → "):
                metodo = nombre.split("→ ")[1]
                p_init = _firma(regresion.Simple.__init__)
                p_met = _firma(getattr(regresion.Simple, metodo))
                modelo = regresion.Simple(**self._leer(p_init))
                args = self._leer(p_met)
                if metodo == "ajuste":
                    resultados = [modelo.ajuste(**args)]
                else:
                    resultados = [modelo.ajuste(), getattr(modelo, metodo)(**args)]
            else:
                f = getattr(mod, nombre)
                resultados = [f(**self._leer(_firma(f)))]
        except Exception as e:  # noqa: BLE001
            messagebox.showerror("No se pudo resolver", str(e) or e.__class__.__name__)
            return
        self._mostrar(resultados)

    def _mostrar_vacio(self):
        t = self.hoja
        t.configure(state="normal")
        t.delete("1.0", "end")
        t.insert("end", "Elegí el tema y el cálculo, completá los datos (los que tienen * son obligatorios) "
                        "y apretá Resolver.", "vacio")
        t.configure(state="disabled")

    def _tabla(self, tab):
        """Tabla con bordes, en letra de ancho fijo, como las de los apuntes."""
        t = self.hoja
        filas = [tab["columnas"], *tab["filas"]]
        anchos = [max(_ancho(str(f[j])) for f in filas) for j in range(len(tab["columnas"]))]

        def linea(izq, med, der):
            return izq + med.join("─" * (a + 2) for a in anchos) + der + "\n"

        def fila(celdas):
            partes = []
            for j, (c, a) in enumerate(zip(celdas, anchos)):
                c = str(c)
                relleno = " " * (a - _ancho(c))
                partes.append(f" {c}{relleno} " if j == 0 else f" {relleno}{c} ")
            return "│" + "│".join(partes) + "│\n"

        if tab["titulo"]:
            t.insert("end", tab["titulo"] + "\n", "tabla_tit")
        t.insert("end", linea("┌", "┬", "┐"), "tabla")
        t.insert("end", fila(tab["columnas"]), "tabla")
        t.insert("end", linea("├", "┼", "┤"), "tabla")
        for f in tab["filas"]:
            if str(f[0]) == "Total":
                t.insert("end", linea("├", "┼", "┤"), "tabla")
            t.insert("end", fila(f), "tabla")
        t.insert("end", linea("└", "┴", "┘"), "tabla")

    def _mostrar(self, resultados):
        t = self.hoja
        t.configure(state="normal")
        t.delete("1.0", "end")
        for res in resultados:
            t.insert("end", res.titulo + "\n", "titulo")
            # 1) Hipótesis, con el riesgo al costado (como «H0) … } α = 0,05»)
            for i, h in enumerate(res.hipotesis):
                t.insert("end", h, "hip")
                if i == 0 and res.riesgo:
                    t.insert("end", f"        {res.riesgo}", "riesgo")
                t.insert("end", "\n")
            # 2) Tablas (Foᵢ, P(kᵢ), Feᵢ; observados y esperados; diferencias)
            for tab in res.tablas:
                self._tabla(tab)
            # 3) Valor crítico, CR y RD (en los apuntes van antes de mirar la muestra)
            for nombre, texto, tag in (("Valor crítico", res.critico, "crit"), ("CR", res.cr, "etq"), ("RD", res.rd, "rd")):
                if texto:
                    t.insert("end", f"{nombre}: ", "etq")
                    t.insert("end", texto + "\n", tag)
            # 4) Desarrollo
            if res.pasos:
                t.insert("end", "Desarrollo\n", "sub")
                for i, paso in enumerate(res.pasos, 1):
                    tag = "h0" if paso.startswith("H0") else ""
                    t.insert("end", f"{i}.  ", "num")
                    t.insert("end", paso + "\n", tag)
            # 5) Conclusión en un recuadro (verde: no se rechaza; rojo: se rechaza; azul: estimación)
            if res.conclusion:
                lineas = res.conclusion.split("\n")
                if res.decision:
                    tag = "rechaza" if res.decision.startswith(RECHAZA) else "norechaza"
                else:
                    tag = "estima"
                t.insert("end", "\n")
                t.insert("end", lineas[0] + "\n", tag)
                for extra in lineas[1:]:
                    t.insert("end", extra + "\n", "estima")
            elif res.decision:
                t.insert("end", "\n")
                t.insert("end", f"{res.decision}\n", "rechaza" if res.decision.startswith(RECHAZA) else "norechaza")
            # 6) Valores calculados (para copiar números)
            if res.valores:
                t.insert("end", "Valores calculados\n", "sub")
                valores = {k: v for k, v in res.valores.items() if not (isinstance(v, list) and v and isinstance(v[0], dict))}
                nombres = {k: VALORES.get(k, k) for k in valores}
                ancho = max(_ancho(n) for n in nombres.values())
                for k, v in valores.items():
                    relleno = " " * (ancho - _ancho(nombres[k]))
                    t.insert("end", f"  {nombres[k]}{relleno}   {fmt(v)}\n", "valor")
            t.insert("end", "\n")
        t.configure(state="disabled")
        t.yview_moveto(0)
        self.after_idle(lambda: t.yview_moveto(0))  # la primera vez que se dibuja, Tk puede desplazar el texto
        self.texto_plano = "\n\n".join(str(r) for r in resultados)

    def _copiar(self):
        if self.texto_plano:
            self.clipboard_clear()
            self.clipboard_append(self.texto_plano)


def main():
    if sys.platform == "win32":
        try:
            import ctypes
            ctypes.windll.shcore.SetProcessDpiAwareness(1)  # texto nítido en pantallas con escala
        except Exception:  # noqa: BLE001
            pass
    App().mainloop()


if __name__ == "__main__":
    main()
