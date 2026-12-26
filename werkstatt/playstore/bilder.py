"""Baut die fertigen Bilder für den Play Store aus den Aufnahmen (vorher: aufnahme.py daten und roh).

    python3 werkstatt/playstore/bilder.py                alles
    python3 werkstatt/playstore/bilder.py coach titel     nur diese (Bildschirm-Name, titel oder symbol)

Name und Texte stehen hier oben. Ergebnis in werkstatt/playstore/bilder/, Prüfung mit pruefen.py."""
import sys, os, base64, io, glob
import numpy as np
from PIL import Image, ImageFilter
ORT = os.path.dirname(os.path.abspath(__file__)); WERK = os.path.dirname(ORT); ROH = WERK + '/aus/playstore/'; ZIEL = ORT + '/bilder/'; os.makedirs(ZIEL, exist_ok=True)
sys.path[:0] = [WERK + '/tests']
import pfad; from pfad import sync_playwright

NAME, UNTER = 'Mantaro', 'Dein Training unter deinem Dach'
# (Aufnahme, Überschrift, oberer Rand des Ausschnitts in Bildpunkten der App)
FOLGE = [
    ('training',    'Die App führt dich Satz für Satz',     62),
    ('coach',       'Dein Coach sagt, was heute passt',        34),
    ('skills',      'Lerne Handstand und Klimmzüge',        34),
    ('heute',       'Dein Training auf einen Blick',        34),
    ('lauf',        'Laufen mit Karte und Ansagen',         92),
    ('essen',       'Essen und Trinken schnell eintragen',        34),
    ('fortschritt', 'Sieh, was du geschafft hast',        34),
    ('koerper',     'Schlaf und Puls zählen mit',        34),
]
S = 2  # erst doppelt so groß rechnen, dann verkleinern: gibt glatte Kanten
SCHRIFT = "font-family:'Inter Display',Inter,sans-serif"

def uri(im, art='PNG'): b = io.BytesIO(); im.save(b, art, quality=95); return f'data:image/{art.lower()};base64,' + base64.b64encode(b.getvalue()).decode()
def licht(im, w, h):
    # Hintergrund: das Farblicht des gezeigten Bildschirms, ganz weich
    k = im.convert('RGB').resize((64, 138), Image.LANCZOS).filter(ImageFilter.GaussianBlur(9)).resize((w, h), Image.BICUBIC)
    a = np.asarray(k).astype(float); m = a.mean(2, keepdims=True); a = np.clip((m + (a - m) * 1.75) * 1.28 + 4, 0, 255)
    a += np.random.default_rng(1).normal(0, 1.1, a.shape); return Image.fromarray(np.clip(a, 0, 255).astype('uint8'))
def male(pg, html, w, h): pg.set_viewport_size({'width': w, 'height': h}); pg.set_content(html, wait_until='load'); pg.evaluate('()=>document.fonts.ready'); return Image.open(io.BytesIO(pg.screenshot())).convert('RGB')
def fertig(im, w, h, name): p = ZIEL + name; im.resize((w, h), Image.LANCZOS).save(p, optimize=True); print(p, os.path.getsize(p) // 1024, 'KB')

def bildschirm(pg, nr, name, titel, oben):
    im = Image.open(ROH + f'roh_{name}.png').convert('RGB'); f = im.width / 412; B, H, rand, y = 1080, 1920, 52, 372; pw = B - 2 * rand; s = pw / 412
    aus = im.crop((0, int(oben * f), im.width, min(im.height, int((oben + (H - y) / s + 2) * f))))
    fertig(male(pg, f"""<body style="margin:0;width:{B}px;height:{H}px;background:url({uri(licht(im, 540, 960), 'JPEG')}) center/cover;overflow:hidden;position:relative">
      <h1 style="{SCHRIFT};position:absolute;left:{rand + 12}px;right:{rand}px;top:0;height:{y - 28}px;margin:0;display:flex;align-items:center;color:#fff;font-weight:700;font-size:98px;line-height:1.04;letter-spacing:-.034em;text-wrap:balance">{titel}</h1>
      <div style="position:absolute;left:{rand}px;top:{y}px;width:{pw}px;height:{H - y + 90}px;border-radius:76px 76px 0 0;overflow:hidden;box-shadow:0 -2px 90px rgba(0,0,0,.42),0 0 0 2px rgba(255,255,255,.17)"><img src="{uri(aus, 'JPEG')}" style="width:{pw}px;display:block"></div></body>""", B, H), B, H, f'handy-{nr}.png')

def titelbild(pg):
    """Das Dach aus dem Symbol über dem Trainings-Bildschirm. Wichtiges bleibt in der Mitte, Google schneidet die Ränder manchmal ab"""
    im = Image.open(ROH + 'roh_training.png').convert('RGB'); f = im.width / 412; aus = im.crop((0, int(214 * f), im.width, int(640 * f)))
    fertig(male(pg, f"""<body style="margin:0;width:1024px;height:500px;overflow:hidden;position:relative;background:linear-gradient(118deg,#3d8aff 0%,#5a72ff 38%,#7a5cff 72%,#8f5aff 100%)">
      <div style="position:absolute;left:602px;top:212px;width:308px;height:320px;border-radius:44px 44px 0 0;overflow:hidden;background:#05060c;box-shadow:0 24px 60px rgba(10,6,50,.45),0 0 0 7px #fff"><img src="{uri(aus, 'JPEG')}" style="width:308px;display:block;margin-top:2px"></div>
      <svg width="1024" height="500" style="position:absolute;inset:0"><path d="M548 236 L756 66 L964 236" fill="none" stroke="#fff" stroke-width="46" stroke-linecap="round" stroke-linejoin="round"/></svg>
      <div style="{SCHRIFT};position:absolute;left:72px;top:0;height:500px;width:460px;display:flex;flex-direction:column;justify-content:center;color:#fff"><div style="font-weight:750;font-size:70px;letter-spacing:-.04em;line-height:1">{NAME}</div><div style="font-weight:500;font-size:32px;letter-spacing:-.015em;line-height:1.25;margin-top:18px;max-width:330px">{UNTER}</div></div></body>""", 1024, 500), 1024, 500, 'titelbild.png')
def symbol(): fertig(Image.open(WERK + '/symbol/ebenen/manta-1024.png').convert('RGBA'), 512, 512, 'symbol.png')

if __name__ == '__main__':
    will = sys.argv[1:]
    if not will: [os.remove(x) for x in glob.glob(ZIEL + 'handy-*.png')]
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(device_scale_factor=S)
        for i, z in enumerate(FOLGE, 1):
            if not will or z[0] in will: bildschirm(pg, i, *z)
        if not will or 'titel' in will: titelbild(pg)
        b.close()
    if not will or 'symbol' in will: symbol()
