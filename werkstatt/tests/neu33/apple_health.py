"""Apple Health wie in der iPhone-App, nachgespielt auf der Testseite: Frage beim Einrichten, Werte kommen von selbst, trennen löscht.
Dazu: ohne Einwilligung keine Frage, unter 16 kein Weiter, auf der echten Website gibt es den Schritt nicht, sichtbare Version ist 1.0."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); from geb import geb
import os, sys, json, mimetypes; T = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [T]; os.chdir(T)
from playwright.sync_api import sync_playwright # nicht aus pfad: das stimmt von selbst zu und überspringt die Einrichtung
W = os.path.dirname(os.path.dirname(T)); U = 'https://jarvis-sketch-ui.github.io/Heimtraining/'; schlecht = 0; ZEIT = 0
def ok(n, b, x=''):
    global schlecht; print(('ok     ' if b else 'FEHLER ') + n, '' if b else x); schlecht += not b
def datei(r):
    q = r.request.url.split('?')[0].split('#')[0]
    if not q.startswith(U): return r.abort()
    f = os.path.join(W, q[len(U):]); f = os.path.join(f, 'index.html') if q.endswith('/') else f
    return r.fulfill(status=200, body=open(f, 'rb').read(), headers={'content-type': mimetypes.guess_type(f)[0] or 'text/plain'}) if os.path.isfile(f) else r.fulfill(status=404, body='')
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader']); F = []
    def neu(ordner='test/'):
        c = b.new_context(viewport={'width': 390, 'height': 844}, service_workers='block', has_touch=True, color_scheme='dark'); c.route('**/*', datei); g = c.new_page(); g.on('pageerror', lambda e: F.append(str(e)[:200])); g.goto(U + 'v.txt'); g.goto(U + ordner); g.wait_for_timeout(2600); return c, g
    da = lambda g, s: g.evaluate('s=>[...document.querySelectorAll(s)].filter(e=>!e.closest(".out")).length', s)
    def kl(g, s, w=450): g.evaluate("s=>{const e=document.querySelector(s);if(!e)throw new Error('fehlt '+s);e.click()}", s); g.wait_for_timeout(w)
    def bis_tage(g, alter='25', ges=True, halt=False):
        g.wait_for_selector('#onb [data-a=onbVor]', timeout=15000)
        global ZEIT
        while da(g, '#onb [data-a=onbVor]'): n = g.evaluate("document.querySelector('#onb [data-a=onbVor]').textContent.trim()"); kl(g, '#onb [data-a=onbVor]', 30 if n != 'Weiter' else 750)
        ZEIT = da(g, '#zust'); g.wait_for_timeout(500)
        kl(g, '#zust [data-k=b]', 120); ges and kl(g, '#zust [data-k=a]', 120); kl(g, '[data-a=zuOk]', 700); kl(g, '#einr [data-k=goal]', 700); kl(g, '#einr [data-k=fok]', 700); geb(g, alter); kl(g, '#einr [data-a=einNext]', 600)
        if halt: return
        kl(g, "#einr [data-k=pu][data-v='10']", 700); kl(g, '#einr [data-a=einNext]')
    H = "()=>document.querySelector('#einr h1')?document.querySelector('#einr h1').textContent:''"; ST = "()=>JSON.parse(localStorage.getItem('heimtraining-v1')||'{}')" 
    tu = lambda g, a, w=700, **d: (g.evaluate("([a,d])=>{const b=document.createElement('button');b.dataset.a=a;Object.assign(b.dataset,d);document.querySelector('#page').append(b);b.click();b.remove()}", [a, d]), g.wait_for_timeout(w))
    c, g = neu(); bis_tage(g); ok('die Einwilligung steht nach den Folien sofort da', ZEIT == 1); ok('sieben Schritte mit Apple Health', g.evaluate("document.querySelector('.ebar').getAttribute('aria-valuemax')") == '7'); kl(g, '#einr [data-a=einNext]'); ok('Frage nach Apple Health vor dem Plan', 'Apple Health' in g.evaluate(H), g.evaluate(H)); ok('kein Knopf zum Umgehen, erst das Fenster des iPhones', not da(g, '.eskip'))
    kl(g, '#einr [data-a=einNext]'); ok('das Fenster fragt', da(g, '#hprobe') == 1); kl(g, '#einr [data-a=einNext]', 200); ok('zweimal tippen öffnet kein zweites', da(g, '#hprobe') == 1); kl(g, '#hprobe .primary', 900); ok('danach entsteht der Plan', da(g, '.ebau') == 1); s = g.evaluate(ST)
    ok('verbunden, Schlafwerte sind da (alles ist frei)', bool(s['cfg'].get('uhr')) and len((s.get('hk') or {}).get('d') or {}) > 3, s.get('hk')); kl(g, '.ebau', 1200); kl(g, '[data-a=einOk]', 900); da(g, '[data-a=aboNein]') and kl(g, '[data-a=aboNein]', 1500); g.evaluate("document.querySelectorAll('#tour').forEach(e=>e.remove())")
    tu(g, 'tab', t='more'); t = g.inner_text('#view'); ok('Einstellungen: Apple Health verbunden, Version 1.0', 'Apple Health' in t and 'Version 1.0' in t and 'Version 36' not in t, t[:400]); tu(g, 'uhrAuf'); t = g.inner_text('#view'); ok('Seite zeigt „Verbunden“ und aktualisiert von selbst', 'Verbunden' in t and 'aktualisiert' in t, t[:300]); ok('keine Knöpfe zum Holen, kein Kurzbefehl', not da(g, '[data-a=uhrHol],[data-a=hcHol],[data-a=uhrDatei],[data-a=uhrTok]') and 'Kurzbefehl' not in t)
    # mit Pro (Testmodus): Werte kommen nach 10 Minuten von selbst
    g.evaluate("()=>localStorage.setItem('ht-nat-hc',JSON.stringify(Object.assign(JSON.parse(localStorage.getItem('ht-nat-hc')),{t:Date.now()-7e5})))"); alt = g.evaluate("JSON.parse(localStorage.getItem('ht-nat-hc')).t"); g.evaluate("document.dispatchEvent(new Event('visibilitychange'))"); g.wait_for_timeout(700); ok('beim Zurückkommen holt die App neue Werte', g.evaluate("JSON.parse(localStorage.getItem('ht-nat-hc')).t") > alt); neuer = g.evaluate("JSON.parse(localStorage.getItem('ht-nat-hc')).t"); g.evaluate("document.dispatchEvent(new Event('visibilitychange'))"); g.wait_for_timeout(400); ok('aber höchstens alle 10 Minuten', g.evaluate("JSON.parse(localStorage.getItem('ht-nat-hc')).t") == neuer)
    kl(g, '[data-a=uhrWegFrag]', 700); t = g.inner_text('#sheet'); ok('Trennen nennt Apple Health, nicht Health Connect', 'Apple Health' in t and 'Connect' not in t, t[:200]); kl(g, '#sheet .danger', 900); s = g.evaluate(ST); ok('Trennen: Verbindung weg', not s['cfg'].get('uhr') and not g.evaluate("JSON.parse(localStorage.getItem('ht-nat-hc')).an"), s['cfg'].get('uhr')); ok('Verbinden geht in den Einstellungen wieder', da(g, '[data-a=hcVerb]') == 1); kl(g, '[data-a=hcVerb]'); kl(g, '#hprobe .btn:last-child', 700); ok('Nein: bleibt getrennt oder nur, was schon erlaubt war', da(g, '#hprobe') == 0); c.close()
    c, g = neu(); bis_tage(g); kl(g, '#einr [data-a=einNext]'); kl(g, '#einr [data-a=einNext]'); kl(g, '#hprobe .btn:last-child', 900); ok('Nein im Fenster: der Plan kommt trotzdem', da(g, '.ebau') == 1 and not g.evaluate("(JSON.parse(localStorage.getItem('ht-nat-hc'))||{}).an")); c.close()
    c, g = neu(); bis_tage(g, '15', halt=True); ok('unter 16 geht es nicht weiter', 'ab 16' in g.evaluate("document.querySelector('#einr').innerText") and not da(g, '#einr [data-k=pu]'), g.evaluate("document.querySelector('#einr').innerText")); c.close()
    c, g = neu(); bis_tage(g, ges=False); ok('ohne Einwilligung keine Frage', g.evaluate("document.querySelector('.ebar').getAttribute('aria-valuemax')") == '6'); c.close()
    c, g = neu(''); bis_tage(g); ok('echte Website: kein Apple Health beim Einrichten', g.evaluate("document.querySelector('.ebar').getAttribute('aria-valuemax')") == '6' and not g.evaluate('window.HT_NEBEN')); c.close()
    ok('keine Fehler', not F, F[:4]); b.close()
print('Fehler:', schlecht); sys.exit(1 if schlecht else 0)
