"""Auto_Potwierdzenia — start programu.

Program mozna uruchomic z dowolnego miejsca (skrot, dwuklik, inny katalog):
sam ustala folder, w ktorym lezy, i tam trzyma ustawienia, logi i wyniki.
"""
from __future__ import annotations

import os
import sys
import traceback
from pathlib import Path


def _app_dir() -> Path:
    if getattr(sys, "frozen", False):
        return Path(os.path.abspath(sys.executable)).parent
    return Path(os.path.abspath(__file__)).parent


def _report_startup_error(details: str) -> None:
    """Skrot uruchamia program bez konsoli — blad startu musi byc widoczny."""
    log_path = _app_dir() / "logs" / "startup_error.log"
    try:
        log_path.parent.mkdir(parents=True, exist_ok=True)
        log_path.write_text(details, encoding="utf-8")
    except OSError:
        log_path = None
    last_line = details.strip().splitlines()[-1] if details.strip() else ""
    if "JSONDecodeError" in details:
        hint = (
            "Plik config.json jest uszkodzony (blad w zapisie).\n"
            "Popraw go albo usun - program utworzy nowy, a dane Apilo\n"
            "trzeba bedzie wpisac ponownie w oknie programu."
        )
    elif "No module named 'app" in details:
        hint = (
            "Brakuje plikow programu (niedokonczona aktualizacja lub niepelne rozpakowanie).\n"
            "Uruchom Aktualizuj.bat jeszcze raz albo pobierz program ponownie."
        )
    elif "ModuleNotFoundError" in details or "ImportError" in details:
        hint = (
            "Brakuje bibliotek programu. Uruchom plik Instaluj.bat z folderu programu\n"
            "(takze wtedy, gdy folder zostal skopiowany z innego komputera)."
        )
    else:
        hint = "Wyslij plik ze szczegolami osobie, ktora opiekuje sie programem."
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
