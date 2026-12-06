"""CLI: `python -m estad` (interactivo), `python -m estad resolver archivo.yaml` o `python -m estad planteo` (asistente)."""
from __future__ import annotations

import inspect
import os
import sys

if __package__ in (None, ""):
    # Ejecutado como script (por ejemplo, el botón Run de IntelliJ sobre este archivo):
    # no hay paquete padre, así que se agrega la carpeta estad_pkg al path y se importa por nombre.
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    from estad import bernoulli, chi2, comp_medias, comp_varianzas, media, regresion, varianza
else:
    from . import bernoulli, chi2, comp_medias, comp_varianzas, media, regresion, varianza

TEMAS = {
    "1": ("Tema I – Media", media, ["intervalo", "n_para_error", "ensayo", "beta", "n_alfa_beta", "alfa_posteriori"]),
    "2": ("Tema II – Varianza / desvío", varianza, ["intervalo", "n_relacion", "ensayo", "n_alfa_beta"]),
    "3": ("Tema III – Bernoulli", bernoulli, ["intervalo", "elegir_aproximacion", "n_estimar", "n_relacion", "ensayo", "alfa_posteriori",
                                             "plan_exacto", "n_normal", "n_poisson", "aql_ltpd"]),
    "4": ("Tema IV – Comparación de varianzas", comp_varianzas, ["intervalo", "ensayo", "prueba_F_previa", "n_alfa_beta", "n_relacion"]),
    "5": ("Tema V – Comparación de medias", comp_medias, ["comparar", "comparar_agrupados", "apareadas", "h_minimo", "n_para_error"]),
    "6": ("Tema VI – Chi-Cuadrado", chi2, ["contingencia", "bondad_ajuste", "ajuste_poisson", "ajuste_continuo"]),
    "7": ("Temas VII/VIII – Regresión", regresion, ["simple", "comparar_modelos", "por_origen", "multiple"]),
}
MODULOS = {"media": media, "varianza": varianza, "bernoulli": bernoulli, "comp_varianzas": comp_varianzas,
           "comp_medias": comp_medias, "chi2": chi2, "regresion": regresion}


def _valor(txt: str):
    txt = txt.strip()
    if txt == "":
        return None
    if ";" in txt:  # matriz: filas separadas por ;
        return [_valor(f) for f in txt.split(";") if f.strip()]
    # Con espacios, cada número va separado por espacio y la coma es decimal ("3,8 4,1" → [3.8, 4.1]).
    # Sin espacios y con varias comas, la coma separa enteros ("1,2,3" → [1, 2, 3]).
    if any(c.isspace() for c in txt):
        # Un guion suelto separa datos, como en la guía ("3,8 – 3,74 – 3,98"); pegado a un número es el signo.
        partes = [p for p in txt.split() if p not in ("-", "–", "—")]
    elif txt.count(",") > 1:
        partes = txt.split(",")
    else:
        partes = [txt]
    def num(s):
        if s.lower() in ("si", "sí", "s", "true", "verdadero"):
            return True
        if s.lower() in ("no", "false", "falso"):
            return False
        s = s.replace(",", ".")
        try:
            return int(s)
        except ValueError:
            try:
                return float(s)
            except ValueError:
                return s
    vals = [num(p) for p in partes]
    return vals if len(vals) > 1 else vals[0]


def _pedir_args(func):
    args = {}
    from .explicaciones import explicacion, texto_plano
    print(texto_plano(explicacion(func)))
    print("(Enter = valor por defecto / no aplica. Listas: 3,8 4,1 5 o 3.8 4.1 5. Tablas: filas separadas por ';')")
    for nombre, par in inspect.signature(func).parameters.items():
        if nombre == "self":
            continue
        defecto = "" if par.default is inspect._empty else f" [{par.default}]"
        txt = input(f"  {nombre}{defecto}: ")
        v = _valor(txt)
        if v is not None:
            args[nombre] = v
    return args


def _simple_interactivo():
    print("Datos de la regresión simple (x e y como listas).")
    x = _valor(input("  x: "))
    y = _valor(input("  y: "))
    t = input("  transformación [lineal | doble_log | log_lineal | lineal_log] (Enter = lineal): ").strip() or "lineal"
    m = regresion.Simple(x, y, transformacion=t)
    print(m.ajuste())
    metodos = ["ic_rho", "ic_b1", "ensayo_b1", "intervalo_y"]
    while True:
        op = input("\nOtra consulta sobre esta recta? " + " / ".join(f"{i + 1}) {n}" for i, n in enumerate(metodos)) + " / Enter = salir: ").strip()
        if not op:
            return
        f = getattr(m, metodos[int(op) - 1])
        print(f(**_pedir_args(f)))


def interactivo():
    while True:
        print("\n=== Estadística Aplicada – resolvedor ===")
        for k, (n, _, _) in TEMAS.items():
            print(f"  {k}) {n}")
        print("  a) Asistente de planteo: no sé qué tema o qué caso es")
        try:
            op = input("Tema (Enter = salir): ").strip()
        except EOFError:
            return
        if not op:
            return
        if op.lower() == "a":
            from .planteo import recorrer_consola
            recorrer_consola()
            continue
        if op not in TEMAS:
            print("Opción inválida.")
            continue
        nombre, mod, funcs = TEMAS[op]
        for i, f in enumerate(funcs, 1):
            print(f"  {i}) {f}")
        try:
            fi = funcs[int(input("Cálculo: ")) - 1]
        except (ValueError, IndexError):
            print("Opción inválida.")
            continue
        except EOFError:
            return
        try:
            if fi == "simple":
                _simple_interactivo()
            else:
                f = getattr(mod, fi)
                print("\n" + str(f(**_pedir_args(f))))
        except EOFError:
            return
        except Exception as e:  # noqa: BLE001
            print(f"Error: {e}")


def resolver(ruta: str):
    import yaml
    with open(ruta, encoding="utf-8") as fh:
        doc = yaml.safe_load(fh)
    problemas = doc if isinstance(doc, list) else [doc]
    for p in problemas:
        print("\n" + "#" * 70)
        if p.get("titulo"):
            print(p["titulo"])
        if p.get("funcion") == "simple":
            m = regresion.Simple(**p["datos"])
            print(m.ajuste(**p.get("ajuste", {})))
            for ped in p.get("pedidos", []):
                print(getattr(m, ped["metodo"])(**ped.get("args", {})))
        else:
            f = getattr(MODULOS[p["tema"]], p["funcion"])
            print(f(**p.get("datos", {})))


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv and argv[0] in ("ayuda", "guia", "guía", "help"):
        from pathlib import Path
        guia = Path(__file__).resolve().parent.parent / "docs" / "GUIA_DE_USO.md"
        print(guia.read_text(encoding="utf-8") if guia.exists() else "No se encontró docs/GUIA_DE_USO.md")
        return
    if argv and argv[0] == "planteo":
        if __package__:
            from .planteo import recorrer_consola
        else:
            from estad.planteo import recorrer_consola
        recorrer_consola()
        return
    if argv and argv[0] == "gui":
        if __package__:
            from .gui import main as abrir_gui
        else:
            from estad.gui import main as abrir_gui
        abrir_gui()
    elif argv and argv[0] == "resolver":
        for ruta in argv[1:]:
            resolver(ruta)
    else:
        interactivo()


if __name__ == "__main__":
    main()
