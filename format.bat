@echo off
setlocal
cd /d "%~dp0"
".venv\Scripts\python.exe" -m ruff format %* bootstrap.py tests/test_bootstrap.py
exit /b %errorlevel%
