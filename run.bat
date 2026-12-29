@echo off
setlocal
cd /d "%~dp0"
where py >nul 2>nul
if not errorlevel 1 (
    py -3 bootstrap.py %*
) else (
    python bootstrap.py %*
)
set "GAME_EXIT=%errorlevel%"
if not "%GAME_EXIT%"=="0" (
    echo Startup failed. Python 3.10 or later and internet access for setup are required.
    pause
)
exit /b %GAME_EXIT%
