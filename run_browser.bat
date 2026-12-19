@echo off
cd /d "%~dp0"
py -3 web.py
if errorlevel 1 pause
