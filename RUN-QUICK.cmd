@echo off
setlocal EnableExtensions
cd /d "%~dp0"

rem ===================================================================
rem  YOGA - quick start without rebuilding (after RUN.cmd was used once)
rem ===================================================================

title YOGA - Quick start

echo.
echo  YOGA - quick start on http://localhost:5177
echo.

where dotnet >nul 2>nul
if errorlevel 1 (
    echo  [X] .NET is not installed.
    pause
    exit /b 1
)

if not exist "hospital\bin\Debug\net10.0\hospital.dll" (
    echo  The project is not built yet. Run RUN.cmd first.
    echo.
    pause
    exit /b 1
)

powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0tools\port-busy.ps1"
if %errorlevel%==1 (
    echo  The server is already running on port 5177. Opening it...
    start "" "http://localhost:5177"
    timeout /t 3 /nobreak >nul
    exit /b 0
)

start "" /b powershell -NoProfile -WindowStyle Hidden -Command "Start-Sleep -Seconds 5; Start-Process 'http://localhost:5177'"

dotnet run --project "hospital\hospital.csproj" --launch-profile http --no-build

echo.
echo  Server stopped.
pause
