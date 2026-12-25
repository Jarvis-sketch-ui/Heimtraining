"""Nimmt die App auf: Vorschau mit Beispieldaten, Bild für Bild mit eigener Uhr (uhr.js).
Es geht nichts ins Netz: Der Browser erreicht nur den kleinen Server auf diesem Rechner."""
import base64, datetime, functools, http.server, os, re, threading

HIER = os.path.dirname(os.path.abspath(__file__)); WURZEL = os.path.dirname(os.path.dirname(HIER))
B, H, SCHARF, FPS = 390, 720, 2.4, 30

# Beispieldaten für die Videos: heute ist immer ein normaler Trainingstag, keine Markennamen
TAUSCH = [
    ("ESN Designer Whey", "Eiweißpulver"), ("ESN Ultrapure Creatine", "Kreatin"),
    ("(we ? 35 : -65)", "(we ? -20 : -65)"), ("(we ? 545 : 402)", "(we ? 470 : 402)"),
    ("tage = [w0, (w0 + 2) % 7, (w0 + 4) % 7]", "tage = [(w0 + 1) % 7, (w0 + 3) % 7, (w0 + 5) % 7]"),
    ("S.cfg.plan = { 0: [mk('pu', 3, 18), mk('su', 3, 25), mk('pl', 3, 60)], 1: [mk('kb', 4, 20), mk('rt', 3, 12)], 2: [mk('pu', 4, 16), mk('pl', 2, 75)], 3: [], 4: [mk('pu', 3, 18), mk('kb', 3, 20), mk('su', 3, 25)], 5: [mk('rt', 3, 12), mk('pl', 2, 60)], 6: [] };",
     "{ const w = wd(t), q = n => (w + n) % 7; S.cfg.plan = { [q(0)]: [mk('pu', 3, 18), mk('kb', 3, 20), mk('pl', 2, 60)], [q(1)]: [mk('su', 3, 25)], [q(2)]: [mk('pu', 3, 18), mk('rt', 3, 12)], [q(3)]: [], [q(4)]: [mk('pu', 3, 16), mk('su', 3, 25)], [q(5)]: [mk('kb', 4, 20)], [q(6)]: [] }; }"),
]

def vorschau_text():
    """Die App aus index.html mit erfundenen Beispieldaten, ohne Netz und ohne Konto. Nur im Speicher, index.html bleibt unberührt."""
    s = open(os.path.join(WURZEL, 'index.html'), encoding='utf-8').read()
    # wie in bauen.py: ohne Schutzregel und ohne Firebase, dafür mit Beispieldaten
    s = re.sub(r'<meta http-equiv="Content-Security-Policy"[^>]*>', '', s)
    s = re.sub(r'<script src="https://www\.gstatic\.com/firebasejs/[^>]*></script>', '', s).replace('window.HT_SITE = true;', '')
    s = s.replace('<script>', '<script>window.HT_DEMO = true;</script>\n<script>', 1)
    for alt, neu in TAUSCH:
        if alt not in s: print('Hinweis: Beispieldaten passen nicht mehr ganz, bitte TAUSCH in aufnahme.py prüfen:', alt[:50])
        s = s.replace(alt, neu)
    return s

def server(ordner=WURZEL):
    class Still(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    s = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Still, directory=ordner))
    threading.Thread(target=s.serve_forever, daemon=True).start(); return s

FINDE = """w => { const [css, text] = w.split('|'); const L = [...document.querySelectorAll(css)].filter(e => e.getClientRects().length && (!text || (e.innerText || '').includes(text)));
  const e = L[0]; if (!e) return null; const r = e.getBoundingClientRect(); return { x: r.x, y: r.y, w: r.width, h: r.height, r: parseFloat(getComputedStyle(e).borderTopLeftRadius) || 0 }; }"""
ROLLE = """async ([w, dy]) => { const s = document.querySelector('#sheet:not([hidden])') && document.body.classList.contains('sheet-open') ? document.querySelector('#sheet') : document.querySelector('#scr'); window.__ziel = s; if (typeof w === 'number') return [s.scrollTop, w];
  const [css, text] = w.split('|'); const e = [...document.querySelectorAll(css)].find(e => e.getClientRects().length && (!text || (e.innerText || '').includes(text))); if (!e) return null; const r = e.getBoundingClientRect(); return [s.scrollTop, Math.max(0, s.scrollTop + r.top - (dy || 110))]; }"""
SEITE = "k => { const x = document.createElement('button'); x.dataset.a = 'tab'; x.dataset.t = k; x.style.display = 'none'; document.querySelector('#view').append(x); x.click(); x.remove(); }"
RUF = "o => { const x = document.createElement('button'); Object.assign(x.dataset, o); x.style.display = 'none'; document.querySelector('#view').append(x); x.click(); x.remove(); }"

class App:
    """Eine laufende App. szene() nimmt genau so viele Bilder auf, wie die Szene lang ist."""
    def __init__(self, browser, datum=None, hell=False):
        self.srv = server(os.path.join(WURZEL, 'werkstatt', 'tests')); port = self.srv.server_address[1]
        tag = datum or datetime.date.today()
        start = int(datetime.datetime(tag.year, tag.month, tag.day, 16, 30).timestamp() * 1000)
        self.ctx = browser.new_context(viewport={'width': B, 'height': H}, device_scale_factor=SCHARF, locale='de-DE', timezone_id='Europe/Berlin', color_scheme='light' if hell else 'dark', has_touch=False)
        self.ctx.add_init_script(open(os.path.join(HIER, 'uhr.js'), encoding='utf-8').read().replace('__START__', str(start)))
        text = vorschau_text(); self.ctx.route('**/video-vorschau.html', lambda r: r.fulfill(body=text, content_type='text/html; charset=utf-8'))
        self.pg = self.ctx.new_page(); self.fehler = []; self.pg.on('pageerror', lambda e: self.fehler.append(str(e)))
        self.pg.goto(f'http://127.0.0.1:{port}/video-vorschau.html'); self.cdp = self.ctx.new_cdp_session(self.pg)
        self.vor(5); self.pg.wait_for_timeout(300); self.vor(1)
    def vor(self, s): self.pg.evaluate('ms => __uhr.vor(ms)', s * 1000)
    def finde(self, w): return self.pg.evaluate(FINDE, w)
    def bild(self, pfad):
        d = self.cdp.send('Page.captureScreenshot', {'format': 'jpeg', 'quality': 93, 'optimizeForSpeed': True})
        with open(pfad, 'wb') as f: f.write(base64.b64decode(d['data']))
    def _tipp(self, w):
        r = self.finde(w)
        if not r: raise SystemExit(f'In der App nicht gefunden: {w}')
        x, y = r['x'] + r['w'] / 2, r['y'] + r['h'] / 2
        if not 0 < y < H: raise SystemExit(f'Außerhalb des Bildes, vorher rollen: {w}')
        # Liegt etwas darüber, zum Beispiel die Leiste unten, würde der Finger das Falsche treffen
        if not self.pg.evaluate("([w, x, y]) => { const [css, text] = w.split('|'); const e = [...document.querySelectorAll(css)].find(e => e.getClientRects().length && (!text || (e.innerText || '').includes(text))), o = document.elementFromPoint(x, y); return !!o && (e.contains(o) || o.contains(e)); }", [w, x, y]): raise SystemExit(f'Verdeckt, vorher rollen: {w}')
        return x, y
    def vorher(self, schritte):
        for s in schritte or []:
            if s[0] == 'seite': self.pg.evaluate(SEITE, s[1]); self.vor(1.4)
            elif s[0] == 'ruf': self.pg.evaluate(RUF, s[1]); self.vor(1.2)
            elif s[0] == 'tipp': self.pg.mouse.click(*self._tipp(s[1])); self.vor(1)
            elif s[0] == 'rolle': self._rolle_an(s); self.pg.evaluate('y => { __ziel.scrollTop = y }', self.r1); self.vor(.6)
            elif s[0] == 'schreibe': self.pg.fill(s[1], s[2]); self.vor(1)
            elif s[0] == 'warte': self.vor(s[1])
            elif s[0] == 'frisch': self.pg.evaluate(SEITE, s[1]); self.vor(.05)  # Seite gerade erst geöffnet: Zahlen und Ringe laufen noch
            else: raise SystemExit(f'Unbekannter Schritt {s}')
    def _rolle_an(self, s):
        r = self.pg.evaluate(ROLLE, [s[1], s[3] if len(s) > 3 else 0])
        if not r: raise SystemExit(f'In der App nicht gefunden: {s[1]}')
        self.r0, self.r1 = r
    def szene(self, sz, ordner, dauer, nur=None):
        """sz: {vor, tun, lupe}. nur = Liste von Bildnummern (für die schnelle Probe). Gibt Tipps und Lupen-Rechtecke zurück."""
        os.makedirs(ordner, exist_ok=True); self.vorher(sz.get('vor'))
        n = round(dauer * FPS); aus = {'n': n, 'ordner': ordner, 'tipps': [], 'rechtecke': {}, 'bilder': []}
        plan, t = [], 0.0
        for s in sz.get('tun') or []:
            if s[0] == 'warte': t += s[1]
            elif s[0] == 'tipp': plan.append((t, s)); t += .35
            elif s[0] == 'rolle': plan.append((t, s)); t += s[2]
            elif s[0] == 'schreibe': plan.append((t, s)); t += len(s[2]) * .055
        roll = schreib = None; lupe = sz.get('lupe')
        for i in range(n):
            t = i / FPS
            while plan and plan[0][0] <= t + 1e-6:
                s = plan.pop(0)[1]
                if s[0] == 'tipp': x, y = self._tipp(s[1]); aus['tipps'].append([round(t, 3), x, y]); self.pg.mouse.move(x, y); self.pg.mouse.down(); hoch = i + 3; self._hoch = hoch
                elif s[0] == 'rolle': self._rolle_an(s); roll = (t, s[2], self.r0, self.r1)
                elif s[0] == 'schreibe': schreib = (t, s[1], s[2]); self.pg.focus(s[1])
            if getattr(self, '_hoch', None) == i: self.pg.mouse.up(); self.pg.mouse.move(2, 2); self._hoch = None
            if roll:
                p = min(1, (t - roll[0]) / roll[1]); e = p * p * p * (p * (p * 6 - 15) + 10)
                self.pg.evaluate('y => { __ziel.scrollTop = y }', roll[2] + (roll[3] - roll[2]) * e)
                if p >= 1: roll = None
            if schreib:
                k = min(len(schreib[2]), int((t - schreib[0]) / .055) + 1); self.pg.fill(schreib[1], schreib[2][:k])
                if k == len(schreib[2]): schreib = None
            self.pg.evaluate('ms => __uhr.schritt(ms)', 1000 / FPS)
            if nur is None or i in nur:
                self.bild(os.path.join(ordner, f'{i:04d}.jpg')); aus['bilder'].append(i)
            if lupe:
                q = self.finde(lupe['wahl'])
                if q: q['h'] = min(q['h'], lupe.get('kappe', 320))   # hohe Karten: nur der obere Teil, sonst wird nichts größer
                aus['rechtecke'][i] = q
        if lupe and not any(aus['rechtecke'].values()): raise SystemExit(f"Lupe findet nichts: {lupe['wahl']}")
        return aus
    def figur(self, k):
        self.pg.evaluate(RUF, {'a': 'calEx', 'k': k}); self.vor(.8)
        s = self.pg.evaluate("() => { const f = document.querySelector('#sheet .figur'); return f ? f.outerHTML : '' }"); self.pg.evaluate(RUF, {'a': 'shClose'}); self.vor(.6)
        if not s: raise SystemExit(f'Keine Figur für {k}')
        return s
    def reihe(self, name, tage=30):
        """Bester Satz je Trainingstag aus den Beispieldaten der App, für die Verlaufskurve."""
        return self.pg.evaluate("""([name, tage]) => { let cfg = null; const E = []; for (const k of Object.keys(localStorage)) { let o; try { o = JSON.parse(localStorage[k]); } catch (e) { continue; } (function geh(o, tiefe) { if (!o || typeof o !== 'object' || tiefe > 4) return; if (Array.isArray(o.ex) && o.plan) cfg = o; if (Array.isArray(o.e) && o.e.length && o.e[0].x) { E.push(...o.e); return; } for (const q in o) geh(o[q], tiefe + 1); })(o, 0); }
          const x = (cfg && cfg.ex.find(e => e.name === name)) || { id: name }; const heute = new Date(), M = {}; for (const e of E) if (e.x === x.id) M[e.d] = Math.max(M[e.d] || 0, e.v); return Object.keys(M).sort().map(d => { const p = d.split('-').map(Number); return [tage - Math.round((new Date(heute.getFullYear(), heute.getMonth(), heute.getDate()) - new Date(p[0], p[1] - 1, p[2])) / 864e5), M[d]]; }).filter(q => q[0] >= 1); }""", [name, tage])
    def zu(self): self.ctx.close(); self.srv.shutdown()
