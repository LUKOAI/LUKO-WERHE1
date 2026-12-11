"""Sciezki programu — wszystko liczone wzgledem folderu, w ktorym lezy program.

Program nie zaklada zadnej konkretnej lokalizacji ani nazwy uzytkownika:
konfiguracja, logi, logowania przegladarki i (domyslnie) wyniki leza obok main.py.
Sciezki wzgledne z config.json sa ZAWSZE wzgledne wobec folderu programu,
nigdy wobec katalogu, z ktorego program akurat uruchomiono.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

DEFAULT_OUTPUT_DIRNAME = "WERHE_PDF"
DEFAULT_PROFILES_DIRNAME = "browser_profiles"


def _detect_app_dir() -> Path:
    if getattr(sys, "frozen", False):  # wersja .exe (PyInstaller): folder z plikiem .exe
        return Path(os.path.abspath(sys.executable)).parent
    # .../<folder programu>/app/paths.py -> <folder programu>
    # abspath (nie resolve): zachowuje litere dysku zmapowanego/subst, tak jak widzi ja uzytkownik
    return Path(os.path.abspath(__file__)).parent.parent


APP_DIR: Path = _detect_app_dir()
CONFIG_PATH: Path = APP_DIR / "config.json"
LOGS_DIR: Path = APP_DIR / "logs"


def resolve_path(value: str | os.PathLike | None, default: str = "") -> Path:
    """Sciezka z konfiguracji -> sciezka bezwzgledna.

    Wzgledna = wzgledem folderu programu. Pusta = `default` (tez wzgledem programu).
    Niczego nie podstawia (~, %ZMIENNA%, $) — sciezka znaczy dokladnie to, co wpisano.
    """
    raw = str(value or "").strip().strip('"').strip() or default
    p = Path(raw) if raw else APP_DIR
    if not p.is_absolute():
        p = APP_DIR / p
    return Path(os.path.abspath(p))


def path_exists(p: str | os.PathLike) -> bool:
    """Czy sciezka istnieje — bez wyjatkow (brak dostepu, niedostepny dysk sieciowy = False)."""
    return os.path.exists(str(p))


def _real(p: str | os.PathLike) -> Path:
    full = os.path.abspath(str(p))
    try:
        return Path(os.path.realpath(full))
    except OSError:  # np. niedostepny udzial sieciowy — traktuj jak zwykla sciezke
        return Path(full)


def is_inside_app_dir(path: str | os.PathLike) -> bool:
    """Czy sciezka lezy w folderze programu (lub jest nim samym)."""
    try:
        _real(path).relative_to(_real(APP_DIR))
        return True
    except ValueError:
        return False


def to_stored(path: str | os.PathLike) -> str:
    """Postac sciezki do zapisania w config.json.

    W folderze programu -> wzgledna (program mozna przeniesc razem z wynikami);
    poza nim -> bezwzgledna.
    """
    try:
        rel = _real(path).relative_to(_real(APP_DIR))
    except ValueError:
        return str(Path(os.path.abspath(str(path))))
    return rel.as_posix()  # "." gdy wybrano sam folder programu


def check_writable_dir(path: str | os.PathLike) -> str | None:
    """None gdy w folderze mozna zapisywac; inaczej opis problemu (po polsku)."""
    p = Path(path)
    if not os.path.exists(str(p)):
        return f"Folder nie istnieje albo nie ma do niego dostepu: {p}"
    if not os.path.isdir(str(p)):
        return f"To nie jest folder: {p}"
    probe = p / f".test_zapisu_{os.getpid()}.tmp"
    try:
        probe.write_bytes(b"ok")
    except OSError as exc:
        return f"Brak prawa zapisu w folderze: {p} ({exc.strerror or exc})"
    finally:
        try:
            probe.unlink()
        except OSError:
            pass
    return None
