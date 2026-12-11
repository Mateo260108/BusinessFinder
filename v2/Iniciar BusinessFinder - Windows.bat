@echo off
setlocal
cd /d "%~dp0"
title BusinessFinder

set "UV=uv"
where uv >nul 2>nul
if not errorlevel 1 goto run

set "UV=%USERPROFILE%\.local\bin\uv.exe"
if exist "%UV%" goto run

echo Instalando uv, solo la primera vez / Installing uv, first time only...
powershell -NoProfile -ExecutionPolicy Bypass -Command "irm https://astral.sh/uv/install.ps1 | iex"
if exist "%UV%" goto run

echo.
echo No se pudo instalar uv / Could not install uv.
pause
exit /b 1

:run
echo Abriendo BusinessFinder / Starting BusinessFinder...
echo La primera vez puede tardar un par de minutos / The first time can take a couple of minutes.
echo Cierra esta ventana para salir / Close this window to quit.
echo.
"%UV%" run --frozen app.py
if errorlevel 1 pause
