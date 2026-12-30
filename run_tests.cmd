@echo off
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0tests\run_tests.ps1" %*
pause
