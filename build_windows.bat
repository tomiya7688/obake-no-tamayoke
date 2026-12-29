@echo off
setlocal
cd /d "%~dp0"
call run.bat --build
set "BUILD_EXIT=%errorlevel%"
if "%BUILD_EXIT%"=="0" pause
exit /b %BUILD_EXIT%
