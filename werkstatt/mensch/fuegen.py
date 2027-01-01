"""Fügt die Bewegungen aus werkstatt/mensch/b/ zu figur/bewegung.js zusammen (ruft auch werkstatt/bauen.py auf)"""
import glob, json, os, re
HIER = os.path.dirname(os.path.abspath(__file__))
def text(teil=None): # teil = nur diese Datei, damit sich mehrere beim Bauen nicht stören
    t = [open(f, encoding='utf-8').read().rstrip() for f in sorted(glob.glob(HIER + '/b/*.js')) if not teil or os.path.basename(f)[0] == '0' or os.path.basename(f)[:-3] in teil.split(',')]
    return '/* Mantaro: wie die Person die Übungen vormacht. Erzeugt aus werkstatt/mensch/b/, nicht von Hand ändern. */\nwindow.BEWEGUNG = (() => {\nconst B = {};\n' + '\n'.join(re.sub(r'(?m)^\s*(//.*|/\*.*\*/)\s*$\n?', '', re.sub(r'\A/\*.*?\*/\s*', '', x, flags=re.S)) for x in t) + '\nconst MU = ' + json.dumps(muskeln()[0], separators=(',', ':')) + ';\nfor (const k in B) B[k].mu = MU[k] || [];\nreturn B;\n})();\n'
# Muskeln je Übung aus muskeln.txt: Kurzname -> (Köpfe am Körper, Etikett in der App)
SCHU = 'Schultern'
KOPF = {'lat': ('lat', 'Latissimus'), 'rueck': ('trapez.mitte trapez.unten blatt', 'Oberer Rücken'), 'nacken': ('trapez.oben', 'Nacken'), 'ruecken': ('ruecken', 'Unterer Rücken'),
    'brust': ('brust', 'Brust'), 'brustoben': ('brust.oben', 'Brust'), 'brustunten': ('brust.unten', 'Brust'), 'schulter': ('schulter', SCHU), 'vorn': ('schulter.vorn', SCHU), 'seit': ('schulter.mitte', SCHU), 'hint': ('schulter.hinten', 'Hintere Schulter'),
    'bizeps': ('bizeps', 'Bizeps'), 'trizeps': ('trizeps', 'Trizeps'), 'unterarm': ('unterarm', 'Unterarme'), 'bauch': ('bauch', 'Bauch'), 'flanke': ('seite.schraeg', 'Seitlicher Bauch'), 'saege': ('seite.saege', 'Sägemuskel'),
    'po': ('po', 'Gesäß'), 'hueftseite': ('po.mittel huefte', 'Seitliche Hüfte'), 'quad': ('quad', 'Oberschenkel vorn'), 'beuger': ('quad.rf huefte', 'Hüftbeuger'), 'innen': ('adduktor', 'Innenschenkel'), 'ham': ('beinhinten', 'Oberschenkel hinten'), 'wade': ('wade', 'Waden')}
def muskeln():
    """(Farben am Körper, Etiketten): {Übung: [[Kopf, Stärke], …]}, {Übung: 'Latissimus,Bizeps|Unterarme'} (vor | die Hauptmuskeln)"""
    M, E = {}, {}
    for z in open(HIER + '/muskeln.txt', encoding='utf-8'):
        if z.startswith('#') or not z.strip(): continue
        wer, was = z.split(':'); L = [(a.split()[0], float(a.split()[1])) for a in was.split(',')]; farbe, et = {}, {}
        for k, v in L:
            for h in KOPF[k][0].split(): farbe[h] = max(farbe.get(h, 0), v)
            et[KOPF[k][1]] = max(et.get(KOPF[k][1], 0), v)
        o = sorted(et, key=lambda n: -et[n])
        for k in wer.split(): assert k not in M, k; M[k] = [[h, v] for h, v in farbe.items()]; E[k] = ','.join(n for n in o if et[n] >= .8) + '|' + ','.join(n for n in o if et[n] < .8)
    return M, E
def fuege():
    ziel = HIER + '/../../figur/bewegung.js'; neu = text()
    if not os.path.exists(ziel) or open(ziel, encoding='utf-8').read() != neu: open(ziel, 'w', encoding='utf-8').write(neu)
    return re.findall(r'(?m)^B\.(\w+) = ', neu)
if __name__ == '__main__': k = fuege(); print(len(k), 'Übungen:', ' '.join(k))
