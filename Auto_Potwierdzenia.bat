@echo off
rem Uruchamia program z folderu, w ktorym lezy ten plik - bez okna konsoli.
cd /d "%~dp0"
if not exist ".venv\Scripts\pythonw.exe" goto :no_venv
start "" .\.venv\Scripts\pythonw.exe main.py
exit /b 0

:no_venv
echo Program nie jest jeszcze zainstalowany w tym folderze.
echo Uruchom najpierw plik Instaluj.bat.
pause
exit /b 1
