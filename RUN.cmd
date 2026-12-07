@echo off
setlocal EnableExtensions

rem ===================================================================
rem  YOGA - Clinic Management System
rem  Double-click this file. It does everything:
rem    1) checks .NET
rem    2) builds the project
rem    3) updates the database
rem    4) starts the server and opens the browser
rem
rem  Plain ASCII on purpose: a .cmd with Arabic text breaks the console
rem  when the file is re-saved as UTF-8 with a BOM.
rem ===================================================================

title YOGA - Clinic Management
cd /d "%~dp0"

echo.
echo  ============================================================
echo     YOGA - Clinic Management System
echo  ============================================================
echo.

where dotnet >nul 2>nul
if errorlevel 1 (
    echo  [X] .NET is not installed.
    echo      Download .NET 10: https://dotnet.microsoft.com/download/dotnet/10.0
    echo.
    pause
    exit /b 1
)

rem ---------- already running? open it instead of failing ----------
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0tools\port-busy.ps1"
if %errorlevel%==1 (
    echo  The server is already running on port 5177.
    echo  Opening it in the browser...
    start "" "http://localhost:5177"
    timeout /t 3 /nobreak >nul
    exit /b 0
)

echo  [1/4] Building...
dotnet build "hospital\hospital.csproj" -v q --nologo
if errorlevel 1 (
    echo.
    echo  [X] Build failed. Read the errors above.
    echo.
    pause
    exit /b 1
)

echo  [2/4] Updating the database...
dotnet ef database update --project "hospital\hospital.csproj" --no-build
if errorlevel 1 (
    echo.
    echo  [X] Database update failed. Is SQL Server running?
    echo      No full SQL Server? Switch to LocalDB - see README.md, Quick start.
    echo.
    pause
    exit /b 1
)

echo  [3/4] Starting the server...
echo  [4/4] Opening the browser...
echo.
echo  ------------------------------------------------------------
echo    http://localhost:5177
echo.
echo    First time? Create the admin account at:
echo      http://localhost:5177/Account/RegisterAdmin
echo      allowed e-mails: hospital\appsettings.json - AdminSettings:AdminEmails
echo.
echo    To stop: close this window or press Ctrl+C
echo  ------------------------------------------------------------
echo.

start "" /b powershell -NoProfile -WindowStyle Hidden -Command "Start-Sleep -Seconds 6; Start-Process 'http://localhost:5177'"

dotnet run --project "hospital\hospital.csproj" --launch-profile http --no-build

echo.
echo  Server stopped.
pause
