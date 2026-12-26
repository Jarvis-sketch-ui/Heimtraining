"""Fügt die Bewegungen aus werkstatt/mensch/b/ zu figur/bewegung.js zusammen (ruft auch werkstatt/bauen.py auf)"""
import glob, os, re
HIER = os.path.dirname(os.path.abspath(__file__))
def fuege():
    t = [open(f, encoding='utf-8').read().rstrip() for f in sorted(glob.glob(HIER + '/b/*.js'))]; ziel = HIER + '/../../figur/bewegung.js'
    neu = '/* Mantaro: wie die Person die Übungen vormacht. Erzeugt aus werkstatt/mensch/b/, nicht von Hand ändern. */\nwindow.BEWEGUNG = (() => {\nconst B = {};\n' + '\n'.join(re.sub(r'(?m)^\s*(//.*|/\*.*\*/)\s*$\n?', '', re.sub(r'\A/\*.*?\*/\s*', '', x, flags=re.S)) for x in t) + '\nreturn B;\n})();\n'
    if not os.path.exists(ziel) or open(ziel, encoding='utf-8').read() != neu: open(ziel, 'w', encoding='utf-8').write(neu)
    return re.findall(r'(?m)^B\.(\w+) = ', neu)
if __name__ == '__main__': k = fuege(); print(len(k), 'Übungen:', ' '.join(k))
