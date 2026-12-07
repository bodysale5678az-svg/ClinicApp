@echo off
setlocal EnableExtensions

rem ===================================================================
rem  YOGA - Clinic Management System
rem  Double-click this file. It builds, migrates, starts, opens Chrome.
rem
rem  Two rules this file follows, learned the hard way:
rem    1) every exit path ends in "pause" - the window must never flash
rem       closed before a message can be read;
rem    2) every step is appended to run.log - if it fails on another
rem       machine, run.log says exactly where.
rem
rem  Plain ASCII on purpose: Arabic in a .cmd breaks the console when the
rem  file is re-saved as UTF-8 with a BOM.
rem ===================================================================

cd /d "%~dp0"
set "LOG=%~dp0run.log"

rem ---------- start a fresh log ----------
> "%LOG%" echo ============================================================
>> "%LOG%" echo YOGA launcher  %DATE% %TIME%
>> "%LOG%" echo folder: %~dp0
>> "%LOG%" echo ============================================================

title YOGA - Clinic Management
echo.
echo  ============================================================
echo     YOGA - Clinic Management System
echo  ============================================================
echo.

where dotnet >nul 2>nul
if errorlevel 1 goto no_dotnet

rem ---------- is the app already answering? ----------
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0tools\server-alive.ps1"
if not errorlevel 1 goto already_running

rem ---------- build ----------
echo  [1/4] Building...
>> "%LOG%" echo.
>> "%LOG%" echo --- build ---
dotnet build "hospital\hospital.csproj" -v q --nologo >> "%LOG%" 2>&1
if errorlevel 1 goto build_failed
echo        ok

rem ---------- database ----------
echo  [2/4] Updating the database...
>> "%LOG%" echo.
>> "%LOG%" echo --- database ---
dotnet ef database update --project "hospital\hospital.csproj" --no-build >> "%LOG%" 2>&1
if errorlevel 1 goto db_failed
echo        ok

rem ---------- run ----------
echo  [3/4] Starting the server...
echo  [4/4] Opening the browser...
>> "%LOG%" echo.
>> "%LOG%" echo --- run ---
echo.
echo  ------------------------------------------------------------
echo    The browser opens on:  http://localhost:5177
echo.
echo    First time? Create the admin account at:
echo      http://localhost:5177/Account/RegisterAdmin
echo      allowed e-mails: hospital\appsettings.json - AdminSettings:AdminEmails
echo.
echo    Keep this window open. Close it or press Ctrl+C to stop.
echo  ------------------------------------------------------------
echo.

start "" /b powershell -NoProfile -WindowStyle Hidden -Command "Start-Sleep -Seconds 7; Start-Process 'http://localhost:5177'"

dotnet run --project "hospital\hospital.csproj" --launch-profile http --no-build

echo.
echo  Server stopped.
echo  Log: %LOG%
echo.
pause
exit /b 0

rem ===================================================================
:already_running
echo  The app is ALREADY running on http://localhost:5177
echo  Opening it in the browser - nothing to start.
echo.
start "" "http://localhost:5177"
echo  If the page does not load, the old server is stuck:
echo    Task Manager -^> hospital.exe -^> End task, then run this again.
echo.
pause
exit /b 0

rem ===================================================================
:no_dotnet
echo  [X] .NET is not installed on this machine.
echo      Download .NET 10: https://dotnet.microsoft.com/download/dotnet/10.0
echo.
pause
exit /b 1

rem ===================================================================
:build_failed
echo.
echo  [X] Build failed.
echo      Opening the full output: %LOG%
echo.
start "" notepad "%LOG%"
pause
exit /b 1

rem ===================================================================
:db_failed
echo.
echo  [X] The database could not be updated.
echo      Most likely SQL Server is not running, or the connection string
echo      in hospital\appsettings.json does not match this machine.
echo.
echo      No full SQL Server? Switch to LocalDB - README.md, "Quick start".
echo      Full output: %LOG%
echo.
pause
exit /b 1
