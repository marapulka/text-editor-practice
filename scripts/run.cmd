@echo off
rem Запуск TextPad.
chcp 65001 >nul
cd /d "%~dp0.."
python src\text_editor.py
if errorlevel 1 pause
exit /b %ERRORLEVEL%
