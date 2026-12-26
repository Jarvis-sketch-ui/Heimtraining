#!/usr/bin/env python3
"""Prüft die Texte für Apples App Store.   python3 docs/appstore/pruefen.py   Ende mit 1, wenn etwas falsch ist.
Grenzen, gelesen am 26.12.2026:
  https://developer.apple.com/help/app-store-connect/reference/app-information/app-and-compliance-information
  https://developer.apple.com/help/app-store-connect/reference/app-information/platform-version-information
Suchwörter zählen in Byte, ein ä braucht zwei."""
import re, sys
from pathlib import Path
O = Path(__file__).parent / 'texte'; schlecht = 0
L = lambda t: len(t.encode('utf-16-le')) // 2; B = lambda t: len(t.encode())
T = {'name': (30, L), 'untertitel': (30, L), 'werbetext': (170, L), 'suchwoerter': (100, B), 'beschreibung': (4000, L), 'hinweise-fuer-pruefer': (4000, B)}
def sag(ok, t):
    global schlecht; schlecht += not ok; print(('ok     ' if ok else 'FEHLER ') + t)
t = {k: (O / (k + '.txt')).read_text(encoding='utf-8').strip() for k in [*T, 'beschreibung-abo']}
for k, (n, f) in T.items(): sag(0 < f(t[k]) <= n, f'{k}: {f(t[k])} von {n}')
sag(L(t['beschreibung'] + '\n\n' + t['beschreibung-abo']) <= 4000, f"beschreibung mit Abo-Absatz: {L(t['beschreibung'] + t['beschreibung-abo']) + 2} von 4000")
W = t['suchwoerter'].split(','); sag(all(len(w) > 2 for w in W) and len(set(W)) == len(W), 'Suchwörter länger als 2 Zeichen und nicht doppelt'); sag(not [w for w in W if w in (t['name'] + ' ' + t['untertitel']).lower().split()], 'Suchwörter stehen nicht schon im Namen')
for k, x in t.items():
    f = re.findall(r'android|google|play store|health connect|healthkit|[\U0001F000-\U0001FAFF\u2600-\u27BF]|[–—·•]', x, re.I); sag(not f, f'{k}: keine anderen Plattformen, Emojis oder Striche {f or ""}')
for k in ('name', 'untertitel', 'werbetext'): sag(not re.search(r'€|euro|gratis|kostenlos|beste|nr\. ?1', t[k], re.I), f'{k}: kein Preis, keine Werbung')
sys.exit(1 if schlecht else 0)
