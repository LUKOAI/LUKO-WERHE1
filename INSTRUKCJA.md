# Auto_Potwierdzenia — instrukcja instalacji i obsługi

Program automatycznie przygotowuje comiesięczną dokumentację dla urzędu skarbowego
dla zamówień eksportowych poza UE: pobiera zamówienia z Apilo, robi zrzuty ekranu
(tracking kuriera, Amazon, panel Apilo), ściąga faktury (Apilo i Amazon)
i skleja wszystko w gotowe do druku pliki PDF.

---

## CZĘŚĆ 1 — INSTALACJA (jednorazowo, na nowym komputerze)

Program **nie jest przywiązany do żadnego folderu ani nazwy użytkownika**.
Może leżeć w dowolnym miejscu na dysku (byle ścieżka była krótka — patrz 1.2).
Wszystko, czego potrzebuje — ustawienia,
logi, zapamiętane logowania i (domyślnie) także wyniki — trzyma **we własnym
folderze**, obok pliku `main.py`:

```
Auto_Potwierdzenia\            ← folder programu (dowolna nazwa i miejsce)
├── main.py, app\, ...         ← program
├── Instaluj.bat               ← instalacja (dwuklik)
├── Auto_Potwierdzenia.bat     ← uruchomienie (dwuklik)
├── Aktualizuj.bat             ← aktualizacja (dwuklik)
├── config.json                ← ustawienia (powstaje sam)
├── logs\                      ← logi
├── browser_profiles\          ← zapamiętane logowania
└── WERHE_PDF\                 ← wyniki (domyślnie; do zmiany w Ustawieniach)
```

> Napisy na przyciskach w programie są bez polskich znaków (np. „Polacz z Apilo",
> „Utworz skrot na pulpicie"). W instrukcji piszemy je normalnie, po polsku.

### 1.1. Zainstaluj Pythona

1. Wejdź na <https://www.python.org/downloads/> i pobierz **Python 3.11** lub nowszy.
2. Uruchom pobrany instalator. **WAŻNE:** jeśli na pierwszym ekranie jest kratka
   **„Add python.exe to PATH"** (w starszych wersjach „Add Python to PATH") —
   zaznacz ją.
3. Dokończ instalację (w klasycznym instalatorze: przycisk „Install Now")
   i poczekaj do końca.

Nie trzeba niczego więcej ustawiać — `Instaluj.bat` (punkt 1.3) sam sprawdzi,
czy Python jest gotowy, i powie, jeśli czegoś brakuje.

### 1.2. Pobierz program z GitHuba

1. Otwórz w przeglądarce stronę programu (kliknij link):
   <https://github.com/LUKOAI/LUKO-WERHE1/tree/claude/desktop-automation-tool-PhjMR>
2. Kliknij zielony przycisk **Code** (nad listą plików, po prawej), a w okienku,
   które się rozwinie — **Download ZIP** (na samym dole).
   Można też od razu użyć bezpośredniego linku do ZIP-a:
   <https://github.com/LUKOAI/LUKO-WERHE1/archive/refs/heads/claude/desktop-automation-tool-PhjMR.zip>
3. Plik `LUKO-WERHE1-claude-desktop-automation-tool-PhjMR.zip` trafi do folderu
   **Pobrane**.
4. Kliknij go **prawym przyciskiem → Właściwości**. Jeśli na dole jest kratka
   **Odblokuj** — zaznacz ją i kliknij OK (Windows nie będzie potem ostrzegał
   przy uruchamianiu plików programu).
5. Kliknij ZIP **prawym przyciskiem → Wyodrębnij wszystkie…**, wskaż miejsce
   (np. dysk `C:\`) i kliknij **Wyodrębnij**. Powstanie folder
   `LUKO-WERHE1-claude-desktop-automation-tool-PhjMR` — to jest **folder
   programu**. Uwaga: po rozpakowaniu bywa „folder w folderze" o tej samej
   nazwie — folder programu to ten, w którym widać pliki `main.py`
   i `Instaluj.bat`.
6. **Zmień nazwę folderu programu na krótką**, np. `Auto_Potwierdzenia`,
   i trzymaj go płytko na dysku — tak, żeby cała ścieżka była krótka,
   np. `C:\Auto_Potwierdzenia`.

Gdzie go położyć:

- dobrze: zwykły folder na dysku, np. `C:\Auto_Potwierdzenia`,
- **ważne — krótka ścieżka:** Windows ma limit długości ścieżek. W głęboko
  zagnieżdżonym folderze (np. `Pobrane\LUKO-…\LUKO-…`) instalacja bibliotek
  się nie uda — `Instaluj.bat` wtedy o tym napisze i poprosi o przeniesienie,
- źle: `C:\Program Files` (Windows nie pozwala tam zapisywać),
- źle: folder synchronizowany z OneDrive (program zapisuje dużo małych plików),
- **nie uruchamiaj** niczego z wnętrza ZIP-a — najpierw go rozpakuj.

### 1.3. Zainstaluj — dwuklik na `Instaluj.bat`

W folderze programu kliknij dwa razy plik **`Instaluj.bat`**. Rób to zwykłym
dwuklikiem, **na koncie osoby, która będzie używać programu** — nie przez
„Uruchom jako administrator" (skrót i przeglądarka trafiłyby wtedy na konto
administratora).

Jeśli Windows wyświetli ostrzeżenie o zabezpieczeniach, kliknij **Uruchom**
(w niebieskim oknie „System Windows ochronił ten komputer":
**Więcej informacji → Uruchom mimo to**).

Otworzy się czarne okno, w którym instalator sam, po kolei:

1. sprawdzi, czy jest Python,
2. utworzy środowisko programu (folder `.venv`),
3. zainstaluje biblioteki (kilka minut, potrzebny internet),
4. pobierze przeglądarkę **Firefox** dla programu (osobna kopia — nie rusza
   Twojego Firefoksa),
5. utworzy **skrót „Auto_Potwierdzenia" na pulpicie**.

Na końcu zobaczysz napis **GOTOWE**. Jeśli zamiast niego jest **BLAD** —
w oknie jest napisane, co zrobić (najczęściej: brak Pythona albo internetu).
`Instaluj.bat` można uruchamiać wiele razy — niczego nie psuje, a naprawia
niedokończoną instalację.

**Instalacja ręczna (awaryjnie, gdyby `Instaluj.bat` nie dało się uruchomić).**
Otwórz folder programu w Eksploratorze, kliknij w pasek adresu u góry, wpisz
`powershell` i naciśnij Enter — PowerShell otworzy się **od razu w folderze
programu**. Wklej po kolei, każdą linię osobno:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m playwright install firefox
.\.venv\Scripts\python.exe -m app.shortcut
```

### 1.4. Pierwsze uruchomienie

1. Kliknij dwa razy skrót **Auto_Potwierdzenia** na pulpicie
   (albo plik `Auto_Potwierdzenia.bat` w folderze programu).
2. W zakładce **Generowanie** wpisz **Client ID**, **Client Secret** i **Kod
   autoryzacji** z panelu Apilo (skąd je wziąć — punkt 1.5) i kliknij
   **„Połącz z Apilo"**. Powinno pojawić się:
   `Autentykacja Apilo OK — token ważny do ...`. Token odświeża się potem sam.
3. Zaloguj się do Amazona i panelu Apilo — punkt 1.6.
4. Zajrzyj do zakładki **Ustawienia** (punkt 1.7) — tam widać, gdzie będą
   trafiać wyniki, i można to zmienić.
5. Na próbę wygeneruj dokumenty dla 1–2 zamówień (punkt 2.3).

Pliku `config.json` **nie trzeba edytować ręcznie** — program tworzy go sam
przy pierwszym uruchomieniu, a dane wpisuje się w oknie.

**Program się nie uruchamia?** Pojawi się okno z opisem błędu i podpowiedzią.
Szczegóły są w pliku `logs\startup_error.log`. Można też uruchomić
`WERHE_Uruchom.bat` — otwiera program razem z czarnym oknem, w którym widać
komunikaty.

### 1.5. Dane API z panelu Apilo

W panelu Apilo: **Ustawienia → API → Aplikacje** (lub podobnie) → utwórz/otwórz
aplikację. Skopiuj **Client ID** i **Client Secret**. Potem wygeneruj
**Kod autoryzacji** — on wygasa po kilku minutach, więc od razu wklej go
w oknie programu i kliknij **„Połącz z Apilo"**.

Jeśli pojawi się błąd połączenia — najczęściej wygasł kod autoryzacji:
wygeneruj nowy w Apilo, wklej w oknie programu, spróbuj ponownie.

(Program jest ustawiony na konto `https://werhe.apilo.com`. Dla innego konta
Apilo trzeba zmienić pola `apilo_base_url` i `apilo_panel_url` w `config.json`.)

### 1.6. Logowania do Amazon i panelu Apilo (jednorazowo)

W programie są trzy przyciski logowania:

1. **„Zaloguj do Amazon EU"** — otworzy się Firefox; zaloguj się do Seller
   Central (e-mail, hasło, kod 2FA). Po zalogowaniu zamknij okno.
2. **„Zaloguj do Amazon USA"** — to samo dla amerykańskiego panelu
   (potrzebne tylko, jeśli są zamówienia z USA/Kanady/Meksyku).
3. **„Zaloguj do panelu Apilo"** — to samo dla panelu www Apilo.

Sesje zapisują się w folderze `browser_profiles` i **pamiętają logowanie** —
nie trzeba tego robić przy każdym uruchomieniu. Trzeba powtórzyć tylko, gdy
Amazon/Apilo wyloguje (co kilka tygodni). Panel Amazona ustaw na **język
angielski** (program tego wymaga do rozpoznawania przycisków).

### 1.7. Zakładka „Ustawienia" — foldery i skrót

| Co widać | Do czego służy |
|---|---|
| **Folder programu** | Pokazuje, gdzie program teraz leży (tylko do odczytu). „Otwórz folder" otwiera go w Eksploratorze. |
| **Folder wyników (PDF-y)** | Tu trafiają wygenerowane dokumenty. Domyślnie `WERHE_PDF` w folderze programu. |
| „Wybierz…" | Wskazujesz inny folder — zapisuje się od razu. |
| „Zapisz" | Zapisuje ścieżkę wpisaną ręcznie w polu (to samo robi klawisz Enter). |
| „Przywróć domyślny" | Wraca do `WERHE_PDF` obok programu. |
| „Otwórz folder wyników" | Otwiera aktualny folder wyników. |
| **„Utwórz skrót na pulpicie"** | Tworzy (lub odświeża) skrót „Auto_Potwierdzenia" na Twoim pulpicie. |
| „Otwórz folder logów" | Otwiera `logs` — stąd bierzesz plik do zgłoszenia problemu. |

Zasady:

- Program **niczego nie narzuca** — jeśli nic nie zmienisz, wyniki są obok
  programu.
- Folder wyników leżący **w folderze programu** jest zapamiętywany „względnie",
  więc po przeniesieniu całego folderu programu wszystko dalej działa.
- Folderu wyników nie da się zmienić w trakcie generowania.
- Jeśli wpiszesz w polu inną ścieżkę i jej nie zapiszesz, program przed
  generowaniem zapyta, czy ma jej użyć.
- Jeśli ustawiony folder wyników **nie istnieje** (np. plik `config.json`
  pochodzi z innego komputera), program przed generowaniem zapyta:
  **Tak** — utwórz ten folder, **Nie** — użyj folderu domyślnego obok programu,
  **Anuluj** — przerwij. Sam z siebie nie tworzy folderów poza folderem programu.
- Na niektórych firmowych komputerach Windows nie pozwala utworzyć skrótu —
  wtedy na pulpicie pojawi się plik `Auto_Potwierdzenia.bat`, który działa tak samo.

### 1.8. Przeniesienie programu lub inny komputer

**Inne miejsce na tym samym komputerze:** przenieś cały folder programu, a potem
uruchom w nim `Instaluj.bat` (trwa chwilę — wszystko już jest pobrane; odświeży
skrót na pulpicie). Stary skrót wskazywał poprzednie miejsce, więc przestaje działać.

**Inny komputer:** zainstaluj tam Pythona (1.1), skopiuj folder programu albo
pobierz program od nowa (1.2) i uruchom `Instaluj.bat`. Potem:

- zaloguj się ponownie do Amazona i panelu Apilo (1.6),
- jeśli skopiowałeś `config.json`, dane Apilo są już wpisane; folder wyników
  sprawdź w zakładce Ustawienia.

---

## CZĘŚĆ 2 — OBSŁUGA (co miesiąc)

### 2.1. Normalny przebieg

1. Uruchom program skrótem **Auto_Potwierdzenia** z pulpitu
   (albo plikiem `Auto_Potwierdzenia.bat` w folderze programu).
2. Ustaw **daty od–do** (np. cały miesiąc: 2026-07-01 do 2026-07-31).
3. Zostaw checkboxy tak, jak są (wszystkie ścieżki włączone).
4. Kliknij **„Generuj PDF-y"**.
5. Nie wyłączaj komputera. Będą otwierać się okna przeglądarki — **nie zamykaj
   ich i nie klikaj w nich** (program sam nimi steruje).
6. Jeśli pojawi się komunikat `UWAGA: serwis prosi o logowanie/kod 2FA` —
   wpisz dane/kod w otwartym oknie przeglądarki; program poczeka (do 5 minut)
   i sam pojedzie dalej.
7. Na końcu: `Gotowe. Kompletne (DO_WYDRUKU): X, niekompletne (DO_KONTROLI): Y,
   pominiete: Z, bledy: W. Katalog: ...` — ta sama linia pojawia się w okienku
   „Zakonczone" razem ze ścieżką do logu tego uruchomienia.

Pełny miesiąc trwa zwykle **1–2 godziny** (program celowo zwalnia zapytania
do Apilo — limit API 150/min — oraz robi przerwy między stronami Amazona).

### 2.2. Wyniki — struktura folderów

Wyniki są w **folderze wyników** (domyślnie `WERHE_PDF` w folderze programu —
patrz 1.7; przycisk „Otwórz folder wyników" w zakładce Ustawienia), w podfolderze
danego miesiąca:

```
WERHE_PDF\PDFy_2026_07\
├── DO_WYDRUKU\          ← TO DRUKUJESZ — tylko KOMPLETNE zestawy
│   ├── WA260605861.pdf      (jeden plik = jedno zamówienie:
│   ├── WB260604227.pdf       wszystkie wymagane zrzuty + faktura)
│   ├── ...
│   ├── podsumowanie.pdf
│   └── podsumowanie.xlsx
└── DO_KONTROLI\         ← wszystko, co NIE jest kompletne (do sprawdzenia)
    ├── _RAPORT_BRAKOW_2026-08-14_08-29.txt   (lista braków + numery do powtórki)
    ├── WA260604959\
    │   ├── WA260604959_NIEKOMPLETNY.pdf      (to, co udało się zebrać)
    │   ├── BRAKI.txt                          (czego brakuje i dlaczego)
    │   └── ...zrzuty, faktury, _DEBUG_*.png
    ├── WA260605861\         (materiały robocze zamówień kompletnych —
    │                         pojedyncze zrzuty i faktury, bez pliku finalnego)
    └── ...
```

Zasada: zamówienie ma **komplet** (wszystkie wymagane zrzuty **i** fakturę PL)
→ gotowy PDF ląduje w `DO_WYDRUKU`. Czegokolwiek brakuje → PDF
`_NIEKOMPLETNY.pdf` + `BRAKI.txt` w `DO_KONTROLI\{numer}\`.

- **DO_WYDRUKU** — zaznacz wszystkie pliki → drukuj. Nic więcej nie trzeba sprawdzać.
  `podsumowanie.pdf/.xlsx` obejmuje **wszystkie** zamówienia obecne w DO_WYDRUKU
  (także z poprzednich uruchomień w tym miesiącu) — powtórka dla kilku numerów
  nie psuje podsumowania całego miesiąca.
- **DO_KONTROLI** — otwórz `_RAPORT_BRAKOW_*.txt`: jest tam lista wszystkich
  zamówień z brakami i powód. Na końcu raportu jest gotowa linia z numerami do
  wklejenia w pole „Numery Apilo" — po naprawieniu przyczyny (np. ponowne
  logowanie do Amazona) uruchom program tylko dla nich.
- Zamówienia **POMINIĘTE** (FBA z fakturą FR/IT/DE zamiast PL) też są w
  `DO_KONTROLI` ze swoimi zrzutami — to celowe, zgodnie z ustaleniem.

### 2.3. Ręczny wybór zamówień (opcjonalnie)

Aby przetworzyć tylko konkretne zamówienia, wpisz ich numery (po przecinku):

- pole **„Numery Apilo"** — np. `WA260605861, WB260604227`
- pole **„Numery Amazon"** — np. `305-3236501-2279526`

Daty ustaw tak, żeby obejmowały te zamówienia. Puste pola = wszystkie
zamówienia z zakresu dat.

### 2.4. Co program robi z każdym typem zamówienia

| Typ | Dowód w PDF |
|---|---|
| Wysyłka własna, **dostarczona** | zrzut trackingu kuriera (UPS/DPD/Poczta) + faktura |
| Wysyłka własna, dostarczona, ale **kurier nierozpoznany** (brak linku do śledzenia) | jak niedostarczona: zrzut Amazon + zrzut Apilo + faktura |
| Wysyłka własna, **niedostarczona** | zrzut Amazon + zrzut Apilo + faktura |
| **FBA** | zrzut Amazon + zrzut Apilo + faktury PL z Amazona |
| FBA **bez faktury PL** (np. wysyłka z magazynu FR/IT) | POMINIĘTE (zgodnie z ustaleniem) |
| eBay / inne platformy | tracking/Apilo + faktura z Apilo (bez Amazona) |

### 2.5. Komunikaty w logach — co znaczą

| Komunikat | Znaczenie / co robić |
|---|---|
| `Log tego uruchomienia: ...logs\run_2026-09-14_14-05-12.log` | tu jest pełny log tego runa — ten plik wysyłasz przy problemie |
| `Limit zapytan Apilo: 130/min` | OK — ochrona przed limitem API |
| `Rate limit (429) — czekam ...` | OK — program sam czeka i ponawia |
| `UWAGA: serwis prosi o logowanie/kod 2FA` | wpisz dane w otwartym oknie (masz 5 min) |
| `Limit czasu logowania (5 min) minal — sesja wygasla i nie zalogowano (...)` | nikt nie zalogował się w 5 min; zamówienia z tego panelu trafią do DO_KONTROLI — zaloguj się przyciskiem w programie i uruchom je ponownie z raportu (Amazon EU i USA to osobne panele — wygaśnięcie jednego nie blokuje drugiego) |
| `sesja wygasla i nie zalogowano — pozostale zamowienia bez dowodow` | jw. — pozostałe zamówienia z tego panelu są pomijane bez czekania |
| `Przegladarka ... padla/zostala zamknieta — otwieram ponownie` | OK — program sam wznawia (nie zamykaj okien przeglądarki!) |
| `pobrano fakture ... (78 KB)` | OK — faktura ściągnięta |
| `[D ...] OK` | komplet → DO_WYDRUKU |
| `[D ...] NIEKOMPLETNE ...: brak ...` | czegoś brakuje → DO_KONTROLI (powód w komunikacie i w BRAKI.txt) |
| `[D ...] POMINIETO ... brak faktury PL` | celowe — FBA z fakturą FR/IT/DE zamiast PL → DO_KONTROLI |
| `Raport brakow: ...` | ścieżka do `_RAPORT_BRAKOW_*.txt` |
| `[diag ...]` | szczegóły techniczne — przy zgłaszaniu problemu wyślij log |
| `BLAD ...` | zamówienie się nie udało — patrz 2.6 |

### 2.6. Typowe problemy

**„Błąd połączenia z Apilo" przy starcie** — najpewniej wygasły token i kod:
wygeneruj nowy Kod autoryzacji w Apilo → wklej go w oknie programu →
„Połącz z Apilo".

**Skrót na pulpicie nie działa / program się nie otwiera** — jeśli folder
programu został przeniesiony, skrót wskazuje stare miejsce: uruchom
`Instaluj.bat` w nowym miejscu (albo `Auto_Potwierdzenia.bat`, a potem
Ustawienia → „Utwórz skrót na pulpicie"). Jeśli pojawia się okno
„Program nie mógł się uruchomić" — jest w nim napisane, co zrobić;
szczegóły są w `logs\startup_error.log`.

**„Folder wyników nie istnieje" przy starcie generowania** — w ustawieniach
jest ścieżka, której na tym komputerze nie ma (np. z innego komputera).
Wybierz **Nie**, żeby użyć folderu obok programu, albo ustaw własny w zakładce
Ustawienia.

**Dużo zamówień w DO_KONTROLI z „brak screenshota zamowienia w Amazon"
albo „brak screenshota panelu Apilo"** — najczęściej wygasła sesja
(Amazon/Apilo wylogowują co kilka tygodni), a nikt nie wpisał kodu 2FA w
5 minut. W logu będzie linia „sesja wygasla i nie zalogowano". Rozwiązanie:
kliknij „Zaloguj do Amazon EU" (i/lub USA, panel Apilo), zaloguj się,
a potem uruchom program tylko dla zamówień z raportu (numery są na końcu
`_RAPORT_BRAKOW_*.txt` — wklej je w „Numery Apilo").

**Rada:** przed pełnym miesięcznym runem uruchom program na 1–2 zamówieniach —
jeśli poprosi o logowanie, zrobisz to od razu, zamiast po 2 godzinach
odkryć, że wszystko wylądowało w DO_KONTROLI.

**Program bardzo wolny** — to normalne (limity Apilo i Amazona). Nie przerywaj
i nie zamykaj okien przeglądarki, które program sam otwiera.

**Pojedyncze BLAD-y / NIEKOMPLETNE w długim runie** — uruchom ponownie z
numerami tych zamówień wpisanymi w „Numery Apilo" (patrz 2.3 — gotowa linia
jest w raporcie braków). Program czyści stare pliki tego zamówienia i robi je
od nowa; kompletny PDF trafi do DO_WYDRUKU.

**Gdzie są logi?** W folderze programu, podfolder `logs\` (najszybciej:
zakładka Ustawienia → „Otwórz folder logów"):
- `run_2026-09-14_14-05-12.log` — osobny plik na każde uruchomienie
  (data_godzina-minuta-sekunda w nazwie) — **ten wysyłasz przy zgłoszeniu**,
- `app.log` — wszystko od początku, w jednym pliku.

**Coś innego** — zbierz: (1) plik `logs\run_...log` z tego uruchomienia,
(2) `_RAPORT_BRAKOW_*.txt` i pliki `_DEBUG_*.png` z folderu DO_KONTROLI danego
zamówienia, (3) zrzut ekranu problemu — i wyślij do wsparcia.

### 2.7. Aktualizacja programu

Gdy dostaniesz informację o nowej wersji: zamknij program (i tę instrukcję,
jeśli masz otwarty plik PDF z folderu programu) i kliknij dwa razy plik
**`Aktualizuj.bat`** w folderze programu. Pobierze wszystkie pliki najnowszej
wersji i wypisze, co się zmieniło. Potem uruchom program ponownie.

Konfiguracja (`config.json`), logowania (`browser_profiles`), logi i wyniki
zostają nietknięte.

Jeśli w folderze nie ma jeszcze pliku `Aktualizuj.bat` (starsza instalacja):
otwórz folder programu w Eksploratorze, kliknij w pasek adresu, wpisz
`powershell`, naciśnij Enter i wklej **dwa razy** (drugi raz dociąga nowe pliki):

```powershell
.\.venv\Scripts\python.exe update.py
```

Jeśli pojawi się błąd, że nie ma pliku `update.py` (bardzo stara instalacja),
wklej najpierw tę jedną linię — pobierze aktualizator — a potem komendę powyżej
(wtedy wystarczy raz):

```powershell
.\.venv\Scripts\python.exe -c "import urllib.request as u; u.urlretrieve('https://raw.githubusercontent.com/LUKOAI/LUKO-WERHE1/claude/desktop-automation-tool-PhjMR/update.py','update.py')"
```

---

*Dokument dla WERHE / WERKON Polska. Wersja: grudzień 2026.*
