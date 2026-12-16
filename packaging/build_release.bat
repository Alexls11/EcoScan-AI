@echo off
setlocal
cd /d "%~dp0.."
if not exist ".venv\Scripts\python.exe" call instalar.bat
if errorlevel 1 exit /b 1
set "PY=.venv\Scripts\python.exe"
"%PY%" -m pip install -r packaging\requirements-build.txt || exit /b 1
powershell.exe -NoProfile -File packaging\tools.ps1 || exit /b 1
powershell.exe -NoProfile -File packaging\wizard.ps1 || exit /b 1
"%PY%" -m PyInstaller --noconfirm packaging\EcoScan_AI.spec || exit /b 1
"%PY%" packaging\licenses.py || exit /b 1
"%PY%" verificar_robustez.py || exit /b 1
"%PY%" prueba_web.py empaquetado101 dist\EcoScan_AI\EcoScan_AI.exe || exit /b 1
build\tools\Inno\ISCC.exe /Q packaging\EcoScan_AI.iss || exit /b 1
"%PY%" packaging\checksums.py || exit /b 1
echo Instalador listo en release.
endlocal
