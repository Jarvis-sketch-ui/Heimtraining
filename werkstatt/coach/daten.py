"""Macht aus den Messwerten von alle.sh eine kleine Datei für test.mjs: python3 daten.py <ordner mit json>"""
import gzip, json, sys, pathlib
aus = {}
for p in sorted(pathlib.Path(sys.argv[1]).glob('*.json')):
    R = []
    for r in json.loads(p.read_text()):
        for s in r['R']:
            k = lambda P: [round(v * 1000) for q in P for v in q]
            R.append({'f': int(r['falsch']), 'text': r['text'] if r['falsch'] else '', 'art': r['art'], 'dreh': s['dreh'], 'hz': round(r['hz'], 3), 'E': [[z[0], k(z[1]), k(z[2])] for z in s['E']]})
    if R: aus[p.stem] = R
ziel = pathlib.Path(__file__).with_name('daten.json.gz')
ziel.write_bytes(gzip.compress(json.dumps(aus, separators=(',', ':')).encode(), 9, mtime=0)); print(len(aus), 'Übungen,', ziel.stat().st_size // 1024, 'KB')
