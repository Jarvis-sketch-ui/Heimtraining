#!/usr/bin/env python3
"""Prüft die Unterlagen für den Google Play Store.

    python3 werkstatt/playstore/pruefen.py            alles prüfen
    python3 werkstatt/playstore/pruefen.py ORDNER     anderer Ordner mit texte/ und bilder/

Texte müssen da sein. Bilder dürfen noch fehlen, das wird nur gemeldet.
Ende mit 1, wenn etwas falsch ist, sonst 0. Braucht nur Python, keine Zusatzpakete.

Vorgaben aus der Google-Hilfe, Stand 25.12.2026:
  Texte   https://support.google.com/googleplay/android-developer/answer/9859152
          https://support.google.com/googleplay/android-developer/answer/9898842
  Bilder  https://support.google.com/googleplay/android-developer/answer/9866151
"""
import re
import struct
import sys
import zlib
from pathlib import Path

TEXTE = {'title.txt': 30, 'short.txt': 80, 'full.txt': 4000, 'whatsnew.txt': 500}
MB = 1024 * 1024
FEHLER, TIPPS, OFFEN = [], [], []


def gut(t): print('  ok     ' + t)
def fehler(t): FEHLER.append(t); print('  FEHLER ' + t)
def tipp(t): TIPPS.append(t); print('  Tipp   ' + t)
def offen(t): OFFEN.append(t); print('  fehlt  ' + t)


# ---------- Texte ----------
def laenge(t):
    """Zeichen so zählen wie ein Eingabefeld im Browser (UTF-16). Das ist nie zu wenig."""
    return len(t.encode('utf-16-le')) // 2


# Google verbietet Werbung, Rang und Preis in Titel, Kurztext und Bildern (answer/9898842).
WERBUNG = r'\b(beste[rns]?|nr\.? ?1|nummer 1|#1|top|kostenlos|gratis|neu|rabatt|sale|jetzt|lade|laden|installier\w*)\b'
# Grobe Hilfe gegen Heilversprechen und Superlative im langen Text.
HEIKEL = r'\b(heilt|garantiert\w*|wissenschaftlich bewiesen|bewiesen|beste[rns]?|weltweit|einzigartig\w*|revolutionär\w*|diagnostizier\w*|KI|kostenlos|gratis)\b'
EMOJI = re.compile('[\U0001F000-\U0001FAFF\u2600-\u27BF\uFE0F]')


def texte(ordner):
    print('Texte in ' + str(ordner))
    for name, grenze in TEXTE.items():
        p = ordner / name
        if not p.exists():
            fehler(f'{name} gibt es nicht')
            continue
        try:
            t = p.read_text(encoding='utf-8').strip()
        except UnicodeDecodeError:
            fehler(f'{name} ist nicht als UTF-8 gespeichert')
            continue
        n = laenge(t)
        if not t:
            fehler(f'{name} ist leer')
        elif n > grenze:
            fehler(f'{name}: {n} Zeichen, erlaubt sind {grenze}')
        else:
            gut(f'{name}: {n} von {grenze} Zeichen')
        if EMOJI.search(t):
            (fehler if name == 'title.txt' else tipp)(f'{name} enthält Emojis')
        if name in ('title.txt', 'short.txt'):
            if '\n' in t:
                fehler(f'{name} hat mehr als eine Zeile')
            m = re.search(WERBUNG, t, re.I)
            if m:
                fehler(f'{name}: „{m.group(0)}“ ist dort nicht erlaubt (Werbung, Preis oder Aufforderung)')
            if name == 'title.txt' and len(t) > 3 and t.isupper():
                fehler('title.txt steht ganz in Großbuchstaben')
        if name == 'full.txt':
            for w in sorted({m.group(0) for m in re.finditer(HEIKEL, t)}):
                tipp(f'full.txt: Wort „{w}“ prüfen')
            if 'kein Medizinprodukt' not in t or not re.search(r'\bArzt\b', t):
                fehler('full.txt: Der Pflicht-Hinweis „kein Medizinprodukt“ mit Rat zum Arzt fehlt')


# ---------- Bilder ----------
def png(b):
    """Breite, Höhe, durchsichtig möglich, wirklich durchsichtige Punkte (oder None), 32 Bit"""
    if b[12:16] != b'IHDR':
        raise ValueError('kaputtes PNG')
    w, h, tiefe, farbe, _, _, verschachtelt = struct.unpack('>IIBBBBB', b[16:29])
    i, daten, trns, ende = 8, [], False, False
    while i + 8 <= len(b):
        n, art = struct.unpack('>I4s', b[i:i + 8])
        inhalt = b[i + 8:i + 8 + n]
        if len(inhalt) < n or i + 12 + n > len(b):
            raise ValueError('PNG ist abgeschnitten')
        if zlib.crc32(art + inhalt) & 0xffffffff != struct.unpack('>I', b[i + 8 + n:i + 12 + n])[0]:
            raise ValueError('PNG ist beschädigt')
        if art == b'IDAT': daten.append(inhalt)
        elif art == b'tRNS': trns = True
        elif art == b'IEND': ende = True; break
        i += 12 + n
    if not ende or not daten:
        raise ValueError('PNG ist unvollständig')
    alpha = farbe in (4, 6) or trns
    echt = None
    if farbe == 6 and tiefe == 8 and not verschachtelt and w * h <= 4_000_000:
        echt = alpha_da(zlib.decompress(b''.join(daten)), w, h)
    return dict(art='PNG', w=w, h=h, alpha=alpha, echt=echt, b32=(farbe == 6 and tiefe == 8))


def alpha_da(roh, w, h):
    """Ist in einem RGBA-Bild mindestens ein Punkt nicht ganz deckend? Rechnet nur den Alpha-Kanal aus."""
    z = w * 4
    if len(roh) < (z + 1) * h:
        raise ValueError('PNG ist unvollständig')
    vor = [0] * w
    for y in range(h):
        f, s = roh[y * (z + 1)], roh[y * (z + 1) + 4:y * (z + 1) + 1 + z:4]
        neu, a, c = [0] * w, 0, 0
        for x in range(w):
            o = vor[x]
            if f == 0: v = 0
            elif f == 1: v = a
            elif f == 2: v = o
            elif f == 3: v = (a + o) >> 1
            else:
                pa, pb, pc = abs(o - c), abs(a - c), abs(a + o - 2 * c)
                v = a if pa <= pb and pa <= pc else o if pb <= pc else c
            a = neu[x] = (s[x] + v) & 255
            c = o
            if a != 255: return True
        vor = neu
    return False


def jpg(b):
    i = 2
    while i + 9 < len(b):
        if b[i] != 255: i += 1; continue
        m = b[i + 1]
        if m == 255: i += 1; continue
        if m in (0x01, *range(0xD0, 0xD9)): i += 2; continue
        n = struct.unpack('>H', b[i + 2:i + 4])[0]
        if 0xC0 <= m <= 0xCF and m not in (0xC4, 0xC8, 0xCC):
            h, w = struct.unpack('>HH', b[i + 5:i + 9])
            return dict(art='JPEG', w=w, h=h, alpha=False, echt=False, b32=False)
        i += 2 + n
    raise ValueError('kaputtes JPEG')


def lies(p):
    b = p.read_bytes()
    if b[:8] == b'\x89PNG\r\n\x1a\n': o = png(b)
    elif b[:2] == b'\xff\xd8': o = jpg(b)
    else: raise ValueError('weder PNG noch JPEG')
    o['bytes'] = len(b)
    endung = 'PNG' if p.suffix.lower() == '.png' else 'JPEG'
    if endung != o['art']:
        tipp(f'{p.name} ist in Wahrheit ein {o["art"]}')
    return o


def versuch(p):
    try:
        return lies(p)
    except (ValueError, struct.error, zlib.error, IndexError) as e:
        fehler(f'{p.name}: {e}')


def suche(ordner, stamm):
    return [p for e in ('png', 'jpg', 'jpeg') for p in [ordner / f'{stamm}.{e}'] if p.exists()]


def nummer(p):
    m = re.search(r'-(\d+)$', p.stem)
    return int(m.group(1)) if m else 999


def symbol(ordner):
    L = suche(ordner, 'symbol')
    if not L: return offen('symbol.png (512 × 512)')
    if len(L) > 1: fehler('symbol gibt es mehrfach')
    o = versuch(L[0])
    if not o: return
    vor, n = len(FEHLER), L[0].name
    if o['art'] != 'PNG': fehler(f'{n} muss ein PNG sein')
    elif not o['b32']: fehler(f'{n} muss ein PNG mit 32 Bit sein (Farbe plus Alpha-Kanal)')
    if (o['w'], o['h']) != (512, 512): fehler(f'{n} ist {o["w"]} × {o["h"]}, nötig ist 512 × 512')
    if o['bytes'] > MB: fehler(f'{n} ist {o["bytes"] / MB:.2f} MB groß, erlaubt ist 1 MB')
    if o['echt']: tipp(f'{n} hat durchsichtige Stellen. Google rundet die Ecken selbst, besser das ganze Quadrat füllen')
    if len(FEHLER) == vor: gut(f'{n}: 512 × 512, {o["bytes"] / 1024:.0f} KB')


def titelbild(ordner):
    L = suche(ordner, 'titelbild')
    if not L: return offen('titelbild.png oder titelbild.jpg (1024 × 500)')
    if len(L) > 1: fehler('titelbild gibt es mehrfach')
    o = versuch(L[0])
    if not o: return
    vor, n = len(FEHLER), L[0].name
    if (o['w'], o['h']) != (1024, 500): fehler(f'{n} ist {o["w"]} × {o["h"]}, nötig ist 1024 × 500')
    if o['alpha']: fehler(f'{n} hat einen Alpha-Kanal. Als PNG mit 24 Bit oder als JPEG speichern')
    if len(FEHLER) == vor: gut(f'{n}: 1024 × 500')


def fotos(ordner, stamm, was, unten, oben, noetig):
    L = sorted((p for p in ordner.glob(f'{stamm}-*') if p.suffix.lower() in ('.png', '.jpg', '.jpeg')), key=lambda p: (nummer(p), p.name))
    if not L:
        return offen(f'{stamm}-1.png … ({was}, 2 bis 8 Stück)') if noetig else print(f'  frei   {was}: keine Bilder, das ist erlaubt')
    vor, gross = len(FEHLER), 0
    if len(L) > 8: fehler(f'{was}: {len(L)} Bilder, erlaubt sind 8')
    if noetig and len(L) < 2: offen(f'{was}: erst {len(L)} Bild, nötig sind mindestens 2')
    for p in L:
        o = versuch(p)
        if not o: continue
        k, g, wo = min(o['w'], o['h']), max(o['w'], o['h']), f'{p.name} ({o["w"]} × {o["h"]})'
        if k < unten or g > oben: fehler(f'{wo}: jede Seite muss {unten} bis {oben} Punkte haben')
        if g > 2.3 * k: fehler(f'{wo}: die lange Seite darf höchstens 2,3-mal so lang sein wie die kurze')
        if o['alpha']: fehler(f'{wo} hat einen Alpha-Kanal. Als PNG mit 24 Bit oder als JPEG speichern')
        if o['bytes'] > 8 * MB: fehler(f'{wo} ist {o["bytes"] / MB:.1f} MB groß, erlaubt sind 8 MB')
        # Für Empfehlungen im Store: mindestens 1080 × 1920 hoch oder 1920 × 1080 quer
        gross += k >= 1080 and g >= 1920 and abs(g / k - 16 / 9) < 0.01
    if len(FEHLER) == vor: gut(f'{was}: {len(L)} Bilder passen')
    if gross < 4: tipp(f'{was}: {gross} Bilder sind 9:16 mit mindestens 1080 × 1920. Ab 4 davon kann Google die App besser empfehlen')


def bilder(ordner):
    print('Bilder in ' + str(ordner))
    if not ordner.is_dir(): return offen('Der Ordner bilder/')
    symbol(ordner)
    titelbild(ordner)
    fotos(ordner, 'handy', 'Handy', 320, 3840, True)
    fotos(ordner, 'tablet7', 'Kleines Tablet', 1080, 7680, False)
    fotos(ordner, 'tablet10', 'Großes Tablet', 1080, 7680, False)
    bekannt = re.compile(r'(symbol|titelbild|(handy|tablet7|tablet10)-.+)\.(png|jpe?g)$', re.I)
    for p in sorted(ordner.iterdir()):
        if p.is_file() and p.name not in ('README.md', '.gitkeep') and not bekannt.match(p.name):
            tipp(f'{p.name}: Name unbekannt, wird nicht geprüft')


if __name__ == '__main__':
    basis = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent
    texte(basis / 'texte' / 'de-DE')
    bilder(basis / 'bilder')
    print(f'\n{len(FEHLER)} Fehler, {len(OFFEN)} noch offen, {len(TIPPS)} Tipps')
    sys.exit(1 if FEHLER else 0)
