"""Baut die Android-App aus der Website.

    python3 android-app/bauen.py test        nur die Web-Dateien, mit eigener Test-Datenbank wie /test/
    python3 android-app/bauen.py test apk    dazu Test-App zum Installieren (app-debug.apk)
    python3 android-app/bauen.py echt aab    Paket für den Play Store (braucht den Schlüssel, siehe docs/ANDROID.md)

Vorher einmal: cd android-app && npm ci. Für apk und aab muss ANDROID_HOME auf das Android-SDK zeigen."""
import re,subprocess,sys,hashlib,base64,shutil,os
A=os.path.dirname(os.path.abspath(__file__))+'/'; Q=os.path.dirname(A[:-1])+'/'; W=A+'www/'; TEST='echt' not in sys.argv
if not os.path.isdir(A+'node_modules'): sys.exit('Erst einmal: cd android-app && npm ci')
WEB='https://jarvis-sketch-ui.github.io/Heimtraining/'
shutil.rmtree(W,ignore_errors=True); os.makedirs(W+'fb'); os.makedirs(W+'ki'); os.makedirs(W+'zxing'); os.makedirs(W+'icons')
subprocess.run(['node_modules/.bin/esbuild',A+'nativ/src.js','--bundle','--minify','--format=iife','--target=chrome111','--charset=utf8','--outfile='+W+'nativ.js','--log-level=warning'],cwd=A,check=True,env=dict(os.environ,NODE_PATH=A+'node_modules'))
s=open(Q+'index.html',encoding='utf-8').read()
s,n=re.subn(r'<script src="https://www\.gstatic\.com/firebasejs/10\.12\.2/(firebase-[a-z]+-compat\.js)"[^>]*></script>',lambda m:f'<script src="fb/{m.group(1)}"></script>',s); assert n==3
s,n=re.subn(r'(<script src="fb/firebase-app-compat\.js">)',('<script>window.HT_APPTEST=true</script>\n' if TEST else '')+r'<script src="nativ.js"></script>\n\1',s,count=1); assert n==1
# Abstand zur Statusleiste: ältere WebViews kennen env() dort nicht, dann gilt der Wert von Android
s=re.sub(r'env\(safe-area-inset-(top|bottom|left|right)\s*(?:,\s*0px)?\)',lambda m:f'var(--safe-area-inset-{m.group(1)},env(safe-area-inset-{m.group(1)},0px))',s)
s=re.sub(r'<link rel="(?:manifest|apple-touch-icon)"[^>]*>\n?','',s); s=re.sub(r'<meta name="apple-[^>]*>\n?','',s)
H=' '.join("'sha256-"+base64.b64encode(hashlib.sha256(x.encode()).digest()).decode()+"'" for x in re.findall(r'<script>(.*?)</script>',s,re.S))
G='https://firestore.googleapis.com https://identitytoolkit.googleapis.com https://securetoken.googleapis.com https://www.googleapis.com'
C=f"default-src 'none'; script-src 'self' 'wasm-unsafe-eval' {H}; style-src 'self' 'unsafe-inline'; img-src 'self' data: blob:; font-src 'self' data:; media-src 'self' data: blob: mediastream:; connect-src 'self' data: blob: {G} https://world.openfoodfacts.org https://tiles.openfreemap.org https://jarvis-sketch-ui.github.io https://*.workers.dev; worker-src 'self' blob:; base-uri 'none'; form-action 'none'"
s,n=re.subn(r'(<meta http-equiv="Content-Security-Policy" content=")[^"]*(">)',lambda m:m.group(1)+C+m.group(2),s,count=1); assert n==1
open(W+'index.html','w',encoding='utf-8').write(s)
for f in ('firebase-app-compat.js','firebase-auth-compat.js','firebase-firestore-compat.js'):
    t=open(A+'node_modules/firebase/'+f,encoding='utf-8').read(); open(W+'fb/'+f,'w',encoding='utf-8').write(re.sub(r'\n?//# sourceMappingURL=\S+\s*$','\n',t))
shutil.copy(A+'node_modules/@zxing/library/umd/index.min.js',W+'zxing/index.min.js')
shutil.copytree(Q+'karte',W+'karte'); [shutil.copy(Q+'icons/'+f,W+'icons/'+f) for f in os.listdir(Q+'icons') if f.endswith('-192.png') or f=='icon-ringe-180.png'] # das zweite ist das Logo auf der Anmeldeseite
if os.path.isdir(Q+'recht'): shutil.copytree(Q+'recht',W+'recht')
# Programm der Bilderkennung liegt in der App, das große Modell (64 MB) wird erst bei der ersten Benutzung geladen
for f in ('arbeiter2.js','koerper.js','koerper.onnx','kopf-1.onnx','liste2.json','worte2.bin','ort-wasm-simd-threaded.mjs','ort-wasm-simd-threaded.wasm','ort.wasm.min.js','LIZENZ.txt'): shutil.copy(Q+'ki/'+f,W+'ki/'+f)
p=W+'ki/arbeiter2.js'; k=open(p,encoding='utf-8').read(); a="const url = new URL(name, self.location.href).href;"; assert k.count(a)==1
open(p,'w',encoding='utf-8').write(k.replace(a,f"const url = /^modell-/.test(name) ? '{WEB}ki/' + name : new URL(name, self.location.href).href;"))
V=re.search(r'APP_VER = (\d+)',s).group(1); g=sum(os.path.getsize(os.path.join(d,f)) for d,_,F in os.walk(W) for f in F)
print('www fertig, Version',V,'Test' if TEST else 'echt',round(g/1e6,1),'MB')

def lauf(*k,wo): r=subprocess.run(k,cwd=wo,env=UMG); r.returncode and sys.exit(r.returncode)
UMG=dict(os.environ,PATH=A+'node_modules/.bin:'+os.environ['PATH'])
if 'apk' in sys.argv or 'aab' in sys.argv or 'sync' in sys.argv:
    lauf('node',A+'node_modules/@capacitor/cli/bin/capacitor','sync','android',wo=A)
if 'apk' in sys.argv or 'aab' in sys.argv:
    if not os.environ.get('ANDROID_HOME'): sys.exit('ANDROID_HOME fehlt (Ordner mit dem Android-SDK, siehe docs/ANDROID.md)')
    ziel=['testDebugUnitTest','assembleDebug'] if 'apk' in sys.argv else ['bundleRelease']
    lauf('./gradlew','--no-daemon',*ziel,wo=A+'android'); print('fertig:',A+'android/app/build/outputs/')
