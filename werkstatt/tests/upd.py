# automatische Updates auf einer https-Seite mit echtem Service-Worker
from pfad import sync_playwright
import shutil,re,os,ssl,subprocess,threading,http.server,functools
R='../../'; V=int(re.search(r'APP_VER = (\d+)',open(R+'index.html',encoding='utf-8').read())[1]); Z='/tmp/upd/Heimtraining/'; U='https://localhost:8443/Heimtraining/'
def stell(ver=None,vt=None):
    s=open(R+'index.html',encoding='utf-8').read(); w=open(R+'sw.js').read()
    s=re.sub(r'<meta http-equiv="Content-Security-Policy"[^>]*>','',s)   # geänderte Nummer passt nicht zur Prüfsumme, sonst bliebe die Seite leer (csp.py prüft sie)
    if ver: s=s.replace(f'APP_VER = {V}',f'APP_VER = {ver}'); w=w.replace(f'heimtraining-v{V}',f'heimtraining-v{ver+20}')
    open(Z+'index.html','w',encoding='utf-8').write(s); open(Z+'sw.js','w').write(w); open(Z+'v.txt','w').write(str(vt or ver or V)+'\n')
os.makedirs(Z,exist_ok=True)
# eigener https-Server mit selbst gemachtem Zertifikat, nur auf diesem Rechner
subprocess.run(['openssl','req','-x509','-newkey','rsa:2048','-nodes','-days','2','-subj','/CN=localhost','-keyout','/tmp/upd/k.pem','-out','/tmp/upd/c.pem'],check=True,capture_output=True)
class Still(http.server.SimpleHTTPRequestHandler):
    def log_message(*a): pass
SRV=http.server.ThreadingHTTPServer(('127.0.0.1',8443),functools.partial(Still,directory='/tmp/upd')); K=ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER); K.load_cert_chain('/tmp/upd/c.pem','/tmp/upd/k.pem'); SRV.socket=K.wrap_socket(SRV.socket,server_side=True); threading.Thread(target=SRV.serve_forever,daemon=True).start()
for f in ('manifest.webmanifest','apple-touch-icon.png','icon-192.png','icon-512.png'): shutil.copy(R+f,Z+f)
shutil.copytree(R+'fb',Z+'fb',dirs_exist_ok=True); FBN=[f'/fb/firebase-{n}-compat.js' for n in ('app','auth','firestore')] # Datenbank-Programm liegt seit Version 34 auf dem eigenen Server
ok=lambda n,x,i='':print(('ok   ' if x else 'FEHLER ')+n,i)
stell()
with sync_playwright() as p:
    b=p.chromium.launch(args=["--ignore-certificate-errors"]); c=b.new_context(viewport={"width":390,"height":844},ignore_https_errors=True); c.route("**/fb/firebase-*",lambda r:r.abort()); c.add_init_script("window.__fallback=1"); c.add_init_script(path="./fbmock.js"); pg=c.new_page(); E=[]; pg.on("pageerror",lambda x:E.append(str(x)[:200])); n=[0]; pg.on("load",lambda *_:n.__setitem__(0,n[0]+1))
    ver=lambda:pg.evaluate("document.querySelector('script:not([src]):last-of-type')&&+(document.documentElement.innerHTML.match(/APP_VER = (\\d+)/)||[])[1]"); sicht=lambda:pg.evaluate("document.dispatchEvent(new Event('visibilitychange'))"); cache=lambda:pg.evaluate("(async()=>{const o={};for(const k of await caches.keys()){const c=await caches.open(k);o[k]=(await c.keys()).map(r=>r.url.replace(/.*Heimtraining/,''))}return o})()")
    pg.goto(U); pg.evaluate("localStorage.clear();localStorage.setItem('ht-onb','1');localStorage.setItem('heimtraining-seen','999');localStorage.setItem('__fbuser',JSON.stringify({uid:'u1',email:'a@b.de'}))"); pg.reload(); pg.wait_for_timeout(6500); n[0]=0
    ok('Start ohne Fehler',not E,E); ok('Service-Worker aktiv',pg.evaluate("!!navigator.serviceWorker.controller")); ok('keine Schleife bei gleicher Version',n[0]==0 and ver()==V,(n,ver()))
    for i in range(3): sicht(); pg.wait_for_timeout(900)
    k=cache(); ok('Speicher wächst nicht',sum(len(v) for v in k.values())<=15,k); ok('Speicher ohne v.txt',not any('v.txt' in x for v in k.values() for x in v))
    # neue Version, aber ein Fenster ist offen
    stell(V+2); pg.evaluate("document.querySelector('#gear button').click()"); pg.wait_for_timeout(900); sicht(); pg.wait_for_timeout(2600); ok('offenes Schnellmenü wird nicht unterbrochen',n[0]==0 and pg.evaluate("!!document.querySelector('#qm.offen')"),n); pg.evaluate("document.querySelector('#gear button').click()"); pg.wait_for_timeout(700); pg.evaluate("document.querySelector('#qm.offen')&&Glas.schliessen('#qm')"); pg.wait_for_timeout(600)
    pg.evaluate("document.querySelector('#nav [data-t=food]').click()"); pg.wait_for_timeout(600); pg.evaluate("document.querySelector('[data-a=trinkAuf]').click()"); pg.wait_for_timeout(700); sicht(); pg.wait_for_timeout(2600); ok('offenes Fenster wird nicht unterbrochen',n[0]==0 and 'sheet-open' in pg.evaluate("document.body.className"),n)
    pg.evaluate("document.querySelector('#sheetwrap').click()"); pg.wait_for_timeout(700); pg.evaluate("document.activeElement&&document.activeElement.blur()"); print('   zu:',pg.evaluate("document.body.className")); sicht(); pg.wait_for_timeout(5500); ok('danach lädt die neue Version von selbst',ver()==V+2 and n[0]==1,(ver(),n)); k=cache(); ok('alter Speicher weg',sorted(k)==[f'heimtraining-v{V+22}','ht-fb-1'],k)
    # Server meldet 32, liefert aber noch 31
    stell(V+2,V+3); n[0]=0; sicht(); pg.wait_for_timeout(4500); sicht(); pg.wait_for_timeout(5500); ok('höchstens ein Versuch, keine Schleife',n[0]==1 and ver()==V+2,(n,ver()))
    # offline
    c.set_offline(True); pg.reload(); pg.wait_for_timeout(5000); x=pg.evaluate("document.body.innerText"); ok('läuft ohne Netz',pg.evaluate("document.querySelector('#view').innerText.length")>200,x[:300]); c.set_offline(False)
    # Mit dem echten Datenbank-Programm: erster Besuch, danach ohne Netz. Nichts davon kommt von Google
    stell(); c.close(); c=b.new_context(viewport={"width":390,"height":844},ignore_https_errors=True); pg=c.new_page(); E2=[]; fremd=[]; pg.on("pageerror",lambda x:E2.append(str(x)[:200])); pg.on("request",lambda r:fremd.append(r.url) if not r.url.startswith(('https://localhost','data:','blob:')) else None)
    pg.goto(U); pg.evaluate("localStorage.setItem('ht-onb','1');localStorage.setItem('heimtraining-seen','999')"); pg.reload(); pg.wait_for_timeout(3500); k=cache(); ok('Datenbank-Programm liegt für den Start ohne Netz bereit',sorted(k.get('ht-fb-1',[]))==FBN,k); ok('Echtes Programm: geladen, nichts von fremden Servern',pg.evaluate("!!(window.firebase&&firebase.auth&&firebase.firestore)") and not fremd and not E2,(fremd[:3],E2)); c.set_offline(True); pg.reload(); pg.wait_for_timeout(3000)
    c.set_offline(False); stell(V+2); pg.reload(); pg.wait_for_timeout(3000); k=cache(); ok('... bleibt nach einem Update im Speicher',sorted(k)==[f'heimtraining-v{V+22}','ht-fb-1'] and sorted(k['ht-fb-1'])==FBN,k); c.set_offline(True); pg.reload(); pg.wait_for_timeout(2500)
    ok('... und startet auch ohne Netz',pg.evaluate("!!(window.firebase&&firebase.auth&&firebase.firestore)") and pg.evaluate("document.body.innerText.length")>80 and not E2,(pg.evaluate("document.body.innerText.slice(0,200)"),E2)); c.set_offline(False)
    print('Fehler',E[:5]); b.close()
