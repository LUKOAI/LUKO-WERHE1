"""Auto_Potwierdzenia — start programu.

Program mozna uruchomic z dowolnego miejsca (skrot, dwuklik, inny katalog):
sam ustala folder, w ktorym lezy, i tam trzyma ustawienia, logi i wyniki.
"""
from __future__ import annotations

import os
import sys
import tempfile
import traceback
from pathlib import Path


def _app_dir() -> Path:
    if getattr(sys, "frozen", False):
        return Path(os.path.abspath(sys.executable)).parent
    return Path(os.path.abspath(__file__)).parent


def _report_startup_error(details: str) -> None:
    """Skrot uruchamia program bez konsoli — blad startu musi byc widoczny."""
    app_dir = _app_dir()
    # Szczegoly do pliku: w logs\ programu, a gdy tam nie da sie pisac — w folderze tymczasowym
    log_path = None
    for folder, name in ((app_dir / "logs", "startup_error.log"),
                         (Path(tempfile.gettempdir()), "Auto_Potwierdzenia_startup_error.log")):
        try:
            folder.mkdir(parents=True, exist_ok=True)
            (folder / name).write_text(details, encoding="utf-8")
            log_path = folder / name
            break
        except OSError:
            continue
    try:  # WERHE_Uruchom.bat ma konsole — tam pelny opis bledu tez sie przyda
        if sys.stderr is not None:
            sys.stderr.write(details + "\n")
    except Exception:
        pass

    own_venv = app_dir / ".venv"
    in_own_venv = os.path.normcase(os.path.abspath(sys.prefix)) == os.path.normcase(str(own_venv))
    last_line = details.strip().splitlines()[-1] if details.strip() else ""
    if "JSONDecodeError" in details:
        hint = (
            "Plik config.json jest uszkodzony (blad w zapisie).\n"
            "Popraw go albo usun - program utworzy nowy, a dane Apilo\n"
            "trzeba bedzie wpisac ponownie w oknie programu."
        )
    elif "No module named 'app" in details:
        if (app_dir / "Aktualizuj.bat").exists():
            hint = (
                "Brakuje plikow programu (niedokonczona aktualizacja).\n"
                "Uruchom plik Aktualizuj.bat z folderu programu."
            )
        else:
            hint = (
                "Brakuje plikow programu (niedokonczona aktualizacja).\n"
                "Otworz folder programu, kliknij w pasek adresu, wpisz powershell,\n"
                "nacisnij Enter i wklej dwa razy, raz po razie:\n"
                ".\\.venv\\Scripts\\python.exe update.py"
            )
    elif "ModuleNotFoundError" in details or "ImportError" in details:
        if (own_venv / "Scripts" / "pythonw.exe").exists() and not in_own_venv:
            hint = (
                "Program uruchomiono innym Pythonem niz jego wlasne srodowisko.\n"
                "Uruchamiaj go skrotem z pulpitu albo plikiem Auto_Potwierdzenia.bat,\n"
                "a nie plikiem main.py."
            )
        else:
            hint = (
                "Brakuje bibliotek programu. Uruchom plik Instaluj.bat z folderu programu\n"
                "(takze wtedy, gdy folder zostal skopiowany z innego komputera)."
            )
    elif "PermissionError" in details:
        hint = (
            "Program nie moze zapisywac w swoim folderze.\n"
            "Przenies caly folder programu w zwykle miejsce, np. C:\\Auto_Potwierdzenia\n"
            "(nie do Program Files), i uruchom w nim Instaluj.bat."
        )
    elif log_path:
        hint = "Wyslij plik ze szczegolami osobie, ktora opiekuje sie programem."
    else:
        hint = "Zrob zrzut ekranu tego okna i wyslij osobie, ktora opiekuje sie programem."
    text = f"Program nie mogl sie uruchomic.\n\n{last_line}\n\n{hint}"
    if log_path:
        text += f"\n\nSzczegoly: {log_path}"
    try:
        import tkinter
        import tkinter.messagebox as mbox
        # Blad mogl pasc juz po utworzeniu okna programu — zamknij je, zeby
        # komunikat nie schowal sie za pustym, niedokonczonym oknem.
        half_built = getattr(tkinter, "_default_root", None)
        if half_built is not None:
            try:
                half_built.destroy()
            except Exception:
                pass
        root = tkinter.Tk()
        root.withdraw()
        mbox.showerror("Auto_Potwierdzenia", text)
        root.destroy()
    except Exception:
        try:
            sys.stderr.write(text + "\n")
        except Exception:
            pass


def main() -> int:
    try:
        app_dir = _app_dir()
        os.chdir(app_dir)
        if str(app_dir) not in sys.path:
            sys.path.insert(0, str(app_dir))
        from app.gui import run_app
        run_app()
        return 0
    except Exception:
        _report_startup_error(traceback.format_exc())
        return 1


if __name__ == "__main__":
    sys.exit(main())
