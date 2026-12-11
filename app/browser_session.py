from __future__ import annotations

from pathlib import Path
from typing import Callable

from playwright.sync_api import sync_playwright

from app.config import AppConfig


# Adresy stron logowania dla każdego serwisu
LOGIN_URLS = {
    "amazon": "https://{domain}/",
    "apilo": "{panel_url}/",
}

USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/125.0.0.0 Safari/537.36"
)


class BrowserSessionError(Exception):
    pass


def _profile_dir(config: AppConfig, site: str) -> Path:
    """Katalog trwałego profilu przegladarki dla danego serwisu.

    amazon_us wspoldzieli profil z amazon — jeden profil Firefox trzyma
    cookies obu domen (sellercentral-europe i sellercentral.amazon.com).
    """
    base = config.browser_profiles_path  # wzgledna -> wzgledem folderu programu
    folder = "amazon" if site in ("amazon", "amazon_us") else site
    path = base / folder
    path.mkdir(parents=True, exist_ok=True)
    return path


def _login_url(config: AppConfig, site: str) -> str:
    if site == "amazon":
        return LOGIN_URLS["amazon"].format(domain=config.amazon_seller_domain)
    if site == "amazon_us":
        return LOGIN_URLS["amazon"].format(domain=config.amazon_seller_domain_na)
    if site == "apilo":
        if not config.apilo_panel_url:
            raise BrowserSessionError(
                "Brak adresu panelu Apilo (apilo_panel_url) w konfiguracji."
            )
        return LOGIN_URLS["apilo"].format(panel_url=config.apilo_panel_url.rstrip("/"))
    raise BrowserSessionError(f"Nieznany serwis: {site}")


def open_login(site: str, config: AppConfig, on_done: Callable[[], None] | None = None,
               log_cb: Callable[[str], None] | None = None) -> None:
    """Otwiera WIDOCZNA przegladarke na stronie logowania danego serwisu.

    Klient loguje sie recznie (z 2FA). Sesja zapisuje sie w trwalym profilu.
    Przegladarka pozostaje otwarta dopoki uzytkownik jej nie zamknie —
    po zamkniciu sesja (cookies) jest juz zapisana w profilu na dysku.
    """
    def log(msg: str) -> None:
        if log_cb:
            log_cb(msg)

    profile = _profile_dir(config, site)
    url = _login_url(config, site)

    log(f"Otwieram przegladarke do logowania ({site}). Zaloguj sie recznie.")
    log("Po zalogowaniu ZAMKNIJ okno przegladarki — sesja zostanie zapisana.")

    with sync_playwright() as p:
        context = p.firefox.launch_persistent_context(
            user_data_dir=str(profile),
            headless=False,
            viewport={"width": 1500, "height": 950},
            user_agent=USER_AGENT,
        )
        page = context.pages[0] if context.pages else context.new_page()
        try:
            page.goto(url, wait_until="domcontentloaded", timeout=60000)
        except Exception as exc:
            log(f"Nie udalo sie otworzyc {url}: {exc}")

        # Czekamy az uzytkownik zamknie przegladarke (zalogowawszy sie)
        try:
            page.wait_for_event("close", timeout=0)
        except Exception:
            pass
        try:
            context.close()
        except Exception:
            pass

    log(f"Sesja {site} zapisana w profilu: {profile}")
    if on_done:
        on_done()


class BrowserDeadError(RuntimeError):
    """Przegladarka/kontekst Playwright padla lub zostala zamknieta.

    Celowo NIE jest polykana w capture()/capture_cropped()/pobieraniu faktur —
    pipeline lapie ja, otwiera przegladarke ponownie i ponawia zamowienie.
    """


_DEAD_MARKERS = ("has been closed", "target closed", "browser closed", "page closed",
                 "connection closed", "disconnected", "not open")


def is_browser_dead(exc: BaseException) -> bool:
    """Czy wyjatek Playwright oznacza padnieta/zamknieta przegladarke."""
    if type(exc).__name__ == "TargetClosedError":
        return True
    msg = str(exc).lower()
    return any(k in msg for k in _DEAD_MARKERS)


def has_session(config: AppConfig, site: str) -> bool:
    """Sprawdza czy istnieje zapisany profil dla serwisu (czy logowano sie wczesniej)."""
    profile = config.browser_profiles_path / site
    # Firefox profil zawiera m.in. cookies.sqlite po zalogowaniu
    return profile.exists() and any(profile.iterdir())


class CaptureSession:
    """Otwiera trwaly profil przegladarki do robienia wielu screenshotow.

    Uzycie:
        with CaptureSession("amazon", config) as sess:
            sess.capture(url, output_path)
    """

    def __init__(self, site: str, config: AppConfig, headless: bool = False) -> None:
        self.site = site
        self.config = config
        self.headless = headless
        self._pw = None
        self._context = None
        # Hosty (np. sellercentral-europe.amazon.com), dla ktorych serwis zazadal
        # logowania i nikt go nie przeszedl w 5 min. Jedna sesja Amazon obsluguje
        # panel EU i USA — wygasle USA nie moze blokowac zamowien EU (i odwrotnie).
        self.login_blocked_hosts: set[str] = set()

    @property
    def login_blocked(self) -> bool:
        return bool(self.login_blocked_hosts)

    def is_host_blocked(self, url: str) -> bool:
        from urllib.parse import urlparse
        return urlparse(url).netloc.lower() in self.login_blocked_hosts

    def __enter__(self) -> "CaptureSession":
        profile = _profile_dir(self.config, self.site)
        self._pw = sync_playwright().start()
        self._context = self._pw.firefox.launch_persistent_context(
            user_data_dir=str(profile),
            headless=self.headless,
            viewport={"width": 1500, "height": 1100},
            user_agent=USER_AGENT,
        )
        return self

    def new_page(self):
        """Nowa karta w sesji (do operacji niestandardowych, np. pobierania faktur)."""
        return self._context.new_page()

    def wait_if_login(self, page, target_url: str,
                      log: Callable[[str], None]) -> bool:
        """Publiczny dostep do obslugi ekranu logowania/2FA.

        True = strona uzyteczna (zalogowany), False = nadal ekran logowania.
        """
        return self._wait_if_login(page, target_url, log)

    def capture(self, url: str, output_path: Path, wait_ms: int = 5000,
                clip_keyword: str | None = None,
                wait_for_text: str | None = None,
                log_cb: Callable[[str], None] | None = None) -> Path | None:
        """Otwiera URL i robi screenshot. Zwraca sciezke lub None przy bledzie.

        Jesli Amazon/Apilo wyswietli ekran logowania lub kod 2FA (takze w trakcie
        pracy), wykrywa to i CZEKA az uzytkownik wpisze dane w widocznym oknie.

        wait_for_text: jesli podany, czeka az ten tekst pojawi sie na stronie
        (np. numer zamowienia) — gwarantuje ze SPA sie zaladowal.
        """
        def log(m: str) -> None:
            if log_cb:
                log_cb(m)

        output_path.parent.mkdir(parents=True, exist_ok=True)
        page = None
        try:
            # new_page() W SRODKU try: jesli przegladarka padla/zostala zamknieta,
            # blad ma zostac zwrocony jako None, a nie zabic cala faze w pipeline
            page = self._context.new_page()
            try:
                page.goto(url, wait_until="domcontentloaded", timeout=45000)
            except Exception:
                page.goto(url, wait_until="commit", timeout=45000)
            page.wait_for_timeout(2000)

            # Wykrycie ekranu logowania / 2FA (kod autoryzacji)
            if not self._wait_if_login(page, url, log):
                log("Strona logowania — pomijam screenshot (wymagane ponowne zalogowanie).")
                return None

            # Czekanie az tresc strony sie zaladuje (np. numer zamowienia)
            if wait_for_text:
                try:
                    page.get_by_text(wait_for_text, exact=False).first.wait_for(timeout=35000)
                except Exception:
                    log("Nie wykryto tresci zamowienia w 35s — robie screenshot mimo to.")
            else:
                try:
                    page.wait_for_load_state("networkidle", timeout=15000)
                except Exception:
                    pass

            page.wait_for_timeout(wait_ms)

            if clip_keyword:
                try:
                    loc = page.get_by_text(clip_keyword, exact=False).first
                    loc.wait_for(timeout=4000)
                    box = loc.bounding_box()
                    if box:
                        clip = {
                            "x": 0,
                            "y": max(box["y"] - 200, 0),
                            "width": 1500,
                            "height": min(box["height"] + 800, 1400),
                        }
                        page.screenshot(path=str(output_path), clip=clip)
                        return output_path
                except Exception:
                    pass

            page.screenshot(path=str(output_path), full_page=True)
            return output_path
        except Exception as exc:
            if is_browser_dead(exc):
                raise BrowserDeadError(str(exc)) from exc  # pipeline otworzy przegladarke ponownie
            log(f"Screenshot nie powiodl sie: {str(exc)[:160]}")
            return None
        finally:
            try:
                if page is not None:
                    page.close()
            except Exception:
                pass

    def capture_cropped(self, url: str, output_path: Path,
                        bottom_text: str, top_text: str | None = None,
                        wait_for_text: str | None = None, wait_ms: int = 4000,
                        log_cb: Callable[[str], None] | None = None) -> Path | None:
        """Robi screenshot strony przyciety od gory (top_text) do tekstu bottom_text.

        Uzywane dla panelu Apilo: przycina karte zamowienia w dol do
        'Wiadomosci i zalaczniki', odcinajac menu boczne (left z top_text).
        """
        def log(m: str) -> None:
            if log_cb:
                log_cb(m)

        output_path.parent.mkdir(parents=True, exist_ok=True)
        page = None
        try:
            page = self._context.new_page()
            try:
                page.goto(url, wait_until="domcontentloaded", timeout=45000)
            except Exception:
                page.goto(url, wait_until="commit", timeout=45000)
            page.wait_for_timeout(2000)
            if not self._wait_if_login(page, url, log):
                log("Apilo: strona logowania — pomijam screenshot (wymagane ponowne zalogowanie).")
                return None

            if wait_for_text:
                try:
                    page.get_by_text(wait_for_text, exact=False).first.wait_for(timeout=35000)
                except Exception:
                    log("Apilo: nie wykryto tresci zamowienia w 35s.")
            page.wait_for_timeout(wait_ms)

            # przewin do dolnego punktu aby sie wyrenderowal
            try:
                anchor = page.get_by_text(bottom_text, exact=False).first
                anchor.scroll_into_view_if_needed(timeout=5000)
                page.wait_for_timeout(1500)
            except Exception:
                log(f"Apilo: nie znaleziono '{bottom_text}' — pelny screenshot.")

            tmp = output_path.with_name(output_path.stem + "_full.png")
            page.screenshot(path=str(tmp), full_page=True)

            def abs_rect(text: str):
                try:
                    el = page.get_by_text(text, exact=False).first
                    return el.evaluate(
                        "e=>{const r=e.getBoundingClientRect();"
                        "return {top:r.top+window.scrollY,bottom:r.bottom+window.scrollY,"
                        "left:r.left+window.scrollX,right:r.right+window.scrollX};}"
                    )
                except Exception:
                    return None

            try:
                from PIL import Image
                img = Image.open(tmp)
                W, H = img.size
                top, left, bottom = 0, 0, H
                br = abs_rect(bottom_text)
                if br:
                    bottom = min(H, int(br["bottom"]) + 25)
                if top_text:
                    tr = abs_rect(top_text)
                    if tr:
                        top = max(0, int(tr["top"]) - 30)
                        left = max(0, int(tr["left"]) - 30)
                cropped = img.crop((left, top, W, bottom))
                cropped.save(output_path)
                try:
                    tmp.unlink()
                except Exception:
                    pass
                return output_path
            except Exception as exc:
                log(f"Apilo: przycinanie nie powiodlo sie ({exc}) — pelny screenshot.")
                try:
                    tmp.replace(output_path)
                except Exception:
                    pass
                return output_path if output_path.exists() else None
        except Exception as exc:
            if is_browser_dead(exc):
                raise BrowserDeadError(str(exc)) from exc  # pipeline otworzy przegladarke ponownie
            log(f"Apilo: screenshot nie powiodl sie: {str(exc)[:160]}")
            return None
        finally:
            try:
                if page is not None:
                    page.close()
            except Exception:
                pass

    # Markery URL-a wskazujace na ekran logowania / kodu 2FA Amazon
    _LOGIN_MARKERS = ("signin", "/ap/", "mfa", "two-step", "transition", "/login", "cvf")

    def _wait_if_login(self, page, target_url: str,
                       log: Callable[[str], None]) -> bool:
        """Jesli strona to logowanie/2FA — czeka az uzytkownik je przejdzie (do 5 min).

        Zwraca True gdy strona jest uzyteczna (zalogowany), False gdy nadal
        jest to ekran logowania. Po jednym nieudanym oczekiwaniu ustawia
        login_blocked — kolejne zamowienia nie czekaja juz po 5 min kazde.
        """
        def looks_like_login() -> bool:
            try:
                u = (page.url or "").lower()
            except Exception:
                return False
            return any(m in u for m in self._LOGIN_MARKERS)

        if not looks_like_login():
            return True

        from urllib.parse import urlparse
        host = urlparse(target_url).netloc.lower()
        if host in self.login_blocked_hosts:
            log(f"Sesja {host} wymaga zalogowania (nie przeszlo w 5 min) — pomijam.")
            return False

        log("UWAGA: serwis prosi o logowanie/kod 2FA. Wpisz dane w OTWARTYM oknie przegladarki...")
        # Czekamy do 5 minut (150 x 2s) az uzytkownik przejdzie logowanie
        for _ in range(150):
            page.wait_for_timeout(2000)
            if not looks_like_login():
                log("Logowanie zakonczone — kontynuuje.")
                # Wroc na strone zamowienia jesli nas przekierowalo
                try:
                    if target_url.split("?")[0] not in (page.url or ""):
                        page.goto(target_url, wait_until="domcontentloaded", timeout=45000)
                        page.wait_for_timeout(3000)
                except Exception:
                    pass
                return True
        self.login_blocked_hosts.add(host)
        log(f"Limit czasu logowania (5 min) minal — sesja wygasla i nie zalogowano ({host})."
            " Kliknij 'Zaloguj do ...' w programie, zaloguj sie i uruchom ponownie"
            " brakujace zamowienia (lista w _RAPORT_BRAKOW).")
        return False

    def __exit__(self, *exc) -> None:
        try:
            if self._context:
                self._context.close()
        except Exception:
            pass
        try:
            if self._pw:
                self._pw.stop()
        except Exception:
            pass
