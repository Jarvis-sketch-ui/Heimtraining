# v29: Uhr-Verbindung auf der Testseite mit nachgebautem Server, Export-Datei, Getränke
from pfad import sync_playwright
import json,datetime as D
U="http://localhost:8765/test/"
def text(t0):
    f=lambda d,h,m:(d.replace(hour=h,minute=m)).strftime('%d.%m.%Y, %H:%M'); y=t0-D.timedelta(days=1)
    return '\n'.join(['#schlaf','Kern','Tief','REM','Kern','|',f(y,22,40),f(t0,0,40),f(t0,1,40),f(t0,3,0),'|',f(t0,0,40),f(t0,1,40),f(t0,3,0),f(t0,6,50),'#hrv','58,2 ms','62,0 ms','|',f(t0,2,0),f(t0,5,0),'#puls','53 Schläge/min','|',f(t0,0,0),'#schritte','9.812 Schritte','|',f(y,0,0),'#minuten','(Wert)','47 min','|','(Startdatum)',f(y,0,0)])
with sync_playwright() as p:
    b=p.chromium.launch(args=["--use-angle=swiftshader","--enable-unsafe-swiftshader"]); ctx=b.new_context(viewport={"width":390,"height":844}); ctx.route("**/fb/firebase-*", lambda r: r.abort()); ctx.add_init_script(path="./fbmock.js")
    pg=ctx.new_page(); E=[]; pg.on("pageerror",lambda x:E.append(str(x)[:300]))
    pg.goto(U); pg.evaluate("localStorage.clear();localStorage.setItem('ht-onb','1');localStorage.setItem('heimtraining-seen','999');localStorage.setItem('__fbuser',JSON.stringify({uid:'u1',email:'a@b.de'}));localStorage.setItem('__fbadmin','1')"); pg.reload(); pg.wait_for_timeout(3500)
    ok=lambda n,x,i='':print(('ok   ' if x else 'FEHLER ')+n,i); k=lambda s: pg.evaluate("s=>{const e=document.querySelector(s);if(!e)throw new Error('fehlt '+s);e.click()}",s); st=lambda: pg.evaluate("JSON.parse(localStorage.getItem('__fbstore')||'{}')")
    k("#nav [data-t=coach]"); pg.wait_for_timeout(500); k("[data-a=ctab][data-k=koerper]"); pg.wait_for_timeout(300); k("[data-a=uhrAuf]"); pg.wait_for_timeout(500); ok('ohne Zustimmung kein Import',pg.locator('[data-a=uhrDatei]').count()==0 and pg.locator('[data-a=uhrOk]').count()==1); pg.screenshot(path='u1.png')
    k("[data-a=uhrOk]"); pg.wait_for_timeout(400); k("[data-a=uhrTok]"); pg.wait_for_timeout(600); w=[x for x in st() if x.startswith('test_watch/')]; ok('Zugang angelegt',len(w)==1 and st()[w[0]]['uid']=='u1' and len(w[0].split('/')[1])==40,w); tok=w[0].split('/')[1]; pg.screenshot(path='u2.png',full_page=False)
    pg.evaluate("document.querySelector('#scr').scrollTo(0,99999)"); pg.wait_for_timeout(400); pg.screenshot(path='u3.png')
    k("[data-k=us2]"); pg.wait_for_timeout(300); pg.evaluate("document.querySelector('a[data-a=uhrHol]').addEventListener('click',e=>e.preventDefault())"); href=pg.evaluate("document.querySelector('a[data-a=uhrHol]').href"); ok('Kurzbefehl-Link',href=='shortcuts://run-shortcut?name=Heimtraining%20Uhr',href); k("a[data-a=uhrHol]"); pg.wait_for_timeout(700)
    pg.evaluate("([p,t])=>firebase.firestore().collection('test_watch').doc(p).update({t})",[tok,text(D.datetime.now())]); pg.wait_for_timeout(1800); d=st(); hk=d.get('test_users/u1/docs/hk',{}); h=(hk.get('d')or{}).get(D.date.today().isoformat()); ok('Werte angekommen und gespeichert',h and h['sl']==8.17 and h['hv']==60.1 and h['rp']==53 and h['sb']==-80,h); ok('Schritte und Minuten von gestern',(hk['d'].get((D.date.today()-D.timedelta(days=1)).isoformat())or{})=={'st':9812,'tm':47},hk['d']); ok('Zwischenablage geleert',d[w[0]]['t']==''); pg.screenshot(path='u4.png'); print(pg.locator('.uok').first.inner_text() if pg.locator('.uok').count() else 'keine Meldung')
    pg.evaluate("([p,t])=>firebase.firestore().collection('test_watch').doc(p).update({t})",[tok,'#schlaf\n|\n|\n#hrv\n|']); pg.wait_for_timeout(700); print('leer:',pg.locator('.uerr').first.inner_text()); 
    k("#nav [data-t=today]"); pg.wait_for_timeout(500); pg.evaluate("()=>{if(!document.querySelector('[data-a=pTog][data-k=chk]'))document.querySelector('[data-a=pTog][data-k=mehr]').click()}"); pg.wait_for_timeout(300); k('[data-a=pTog][data-k=chk]'); pg.wait_for_timeout(400); tx=pg.locator('.chk').inner_text(); ok('Tagescheck zeigt Schlaf der Uhr','8,2 h' in tx and 'von der uhr' in tx.lower(),tx.replace('\n',' ')[:200])
    # zweites Gerät
    p2=ctx.new_page(); p2.goto(U); p2.wait_for_timeout(2500); l=p2.evaluate("(()=>{const k=Object.keys(localStorage).find(k=>k==='heimtraining-v1:u1');return JSON.parse(localStorage.getItem(k)).hk})()"); ok('zweites Gerät hat die Werte',D.date.today().isoformat() in l['d']); p2.close()
    # Export-Datei
    k("#nav [data-t=coach]"); pg.wait_for_timeout(300); k("[data-a=ctab][data-k=koerper]"); pg.wait_for_timeout(300); k("[data-a=uhrAuf]"); pg.wait_for_timeout(400)
    with pg.expect_file_chooser() as fc: pg.locator('[data-a=uhrDatei]').click()
    fc.value.set_files('klein.zip'); pg.wait_for_selector('.uok',timeout=60000); print(pg.locator('.uok').first.inner_text()); pg.wait_for_timeout(1500); hk=st()['test_users/u1/docs/hk']; ok('Export gespeichert',len(hk['d'])>=200-max(0,(D.date.today()-D.date(2026,12,25)).days) and len(hk['w'])>60,(len(hk['d']),len(hk['w']),len(json.dumps(hk)))); pg.screenshot(path='u5.png')
    k("[data-a=uhrWegFrag]"); pg.wait_for_timeout(400); k("[data-a=uhrWeg]"); pg.wait_for_timeout(1600); d=st(); ok('alles gelöscht',not d['test_users/u1/docs/hk']['d'] and w[0] not in d); ok('Konto-Daten bleiben','test_users/u1/docs/cfg' in d)
    # Getränke
    lies=lambda:pg.evaluate("(()=>{const k=Object.keys(localStorage).find(k=>k==='heimtraining-v1:u1');return JSON.parse(localStorage.getItem(k)).cfg})()"); t=D.date.today().isoformat(); wt=lambda:pg.evaluate("(()=>{const e=[...document.querySelectorAll('#view .big,#view .card')].map(x=>x.innerText).find(x=>/ml/.test(x));return e})()")
    k("#nav [data-t=food]"); pg.wait_for_timeout(500); k("[data-a=trinkAuf]"); pg.wait_for_timeout(500); pg.screenshot(path='u6.png'); pg.fill('#sheet input, .sheet input','300 ml Kakao'); pg.wait_for_timeout(700); pg.screenshot(path='u7.png'); print('Treffer:',pg.locator('.sheet').inner_text().replace('\n',' ')[:260])
    print('Fehler',E[:5]); b.close()
