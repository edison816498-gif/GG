@echo off
cd /d "%~dp0"
py -3 -m endless_front
if errorlevel 1 pause
