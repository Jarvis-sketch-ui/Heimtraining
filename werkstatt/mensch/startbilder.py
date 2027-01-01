"""Baut die Bilderreihe der ersten Folie neu: python3 werkstatt/mensch/startbilder.py
Nach jeder Änderung an der Figur laufen lassen. Ergebnis: figur/start-dunkel.webp und figur/start-hell.webp (6 x 2 Bilder zu 240 Pixeln, durchsichtig)."""
import os, sys, io, base64, threading, functools, http.server
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import schau
from PIL import Image
from playwright.sync_api import sync_playwright
REIHE = ['lieg', 'knie', 'klimm', 'hoheplank', 'bulg', 'kr', 'dips', 'pike', 'pla', 'brueck', 'diamant', 'hollow']
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(schau.Still, directory=schau.WEB)); threading.Thread(target=srv.serve_forever, daemon=True).start()
with sync_playwright() as p:
    b = p.chromium.launch(); g = b.new_page(); g.goto(f'http://127.0.0.1:{srv.server_address[1]}/werkstatt/mensch/buehne.html'); g.wait_for_function('window.bereit')
    for art, hell in (('dunkel', False), ('hell', True)):
        G = Image.new('RGBA', (1440, 480))
        for koerper in 'mw': # erst alle Männer, dann alle Frauen: der Körper muss nicht ständig gewechselt werden
            for i, k in enumerate(REIHE):
                if 'mw'[i % 2] != koerper: continue
                u = g.evaluate("([k, a, hell]) => FIGUR.bild(BEWEGUNG[k], { koerper: a, farben: { akzent: '#9d8df1', hell }, w: 480, h: 480 })", [k, koerper, hell])
                G.paste(Image.open(io.BytesIO(base64.b64decode(u.split(',')[1]))).convert('RGBA').resize((240, 240), Image.LANCZOS), (i % 6 * 240, i // 6 * 240))
        z = os.path.join(schau.WEB, 'figur', f'start-{art}.webp'); G.save(z, quality=86, method=6); print(art, os.path.getsize(z) // 1024, 'KB')
    b.close()
srv.shutdown()
