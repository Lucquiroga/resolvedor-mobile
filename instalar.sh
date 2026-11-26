#!/usr/bin/env sh
# Instalador para macOS / Linux:  sh instalar.sh   (acepta --venv y --tests)
cd "$(dirname "$0")" || exit 1
for PY in python3 python; do
    if command -v "$PY" >/dev/null 2>&1 && "$PY" -c "import sys; sys.exit(sys.version_info < (3,10))"; then
        exec "$PY" instalar.py "$@"
    fi
done
echo "No se encontró Python 3.10 o más nuevo."
echo "  macOS:  brew install python python-tk   (o https://www.python.org/downloads/)"
echo "  Linux:  sudo apt install python3 python3-venv python3-tk"
exit 1
