from __future__ import annotations

import os
import subprocess
import sys
import threading
import traceback
import tkinter.filedialog as fdialog
import tkinter.messagebox as mbox
from datetime import date, datetime
from pathlib import Path

import customtkinter as ctk
from tkcalendar import DateEntry

from app.apilo_auth import authenticate, ApiloAuthError
from app.browser_session import open_login, has_session
from app.config import AppConfig, ConfigError, bootstrap_config, load_config, save_config, safe_config_preview
from app.logging_setup import setup_logging, start_run_log, stop_run_log
from app.paths import (
    APP_DIR, CONFIG_PATH, DEFAULT_OUTPUT_DIRNAME, LOGS_DIR,
    check_writable_dir, is_inside_app_dir, path_exists, resolve_path, to_stored,
)
from app.pipeline import DocumentPipeline
from app.shortcut import create_desktop_shortcut


class App(ctk.CTk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Auto_Potwierdzenia")
        self.geometry("1020x780")

        ctk.set_appearance_mode("light")
        ctk.set_default_color_theme("blue")

        # Wszystko obok programu — niezaleznie od tego, skad go uruchomiono
        self.config_path = CONFIG_PATH
        self.config_obj = self._load_or_bootstrap()
        self.logger = setup_logging(LOGS_DIR / "app.log", self._append_log)
        self._is_running = False

        self._build_ui()
        self._refresh_config_preview()

    def report_callback_exception(self, exc, val, tb) -> None:
        """Blad w obsludze przycisku nie moze zniknac bez sladu.

        Program dziala bez konsoli (pythonw), wiec domyslne wypisanie bledu na
        ekran konsoli nikomu nic nie mowi. Zawsze zapisujemy do logu, a okno
        z komunikatem pokazujemy, gdy blad pochodzi z kodu programu.
        """
        details = "".join(traceback.format_exception(exc, val, tb))
        try:
            self.logger.error("Nieoczekiwany blad w oknie programu:\n" + details)
        except Exception:
            pass
        own_code = os.path.join(str(APP_DIR), "app") + os.sep
        frame_tb, ours = tb, False
        while frame_tb is not None:
            if own_code in (frame_tb.tb_frame.f_code.co_filename or ""):
                ours = True
                break
            frame_tb = frame_tb.tb_next
        if ours:
            try:
                mbox.showerror("Blad", f"Wystapil nieoczekiwany blad:\n{val}\n\n"
                                       f"Szczegoly zapisano w pliku:\n{LOGS_DIR / 'app.log'}")
            except Exception:
                pass

    def _load_or_bootstrap(self) -> AppConfig:
        try:
            return load_config(self.config_path)
        except ConfigError:
            return bootstrap_config(self.config_path)

    def _build_ui(self) -> None:
        self.tabs = ctk.CTkTabview(self)
        self.tabs.pack(fill="both", expand=True, padx=12, pady=(4, 12))
        frame = self.tabs.add("Generowanie")
        self._build_settings_tab(self.tabs.add("Ustawienia"))
        self.tabs.set("Generowanie")

        # === Konfiguracja Apilo (OAuth) ===
        cfg_label = ctk.CTkLabel(frame, text="Konfiguracja Apilo (OAuth)", font=("Arial", 16, "bold"))
        cfg_label.pack(anchor="w", pady=(8, 4), padx=8)

        cred_frame = ctk.CTkFrame(frame)
        cred_frame.pack(fill="x", padx=8, pady=4)

        ctk.CTkLabel(cred_frame, text="Client ID:").grid(row=0, column=0, padx=4, pady=2, sticky="w")
        self.client_id_entry = ctk.CTkEntry(cred_frame, width=300, placeholder_text="Client ID z panelu Apilo")
        self.client_id_entry.grid(row=0, column=1, padx=4, pady=2)
        self.client_id_entry.insert(0, self.config_obj.apilo_client_id)

        ctk.CTkLabel(cred_frame, text="Client Secret:").grid(row=0, column=2, padx=4, pady=2, sticky="w")
        self.client_secret_entry = ctk.CTkEntry(cred_frame, width=300, placeholder_text="Client Secret", show="*")
        self.client_secret_entry.grid(row=0, column=3, padx=4, pady=2)
        self.client_secret_entry.insert(0, self.config_obj.apilo_client_secret)

        ctk.CTkLabel(cred_frame, text="Kod autoryzacji:").grid(row=1, column=0, padx=4, pady=2, sticky="w")
        self.auth_code_entry = ctk.CTkEntry(cred_frame, width=300, placeholder_text="Kod autoryzacji z panelu Apilo")
        self.auth_code_entry.grid(row=1, column=1, padx=4, pady=2)
        self.auth_code_entry.insert(0, self.config_obj.apilo_auth_code)

        btn_frame_cfg = ctk.CTkFrame(cred_frame, fg_color="transparent")
        btn_frame_cfg.grid(row=1, column=2, columnspan=2, padx=4, pady=2, sticky="w")

        self.connect_btn = ctk.CTkButton(btn_frame_cfg, text="Polacz z Apilo", command=self._connect_apilo,
                                          fg_color="#2196F3")
        self.connect_btn.pack(side="left", padx=4)

        save_btn = ctk.CTkButton(btn_frame_cfg, text="Zapisz dane", command=self._save_credentials,
                                  fg_color="#607D8B")
        save_btn.pack(side="left", padx=4)

        self.cfg_preview = ctk.CTkLabel(frame, text="", font=("Consolas", 10))
        self.cfg_preview.pack(anchor="w", padx=8, pady=(2, 8))

        # === Zakres dat ===
        date_label = ctk.CTkLabel(frame, text="Zakres dat", font=("Arial", 16, "bold"))
        date_label.pack(anchor="w", padx=8)

        date_frame = ctk.CTkFrame(frame, fg_color="transparent")
        date_frame.pack(fill="x", padx=8, pady=2)

        today = date.today()
        month_start = today.replace(day=1)

        ctk.CTkLabel(date_frame, text="Od:").pack(side="left", padx=4)
        self.from_cal = DateEntry(date_frame, width=14, date_pattern="yyyy-mm-dd",
                                   year=month_start.year, month=month_start.month, day=month_start.day,
                                   font=("Arial", 11))
        self.from_cal.pack(side="left", padx=4)

        ctk.CTkLabel(date_frame, text="Do:").pack(side="left", padx=(16, 4))
        self.to_cal = DateEntry(date_frame, width=14, date_pattern="yyyy-mm-dd",
                                 year=today.year, month=today.month, day=today.day,
                                 font=("Arial", 11))
        self.to_cal.pack(side="left", padx=4)

        # === Ręczny wybór zamówień ===
        select_label = ctk.CTkLabel(
            frame,
            text="Wybor zamowien (opcjonalnie, rozdziel przecinkiem)",
            font=("Arial", 14, "bold"),
        )
        select_label.pack(anchor="w", padx=8, pady=(10, 4))

        self.apilo_orders_entry = ctk.CTkEntry(
            frame, width=960,
            placeholder_text="Numery Apilo (order_number / order_id), np. 12345, 12346",
        )
        self.apilo_orders_entry.pack(anchor="w", padx=8, pady=2)

        self.amazon_orders_entry = ctk.CTkEntry(
            frame, width=960,
            placeholder_text="Numery Amazon, np. 302-1234567-1234567, 302-1111111-2222222",
        )
        self.amazon_orders_entry.pack(anchor="w", padx=8, pady=2)

        # === Opcje ===
        opt_frame = ctk.CTkFrame(frame, fg_color="transparent")
        opt_frame.pack(fill="x", padx=8, pady=6)

        self.headless_var = ctk.BooleanVar(value=self.config_obj.playwright_headless)
        ctk.CTkCheckBox(opt_frame, text="Headless (tracking)", variable=self.headless_var).pack(side="left", padx=8)

        self.amazon_var = ctk.BooleanVar(value=self.config_obj.capture_amazon)
        ctk.CTkCheckBox(opt_frame, text="Screenshoty Amazon (FBA poza UE)", variable=self.amazon_var).pack(side="left", padx=8)

        self.apilo_panel_var = ctk.BooleanVar(value=self.config_obj.capture_apilo_panel)
        ctk.CTkCheckBox(opt_frame, text="Screenshoty Apilo (brak trackingu)", variable=self.apilo_panel_var).pack(side="left", padx=8)

        self.invoices_var = ctk.BooleanVar(value=self.config_obj.download_pl_invoices)
        ctk.CTkCheckBox(opt_frame, text="Pobierz faktury PL", variable=self.invoices_var).pack(side="left", padx=8)

        # === Logowanie do serwisow (raz, recznie) ===
        login_frame = ctk.CTkFrame(frame, fg_color="transparent")
        login_frame.pack(fill="x", padx=8, pady=2)

        ctk.CTkButton(login_frame, text="Zaloguj do Amazon EU", command=lambda: self._open_login("amazon"),
                      fg_color="#FF9900", hover_color="#CC7A00", text_color="black").pack(side="left", padx=4)
        ctk.CTkButton(login_frame, text="Zaloguj do Amazon USA", command=lambda: self._open_login("amazon_us"),
                      fg_color="#FF9900", hover_color="#CC7A00", text_color="black").pack(side="left", padx=4)
        ctk.CTkButton(login_frame, text="Zaloguj do panelu Apilo", command=lambda: self._open_login("apilo"),
                      fg_color="#2196F3", hover_color="#1976D2").pack(side="left", padx=4)
        self.login_status = ctk.CTkLabel(login_frame, text="", font=("Consolas", 10))
        self.login_status.pack(side="left", padx=8)
        self._refresh_login_status()

        # === Akcje ===
        btn_frame = ctk.CTkFrame(frame, fg_color="transparent")
        btn_frame.pack(fill="x", padx=8, pady=6)

        self.run_btn = ctk.CTkButton(btn_frame, text="Generuj PDF-y", command=lambda: self._run_pipeline(False),
                                      fg_color="#4CAF50", hover_color="#388E3C", height=36)
        self.run_btn.pack(side="left", padx=4)

        self.test_btn = ctk.CTkButton(btn_frame, text="Test na 5 zamowieniach",
                                       command=lambda: self._run_pipeline(True),
                                       fg_color="#FF9800", hover_color="#F57C00", height=36)
        self.test_btn.pack(side="left", padx=4)

        # === Progress ===
        self.progress = ctk.CTkProgressBar(frame, width=960)
        self.progress.set(0)
        self.progress.pack(padx=8, pady=(4, 2))

        self.progress_label = ctk.CTkLabel(frame, text="Postep: 0/0")
        self.progress_label.pack(anchor="w", padx=8)

        # === Logi ===
        log_label = ctk.CTkLabel(frame, text="Logi", font=("Arial", 14, "bold"))
        log_label.pack(anchor="w", padx=8, pady=(8, 2))

        self.log_box = ctk.CTkTextbox(frame, width=960, height=180, font=("Consolas", 10))
        self.log_box.pack(padx=8, pady=4, fill="both", expand=True)

    # ------------------------------------------------------------------
    # Zakladka "Ustawienia": gdzie lezy program, gdzie trafiaja wyniki, skrot
    # ------------------------------------------------------------------
    def _build_settings_tab(self, tab) -> None:
        bold = ("Arial", 14, "bold")
        hint = {"font": ("Arial", 11), "text_color": "#555555", "justify": "left"}

        # Folder programu (tylko do odczytu)
        ctk.CTkLabel(tab, text="Folder programu", font=bold).pack(anchor="w", padx=12, pady=(14, 2))
        row = ctk.CTkFrame(tab, fg_color="transparent")
        row.pack(fill="x", padx=12)
        self.app_dir_entry = ctk.CTkEntry(row, width=720)
        self.app_dir_entry.insert(0, str(APP_DIR))
        self.app_dir_entry.configure(state="readonly")
        self.app_dir_entry.pack(side="left")
        ctk.CTkButton(row, text="Otworz folder", width=140, fg_color="#607D8B", hover_color="#455A64",
                      command=lambda: self._open_folder(APP_DIR)).pack(side="left", padx=8)
        ctk.CTkLabel(tab, text=(
            "Tu program trzyma swoje pliki: config.json (ustawienia), logs (logi), "
            "browser_profiles (logowania).\n"
            "Caly folder mozna przeniesc w inne miejsce - program sam ustali, gdzie jest "
            "(po przeniesieniu utworz skrot ponownie)."
        ), **hint).pack(anchor="w", padx=12, pady=(2, 12))

        # Folder wynikow
        ctk.CTkLabel(tab, text="Folder wynikow (PDF-y)", font=bold).pack(anchor="w", padx=12, pady=(6, 2))
        row = ctk.CTkFrame(tab, fg_color="transparent")
        row.pack(fill="x", padx=12)
        self.output_entry = ctk.CTkEntry(row, width=720)
        self._output_entry_shown = str(self.config_obj.output_root_path)
        self.output_entry.insert(0, self._output_entry_shown)
        self.output_entry.bind("<Return>", lambda _event: self._save_output_from_entry())
        self.output_entry.pack(side="left")
        ctk.CTkButton(row, text="Wybierz...", width=140,
                      command=self._choose_output_dir).pack(side="left", padx=8)
        row = ctk.CTkFrame(tab, fg_color="transparent")
        row.pack(fill="x", padx=12, pady=(6, 0))
        ctk.CTkButton(row, text="Zapisz", width=120, fg_color="#4CAF50", hover_color="#388E3C",
                      command=self._save_output_from_entry).pack(side="left")
        ctk.CTkButton(row, text="Przywroc domyslny", width=160, fg_color="#607D8B", hover_color="#455A64",
                      command=self._reset_output_dir).pack(side="left", padx=8)
        ctk.CTkButton(row, text="Otworz folder wynikow", width=180, fg_color="#607D8B", hover_color="#455A64",
                      command=self._open_output_dir).pack(side="left")
        ctk.CTkLabel(tab, text=(
            f"Domyslnie: {APP_DIR / DEFAULT_OUTPUT_DIRNAME}  (obok programu).\n"
            "W srodku powstaja foldery miesiecy, np. PDFy_2026_12 z podfolderami DO_WYDRUKU i DO_KONTROLI."
        ), **hint).pack(anchor="w", padx=12, pady=(4, 12))

        # Skrot na pulpicie
        ctk.CTkLabel(tab, text="Skrot na pulpicie", font=bold).pack(anchor="w", padx=12, pady=(6, 2))
        row = ctk.CTkFrame(tab, fg_color="transparent")
        row.pack(fill="x", padx=12)
        ctk.CTkButton(row, text="Utworz skrot na pulpicie", width=220,
                      command=self._create_shortcut).pack(side="left")
        self.shortcut_status = ctk.CTkLabel(row, text="", font=("Arial", 11))
        self.shortcut_status.pack(side="left", padx=10)
        ctk.CTkLabel(tab, text="Skrot uruchamia program z tego folderu, bez czarnego okna konsoli.",
                     **hint).pack(anchor="w", padx=12, pady=(2, 12))

        # Logi
        ctk.CTkLabel(tab, text="Logi", font=bold).pack(anchor="w", padx=12, pady=(6, 2))
        row = ctk.CTkFrame(tab, fg_color="transparent")
        row.pack(fill="x", padx=12)
        ctk.CTkButton(row, text="Otworz folder logow", width=220, fg_color="#607D8B", hover_color="#455A64",
                      command=lambda: self._open_folder(LOGS_DIR)).pack(side="left")
        ctk.CTkLabel(tab, text=(
            "Przy zglaszaniu problemu wyslij plik run_DATA_GODZINA.log z ostatniego uruchomienia."
        ), **hint).pack(anchor="w", padx=12, pady=(2, 12))

    def _open_folder(self, path: Path) -> None:
        path = Path(path)
        if not path_exists(path):
            mbox.showinfo("Folder", f"Ten folder nie istnieje albo nie ma do niego dostepu:\n{path}\n\n"
                                    "Folder wynikow i folder logow powstaja przy pierwszym uzyciu.")
            return
        try:
            if os.name == "nt":
                os.startfile(str(path))  # noqa: S606 — otwarcie folderu w Eksploratorze
            elif sys.platform == "darwin":
                subprocess.Popen(["open", str(path)])
            else:
                subprocess.Popen(["xdg-open", str(path)])
        except Exception as exc:
            mbox.showerror("Blad", f"Nie udalo sie otworzyc folderu:\n{path}\n{exc}")

    def _set_output_entry(self, path: Path) -> None:
        self._output_entry_shown = str(path)
        self.output_entry.delete(0, "end")
        self.output_entry.insert(0, self._output_entry_shown)

    def _apply_output_root(self, path: Path, ask_create: bool = True) -> bool:
        """Sprawdza folder wynikow i zapisuje go w config.json. True gdy zapisano."""
        if self._is_running:
            mbox.showwarning("Trwa generowanie",
                             "Folder wynikow mozna zmienic po zakonczeniu generowania.")
            return False
        path = Path(path)
        if not path_exists(path):
            if ask_create and not mbox.askyesno(
                    "Folder nie istnieje", f"Ten folder nie istnieje:\n{path}\n\nUtworzyc go?"):
                return False
            try:
                path.mkdir(parents=True, exist_ok=True)
            except OSError as exc:
                mbox.showerror("Blad", f"Nie udalo sie utworzyc folderu:\n{path}\n{exc.strerror or exc}")
                return False
        problem = check_writable_dir(path)
        if problem:
            mbox.showerror("Blad", problem + "\n\nWybierz inny folder.")
            return False
        # Zmieniamy tylko to jedno pole w AKTUALNYM pliku — reszta config.json
        # (tokeny, ewentualne reczne poprawki) zostaje taka, jaka jest na dysku.
        try:
            cfg = load_config(self.config_path)
        except Exception:
            cfg = self.config_obj
        previous = cfg.output_root
        cfg.output_root = to_stored(path)
        try:
            save_config(cfg, self.config_path)
        except OSError as exc:
            cfg.output_root = previous
            mbox.showerror("Blad", f"Nie udalo sie zapisac config.json:\n{exc.strerror or exc}")
            return False
        self.config_obj = cfg
        self._set_output_entry(self.config_obj.output_root_path)
        self._append_log(f"Folder wynikow: {self.config_obj.output_root_path}")
        return True

    def _choose_output_dir(self) -> None:
        if self._is_running:
            mbox.showwarning("Trwa generowanie",
                             "Folder wynikow mozna zmienic po zakonczeniu generowania.")
            return
        current = self.config_obj.output_root_path
        chosen = fdialog.askdirectory(
            title="Wybierz folder wynikow",
            initialdir=str(current if path_exists(current) else APP_DIR),
            mustexist=False,
        )
        if chosen and self._apply_output_root(resolve_path(chosen)):
            mbox.showinfo("OK", f"Zapisano. Wyniki beda trafialy do:\n{self.config_obj.output_root_path}")

    def _save_output_from_entry(self) -> None:
        raw = self.output_entry.get().strip()
        if not raw:
            self._reset_output_dir()
            return
        if self._apply_output_root(resolve_path(raw)):
            mbox.showinfo("OK", f"Zapisano. Wyniki beda trafialy do:\n{self.config_obj.output_root_path}")

    def _reset_output_dir(self) -> None:
        if self._apply_output_root(APP_DIR / DEFAULT_OUTPUT_DIRNAME, ask_create=False):
            mbox.showinfo("OK", "Przywrocono folder domyslny (obok programu):\n"
                                f"{self.config_obj.output_root_path}")

    def _open_output_dir(self) -> None:
        self._open_folder(self.config_obj.output_root_path)

    def _create_shortcut(self) -> None:
        if self._is_running:
            mbox.showwarning("Trwa generowanie", "Skrot mozna utworzyc po zakonczeniu generowania.")
            return
        self.shortcut_status.configure(text="Tworze skrot...")
        self.update_idletasks()
        res = create_desktop_shortcut()
        if res.detail:
            self._append_log(f"Skrot na pulpicie: {res.detail}")
        if res.ok:
            self.shortcut_status.configure(text="Utworzono.")
            mbox.showinfo("Skrot na pulpicie", res.message + (f"\n\n{res.path}" if res.path else ""))
        else:
            self.shortcut_status.configure(text="Nie udalo sie.")
            mbox.showerror("Skrot na pulpicie", res.message)

    def _ensure_output_root(self) -> bool:
        """Przed startem generowania: folder wynikow musi istniec i dac sie zapisac.

        W folderze programu tworzymy go bez pytania. Poza nim (np. sciezka z innego
        komputera) NIGDY nie budujemy po cichu calego drzewa folderow — pytamy.
        """
        # W polu Ustawien wpisano inny folder, ale go nie zapisano — nie zgadujemy.
        typed = self.output_entry.get().strip()
        if typed != self._output_entry_shown.strip():
            wanted = resolve_path(typed) if typed else APP_DIR / DEFAULT_OUTPUT_DIRNAME
            active = self.config_obj.output_root_path
            if wanted != active:
                if mbox.askyesno(
                        "Niezapisany folder wynikow",
                        f"W zakladce Ustawienia wpisano inny folder wynikow, ale go nie zapisano:\n{wanted}\n\n"
                        "TAK - zapisz go i uzyj teraz\n"
                        f"NIE - zostaje dotychczasowy:\n{active}"):
                    if not self._apply_output_root(wanted):
                        return False
        self._set_output_entry(self.config_obj.output_root_path)

        path = self.config_obj.output_root_path
        default = APP_DIR / DEFAULT_OUTPUT_DIRNAME
        if not path_exists(path):
            if not is_inside_app_dir(path):
                answer = mbox.askyesnocancel(
                    "Folder wynikow nie istnieje",
                    f"Ustawiony folder wynikow nie istnieje:\n{path}\n\n"
                    "TAK - utworz ten folder\n"
                    f"NIE - uzyj folderu domyslnego obok programu:\n{default}\n"
                    "ANULUJ - przerwij",
                )
                if answer is None:
                    return False
                if answer is False:
                    path = default
                    previous = self.config_obj.output_root
                    self.config_obj.output_root = to_stored(path)
                    try:
                        save_config(self.config_obj, self.config_path)
                    except OSError as exc:
                        self.config_obj.output_root = previous
                        mbox.showerror("Blad", f"Nie udalo sie zapisac config.json:\n{exc.strerror or exc}")
                        return False
                    self._set_output_entry(path)
            try:
                path.mkdir(parents=True, exist_ok=True)
            except OSError as exc:
                mbox.showerror("Blad", f"Nie udalo sie utworzyc folderu wynikow:\n{path}\n"
                                       f"{exc.strerror or exc}\n\n"
                                       "Wybierz inny folder w zakladce Ustawienia.")
                return False
        problem = check_writable_dir(path)
        if problem:
            mbox.showerror("Blad", problem + "\n\nWybierz inny folder w zakladce Ustawienia.")
            return False
        return True

    def _append_log(self, msg: str) -> None:
        self.log_box.insert("end", msg + "\n")
        self.log_box.see("end")
        self.update_idletasks()

    def _refresh_login_status(self) -> None:
        a = "✓" if has_session(self.config_obj, "amazon") else "✗"
        p = "✓" if has_session(self.config_obj, "apilo") else "✗"
        self.login_status.configure(text=f"Sesje: Amazon {a}  Apilo {p}")

    def _open_login(self, site: str) -> None:
        if site == "apilo" and not self.config_obj.apilo_panel_url:
            mbox.showerror("Blad", "Najpierw ustaw adres panelu Apilo (apilo_panel_url) w config.json.")
            return
        self._append_log(f"Otwieram logowanie: {site}. Zaloguj sie i ZAMKNIJ okno przegladarki.")

        def runner() -> None:
            try:
                open_login(site, self.config_obj, log_cb=self._append_log)
            except Exception as exc:
                self._append_log(f"Logowanie {site} nie powiodlo sie: {exc}")
            finally:
                self._refresh_login_status()

        threading.Thread(target=runner, daemon=True).start()

    def _save_credentials(self) -> None:
        self.config_obj.apilo_client_id = self.client_id_entry.get().strip()
        self.config_obj.apilo_client_secret = self.client_secret_entry.get().strip()
        self.config_obj.apilo_auth_code = self.auth_code_entry.get().strip()
        save_config(self.config_obj, self.config_path)
        self._refresh_config_preview()
        mbox.showinfo("OK", "Dane zapisane do config.json.")

    def _connect_apilo(self) -> None:
        self._save_credentials()
        try:
            self.config_obj = authenticate(self.config_obj)
            self._refresh_config_preview()
            self._append_log("Polaczono z Apilo — token uzyskany pomyslnie.")
            mbox.showinfo("OK", "Polaczono z Apilo! Token wazny 21 dni.")
        except ApiloAuthError as exc:
            self._append_log(f"Blad polaczenia z Apilo: {exc}")
            mbox.showerror("Blad", str(exc))

    def _refresh_config_preview(self) -> None:
        self.cfg_preview.configure(text=safe_config_preview(self.config_obj))

    def _set_running(self, is_running: bool) -> None:
        self._is_running = is_running
        state = "disabled" if is_running else "normal"
        self.run_btn.configure(state=state)
        self.test_btn.configure(state=state)
        self.connect_btn.configure(state=state)

    @staticmethod
    def _parse_csv_values(raw: str) -> set[str]:
        return {item.strip() for item in raw.split(",") if item.strip()}

    def _run_pipeline(self, test_mode: bool) -> None:
        try:
            self.config_obj = load_config(self.config_path)
        except ConfigError as exc:
            mbox.showerror("Blad konfiguracji", str(exc))
            return

        if not self.config_obj.apilo_access_token:
            mbox.showerror("Blad", "Najpierw kliknij 'Polacz z Apilo' zeby uzyskac token.")
            return

        if not self._ensure_output_root():
            return

        d_from = self.from_cal.get_date()
        d_to = self.to_cal.get_date()

        self.config_obj.playwright_headless = self.headless_var.get()
        self.config_obj.capture_amazon = self.amazon_var.get()
        self.config_obj.capture_apilo_panel = self.apilo_panel_var.get()
        self.config_obj.download_pl_invoices = self.invoices_var.get()

        self._set_running(True)
        self.progress.set(0)
        selected_apilo_numbers = self._parse_csv_values(self.apilo_orders_entry.get())
        selected_amazon_numbers = self._parse_csv_values(self.amazon_orders_entry.get())

        def runner() -> None:
            run_handler = None
            try:
                # osobny plik logu na kazde uruchomienie (data i godzina w nazwie)
                stamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
                run_handler, run_log_path = start_run_log(self.logger, LOGS_DIR, stamp)
                self.logger.info(f"Log tego uruchomienia: {run_log_path.resolve()}")

                pipeline = DocumentPipeline(self.config_obj, self.logger)

                def on_progress(current: int, total: int) -> None:
                    pct = (current / total) if total else 0
                    self.progress.set(pct)
                    self.progress_label.configure(text=f"Postep: {current}/{total}")
                    self.update_idletasks()

                out = pipeline.run(
                    date_from=d_from,
                    date_to=d_to,
                    test_mode=test_mode,
                    selected_apilo_numbers=selected_apilo_numbers,
                    selected_amazon_numbers=selected_amazon_numbers,
                    progress_cb=on_progress,
                    log_cb=self._append_log,
                )
                counts = {s: len([r for r in out.processed if r.status == s])
                          for s in ("ok", "niekompletne", "pominieto", "error")}
                summary = (
                    f"Gotowe. Kompletne (DO_WYDRUKU): {counts['ok']}, "
                    f"niekompletne (DO_KONTROLI): {counts['niekompletne']}, "
                    f"pominiete: {counts['pominieto']}, bledy: {counts['error']}. "
                    f"Katalog: {out.output_dir}"
                )
                self.logger.info(summary)
                mbox.showinfo("Zakonczone", summary + f"\n\nLog: {run_log_path}")
            except Exception as exc:
                self.logger.exception(f"Blad krytyczny: {exc}")
                mbox.showerror("Blad krytyczny", str(exc))
            finally:
                stop_run_log(self.logger, run_handler)
                self._set_running(False)

        threading.Thread(target=runner, daemon=True).start()


def run_app() -> None:
    app = App()
    app.mainloop()
