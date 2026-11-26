"""Instalador del resolvedor de Estadística Aplicada.

Uso (desde la carpeta del proyecto):

    python instalar.py            instala en el Python con el que lo corrés
    python instalar.py --venv     crea un entorno aislado en .venv y lo instala ahí
    python instalar.py --tests    además corre todos los tests de la guía (~5 min)

En IntelliJ también podés abrir este archivo y apretar Run: se instala en el
intérprete que tenga configurado el proyecto, así después todo anda con Run.

Solo usa la biblioteca estándar, así que funciona en una computadora recién instalada.
"""
from __future__ import annotations

import os
import subprocess
import sys
import venv

RAIZ = os.path.dirname(os.path.abspath(__file__))
REQUISITOS = os.path.join(RAIZ, "requirements.txt")
VENV = os.path.join(RAIZ, ".venv")
MINIMO = (3, 10)


def titulo(texto):
    print(f"\n=== {texto} ===", flush=True)


def error(texto):
    print(f"\n[ERROR] {texto}", flush=True)
    sys.exit(1)


ENTORNO = {**os.environ, "PYTHONIOENCODING": "utf-8", "PYTHONUTF8": "1"}


def correr(cmd, capturar=False, mostrar=True):
    if mostrar:
        print("> " + " ".join(f'"{c}"' if " " in c else c for c in cmd), flush=True)
    if capturar:
        return subprocess.run(cmd, cwd=RAIZ, env=ENTORNO, capture_output=True, text=True,
                              encoding="utf-8", errors="replace")
    return subprocess.run(cmd, cwd=RAIZ, env=ENTORNO)


def python_del_venv():
    if os.name == "nt":
        return os.path.join(VENV, "Scripts", "python.exe")
    return os.path.join(VENV, "bin", "python")


def crear_venv():
    py = python_del_venv()
    if os.path.exists(py):
        print(f"Ya existe el entorno: {VENV}")
        return py
    print(f"Creando entorno virtual en {VENV} ...")
    try:
        venv.create(VENV, with_pip=True)
    except Exception as e:  # p. ej. Debian/Ubuntu sin python3-venv
        error(f"No se pudo crear el entorno virtual ({e}).\n"
              "En Linux instalá el paquete del sistema:  sudo apt install python3-venv")
    if not os.path.exists(py):
        error("Se creó .venv pero no se encontró su intérprete de Python.")
    return py


def asegurar_pip(py):
    if correr([py, "-m", "pip", "--version"], capturar=True).returncode == 0:
        return
    print("pip no está instalado; instalándolo con ensurepip ...")
    if correr([py, "-m", "ensurepip", "--upgrade"]).returncode != 0:
        error("No se pudo instalar pip. Reinstalá Python desde https://www.python.org "
              "marcando la opción «pip».")


def instalar(py):
    """Instala los requisitos. Devuelve False si el Python está «administrado externamente»."""
    asegurar_pip(py)
    correr([py, "-m", "pip", "install", "--upgrade", "pip"])
    r = correr([py, "-m", "pip", "install", "-r", REQUISITOS], capturar=True)
    print(r.stdout[-3000:])
    if r.returncode == 0:
        return True
    if "externally-managed-environment" in (r.stderr + r.stdout):
        return False  # Linux/Homebrew: el sistema no deja instalar fuera de un venv
    print(r.stderr[-3000:])
    # Sin permisos de administrador: probar en la carpeta del usuario
    if "Permission" in r.stderr or "denied" in r.stderr:
        print("Sin permisos para instalar en el sistema; probando con --user ...")
        if correr([py, "-m", "pip", "install", "--user", "-r", REQUISITOS]).returncode == 0:
            return True
    error("Falló la instalación de los paquetes. Revisá la conexión a Internet "
          "(o el proxy de la facultad) y volvé a correr el instalador.")


def verificar(py):
    titulo("Verificando")
    codigo = (
        "import sys; sys.path.insert(0, r'%s')\n"
        "import numpy, scipy, yaml\n"
        "print('numpy', numpy.__version__, '| scipy', scipy.__version__, '| pyyaml', yaml.__version__)\n"
        "from estad import core, media, varianza, bernoulli, comp_varianzas, comp_medias, chi2, regresion\n"
        "print('estad: todos los módulos cargan bien')\n"
        "try:\n"
        "    import tkinter; tkinter.Tcl(); print('tkinter OK (la interfaz gráfica va a andar)')\n"
        "except Exception as e:\n"
        "    print('AVISO_TK', e)\n"
    ) % RAIZ
    r = correr([py, "-c", codigo], capturar=True, mostrar=False)
    print(r.stdout)
    if r.returncode != 0:
        print(r.stderr)
        error("Los paquetes se instalaron pero el programa no carga (ver el error de arriba).")
    if "AVISO_TK" in r.stdout:
        print("[AVISO] Falta tkinter: el menú de consola anda, pero la interfaz gráfica no.\n"
              "  Windows: reinstalá Python desde python.org marcando «tcl/tk and IDLE».\n"
              "  Linux:   sudo apt install python3-tk\n"
              "  macOS:   brew install python-tk")


def main():
    args = set(sys.argv[1:])
    titulo("Python")
    print(f"{sys.executable}  (versión {sys.version.split()[0]})")
    if sys.version_info < MINIMO:
        error(f"Se necesita Python {MINIMO[0]}.{MINIMO[1]} o más nuevo. "
              "Descargalo de https://www.python.org/downloads/ y volvé a correr el instalador.")

    py = sys.executable
    if "--venv" in args:
        py = crear_venv()

    titulo("Instalando paquetes (numpy, scipy, pyyaml, pytest)")
    if not instalar(py):
        print("Este Python no permite instalar paquetes globales; uso un entorno virtual (.venv).")
        py = crear_venv()
        if not instalar(py):
            error("No se pudieron instalar los paquetes ni siquiera en .venv.")

    verificar(py)

    if "--tests" in args:
        titulo("Corriendo los tests de la guía (tarda unos minutos)")
        correr([py, "-m", "pytest", "-q"])

    titulo("Listo")
    print("Para abrir la interfaz gráfica:")
    print(f'  "{py}" -m estad gui' if py != sys.executable else "  python -m estad gui")
    if py != sys.executable:
        print("\nEn IntelliJ elegí este intérprete para el proyecto:")
        print("  File > Settings > Project > Python Interpreter > Add Interpreter >")
        print(f"  Add Local Interpreter > Existing >  {py}")
    else:
        print("\nEn IntelliJ: abrí estad/gui.py y apretá Run (▶).")


if __name__ == "__main__":
    main()
