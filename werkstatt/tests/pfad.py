"""Gemeinsamer Anfang aller Tests: wechselt in den Ordner werkstatt/tests und findet den Browser.
Alle Pfade in den Tests gelten ab hier. Bilder und erzeugte Seiten landen auch hier, git ignoriert sie."""
import os, shutil
TESTS = os.path.dirname(os.path.abspath(__file__)); os.chdir(TESTS)
from playwright.sync_api import sync_playwright, BrowserType
_start = BrowserType.launch
_PLATZ = None
def _platz():
    # Höchstens vier Browser gleichzeitig auf diesem Rechner (HT_BROWSER ändert die Zahl), sonst laufen Tests zu langsam und melden falsche Fehler
    global _PLATZ
    if _PLATZ: return
    import fcntl, sys, time, tempfile
    n, gesagt = int(os.environ.get('HT_BROWSER') or 4), False
    while True:
        for i in range(n):
            f = open(os.path.join(tempfile.gettempdir(), f'ht-browser-{i}.lock'), 'w')
            try: fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB); _PLATZ = f; return
            except OSError: f.close()
        if not gesagt: print('Warte auf einen freien Browser-Platz (vier laufen schon). Das ist kein Fehler.', file=sys.stderr, flush=True); gesagt = True
        time.sleep(.4)
def _mit_browser(self, **k):
    _platz()
    # Fehlt der Browser von Playwright, nimmt der Test das installierte Chrome (in Claude Code: /usr/bin/google-chrome)
    if 'executable_path' not in k and self.name == 'chromium' and not os.path.exists(self.executable_path):
        c = os.environ.get('CHROME_PATH') or shutil.which('google-chrome') or shutil.which('chromium') or shutil.which('chromium-browser')
        if c: k['executable_path'] = c
    return _start(self, **k)
BrowserType.launch = _mit_browser

# Mehrere Arbeitskopien gleichzeitig testen: HT_PLUS=100 verschiebt alle Anschlüsse (8765 wird 8865 ...), srv.sh macht dasselbe
import re
PLUS = int(os.environ.get('HT_PLUS') or 0)
if PLUS:
    from playwright.sync_api import Page
    _hin = Page.goto
    Page.goto = lambda self, url, **k: _hin(self, re.sub(r'(localhost|127\.0\.0\.1):(876[579])', lambda m: f'{m[1]}:{int(m[2]) + PLUS}', url), **k)

# Leere Testkonten bekommen seit Version 32 Einwilligung, Einrichtung und Führung. Die älteren Tests überspringen das von selbst,
# die Tests in sim/ und nativ/ prüfen genau das und schalten es mit pfad.AUTO = False aus.
AUTO = True
_WEG = """setInterval(()=>{const k=s=>{const e=document.querySelector(s);if(e&&e.getClientRects().length&&!e.dataset.weg){e.dataset.weg=1;e.click()}};k('#zust [data-k=a][aria-checked=false]');k('#zust [data-k=b][aria-checked=false]');k('#zust [data-a=zuOk]:not(:disabled)');k('#einr .eskip');k('#tour .tkarte.mitte .btn:not(.primary)')},120)"""
from playwright.sync_api import Browser
for _n in ('new_page', 'new_context'):
    def _neu(self, _alt=getattr(Browser, _n), **k):
        x = _alt(self, **k)
        if AUTO: x.add_init_script(_WEG)
        return x
    setattr(Browser, _n, _neu)
