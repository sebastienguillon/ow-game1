@echo off
"%~dp0tools\godot\Godot_v4.8-stable_win64_console.exe" --headless --fixed-fps 60 --path "%~dp0." -s res://tests/test_all.gd
pause
