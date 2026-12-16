@echo off
cd /d "%~dp0"
py -3.14 -m venv .venv
if errorlevel 1 (
  echo Error al configurar Python 3.14.
  pause
  exit /b 1
)
.venv\Scripts\python.exe -m pip install --upgrade pip
if errorlevel 1 goto error
.venv\Scripts\python.exe -m pip install -r requirements.txt
if errorlevel 1 goto error
echo Instalacion completada.
pause
exit /b 0
:error
echo Error de instalacion.
pause
exit /b 1