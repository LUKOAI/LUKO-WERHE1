# Auto_Potwierdzenia (WERHE / WERKON Polska)

Program na Windows, ktory przygotowuje comiesieczna dokumentacje dla urzedu skarbowego
dla zamowien eksportowych poza UE: pobiera zamowienia z Apilo, robi zrzuty ekranu
(tracking kuriera, Amazon Seller Central, panel Apilo), sciaga faktury i sklada
gotowe do druku pliki PDF.

**Pelna instrukcja: [INSTRUKCJA.pdf](INSTRUKCJA.pdf)** (to samo w [INSTRUKCJA.md](INSTRUKCJA.md)).

## Instalacja w skrocie

1. Zainstaluj Pythona 3.11 lub nowszego z https://www.python.org/downloads/
   (jesli instalator ma kratke "Add python.exe to PATH" - zaznacz ja).
2. Na tej stronie kliknij zielony przycisk **Code**, potem **Download ZIP**
   ([bezposredni link](https://github.com/LUKOAI/LUKO-WERHE1/archive/refs/heads/claude/desktop-automation-tool-PhjMR.zip)).
3. Rozpakuj ZIP (prawy przycisk - "Wyodrebnij wszystkie"). Folder programu to ten,
   w ktorym widac `main.py` i `Instaluj.bat` (po rozpakowaniu bywa "folder w folderze").
   Przenies go w krotkie miejsce i nadaj krotka nazwe, np. `C:\Auto_Potwierdzenia` -
   Windows ma limit dlugosci sciezek i w gleboko zagniezdzonym folderze instalacja
   sie nie uda. Nie do `C:\Program Files`.
4. W folderze programu kliknij dwa razy **`Instaluj.bat`** (zwyklym dwuklikiem, nie
   "jako administrator"). Na koncu na pulpicie pojawi sie skrot **Auto_Potwierdzenia**.
5. Uruchom program skrotem, wpisz dane Apilo i kliknij "Polacz z Apilo".

Program nie jest przywiazany do zadnego folderu ani nazwy uzytkownika: ustawienia
(`config.json`), logi (`logs`), logowania (`browser_profiles`) i - domyslnie - wyniki
(`WERHE_PDF`) trzyma we wlasnym folderze. Folder wynikow zmienia sie w zakladce
**Ustawienia**.

## Pliki do klikania

| Plik | Do czego |
|---|---|
| `Instaluj.bat` | instalacja lub naprawa instalacji (mozna uruchamiac wiele razy) |
| `Auto_Potwierdzenia.bat` | uruchomienie programu (to samo co skrot na pulpicie) |
| `Aktualizuj.bat` | pobranie najnowszej wersji programu |
| `WERHE_Uruchom.bat` | uruchomienie z oknem konsoli - do diagnozowania bledow |

## Wyniki

```
<folder wynikow>\PDFy_RRRR_MM\
  DO_WYDRUKU\    kompletne PDF-y zamowien + podsumowanie.pdf / podsumowanie.xlsx
  DO_KONTROLI\   zestawy niekompletne, materialy robocze, _RAPORT_BRAKOW_*.txt
```

## Dla programisty

- `main.py` - start; `app/` - kod (GUI: `app/gui.py`, przebieg: `app/pipeline.py`,
  sciezki: `app/paths.py`, skrot: `app/shortcut.py`).
- `requirements.txt` - biblioteki potrzebne do dzialania.
- `update.py` - aktualizacja plikow programu z tej galezi (uzywa go `Aktualizuj.bat`).
