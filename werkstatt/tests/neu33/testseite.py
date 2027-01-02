"""Die Testseite unter der echten Adresse: startet wie bei jemand Neuem, lässt Daten der echten Website in Ruhe, „von vorn“ löscht nur Eigenes.
Dazu: Logo, Rang und Zahnrad wandern gemeinsam, Knöpfe der Zustimmung stehen gerade, Abo-Bahn steht auf Pro und lässt sich weiterschalten."""
import os, sys, json, mimetypes; T = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [T]; os.chdir(T)
from playwright.sync_api import sync_playwright
W = os.path.dirname(os.path.dirname(T)); U = 'https://jarvis-sketch-ui.github.io/Heimtraining/'; schlecht = 0
def ok(n, b, x=''):
    global schlecht; print(('ok     ' if b else 'FEHLER ') + n, '' if b else x); schlecht += not b
def datei(r):
    q = r.request.url.split('?')[0].split('#')[0]
    if not q.startswith(U): return r.abort()
    f = os.path.join(W, q[len(U):]); f = os.path.join(f, 'index.html') if q.endswith('/') else f
    return r.fulfill(status=200, body=open(f, 'rb').read(), headers={'content-type': mimetypes.guess_type(f)[0] or 'text/plain'}) if os.path.isfile(f) else r.fulfill(status=404, body='')
ROH = "()=>{const f=document.createElement('iframe');document.documentElement.append(f);const L=f.contentWindow.localStorage,o={};for(let i=0;i<L.length;i++)o[L.key(i)]=L.getItem(L.key(i));f.remove();return o}"
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader']); c = b.new_context(viewport={'width': 390, 'height': 844}, service_workers='block', has_touch=True, color_scheme='dark'); c.route('**/*', datei); F = []
    pg = c.new_page(); pg.on('pageerror', lambda e: F.append(str(e)[:200])); pg.on('console', lambda m: F.append(m.text[:200]) if m.type == 'error' and 'Content Security' in m.text and 'cleardot' not in m.text else None)
    pg.goto(U + 'v.txt'); pg.evaluate("()=>{localStorage.setItem('ht-onb','1');localStorage.setItem('heimtraining-v1:guest','1');localStorage.setItem('heimtraining-v1',JSON.stringify({cfg:{u:5,prof:{age:25,h:176},plan:{0:[{id:'a',x:'pu',sets:3,target:20}]},set:{}},m:{}}));localStorage.setItem('echt-merker','bleibt');localStorage.setItem('mantaro-test-art','beispiel');localStorage.setItem('mantaro-test:ht-onb','1');localStorage.setItem('mantaro-test:heimtraining-v1:guest','1')}"); vor = pg.evaluate(ROH)
    pg.goto(U + 'test/'); pg.wait_for_timeout(3500); R = pg.evaluate(ROH)
    ok('Testseite: eigener Speicher an', pg.evaluate("window.HT_NEBEN") == 'mantaro-test3'); ok('abgemeldet, kein Beispiel-Konto', pg.evaluate("!window.HT_DEMO")); ok('Testseite beginnt mit der Tour, auch wenn sie vorher schon benutzt wurde', pg.evaluate("!!document.querySelector('#onb')&&document.querySelector('#onb').getClientRects().length>0"), pg.evaluate("document.body.innerText.slice(0,200)"))
    ok('echte Daten unberührt', all(R.get(k) == v for k, v in vor.items()), {k: R.get(k) for k in vor}); ok('alles Neue trägt den eigenen Anfang', all(k in vor or k.startswith('mantaro-test3:') for k in R), [k for k in R if k not in vor and not k.startswith('mantaro-test3:')])
    ok('Object.keys, length und key passen', pg.evaluate("()=>{localStorage.setItem('x1','1');const k=Object.keys(localStorage);const r=k.includes('x1')&&k.length===localStorage.length&&k.includes(localStorage.key(0))&&localStorage.x1==='1'&&!k.includes('echt-merker');localStorage.removeItem('x1');return r&&localStorage.getItem('x1')===null}"))
    for _ in range(3): pg.click('[data-a=onbVor]'); pg.wait_for_timeout(900)
    pg.wait_for_timeout(700); pg.evaluate("()=>{const r=document.querySelector('.efuss .row');if(r.children.length<2){const k=r.children[0].cloneNode(true);k.textContent='Nicht einverstanden?';r.children[0].textContent='Abmelden';r.append(k)}}"); r = pg.evaluate("()=>[...document.querySelectorAll('.efuss .row .btn')].map(e=>{const r=e.getBoundingClientRect();return [r.top,r.bottom]})"); ok('Zustimmung: beide Knöpfe auf gleicher Höhe', len(r) == 2 and r[0] == r[1], r); pg.screenshot(path=os.environ.get('BILD', '/tmp/zust.png'))
    # „von vorn“
    pg.evaluate("()=>{localStorage.setItem('ht-onb','1');localStorage.setItem('heimtraining-v1:guest','1');localStorage.setItem('heimtraining-seen','999');localStorage.setItem('heimtraining-v1',JSON.stringify({cfg:{u:5,ok:{v:9,t:1},prof:{age:25,h:176},ein:1,plan:{0:[{id:'a',x:'pu',sets:3,target:20}],1:[],2:[],3:[],4:[],5:[],6:[]},set:{}},m:{}}))}"); pg.reload(); pg.wait_for_timeout(3500)
    tu = lambda a, w=900, **d: (pg.evaluate("([a,d])=>{const b=document.createElement('button');b.dataset.a=a;Object.assign(b.dataset,d);document.querySelector('#page').append(b);b.click();b.remove()}", [a, d]), pg.wait_for_timeout(w))
    P = "()=>['.mlogo','.top>.row','#gear'].map(s=>Math.round(document.querySelector(s).getBoundingClientRect().top*10)/10)"
    tu('tab', t='stats'); a = pg.evaluate(P); pg.evaluate("document.querySelector('#scr').scrollTop=37"); pg.wait_for_timeout(80); z = pg.evaluate(P); ok('Logo, Rang und Zahnrad wandern genau zusammen', len({round(x - y, 1) for x, y in zip(a, z)}) == 1 and a[0] - z[0] > 20, (a, z)); ok('Zahnrad wird nicht mehr verzogen', pg.evaluate("()=>{const r=document.querySelector('#gear').getBoundingClientRect();return r.width===48&&r.height===48&&!document.querySelector('#gear').hasAttribute('data-glas')}"))
    pg.evaluate("document.querySelector('#scr').scrollTop=0"); pg.click('#gear button'); pg.wait_for_timeout(900); ok('Zahnrad öffnet das Schnellmenü', pg.evaluate("document.querySelector('#qm').getBoundingClientRect().height>200"), pg.evaluate("JSON.stringify(document.querySelector('#qm').getBoundingClientRect())")); pg.keyboard.press('Escape'); pg.wait_for_timeout(700)
    tu('aboOpen'); n = "()=>[...document.querySelectorAll('.adots button')].findIndex(b=>b.getAttribute('aria-current')==='true')"; m = pg.evaluate("()=>{const r=[...document.querySelectorAll('.aslot')].map(e=>e.getBoundingClientRect());return {b:r.map(x=>Math.round(x.width)),mitte:Math.round(r[1].left+r[1].width/2)}}")
    ok('Abo: Pro steht in der Mitte und ist am größten', pg.evaluate(n) == 1 and m['mitte'] == 195 and m['b'][1] > m['b'][0] and m['b'][1] > m['b'][2], m); pg.click('.adots button:nth-child(3)'); pg.wait_for_timeout(1000); ok('Abo: weiter zu Kostenlos', pg.evaluate(n) == 2, pg.evaluate(n))
    pg.evaluate("document.querySelector('.apos').children[2].querySelector('.aboi').click()"); pg.wait_for_timeout(700); ok('Aufklappen bleibt auf der Karte', pg.evaluate(n) == 2 and pg.evaluate("document.querySelector('.apos').children[2].querySelectorAll('.alle li').length>5"))
    ok('keine Seite läuft zur Seite hinaus', pg.evaluate("document.documentElement.scrollWidth<=innerWidth&&document.querySelector('#scr').scrollWidth<=innerWidth"))
    pg.once('dialog', lambda d: d.accept()); tu('vonVorn', 4000); R = pg.evaluate(ROH); ok('Von vorn: Tour ist wieder da, echte Daten bleiben', pg.evaluate("!!document.querySelector('#onb')") and all(R.get(k) == v for k, v in vor.items()))
    pg.goto(U); pg.wait_for_timeout(2500); ok('echte Website: kein eigener Speicher, Daten da', not pg.evaluate("window.HT_NEBEN") and json.loads(pg.evaluate("localStorage.getItem('heimtraining-v1')"))['cfg']['prof']['age'] == 25)
    ok('keine Fehler', not F, F[:4]); b.close()
print('Fehler:', schlecht); sys.exit(1 if schlecht else 0)
