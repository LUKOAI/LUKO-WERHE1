@echo off
rem Uruchamia program Z OKNEM KONSOLI - do diagnozowania bledow startu.
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" goto :no_venv
".venv\Scripts\python.exe" -c "import sys" >nul 2>nul
if %errorlevel% neq 0 goto :bad_venv

rem Calosc w jednym bloku: plik moze zostac podmieniony przez aktualizacje,
rem gdy program jest otwarty, a cmd czyta plik .bat na biezaco.
(
  .\.venv\Scripts\python.exe main.py
  pause
  exit /b 0
)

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
