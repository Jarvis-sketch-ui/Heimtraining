# Packt den Code zum Prüfen durch andere: python3 werkstatt/code-paket/packen.py <zielordner>   → Mantaro-Code.zip (ohne Bilder, Modelle, fremde Bibliotheken, Privates)
import os, re, shutil, subprocess, sys, zipfile
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(os.path.dirname(H)); ZIEL = os.path.abspath(sys.argv[1]); Z = ZIEL + '/Mantaro-Code'; T = ZIEL + '/roh'
for d in (Z, T): shutil.rmtree(d, ignore_errors=True)
os.makedirs(Z + '/lesbar'); os.makedirs(T)
WEG = re.compile(r'^(test/|ki/(modell|ort|koerper\.onnx|kopf|worte)|android-app/|fb/|zxing/|karte/maplibre|werkstatt/playstore/|docs/(PLAYSTORE|ANDROID))|package-lock\.json$|\.(png|jpe?g|webp|woff2?|ico|gif|mp3|csv|jar|bin|onnx|wasm|zip|gz)$')
n = 0
for f in subprocess.run(['git', 'ls-files', '-z'], cwd=R, capture_output=True, text=True, check=True).stdout.split('\0'):
    if not f or WEG.search(f) or not os.path.isfile(R + '/' + f): continue
    os.makedirs(os.path.dirname(Z + '/code/' + f), exist_ok=True); shutil.copy(R + '/' + f, Z + '/code/' + f); n += 1
L = open(R + '/index.html', encoding='utf-8').read(); JS = re.compile(r'(<script(?![^>]*src=)[^>]*>)(.*?)(</script>)', re.S); CSS = re.compile(r'(<style[^>]*>)(.*?)(</style>)', re.S)
js = [m[1] for m in JS.findall(L)]; assert len(js) == 4, len(js)
for name, t in (('start.js', js[0] + '\n' + js[1]), ('glas.js', js[2]), ('app.js', js[3]), ('app.css', '\n'.join(m[1] for m in CSS.findall(L))), ('.prettierrc', '{"printWidth":140,"singleQuote":true}')): open(f'{T}/{name}', 'w', encoding='utf-8').write(t)
subprocess.run(['npx', '--no-install', 'prettier', '--write', 'start.js', 'glas.js', 'app.js', 'app.css'], cwd=T, check=True, stdout=subprocess.DEVNULL)
for f in ('start.js', 'glas.js', 'app.css'): shutil.copy(f'{T}/{f}', f'{Z}/lesbar/{f}')
open(Z + '/lesbar/seite.html', 'w', encoding='utf-8').write(JS.sub(r'\1/* siehe JS-Dateien */\3', CSS.sub(r'\1/* siehe app.css */\3', L)))
Q = open(T + '/app.js', encoding='utf-8').read().split('\n'); A = [0] + [i for i, l in enumerate(Q) if i and re.match(r' *\/\* ---------- ', l)]; teile = []; cur = []; g = 0
for s in (Q[a:b] for a, b in zip(A, A[1:] + [len(Q)])):
    k = sum(len(l.encode()) + 1 for l in s)
    if cur and g + k > 105000: teile.append(cur); cur = []; g = 0
    cur.append(s); g += k
teile.append(cur); I = ['# Inhalt der Haupt-App', '', 'Die Teile `app-01.js` bis zum letzten ergeben hintereinander ein einziges Programm.', '']; alles = []
for i, t in enumerate(teile, 1):
    txt = '\n'.join('\n'.join(s) for s in t); alles.append(txt); open(f'{Z}/lesbar/app-{i:02d}.js', 'w', encoding='utf-8').write(txt + '\n')
    I.append(f'- **app-{i:02d}.js** ({len(txt.encode()) // 1024} KB): ' + '; '.join(re.sub(r'^ *\/\* -+ *(.*?) *-* *(\*\/.*)?$', r'\1', s[0]).strip() for s in t if re.match(r' *\/\* ---------- ', s[0])))
assert '\n'.join(alles) == '\n'.join(Q)
I += ['- **glas.js**: zeichnet die Glas-Leisten', '- **start.js**: läuft vor allem anderen', '- **app.css**: Aussehen', '- **seite.html**: Grundgerüst']; open(Z + '/lesbar/INHALT.md', 'w', encoding='utf-8').write('\n'.join(I) + '\n'); shutil.copy(H + '/LIES-ZUERST.md', Z)
pr = R + '/../heimtraining/privat/Firestore-Regeln.txt'; geheim = set(re.findall(r'[\w.+-]+@[\w-]+\.\w+', open(pr).read())) if os.path.exists(pr) else set(); z = ZIEL + '/Mantaro-Code.zip'
with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
    for d, _, F in os.walk(Z):
        for f in sorted(F):
            p = os.path.join(d, f); t = open(p, encoding='utf-8', errors='ignore').read(); assert not any(x.lower() in t.lower() for x in geheim) and not re.search(r'BEGIN [A-Z ]*PRIVATE KEY-----\n[A-Za-z0-9+/]{40}|ghp_\w{30}|sk-ant-\w', t), 'Privates in ' + p
            zf.write(p, os.path.relpath(p, ZIEL))
print(n, 'Dateien,', len(teile), 'lesbare Teile,', os.path.getsize(z) // 1024, 'KB,', 'auf Privates geprüft' if geheim else 'ACHTUNG: private Adresse nicht vergleichbar')
