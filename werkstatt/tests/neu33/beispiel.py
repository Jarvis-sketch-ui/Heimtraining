"""Beispiel-Konto der Testseite (?beispiel): Pro, volle Daten, kein Netz, eigener Speicher, jede Seite ohne Fehler, wieder verlassen.  python3 neu33/beispiel.py [ordner für Bilder]"""
import os, sys, json, mimetypes; T = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(T)
from playwright.sync_api import sync_playwright
W = os.path.dirname(os.path.dirname(T)); U = 'https://jarvis-sketch-ui.github.io/Heimtraining/'; BILD = sys.argv[1] if len(sys.argv) > 1 else ''; schlecht = 0; NETZ = []
def ok(n, b, x=''):
    global schlecht; print(('ok     ' if b else 'FEHLER ') + n, '' if b else x, flush=True); schlecht += not b
def datei(r):
    q = r.request.url.split('?')[0].split('#')[0]
    if not q.startswith(U): NETZ.append(q[:120]); return r.abort()
    f = os.path.join(W, q[len(U):]); f = os.path.join(f, 'index.html') if q.endswith('/') else f
    return r.fulfill(status=200, body=open(f, 'rb').read(), headers={'content-type': mimetypes.guess_type(f)[0] or 'text/plain'}) if os.path.isfile(f) else r.fulfill(status=404, body='')
ROH = "()=>{const f=document.createElement('iframe');document.documentElement.append(f);const L=f.contentWindow.localStorage,o={};for(let i=0;i<L.length;i++)o[L.key(i)]=L.getItem(L.key(i));f.remove();return o}"
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader']); c = b.new_context(viewport={'width': 390, 'height': 844}, service_workers='block', has_touch=True, color_scheme='dark', timezone_id='Europe/Berlin', locale='de-DE'); c.route('**/*', datei); F = []
    pg = c.new_page(); pg.on('pageerror', lambda e: F.append(str(e)[:300])); pg.on('console', lambda m: F.append(m.text[:200]) if m.type == 'error' and 'Content Security' in m.text else None)
    pg.goto(U + 'v.txt'); pg.evaluate("()=>{localStorage.setItem('heimtraining-v1','echt');localStorage.setItem('mantaro-test2:heimtraining-v1','neu')}"); vor = pg.evaluate(ROH)
    bild = lambda n: BILD and pg.screenshot(path=f'{BILD}/{n}.png')
    tu = lambda a, w=700, **d: (pg.evaluate("([a,d])=>{const b=document.createElement('button');b.dataset.a=a;Object.assign(b.dataset,d);document.querySelector('#page').append(b);b.click();b.remove()}", [a, d]), pg.wait_for_timeout(w))
    text = lambda: pg.evaluate("document.querySelector('#page').innerText")
    pg.goto(U + 'test/?beispiel'); pg.wait_for_function("()=>HT_BSP.blick&&HT_BSP.blick().demo&&!document.querySelector('#start')", timeout=20000); pg.wait_for_timeout(1500)
    ok('Pro ist an, angemeldet, Adresse ist sauber', pg.evaluate("HT_BSP.blick().pro&&HT_BSP.blick().da&&location.search===''")); ok('keine Einrichtung, keine Einwilligung, keine Anmeldung davor', pg.evaluate("!document.querySelector('#onb,#einr,#zust,#tour')&&document.querySelector('#auth').hidden"))
    ok('8 Wochen Training', pg.evaluate("HT_BSP.blick().n") > 150); bild('heute')
    for t in ('coach', 'food', 'plan', 'stats', 'friends', 'more', 'uhr'):
        tu('tab', t=t); x = text(); ok(f'Seite {t}', len(x) > 80 and 'undefined' not in x and 'NaN' not in x and 'Freischalten' not in x and 'Melde dich an' not in x, x[:300]); bild(t)
        ok(f'  {t} nicht breiter als das Handy', pg.evaluate("document.querySelector('#scr').scrollWidth<=innerWidth"))
    tu('tab', t='uhr'); ok('Apple Health ist verbunden', not pg.evaluate("[...document.querySelectorAll('#page button')].some(b=>b.innerText.trim()==='Verbinden')"), text()[:300])
    tu('tab', t='friends'); ok('Freunde sind da', all(n in text() for n in ('Lena', 'Marco', 'Tom', 'Alex')), text()[:400]); tu('aboOpen', 1400); x = pg.evaluate("document.body.innerText"); ok('Abo-Seite zeigt Pro als deins', 'Pro' in x and pg.evaluate("!!document.querySelector('.tier-pro.cur')")); bild('abo')
    pg.goto(U + 'test/'); pg.wait_for_function("()=>HT_BSP.blick&&HT_BSP.blick().demo&&!document.querySelector('#start')", timeout=20000); pg.wait_for_timeout(2500); ok('bleibt beim nächsten Öffnen, auch die Freunde', pg.evaluate("HT_BSP.blick().pro&&HT_BSP.blick().fr===3&&HT_BSP.blick().n>150"))
    R = pg.evaluate(ROH); ok('anderer Speicher unberührt', all(R.get(k) == v for k, v in vor.items())); ok('nichts geht ins Netz', not NETZ, NETZ[:4]); ok('keine Fehler', not F, F[:4])
    tu('tab', t='more'); ok('Einstellungen: Knopf zum Verlassen', 'Beispiel-Konto verlassen' in text()); tu('bspTog', 3500); ok('verlassen: normale Testseite', pg.evaluate("window.HT_NEBEN==='mantaro-test2'&&!window.HT_DEMO")); pg.evaluate("window.HT_ART(1)"); pg.wait_for_timeout(3000); ok('und wieder zurück mit denselben Daten', pg.evaluate("window.HT_DEMO&&HT_BSP.blick().n>150"))
    pg.goto(U + 'test/?neu'); pg.wait_for_timeout(2500); ok('?neu beendet es auch', pg.evaluate("window.HT_NEBEN") == 'mantaro-test2'); pg.goto(U + '?beispiel'); pg.wait_for_timeout(1500); ok('echte Website kennt das nicht', pg.evaluate("!window.HT_DEMO&&!window.HT_ART&&!window.HT_BSP")); b.close()
print('Fehler:', schlecht); sys.exit(1 if schlecht else 0)
