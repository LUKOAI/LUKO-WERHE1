@echo off
rem Uruchamia program z folderu, w ktorym lezy ten plik - bez okna konsoli.
cd /d "%~dp0"
if not exist ".venv\Scripts\pythonw.exe" goto :no_venv
".venv\Scripts\python.exe" -c "import sys" >nul 2>nul
if %errorlevel% neq 0 goto :bad_venv
start "" .\.venv\Scripts\pythonw.exe main.py
exit /b 0

:no_venv
echo Program nie jest jeszcze zainstalowany w tym folderze.
echo Uruchom najpierw plik Instaluj.bat.
pause
exit /b 1

:bad_venv
echo Srodowisko programu nie dziala na tym komputerze.
echo Tak jest np. po skopiowaniu folderu z innego komputera.
echo Uruchom plik Instaluj.bat - naprawi instalacje.
pause
exit /b 1
