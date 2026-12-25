@echo off
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0tools\ensure_vehicle_imports.ps1" || exit /b 1
start "" "%~dp0tools\godot\Godot_v4.8-stable_win64.exe" --path "%~dp0." -- --demo %*
