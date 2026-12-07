@echo off
setlocal EnableExtensions
cd /d "%~dp0"

rem ===================================================================
rem  YOGA - quick start without rebuilding (after RUN.cmd worked once)
rem  Same rule as RUN.cmd: no exit path without "pause".
rem ===================================================================

set "LOG=%~dp0run.log"
title YOGA - Quick start

echo.
echo  YOGA - quick start on http://localhost:5177
echo.

where dotnet >nul 2>nul
if errorlevel 1 goto no_dotnet

if not exist "hospital\bin\Debug\net10.0\hospital.dll" goto not_built

powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0tools\server-alive.ps1"
if not errorlevel 1 goto already_running

start "" /b powershell -NoProfile -WindowStyle Hidden -Command "Start-Sleep -Seconds 5; Start-Process 'http://localhost:5177'"

dotnet run --project "hospital\hospital.csproj" --launch-profile http --no-build

echo.
echo  Server stopped.
echo.
pause
exit /b 0

:already_running
echo  Already running on http://localhost:5177 - opening it.
echo.
start "" "http://localhost:5177"
pause
exit /b 0

:not_built
echo  The project has not been built yet. Run RUN.cmd first.
echo.
pause
exit /b 1

:no_dotnet
echo  [X] .NET is not installed.
echo.
pause
exit /b 1
