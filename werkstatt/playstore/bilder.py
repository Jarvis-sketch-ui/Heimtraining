"""Baut die fertigen Bilder für den Play Store aus den Aufnahmen (vorher: aufnahme.py daten und roh).

    python3 werkstatt/playstore/bilder.py           alles
    python3 werkstatt/playstore/bilder.py coach      nur dieses Bild (oder titel, symbol)

Name und Texte stehen hier oben. Ergebnis in werkstatt/playstore/bilder/."""
import sys, os, base64, io
import numpy as np
from PIL import Image, ImageFilter
ORT = os.path.dirname(os.path.abspath(__file__)); WERK = os.path.dirname(ORT); ROH = WERK + '/aus/playstore/'; ZIEL = ORT + '/bilder/'; os.makedirs(ZIEL, exist_ok=True)
sys.path[:0] = [WERK + '/tests']
import pfad; from pfad import sync_playwright

NAME, UNTER = 'Heimtraining', 'Dein Training unter deinem Dach'
# Bild: (Überschrift, oberer Rand des Ausschnitts, Lupe: Mitte x, y, halbe Breite, halbe Höhe, Vergrößerung), Maße in Bildpunkten der App (412 breit)
FOLGE = [
    ('training',    'Die App führt dich Satz für Satz',       62, (206, 613, 92, 34, 1.42)),
    ('coach',       'Dein Coach sagt, was heute passt',       84, (206, 484, 70, 44, 1.42)),
    ('skills',      'Lerne Handstand und Klimmzüge',          84, (96, 356, 58, 62, 1.45)),
    ('heute',       'Dein Training auf einen Blick',          84, (98, 452, 82, 40, 1.38)),
    ('lauf',        'Laufen mit Karte und Ansagen',           84, (88, 450, 66, 40, 1.45)),
    ('essen',       'Essen und Trinken schnell eintragen',    84, (298, 336, 66, 74, 1.36)),
    ('fortschritt', 'Sieh, was du geschafft hast',            84, (118, 384, 62, 50, 1.45)),
    ('koerper',     'Schlaf und Puls zählen mit',             84, (206, 368, 184, 28, 1.10)),
]
S = 2  # erst doppelt so groß rechnen, dann verkleinern: gibt glatte Kanten

def uri(im, art='PNG'): b = io.BytesIO(); im.save(b, art, quality=93); return f'data:image/{art.lower()};base64,' + base64.b64encode(b.getvalue()).decode()
def licht(im, w, h, staerke=1.0):
    # Hintergrund: das Farblicht des gezeigten Bildschirms, ganz weich
    k = im.convert('RGB').resize((64, 138), Image.LANCZOS).filter(ImageFilter.GaussianBlur(9)).resize((w, h), Image.BICUBIC)
    a = np.asarray(k).astype(float); m = a.mean(2, keepdims=True); a = np.clip((m + (a - m) * 1.75) * 1.28 * staerke + 4, 0, 255)
    a += np.random.default_rng(1).normal(0, 1.1, a.shape); return Image.fromarray(np.clip(a, 0, 255).astype('uint8'))

def lupe(bild, cx, cy, a, b, mag):
    """Glaslinse: in der Mitte vergrößert, zum Rand hin gebrochen, mit Lichtkante und Schatten"""
    q = np.asarray(bild.convert('RGB')).astype(np.float32); H, W = q.shape[:2]; r = min(a, b) * .92
    pad = int(60 * S); x0, x1, y0, y1 = [int(v) for v in (max(0, cx - a - pad), min(W, cx + a + pad), max(0, cy - b - pad), min(H, cy + b + pad))]
    Y, X = np.mgrid[y0:y1, x0:x1].astype(np.float32); dx, dy = X - cx, Y - cy
    qx, qy = np.abs(dx) - (a - r), np.abs(dy) - (b - r); d = r - np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) - np.minimum(np.maximum(qx, qy), 0)  # > 0 innen
    rand = min(a, b) * .42; t = np.clip(d / rand, 0, 1); weich = 1 - (1 - t) ** 3
    def hol(u, v):
        u, v = np.clip(u, 0, W - 1.001), np.clip(v, 0, H - 1.001); i, j = u.astype(int), v.astype(int); f, g = (u - i)[..., None], (v - j)[..., None]
        return q[j, i] * (1 - f) * (1 - g) + q[j, i + 1] * f * (1 - g) + q[j + 1, i] * (1 - f) * g + q[j + 1, i + 1] * f * g
    aus = np.zeros((*dx.shape, 3), np.float32)
    for c, e in enumerate((1.022, 1.0, .978)):  # ganz leichte Farbränder wie bei echtem Glas
        k = (1.10 * (1 + (e - 1) * (1 - t))) * (1 - weich) + (1 / mag) * weich; aus[..., c] = hol(cx + dx * k, cy + dy * k)[..., c]
    L = np.maximum(np.hypot(dx / a, dy / b), 1e-3); nx, ny = dx / a / L, dy / b / L
    kante = np.exp(-((d - 1.5 * S) / (1.5 * S)) ** 2); seite = np.clip(-(nx * .55 + ny * .83), -1, 1); glanz = kante * (np.clip(seite, 0, 1) ** 1.3 * .95 + np.clip(-seite, 0, 1) ** 2 * .5 + .16)
    innen = np.exp(-np.clip(d, 0, None) / (10 * S)) * np.clip(-seite, 0, 1) * .16
    aus = aus * (1.05 - innen[..., None]) + 255 * glanz[..., None] + 7 * weich[..., None]
    maske = np.clip(d + .5, 0, 1)[..., None]; schatten = np.clip(1 + (d + 0) / (46 * S), 0, 1) ** 2.2 * .46 * (1 - maske[..., 0])
    unter = np.roll(schatten, int(9 * S), 0); g = q[y0:y1, x0:x1] * (1 - unter[..., None]); q = q.copy(); q[y0:y1, x0:x1] = g * (1 - maske) + aus * maske
    return Image.fromarray(np.clip(q, 0, 255).astype('uint8'))

SCHRIFT = "font-family:'Inter Display',Inter,sans-serif"
def male(pg, html, w, h): pg.set_viewport_size({'width': w, 'height': h}); pg.set_content(html, wait_until='load'); pg.evaluate('()=>document.fonts.ready'); return Image.open(io.BytesIO(pg.screenshot())).convert('RGB')

def bildschirm(pg, nr, name, titel, oben, L):
    im = Image.open(ROH + f'roh_{name}.png').convert('RGB'); f = im.width / 412; B, H, rand, y = 1080, 1920, 52, 372; pw = B - 2 * rand; s = pw / 412
    aus = im.crop((0, int(oben * f), im.width, min(im.height, int((oben + (H - y) / s + 2) * f))))
    html = f"""<body style="margin:0;width:{B}px;height:{H}px;background:url({uri(licht(im, 540, 960), 'JPEG')}) center/cover;overflow:hidden;position:relative">
      <h1 style="{SCHRIFT};position:absolute;left:{rand + 12}px;right:{rand}px;top:0;height:{y - 28}px;margin:0;display:flex;align-items:center;color:#fff;font-weight:700;font-size:98px;line-height:1.04;letter-spacing:-.034em;text-wrap:balance">{titel}</h1>
      <div style="position:absolute;left:{rand}px;top:{y}px;width:{pw}px;height:{H - y + 90}px;border-radius:76px 76px 0 0;overflow:hidden;box-shadow:0 -2px 90px rgba(0,0,0,.42),0 0 0 2px rgba(255,255,255,.17)"><img src="{uri(aus, 'JPEG')}" style="width:{pw}px;display:block"></div></body>"""
    b = male(pg, html, B, H); x, yy, a, h, m = L; b = lupe(b, (rand + x * s) * S, (y + (yy - oben) * s) * S, a * s * S, h * s * S, m)
    p = ZIEL + f'bild-{nr}-{name}.png'; b.resize((B, H), Image.LANCZOS).save(p, optimize=True); print(p, os.path.getsize(p) // 1024, 'KB')

def karte(name, x0, y0, x1, y1): im = Image.open(ROH + f'roh_{name}.png').convert('RGB'); f = im.width / 412; return uri(im.crop([int(v * f) for v in (x0, y0, x1, y1)]))
def titelbild(pg):
    grund = Image.open(WERK + '/symbol/haus-1024.png').convert('RGB'); g = np.asarray(grund.resize((1, 1))).ravel()
    karten = [(karte('training', 24, 238, 388, 552), 690, 214, 236, 26, 0), (karte('coach', 18, 238, 394, 590), 592, 268, 168, 20, -3), (karte('koerper', 16, 300, 396, 640), 868, 286, 168, 20, 3)]
    K = ''.join(f'<img src="{u}" style="position:absolute;left:{x}px;top:{y}px;width:{w}px;border-radius:{r}px;transform:rotate({d}deg);box-shadow:0 18px 46px rgba(8,6,40,.5),0 0 0 1.5px rgba(255,255,255,.28)">' for u, x, y, w, r, d in (karten[1], karten[2], karten[0]))
    html = f"""<body style="margin:0;width:1024px;height:500px;overflow:hidden;position:relative;background:linear-gradient(118deg,#3d8aff 0%,#5a72ff 38%,#7a5cff 72%,#8f5aff 100%)">
      <svg width="1024" height="500" style="position:absolute;inset:0"><path d="M512 262 L808 52 L1104 262" fill="none" stroke="#fff" stroke-width="58" stroke-linecap="round" stroke-linejoin="round"/></svg>{K}
      <div style="{SCHRIFT};position:absolute;left:64px;top:0;height:500px;width:440px;display:flex;flex-direction:column;justify-content:center;color:#fff"><div style="font-weight:750;font-size:68px;letter-spacing:-.04em;line-height:1">{NAME}</div><div style="font-weight:500;font-size:31px;letter-spacing:-.015em;line-height:1.25;margin-top:18px;max-width:330px">{UNTER}</div></div></body>"""
    p = ZIEL + 'titelbild-1024x500.png'; male(pg, html, 1024, 500).resize((1024, 500), Image.LANCZOS).save(p, optimize=True); print(p, os.path.getsize(p) // 1024, 'KB')
def symbol(): p = ZIEL + 'symbol-512.png'; Image.open(WERK + '/symbol/haus-1024.png').convert('RGBA').resize((512, 512), Image.LANCZOS).save(p, optimize=True); print(p, os.path.getsize(p) // 1024, 'KB')

if __name__ == '__main__':
    will = sys.argv[1:]
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(device_scale_factor=S)
        for i, z in enumerate(FOLGE, 1):
            if not will or z[0] in will: bildschirm(pg, i, *z)
        if not will or 'titel' in will: titelbild(pg)
        b.close()
    if not will or 'symbol' in will: symbol()
