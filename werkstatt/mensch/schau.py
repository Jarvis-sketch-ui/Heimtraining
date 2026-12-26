#!/usr/bin/env python3
# Bilder der 3D-Figur zum Ansehen. Aufruf aus Python: import schau; schau.bogen('x.png', [(haltung, {dreh: 90}), ...], spalten)
import base64, io, os, sys, threading, http.server, functools, json
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
WEB = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
class Still(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
    def end_headers(self): self.send_header('Cache-Control', 'no-store'); super().end_headers()
    def do_GET(self): # HT_TEIL=1-zug nimmt nur diese Datei aus b/, immer frisch gelesen
        if self.path.split('?')[0] != '/figur/bewegung.js': return super().do_GET()
        import fuegen; t = fuegen.text(os.environ.get('HT_TEIL')).encode(); self.send_response(200); self.send_header('Content-Type', 'text/javascript'); self.send_header('Content-Length', str(len(t))); self.end_headers(); self.wfile.write(t)
def bogen(ziel, liste, spalten=4, seite='/werkstatt/mensch/buehne.html', **alle):
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Still, directory=WEB)); threading.Thread(target=srv.serve_forever, daemon=True).start(); B = []; info = []
    with sync_playwright() as p:
        b = p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']); g = b.new_page(); fe = []; g.on('pageerror', lambda e: fe.append(str(e))); g.on('console', lambda m: fe.append(m.text) if m.type in ('error', 'warning') else None)
        g.goto(f'http://127.0.0.1:{srv.server_address[1]}{seite}'); g.wait_for_function('window.bereit')
        for i, (h, o) in enumerate(liste):
            o = {**alle, **o}; t = o.pop('text', None)
            try: r = g.evaluate('([h, o]) => bild(h, o)', [h, o]) if h is not None else g.evaluate('o => ueb(o)', o)
            except Exception as e: print('FEHLER', i, str(e)[:600]); continue
            x = Image.open(io.BytesIO(base64.b64decode(r['url'].split(',')[1]))).convert('RGB'); ImageDraw.Draw(x).text((8, 6), t or str(i), fill=(160, 160, 170)); B.append(x); info.append({k: v for k, v in r.items() if k != 'url'})
        b.close()
    srv.shutdown()
    if fe: print('Meldungen:', fe[:5])
    if not B: return info
    w, h = max(x.width for x in B), max(x.height for x in B); z = -(-len(B) // spalten); G = Image.new('RGB', (w * min(spalten, len(B)), h * z), (20, 22, 28)); [G.paste(x, (i % spalten * w, i // spalten * h)) for i, x in enumerate(B)]; G.save(ziel); return info
def film(ziel, k, n=8, spalten=4, **o):
    """Bilder über den ganzen Ablauf einer Übung verteilt"""
    d = bogen(ziel, [(None, dict(k=k, t=0))], 1, **o)[0]['dauer']; return bogen(ziel, [(None, dict(k=k, t=d * i / (n - 1), text=f'{k} {d * i / (n - 1):.1f}s')) for i in range(n)], spalten, **o)
def pruefen(keys=None):
    """alle Übungen durchrechnen, ohne Bilder: Kontakt, Boden, Gelenke, Gleichgewicht, Sprünge"""
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Still, directory=WEB)); threading.Thread(target=srv.serve_forever, daemon=True).start(); n = 0
    with sync_playwright() as p:
        b = p.chromium.launch(); g = b.new_page(); g.on('pageerror', lambda e: print('FEHLER Seite', e)); g.goto(f'http://127.0.0.1:{srv.server_address[1]}/werkstatt/mensch/buehne.html'); g.wait_for_function('window.bereit')
        for k in keys or g.evaluate('Object.keys(BEWEGUNG)'):
            r = g.evaluate("async k => { const D = await FIGUR.laden(), o = {}; for (const a of ['m', 'w']) for (const f of [0, 1]) { const U = BEWEGUNG[k]; if (f && !U.falsch) continue; try { o[a + (f ? ' falsch' : '')] = FIGUR.pruefe(FIGUR.skelett(D, a), U, f ? U.falsch : null); } catch (e) { o[a + f] = ['ABSTURZ ' + e.message + ' ' + (e.stack || '').split('\\n')[1]]; } } return o; }", k); alle = {t: [a for a in r if t in r[a]] for a in r for t in r[a]}; print(k, 'ok' if not [t for t in alle if not t.startswith('Hinweis')] else ''); n += len([t for t in alle if not t.startswith('Hinweis')])
            for t, a in alle.items(): print('   ', '/'.join(a), t)
        b.close()
    srv.shutdown(); print(n, 'Funde'); return n
if __name__ == '__main__' and len(sys.argv) > 1 and sys.argv[1] == 'pruefen': sys.exit(1 if pruefen(sys.argv[2:]) else 0)
if __name__ == '__main__': # python3 schau.py <übung> <ziel.png> [seite=90] [falsch]
    a = sys.argv; o = dict(x.split('=') for x in a[3:] if '=' in x); print(film(a[2], a[1], int(o.get('n', 8)), int(o.get('spalten', 4)), **({'dreh': float(o['seite'])} if 'seite' in o else {}), **({'falsch': 1} if 'falsch' in a else {}), **({'koerper': o['koerper']} if 'koerper' in o else {}), w=int(o.get('w', 400)), h=int(o.get('h', 420))))
