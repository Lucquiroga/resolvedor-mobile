@echo off
rem Instalador para Windows: doble clic o escribir  instalar  en la terminal de IntelliJ.
rem Busca Python; si no esta, ofrece instalarlo con winget. Pasa los argumentos (--venv, --tests).
setlocal
cd /d "%~dp0"

set "PY="
where py >nul 2>nul && py -3 -c "import sys; sys.exit(sys.version_info < (3,10))" >nul 2>nul && set "PY=py -3"
if not defined PY (
    where python >nul 2>nul && python -c "import sys; sys.exit(sys.version_info < (3,10))" >nul 2>nul && set "PY=python"
)

if not defined PY (
    echo No se encontro Python 3.10 o mas nuevo.
    where winget >nul 2>nul
    if errorlevel 1 (
        echo Descargalo de https://www.python.org/downloads/ ^(marca "Add python.exe to PATH"^) y volve a correr instalar.bat
        pause
        exit /b 1
    )
    choice /m "Instalar Python 3.12 con winget ahora"
    if errorlevel 2 exit /b 1
    winget install -e --id Python.Python.3.12 --accept-package-agreements
    echo.
    echo Python instalado. Cerra esta ventana ^(o reinicia IntelliJ^) y volve a correr instalar.bat
    pause
    exit /b 0
)

%PY% instalar.py %*
set "CODIGO=%ERRORLEVEL%"
rem Si se abrio con doble clic, que no se cierre la ventana antes de leer el resultado
echo %CMDCMDLINE% | find /i "%~nx0" >nul && pause
exit /b %CODIGO%
