@echo off
rem Uruchamia program Z OKNEM KONSOLI - do diagnozowania bledow startu.
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" goto :no_venv
.\.venv\Scripts\python.exe main.py
pause
exit /b 0

:no_venv
echo Program nie jest jeszcze zainstalowany w tym folderze.
echo Uruchom najpierw plik Instaluj.bat.
pause
exit /b 1
