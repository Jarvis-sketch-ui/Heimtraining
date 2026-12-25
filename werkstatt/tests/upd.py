# automatische Updates auf einer https-Seite mit echtem Service-Worker
from pfad import sync_playwright
import shutil,re,os
R='../../'; Z='/tmp/upd/Heimtraining/'; U='https://localhost:8443/Heimtraining/'
def stell(ver=None,vt=None):
    s=open(R+'index.html',encoding='utf-8').read(); w=open(R+'sw.js').read()
    if ver: s=s.replace('APP_VER = 29',f'APP_VER = {ver}'); w=w.replace('heimtraining-v30',f'heimtraining-v{ver+20}')
    open(Z+'index.html','w',encoding='utf-8').write(s); open(Z+'sw.js','w').write(w); open(Z+'v.txt','w').write(str(vt or ver or 29)+'\n')
for f in ('manifest.webmanifest','apple-touch-icon.png','icon-192.png','icon-512.png'): shutil.copy(R+f,Z+f)
ok=lambda n,x,i='':print(('ok   ' if x else 'FEHLER ')+n,i)
stell()
with sync_playwright() as p:
    b=p.chromium.launch(args=["--ignore-certificate-errors"]); c=b.new_context(viewport={"width":390,"height":844},ignore_https_errors=True); c.route("**/www.gstatic.com/**",lambda r:r.abort()); c.add_init_script("window.__fallback=1"); c.add_init_script(path="./fbmock.js"); pg=c.new_page(); E=[]; pg.on("pageerror",lambda x:E.append(str(x)[:200])); n=[0]; pg.on("load",lambda *_:n.__setitem__(0,n[0]+1))
    ver=lambda:pg.evaluate("document.querySelector('script:not([src]):last-of-type')&&+(document.documentElement.innerHTML.match(/APP_VER = (\\d+)/)||[])[1]"); sicht=lambda:pg.evaluate("document.dispatchEvent(new Event('visibilitychange'))"); cache=lambda:pg.evaluate("(async()=>{const o={};for(const k of await caches.keys()){const c=await caches.open(k);o[k]=(await c.keys()).map(r=>r.url.replace(/.*Heimtraining/,''))}return o})()")
    pg.goto(U); pg.evaluate("localStorage.clear();localStorage.setItem('ht-onb','1');localStorage.setItem('heimtraining-seen','999');localStorage.setItem('__fbuser',JSON.stringify({uid:'u1',email:'a@b.de'}))"); pg.reload(); pg.wait_for_timeout(6500); n[0]=0
    ok('Start ohne Fehler',not E,E); ok('Service-Worker aktiv',pg.evaluate("!!navigator.serviceWorker.controller")); ok('keine Schleife bei gleicher Version',n[0]==0 and ver()==29,(n,ver()))
    for i in range(3): sicht(); pg.wait_for_timeout(900)
    k=cache(); ok('Speicher wächst nicht',sum(len(v) for v in k.values())<=12,k); ok('Speicher ohne v.txt',not any('v.txt' in x for v in k.values() for x in v))
    # neue Version, aber ein Fenster ist offen
    stell(31); pg.evaluate("document.querySelector('#gear button').click()"); pg.wait_for_timeout(900); sicht(); pg.wait_for_timeout(2600); ok('offenes Schnellmenü wird nicht unterbrochen',n[0]==0 and pg.evaluate("!!document.querySelector('#qm.offen')"),n); pg.evaluate("document.querySelector('#gear button').click()"); pg.wait_for_timeout(700); pg.evaluate("document.querySelector('#qm.offen')&&Glas.schliessen('#qm')"); pg.wait_for_timeout(600)
    pg.evaluate("document.querySelector('#nav [data-t=food]').click()"); pg.wait_for_timeout(600); pg.evaluate("document.querySelector('[data-a=trinkAuf]').click()"); pg.wait_for_timeout(700); sicht(); pg.wait_for_timeout(2600); ok('offenes Fenster wird nicht unterbrochen',n[0]==0 and 'sheet-open' in pg.evaluate("document.body.className"),n)
    pg.evaluate("document.querySelector('#sheetwrap').click()"); pg.wait_for_timeout(700); pg.evaluate("document.activeElement&&document.activeElement.blur()"); print('   zu:',pg.evaluate("document.body.className")); sicht(); pg.wait_for_timeout(5500); ok('danach lädt die neue Version von selbst',ver()==31 and n[0]==1,(ver(),n)); k=cache(); ok('alter Speicher weg',list(k)==['heimtraining-v51'],list(k))
    # Server meldet 32, liefert aber noch 31
    stell(31,32); n[0]=0; sicht(); pg.wait_for_timeout(4500); sicht(); pg.wait_for_timeout(5500); ok('höchstens ein Versuch, keine Schleife',n[0]==1 and ver()==31,(n,ver()))
    # offline
    c.set_offline(True); pg.reload(); pg.wait_for_timeout(2500); ok('läuft ohne Netz',pg.evaluate("document.querySelector('#view').innerText.length")>200); c.set_offline(False)
    print('Fehler',E[:5]); b.close()
