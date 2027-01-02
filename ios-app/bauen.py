"""Baut die Web-Dateien der iPhone-App aus der Website.

    python3 ios-app/bauen.py test        mit eigener Test-Datenbank wie /test/ und mit der Probe-Leiste (nur mit Startangabe, siehe probe/)
    python3 ios-app/bauen.py echt        für den App Store
    ... test sync                        dazu alles ins Xcode-Projekt legen (geht auch ohne Mac)

Vorher einmal: cd ios-app && npm ci. Die App selbst baut nur Xcode auf einem Mac: ios-app/ios/App/App.xcodeproj öffnen.
Ohne Mac baut sie GitHub bei jedem Hochladen nach werkstatt, siehe .github/workflows/ios.yml."""
import re,subprocess,sys,hashlib,base64,shutil,os,json
A=os.path.dirname(os.path.abspath(__file__))+'/'; Q=os.path.dirname(A[:-1])+'/'; W=A+'www/'; TEST='echt' not in sys.argv
if not os.path.isdir(A+'node_modules'): sys.exit('Erst einmal: cd ios-app && npm ci')
WEB='https://jarvis-sketch-ui.github.io/Heimtraining/'
shutil.rmtree(W,ignore_errors=True); os.makedirs(W+'fb'); os.makedirs(W+'ki'); os.makedirs(W+'zxing'); os.makedirs(W+'icons')
subprocess.run(['node_modules/.bin/esbuild',A+'nativ/src.js','--bundle','--minify','--format=iife','--target=safari16','--charset=utf8','--outfile='+W+'nativ.js','--log-level=warning'],cwd=A,check=True,env=dict(os.environ,NODE_PATH=A+'node_modules'))
s=open(Q+'index.html',encoding='utf-8').read()
s,n=re.subn(r'<script src="fb/(firebase-[a-z]+-compat\.js)"[^>]*></script>',lambda m:f'<script src="fb/{m.group(1)}"></script>',s); assert n==3
s,n=re.subn(r'(<script src="fb/firebase-app-compat\.js">)',('<script>window.HT_APPTEST=true</script>\n' if TEST else '')+r'<script src="nativ.js"></script>\n'+('<script src="probe.js"></script>\n' if TEST else '')+r'\1',s,count=1); assert n==1
s=re.sub(r'<link rel="(?:manifest|apple-touch-icon)"[^>]*>\n?','',s); s=re.sub(r'<meta name="apple-[^>]*>\n?','',s)
# Bilder für den App Store: das Beispiel-Konto der Testseite, nur mit der Startangabe ladenN
if TEST: assert s.count('\nfunction fbInit() {\n')==1; s=s.replace('\nfunction fbInit() {\n','\n'+''.join(open(Q+f,encoding='utf-8').read().strip()+'\n' for f in ('werkstatt/beispiel.js','ios-app/probe/laden.js'))+'function fbInit() {\n')
H=' '.join("'sha256-"+base64.b64encode(hashlib.sha256(x.encode()).digest()).decode()+"'" for x in re.findall(r'<script>(.*?)</script>',s,re.S))
G='https://firestore.googleapis.com https://identitytoolkit.googleapis.com https://securetoken.googleapis.com https://www.googleapis.com'
C=f"default-src 'none'; script-src 'self' 'wasm-unsafe-eval' {H}; style-src 'self' 'unsafe-inline'; img-src 'self' data: blob:; font-src 'self' data:; media-src 'self' data: blob: mediastream:; connect-src 'self' data: blob: {G} https://world.openfoodfacts.org https://tiles.openfreemap.org https://jarvis-sketch-ui.github.io https://*.workers.dev; worker-src 'self' blob:; base-uri 'none'; form-action 'none'"
s,n=re.subn(r'(<meta http-equiv="Content-Security-Policy" content=")[^"]*(">)',lambda m:m.group(1)+C+m.group(2),s,count=1); assert n==1
open(W+'index.html','w',encoding='utf-8').write(s)
# Probe: zeigt Leiste und Zahnrad mit Beispieldaten, solange index.html sie noch nicht selbst ruft. Kommt nie in die echte App
if TEST: open(W+'probe.js','w',encoding='utf-8').write('window.HT_PROBE_DATEN = '+json.dumps(json.load(open(Q+'werkstatt/tests/demo.json',encoding='utf-8')),ensure_ascii=False,separators=(',',':')).replace('</','<\\/')+';\nwindow.HT_PROBE_LOGO = '+json.dumps(open(A+'ios/App/App/Assets.xcassets/Start.imageset/start.svg',encoding='utf-8').read().strip()).replace('</','<\\/')+';\n'+open(A+'probe/probe.js',encoding='utf-8').read())
else: assert 'probe.js' not in s and 'HT_APPTEST=true' not in s and 'HT_BSP=function' not in s and 'ladenN' not in s and '/^laden' not in s and not os.path.exists(W+'probe.js')
for f in ('firebase-app-compat.js','firebase-auth-compat.js','firebase-firestore-compat.js'):
    t=open(A+'node_modules/firebase/'+f,encoding='utf-8').read(); open(W+'fb/'+f,'w',encoding='utf-8').write(re.sub(r'\n?//# sourceMappingURL=\S+\s*$','\n',t))
shutil.copy(A+'node_modules/@zxing/library/umd/index.min.js',W+'zxing/index.min.js')
shutil.copytree(Q+'karte',W+'karte'); [shutil.copy(Q+'icons/'+f,W+'icons/'+f) for f in os.listdir(Q+'icons') if re.fullmatch(r'icon-(manta|meer|sonne|mensch)-(180|192)\.png',f)] # Logo auf der Anmeldeseite und Auswahl in den Einstellungen
for o in ('recht','figur'): os.path.isdir(Q+o) and shutil.copytree(Q+o,W+o) # figur: die Person, die Übungen vormacht
# Programm der Bilderkennung liegt in der App, das große Modell (64 MB) wird erst bei der ersten Benutzung geladen
for f in ('arbeiter2.js','koerper.js','koerper.onnx','kopf-1.onnx','liste2.json','worte2.bin','ort-wasm-simd-threaded.mjs','ort-wasm-simd-threaded.wasm','ort.wasm.min.js','LIZENZ.txt'): shutil.copy(Q+'ki/'+f,W+'ki/'+f)
p=W+'ki/arbeiter2.js'; k=open(p,encoding='utf-8').read(); a="const url = new URL(name, self.location.href).href;"; assert k.count(a)==1
open(p,'w',encoding='utf-8').write(k.replace(a,f"const url = /^modell-/.test(name) ? '{WEB}ki/' + name : new URL(name, self.location.href).href;"))
V=re.search(r'APP_VER = (\d+)',s).group(1); g=sum(os.path.getsize(os.path.join(d,f)) for d,_,F in os.walk(W) for f in F)
# Im App Store steht VER (1.0, 1.1 …), Apples laufende Nummer ist APP_VER. So steigt sie mit jeder Fassung
N=re.search(r"VER = '(\d+\.\d+)'",s).group(1); p=A+'ios/App/App.xcodeproj/project.pbxproj'; k=open(p,encoding='utf-8').read()
k,n=re.subn(r'MARKETING_VERSION = [\d.]+;',f'MARKETING_VERSION = {N};',k); k,m=re.subn(r'CURRENT_PROJECT_VERSION = \d+;',f'CURRENT_PROJECT_VERSION = {V};',k); assert n>1 and m>1; open(p,'w',encoding='utf-8').write(k)
print('www fertig, Version',N,'intern',V,'Test' if TEST else 'echt',round(g/1e6,1),'MB')

if 'sync' in sys.argv:
    r=subprocess.run(['node',A+'node_modules/@capacitor/cli/bin/capacitor','sync','ios'],cwd=A,env=dict(os.environ,PATH=A+'node_modules/.bin:'+os.environ['PATH'])); sys.exit(r.returncode)
