@echo off
chcp 65001 >nul
cd /d "%~dp0"
python -X utf8 -B read_x3a.py %*
pause
