@echo off
rem Frame-time benchmark in a real window. Example: bench.cmd --bench=rush --secs=30
rem The options are listed in tests\bench.gd. Close other programs first.
setlocal
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0tools\ensure_imports.ps1" || exit /b 1
set "DEMO=--demo"
echo.%* | findstr /c:"rush" /c:"fly" /c:"metro" /c:"ride" /c:"stairs" /c:"descent" >nul && set "DEMO="
"%~dp0tools\godot\Godot_v4.8-stable_win64_console.exe" --path "%~dp0." --resolution 2560x1440 -s res://tests/bench.gd -- %DEMO% %*
pause
