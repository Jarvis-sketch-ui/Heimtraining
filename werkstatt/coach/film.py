"""Malt die 3D-Person als Kamerafilm (mjpeg) für kamera_coach.py: python3 film.py <ziel.mjpeg> <übung>:<0 richtig|1 falsch>[:mal] …"""
import sys, io, base64
import punkte
from PIL import Image
from playwright.sync_api import sync_playwright
ziel, teile = sys.argv[1], [t.split(':') for t in sys.argv[2:]]
with sync_playwright() as p, open(ziel, 'wb') as f:
    g = punkte.seite(p); n = 0
    for t in teile:
        r = g.evaluate('([k, f, a, d, hz, b]) => reihe(k, f, a, d, hz, b)', [t[0], int(t[1]), 'm', [90], 12, 1]); B = []
        for _, u in r['R'][0]['B']:
            im = Image.open(io.BytesIO(base64.b64decode(u.split(',')[1]))).convert('RGB'); q = Image.new('RGB', (480, 640), im.getpixel((3, 470))); q.paste(im.crop((0, 0, 480, 200)).resize((480, 200)), (0, 0)); q.paste(im, (0, 80)); o = io.BytesIO(); q.save(o, 'JPEG', quality=85); B.append(o.getvalue())
        for _ in range(int(t[2]) if len(t) > 2 else 1):
            for b in B:
                f.write(b); f.write(b); n += 2
    print(n, 'Bilder')
