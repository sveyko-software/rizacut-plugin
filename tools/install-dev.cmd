@echo off
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0install-dev.ps1" %*
exit /b %ERRORLEVEL%
