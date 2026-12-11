@echo off
setlocal
title Auto_Potwierdzenia - aktualizacja
cd /d "%~dp0"
if %errorlevel% neq 0 goto :err_cd
if not exist ".venv\Scripts\python.exe" goto :no_venv
if not exist "update.py" goto :no_update

rem Calosc w jednym bloku: aktualizacja moze podmienic takze ten plik, a cmd
rem czyta plik .bat na biezaco. Blok jest wczytany w calosci przed wykonaniem.
(
  ".venv\Scripts\python.exe" update.py
  if errorlevel 1 (
    echo.
    echo Aktualizacja NIE zostala ukonczona - przeczytaj komunikaty powyzej.
    pause
    exit /b 1
  )
  echo.
  echo Gotowe. Zamknij program Auto_Potwierdzenia i uruchom go ponownie.
  pause
  exit /b 0
)

:err_cd
echo BLAD: nie moge przejsc do folderu programu.
goto :fail

:no_venv
echo BLAD: program nie jest zainstalowany w tym folderze - brak .venv.
echo Uruchom najpierw plik Instaluj.bat.
goto :fail

:no_update
echo BLAD: w tym folderze nie ma pliku update.py.
goto :fail

:fail
echo.
pause
exit /b 1
