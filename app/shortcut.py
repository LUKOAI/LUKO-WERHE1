"""Skrot na pulpicie (Windows) uruchamiajacy program bez okna konsoli.

Skrot wskazuje na program TAM, GDZIE TERAZ LEZY. Po przeniesieniu folderu
programu trzeba go utworzyc ponownie (przycisk w zakladce Ustawienia).
"""
from __future__ import annotations

import os
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

from app.paths import APP_DIR

SHORTCUT_NAME = "Auto_Potwierdzenia"


@dataclass
class ShortcutResult:
    ok: bool
    path: str = ""
    message: str = ""
    detail: str = ""  # informacja diagnostyczna do logu (np. dlaczego nie powstal .lnk)


def launch_command() -> tuple[str, str]:
    """(program, argumenty), ktorymi uruchamia sie aplikacje bez okna konsoli."""
    if getattr(sys, "frozen", False):  # wersja .exe
        return sys.executable, ""
    main_py = f'"{APP_DIR / "main.py"}"'
    candidates = [
        APP_DIR / ".venv" / "Scripts" / "pythonw.exe",       # standardowa instalacja
        Path(sys.executable).with_name("pythonw.exe"),       # Python bez .venv
    ]
    for cand in candidates:
        if cand.exists():
            return str(cand), main_py
    return sys.executable, main_py


# Skrypt PowerShell: tylko ASCII i pojedyncze cudzyslowy; sciezki trafiaja przez
# zmienne srodowiskowe AP_*, nigdy przez wklejanie w tresc polecenia (spacje,
# polskie znaki i apostrofy w sciezkach nie moga niczego zepsuc).
_PS_SCRIPT = "; ".join([
    "$ErrorActionPreference = 'Stop'",
    "try { [Console]::OutputEncoding = [System.Text.Encoding]::UTF8 } catch { }",
    "$desktop = [Environment]::GetFolderPath('Desktop')",
    "if (-not $desktop) { throw 'Nie znaleziono folderu Pulpit' }",
    "$lnk = Join-Path $desktop ($env:AP_NAME + '.lnk')",
    # stary skrot o tej nazwie usuwamy, zeby nie zostaly po nim dawne ustawienia
    "Remove-Item -LiteralPath $lnk -Force -ErrorAction SilentlyContinue",
    "$shell = New-Object -ComObject WScript.Shell",
    "$sc = $shell.CreateShortcut($lnk)",
    "$sc.TargetPath = $env:AP_TARGET",
    "if ($env:AP_ARGS) { $sc.Arguments = $env:AP_ARGS }",
    "$sc.WorkingDirectory = $env:AP_WORKDIR",
    "$sc.Description = 'Auto_Potwierdzenia'",
    "$sc.Save()",
    "[Console]::Out.Write($lnk)",
])


def _powershell_exe() -> str:
    root = os.environ.get("SystemRoot") or r"C:\Windows"
    exe = os.path.join(root, "System32", "WindowsPowerShell", "v1.0", "powershell.exe")
    return exe if os.path.exists(exe) else "powershell"


def _ansi_safe(*values: str) -> bool:
    """Skroty tworzone przez WScript.Shell zapisuja sciezki w systemowej stronie kodowej.

    Znak spoza niej (np. polska litera na Windows z innym jezykiem systemu) zostalby
    po cichu znieksztalcony i skrot wskazywalby donikad — wtedy lepszy jest plik .bat.
    """
    try:
        for value in values:
            value.encode("mbcs", "strict")
    except UnicodeEncodeError:
        return False
    except LookupError:  # kodek "mbcs" istnieje tylko w Windows
        return True
    return True


def _create_lnk(target: str, args: str) -> ShortcutResult:
    if not _ansi_safe(target, args, str(APP_DIR)):
        return ShortcutResult(False, "", "sciezka programu zawiera znaki spoza strony kodowej systemu")
    env = dict(os.environ)
    env.update({
        "AP_NAME": SHORTCUT_NAME,
        "AP_TARGET": target,
        "AP_ARGS": args,
        "AP_WORKDIR": str(APP_DIR),
    })
    try:
        proc = subprocess.run(
            [_powershell_exe(), "-NoProfile", "-NonInteractive", "-Command", _PS_SCRIPT],
            env=env, stdin=subprocess.DEVNULL, capture_output=True, timeout=60,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
    except Exception as exc:  # brak PowerShell, timeout itp.
        return ShortcutResult(False, "", f"PowerShell: {exc}")
    out = (proc.stdout or b"").decode("utf-8", "replace").strip()
    if proc.returncode != 0:
        err = (proc.stderr or b"").decode("utf-8", "replace").strip().splitlines()
        return ShortcutResult(False, "", "PowerShell: " + (err[0][:200] if err else f"kod {proc.returncode}"))
    return ShortcutResult(True, out, f"Skrot \"{SHORTCUT_NAME}\" jest na pulpicie.")


def _desktop_dir() -> Path | None:
    """Pulpit uzytkownika wg Windows (takze gdy przeniesiony do OneDrive)."""
    try:
        import ctypes
        buf = ctypes.create_unicode_buffer(1024)
        # CSIDL_DESKTOPDIRECTORY = 0x0010
        if ctypes.windll.shell32.SHGetFolderPathW(None, 0x0010, None, 0, buf) == 0 and buf.value:
            return Path(buf.value)
    except Exception:
        pass
    return None


def bat_launcher_text(target: str, args: str, workdir: str) -> str:
    """Tresc awaryjnego pliku .bat (gdy system nie pozwala utworzyc skrotu .lnk)."""
    def esc(s: str) -> str:
        return s.replace("%", "%%")
    lines = [
        "@echo off",
        "chcp 65001 >nul",
        f'cd /d "{esc(workdir)}"',
        f'start "" "{esc(target)}" {esc(args)}'.rstrip(),
    ]
    return "\r\n".join(lines) + "\r\n"


def _create_bat_fallback(target: str, args: str) -> ShortcutResult:
    desktop = _desktop_dir()
    if desktop is None or not desktop.is_dir():
        return ShortcutResult(False, "", "nie znaleziono folderu Pulpit")
    path = desktop / f"{SHORTCUT_NAME}.bat"
    try:
        path.write_bytes(bat_launcher_text(target, args, str(APP_DIR)).encode("utf-8"))
    except OSError as exc:
        return ShortcutResult(False, "", f"zapis pliku {path.name}: {exc.strerror or exc}")
    return ShortcutResult(True, str(path), f"Na pulpicie jest plik \"{path.name}\" uruchamiajacy program.")


def create_desktop_shortcut() -> ShortcutResult:
    """Tworzy (lub nadpisuje) skrot do programu na pulpicie biezacego uzytkownika."""
    if os.name != "nt":
        return ShortcutResult(False, "", "Skrot na pulpicie mozna utworzyc tylko w systemie Windows.")
    target, args = launch_command()
    if not target or not os.path.exists(target):
        return ShortcutResult(False, "", f"Nie znaleziono programu uruchamiajacego: {target}")
    lnk = _create_lnk(target, args)
    if lnk.ok:
        return lnk
    # Niektore firmowe komputery blokuja tworzenie skrotow z PowerShell — zwykly .bat zadziala
    bat = _create_bat_fallback(target, args)
    if bat.ok:
        bat.detail = f"skrot .lnk nie powstal: {lnk.message}"
        return bat
    return ShortcutResult(False, "", f"Nie udalo sie utworzyc skrotu ({lnk.message}; {bat.message}).")


def main() -> int:
    try:
        sys.stdout.reconfigure(errors="replace")  # konsola z inna strona kodowa
    except Exception:
        pass
    res = create_desktop_shortcut()
    print(("OK: " if res.ok else "BLAD: ") + res.message)
    if res.ok and res.path:
        print("     " + res.path)
    return 0 if res.ok else 1


if __name__ == "__main__":
    sys.exit(main())
