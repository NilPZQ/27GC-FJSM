@echo off
chcp 65001 >nul
cd /d "%~dp0"
python -X utf8 -B field.py --build
if errorlevel 1 echo FAILED
pause
