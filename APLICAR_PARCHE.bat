@echo off
setlocal
chcp 65001 >nul
set PYTHONIOENCODING=utf-8
title Parche ViceDealerships en español
echo ============================================================
echo   Parche en español + arreglo de compra para ViceDealerships
echo   Mod original: Quiq_Ovel  -  Parche: ver LEEME.txt
echo ============================================================
echo.
set "PY="
where py >nul 2>nul && set "PY=py -3"
if not defined PY where python >nul 2>nul && set "PY=python"
if not defined PY (
  echo [ERROR] Necesitas Python 3 instalado: https://www.python.org/downloads/
  echo Al instalarlo marca "Add Python to PATH".
  pause
  exit /b 1
)
echo [*] Instalando lo que necesita el parche (pefile, capstone, keystone-engine)...
%PY% -m pip install --user --quiet pefile capstone keystone-engine
if errorlevel 1 (
  echo [ERROR] No se pudieron instalar los complementos de Python.
  pause
  exit /b 1
)
%PY% -I "%~dp0parche\aplicar.py" "%~dp0."
echo.
pause
