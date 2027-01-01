"""Baut aus index.html alles, was ausgeliefert wird. Nach JEDER Änderung an index.html, admin/index.html oder den Rechtstexten starten:

    python3 werkstatt/bauen.py

Schreibt: Schutzregel (CSP) mit Prüfsummen in index.html und admin/, die Testseite test/, die Versionsdateien v.txt
und in werkstatt/aus/ die beiden Fassungen für Claude-Artifacts (artifact.html = privat, vorschau.html = mit Beispieldaten)."""
import re,subprocess,sys,hashlib,base64,os,shutil
W=os.path.dirname(os.path.abspath(__file__))+'/'; ROOT=os.path.dirname(W[:-1])+'/'; AUS=W+'aus/'; T=W+'tests/'; os.makedirs(AUS,exist_ok=True)
sys.path.insert(0,W+'recht'); import bau as _recht # Rechtstexte aus werkstatt/recht/texte.py
sys.path.insert(0,W+'mensch'); import fuegen as _mensch; _mensch.fuege() # Bewegungen der Person, die Übungen vormacht: figur/bewegung.js
# Programmteile von Firebase und dem Barcode-Leser liegen in fb/ und zxing/ auf der eigenen Seite. Keine Adresse von Google oder einem CDN, sonst erfährt der Dienst schon beim Öffnen die IP-Adresse
tA=open(ROOT+'admin/index.html',encoding='utf-8').read(); assert tA.count('src="../fb/')==3; open(ROOT+'test/admin/index.html','w',encoding='utf-8').write(tA.replace('src="../fb/','src="../../fb/'))
for _n in ('sw.js','manifest.webmanifest'): open(ROOT+'test/admin/'+_n,'w',encoding='utf-8').write(open(ROOT+'admin/'+_n,encoding='utf-8').read().replace('../icons/','../../icons/'))
# CSP: nur die eigenen Skripte (per Prüfsumme) und feste Adressen dürfen laufen. Eingeschmuggelter Code wird vom Browser blockiert.
def csp(h,admin=False):
    H=' '.join("'sha256-"+base64.b64encode(hashlib.sha256(x.encode()).digest()).decode()+"'" for x in re.findall(r'<script>(.*?)</script>',h,re.S))
    G='https://firestore.googleapis.com https://identitytoolkit.googleapis.com https://securetoken.googleapis.com https://www.googleapis.com'
    if admin: C=f"default-src 'none'; script-src 'self' {H}; style-src 'unsafe-inline'; img-src 'self' data:; connect-src {G} https://*.workers.dev; worker-src 'self'; manifest-src 'self'; base-uri 'none'; form-action 'none'" # workers.dev: Knopf „Dienst prüfen“ beim Bezahlen in der Android-App
    else: C=f"default-src 'none'; script-src 'self' 'wasm-unsafe-eval' {H}; style-src 'self' 'unsafe-inline'; img-src 'self' data: blob:; font-src 'self' data:; media-src 'self' data: blob: mediastream:; connect-src 'self' data: blob: {G} https://world.openfoodfacts.org https://tiles.openfreemap.org https://*.workers.dev https://*.run.app https://*.cloudfunctions.net; worker-src 'self' blob:; manifest-src 'self'; base-uri 'none'; form-action 'none'"
    h,n=re.subn(r'(<meta http-equiv="Content-Security-Policy" content=")[^"]*(">)',lambda m:m.group(1)+C+m.group(2),h,count=1); assert n==1; return h
for q in ('admin/index.html','test/admin/index.html'):
    p=ROOT+q; h=open(p,encoding='utf-8').read()
    if 'Content-Security-Policy' in h: open(p,'w',encoding='utf-8').write(csp(h,True))
s=open(ROOT+'index.html',encoding='utf-8').read()
# Start der App (werkstatt/start) und Hintergründe (werkstatt/hintergrund) werden zwischen ihren Marken frisch eingesetzt. Nur dort ändern, nie in index.html
_l=lambda p: re.sub(r'(?m)^\s*//[^\n]*\n','',open(W+p,encoding='utf-8').read()).strip()
import base64
_f='@font-face{font-family:Geist;font-weight:100 900;font-display:swap;src:url(data:font/woff2;base64,'+base64.b64encode(open(W+'schrift/geist.woff2','rb').read()).decode()+') format("woff2")}' # Schrift, Lizenz in werkstatt/schrift
import json
for _a,_e,_t in (('/*SCHRIFT*/','/*ENDE-SCHRIFT*/',_f),('/*MUSKELN*/','/*ENDE-MUSKELN*/',json.dumps(_mensch.muskeln()[1],ensure_ascii=False,separators=(',',':'))),('/*START*/','/*ENDE-START*/',_l('start/start.css')),('<!--START-->','<!--ENDE-START-->',_l('start/start.html')+'\n<script>\n'+_l('start/start.js')+'\n</script>'),('/*GRUENDE*/','/*ENDE-GRUENDE*/',_l('hintergrund/gruende.js'))):
    assert s.count(_a)==1==s.count(_e),_a; i,j=s.index(_a)+len(_a),s.index(_e); s=s[:i]+'\n'+_t+'\n'+s[j:]
s=csp(s); open(ROOT+'index.html','w',encoding='utf-8').write(s)
for k,js in enumerate(re.findall(r'<script>(.*?)</script>',s,re.S)):
    open(AUS+'x.js','w').write(js); r=subprocess.run(['node','--check',AUS+'x.js'],capture_output=True,text=True); print(k,len(js),r.stderr[:500] or 'OK')
a=re.sub(r'<meta http-equiv="Content-Security-Policy"[^>]*>\n','',s); a=re.sub(r'<script src="fb/[^>]*></script>\s*','',a).replace('window.HT_SITE = true;','')
open(AUS+'artifact.html','w',encoding='utf-8').write(a); open(T+'art.html','w',encoding='utf-8').write(a)
pv=a.replace('<script>','<script>window.HT_DEMO = true;</script>\n<script>',1)
open(AUS+'vorschau.html','w',encoding='utf-8').write(pv); open(T+'prev.html','w',encoding='utf-8').write(pv)
assert s.count('src="fb/')==3
shutil.rmtree(ROOT+'test/icons',ignore_errors=True); shutil.copytree(ROOT+'icons',ROOT+'test/icons'); [shutil.copy(ROOT+f,ROOT+'test/'+f) for f in ('apple-touch-icon.png','icon-192.png','icon-512.png')] # die Testseite zeigt dieselben Symbole
_t=s.replace('src="fb/','src="../fb/').replace('<meta charset="utf-8">','<meta charset="utf-8">\n<meta name="robots" content="noindex, nofollow">',1)
# Eigener Speicher und eigene Anmeldung für die Testseite, sonst teilt sie sich beides mit der echten Website (gleiche Adresse)
_t=_t.replace('<script>','<script>'+_l('testseite.js')+'</script>\n<script>',1); assert _t.count('\nfunction fbInit() {\n')==1; _t=_t.replace('\nfunction fbInit() {\n','\n'+_l('beispiel.js')+'\nfunction fbInit() {\n'); open(ROOT+'test/index.html','w',encoding='utf-8').write(csp(_t)) # Beispiel-Konto: mitten in die App, damit es ihre Funktionen sieht

V=re.search(r'APP_VER = (\d+)',s).group(1)
for p in ('v.txt','test/v.txt'): open(ROOT+p,'w').write(V+'\n')
