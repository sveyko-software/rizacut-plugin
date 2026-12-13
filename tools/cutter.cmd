@echo off
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0cutter.ps1" %*
exit /b %ERRORLEVEL%
