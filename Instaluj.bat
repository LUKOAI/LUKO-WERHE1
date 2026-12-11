@echo off
setlocal
title Auto_Potwierdzenia - instalacja
cd /d "%~dp0"
if %errorlevel% neq 0 goto :err_cd

echo ============================================================
echo   Auto_Potwierdzenia - instalacja
echo ============================================================
echo Folder programu:
echo   "%CD%"
echo.
echo Uruchamiaj ten plik zwyklym dwuklikiem, na koncie osoby, ktora bedzie
echo uzywac programu - NIE przez "Uruchom jako administrator".
echo.

if not exist "main.py" goto :err_folder
if not exist "requirements.txt" goto :err_folder

rem --- [1/5] Python 3.10 lub nowszy -----------------------------------------
echo [1/5] Sprawdzam Pythona - to moze chwile potrwac...
set "PY="
py -3 -c "import sys; raise SystemExit(0 if sys.version_info >= (3, 10) else 1)" >nul 2>nul
if %errorlevel% equ 0 set "PY=py -3"
if defined PY goto :have_python
python -c "import sys; raise SystemExit(0 if sys.version_info >= (3, 10) else 1)" >nul 2>nul
if %errorlevel% equ 0 set "PY=python"
if defined PY goto :have_python
goto :err_python

:have_python
echo [1/5] Python - OK
%PY% -c "import sys; print('      wersja ' + sys.version.split()[0])"

rem Windows ogranicza dlugosc sciezek do okolo 260 znakow, a biblioteki maja
rem gleboko zagniezdzone pliki. Zbyt dluga sciezka folderu = nieudana instalacja.
%PY% -c "import os, sys; raise SystemExit(1 if len(os.getcwd()) > 110 else 0)"
if %errorlevel% equ 0 goto :path_ok
if not exist ".venv\Scripts\python.exe" goto :err_longpath
echo UWAGA: sciezka do folderu programu jest dluga. Gdyby instalacja bibliotek
echo sie nie udala, przenies folder w krotsze miejsce, np. C:\Auto_Potwierdzenia.

:path_ok

rem --- [2/5] Srodowisko programu (.venv) ------------------------------------
rem .venv skopiowane z innego komputera albo niedokonczone nie dziala -
rem wtedy powstaje od nowa.
if not exist ".venv\Scripts\python.exe" goto :make_venv
".venv\Scripts\python.exe" -c "import pip" >nul 2>nul
if %errorlevel% equ 0 goto :venv_ok
echo [2/5] Srodowisko .venv nie dziala na tym komputerze - tworze je od nowa...
%PY% -m venv --clear ".venv"
if %errorlevel% neq 0 goto :err_venv
goto :venv_ok

:make_venv
echo [2/5] Tworze srodowisko programu .venv ...
%PY% -m venv ".venv"
if %errorlevel% neq 0 goto :err_venv

:venv_ok
echo [2/5] Srodowisko .venv - OK

rem --- [3/5] Biblioteki -----------------------------------------------------
echo [3/5] Instaluje biblioteki - to moze potrwac kilka minut...
".venv\Scripts\python.exe" -m pip install --disable-pip-version-check -r requirements.txt
if %errorlevel% neq 0 goto :err_pip

rem --- [4/5] Przegladarka Firefox uzywana przez program ---------------------
echo [4/5] Pobieram przegladarke Firefox dla programu - okolo 100 MB...
".venv\Scripts\python.exe" -m playwright install firefox
if %errorlevel% neq 0 goto :err_browser

rem --- [5/5] Skrot na pulpicie ----------------------------------------------
echo [5/5] Tworze skrot na pulpicie...
".venv\Scripts\python.exe" -m app.shortcut
if %errorlevel% neq 0 echo       Skrot mozna utworzyc pozniej w programie: zakladka Ustawienia.

echo.
echo ============================================================
echo   GOTOWE.
echo   Uruchom program skrotem "Auto_Potwierdzenia" na pulpicie
echo   albo plikiem Auto_Potwierdzenia.bat w tym folderze.
echo   Co dalej: INSTRUKCJA.pdf, rozdzial 1.4 "Pierwsze uruchomienie".
echo ============================================================
echo.
pause
exit /b 0

:err_cd
echo BLAD: nie moge przejsc do folderu programu.
echo Jesli program lezy na dysku sieciowym, skopiuj caly folder na dysk tego komputera.
goto :fail

:err_folder
echo BLAD: w tym folderze nie ma plikow programu - brak main.py.
echo Najpierw rozpakuj caly plik ZIP: prawy przycisk myszy, "Wyodrebnij wszystkie",
echo a potem uruchom Instaluj.bat z rozpakowanego folderu.
goto :fail

:err_python
echo BLAD: nie znaleziono Pythona 3.10 lub nowszego.
echo   1. Wejdz na https://www.python.org/downloads/ i pobierz Pythona.
echo   2. Zainstaluj go. Jesli instalator ma kratke "Add python.exe to PATH" - zaznacz ja.
echo   3. Zamknij to okno i uruchom Instaluj.bat jeszcze raz.
goto :fail

:err_longpath
echo BLAD: sciezka do folderu programu jest za dluga - patrz "Folder programu" powyzej.
echo Windows nie pozwala na tak dlugie sciezki przy instalacji bibliotek.
echo Przenies caly folder programu w krotkie miejsce i nadaj mu krotka nazwe,
echo np. C:\Auto_Potwierdzenia - a potem uruchom Instaluj.bat stamtad.
goto :fail

:err_venv
echo BLAD: nie udalo sie utworzyc srodowiska .venv.
echo Zamknij program Auto_Potwierdzenia, jesli jest otwarty, i uruchom Instaluj.bat ponownie.
goto :fail

:err_pip
echo BLAD: nie udalo sie zainstalowac bibliotek.
echo - Sprawdz polaczenie z internetem i uruchom Instaluj.bat jeszcze raz.
echo - Jesli powyzej jest komunikat "No such file or directory" albo "Long Path",
echo   folder programu ma za dluga sciezke: przenies go w krotkie miejsce,
echo   np. C:\Auto_Potwierdzenia, i uruchom Instaluj.bat stamtad.
goto :fail

:err_browser
echo BLAD: nie udalo sie pobrac przegladarki Firefox dla programu.
echo Sprawdz polaczenie z internetem i uruchom Instaluj.bat jeszcze raz.
goto :fail

:fail
echo.
echo Instalacja NIE zostala ukonczona.
pause
exit /b 1
