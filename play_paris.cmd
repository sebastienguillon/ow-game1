@echo off
rem The trial map: Paris in 1984, 1.2 x 1.2 km around Notre-Dame. Takes the same options as play.cmd, without the "--".
start "" "%~dp0tools\godot\Godot_v4.8-stable_win64.exe" --path "%~dp0." -- --city=paris %*
