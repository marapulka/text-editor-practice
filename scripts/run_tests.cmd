@echo off
rem Запуск автотестов TextPad без изменения политики выполнения PowerShell.
chcp 65001 >nul
cd /d "%~dp0.."
python -m unittest discover -s tests -v
exit /b %ERRORLEVEL%
