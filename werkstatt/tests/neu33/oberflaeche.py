# v33: Aussehen und Bedienung. Farbige Balken, Knopfgrößen, schmaler Bildschirm (320), große Schrift (200 %), Texte.  HT_PLUS=... python3 oberflaeche.py
import os, sys; T = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [T, os.path.join(T, 'sim')]
from basis import *
schlecht = 0
def ok(n, b, x=''):
    global schlecht; print(('ok     ' if b else 'FEHLER ') + n, '' if b else x, flush=True); schlecht += not b
D0 = json.load(open('demo.json')); C0 = dict(D0['cfg'], ok={'v': 9, 't': 1}); C0['set'] = dict(C0.get('set') or {}, start=1)
ST = {'test_users/u1/docs/cfg': C0, **{'test_users/u1/docs/m-' + k: {'u': v['u'], 'e': v['e'], 'del': v['del']} for k, v in D0['m'].items()}}
# Text, der über den Rand von Knopf, Karte oder Bild hinausgeht
RAUS = """()=>{const o=[],w=document.createTreeWalker(document.querySelector('#sheet').getClientRects().length?document.querySelector('#sheet'):document.querySelector('#view'),4);while(w.nextNode()){const n=w.currentNode,e=n.parentElement;if(!n.data.trim()||!e.getClientRects().length||e.closest('svg,.odo,.icpick'))continue;
const g=document.createRange();g.selectNodeContents(n);for(const r of g.getClientRects()){if(r.width<2)continue;let raus=r.right>innerWidth+1||r.left<-1;for(let p=e;p&&p!==document.body;p=p.parentElement){const c=getComputedStyle(p),b=p.getBoundingClientRect();if(/auto|scroll/.test(c.overflowX)&&p.scrollWidth>p.clientWidth+1){raus=0;break}if(/hidden|clip/.test(c.overflowX)&&(r.right>b.right+1.5||r.left<b.left-1.5)){raus=1;break}}if(raus)o.push(n.data.trim().slice(0,40))}}return [...new Set(o)]}"""
KLEIN = """()=>[...document.querySelectorAll('#view .btn,#view .seg button,#view .chips button,#view .mini button,#view .icon,#view .dots button,#view button.ex-name,#dim')].filter(e=>e.getClientRects().length&&e.offsetHeight<44).map(e=>(e.dataset.a||e.id)+' '+e.offsetHeight)"""
def gross(ctx, k):
    # wie die große Schrift in Android: jede Schrift mal k, alle anderen Maße bleiben
    f = lambda m: m[1] + '%gpx' % (float(m[2]) * k)
    def h(r):
        x = r.fetch(); b = x.text(); b = re.sub(r'(font-size:\s*(?:calc\()?)([0-9.]+)px', f, b); r.fulfill(response=x, body=re.sub(r'(font:\s*[^;"}]*?)([0-9.]+)px', f, b))
    ctx.route(re.compile(r'/test/$'), h)
def neu(p, w, h, k=1):
    u = Nutzer(p, 'o', '2026-12-23', w=w, h=h, store=json.loads(json.dumps(ST)), csp=k == 1); k != 1 and gross(u.ctx, k); u.heute('2026-12-23'); return u
def tu(u, a, w=450, **d): u.ev("([a,d])=>{const b=document.createElement('button');b.dataset.a=a;Object.assign(b.dataset,d);document.querySelector('#page').append(b);b.click();b.remove()}", [a, d]); u.pg.wait_for_timeout(w)
with sync_playwright() as p:
    u = neu(p, 390, 844); k = u.ev(KLEIN)
    for t in ('plan', 'more', 'food'): tu(u, 'tab', t=t); u.ev('()=>__auf()'); u.pg.wait_for_timeout(200); k += u.ev(KLEIN)
    ok('Knöpfe sind mindestens 44 Pixel hoch', not k, k[:8]); tu(u, 'tab', t='stats')
    f = u.ev("()=>[...document.querySelectorAll('#barg stop')].map(e=>getComputedStyle(e).stopColor)"); ok('Balken im Verlauf haben die Akzentfarbe, ohne Verlauf', len(f) == 1 and 'rgb(0, 0, 0)' not in f, f)
    u.ev('()=>__auf()'); u.pg.wait_for_timeout(300); g = u.ev("()=>[...document.querySelectorAll('.falt [aria-expanded=true]')].length"); ok('Statistik: alle Bereiche lassen sich aufklappen', g >= 6, g)
    ok('Kein Pfeil nach oben bei 0 %', '+0 %' not in u.text('#page')); tu(u, 'planNew'); ok('Einzahl und Mehrzahl beim Abo-Hinweis', 'Mehrere Pläne gehören' in u.text('#toast'), u.text('#toast')); tu(u, 'calQ'); ok('Quellen: der Knopf heißt Schließen', 'Schließen' in u.text('#sheet'), u.text('#sheet')[-40:]); tu(u, 'close')
    tu(u, 'profile'); r = [u.ev("()=>document.querySelector('#sheet').contains(document.activeElement)")]
    for _ in range(9): u.pg.keyboard.press('Tab'); r.append(u.ev("()=>{const e=document.activeElement;return e.id!=='sheet'&&document.querySelector('#sheet').contains(e)}"))
    ok('Tastatur bleibt im offenen Fenster', all(r), r); ok('Profil behauptet nicht, die Angaben lägen nur in der App', 'nur in deiner App' not in u.text('#sheet')); tu(u, 'close'); tu(u, 'tab', t='coach'); u.k('[data-a=ctab][data-k=koerper]'); ok('Leichte Woche statt Deload', 'Deload' not in u.text('#page') and 'Leichte Woche' in u.text('#page')); u.zu()
    for w, h, z in ((320, 568, 1), (390, 844, 2)):
        u = neu(p, w, h, z); n = f'{w} Pixel, Schrift {z * 100} %: '; L = []
        for t in ('today', 'plan', 'cal', 'stats', 'more'): tu(u, 'tab', t=t); u.ev('()=>__auf()'); u.pg.wait_for_timeout(200); L += [t + ': ' + x for x in u.ev(RAUS)]
        ok(n + 'kein Text ist abgeschnitten', not L, L[:8]); tu(u, 'logFree', 700); r = u.ev("()=>{const s=document.querySelector('#sheet').getBoundingClientRect(),b=[...document.querySelectorAll('#sheet .stepper button')].map(e=>e.getBoundingClientRect());return {c:document.querySelector('#sheet .chips').offsetHeight,b:b.every(x=>x.left>=s.left+8&&x.right<=s.right-8)}}")
        ok(n + 'Übung wählen ist sichtbar, Plus und Minus sind ganz im Fenster', r['c'] >= 44 and r['b'], r); L = u.ev(RAUS); ok(n + 'Satz eintragen passt', not L, L); tu(u, 'close'); u.heute('2026-12-24'); tu(u, 'woStart', 800)
        for _ in range(12):
            if u.da('#wo .effort'): break
            u.k('#wo [data-a=woSkip]', 250, False)
        r = u.ev("()=>{const q=s=>document.querySelector('#wo '+s).getBoundingClientRect(),b=q('.wo-bot'),t=q('.wo-bar'),h=q('h1'),p=q('[data-a=woStep][data-d=\"1\"]'),m=q('[data-a=woStep][data-d=\"-1\"]');return {name:h.top>=t.bottom,plus:p.bottom<=b.top&&p.right<=innerWidth,reihe:Math.abs(p.top-m.top)<2,knopf:b.bottom<=innerHeight}}")
        ok(n + 'Training: Name frei, Plus und Minus nebeneinander und sichtbar', all(r.values()), r); tu(u, 'woClose'); tu(u, 'delAccAsk'); u.pg.fill('#del-pw', 'richtig1'); u.k('#sheet [data-a=delAccDo]', 900)
        r = u.ev("()=>{const t=document.querySelector('#toast'),a=document.querySelector('#auth');a.scrollTop=0;const l=a.querySelector('.authbox').getBoundingClientRect();return {text:t.textContent,vorn:+getComputedStyle(t).zIndex>+getComputedStyle(a).zIndex,oben:l.top>=0,da:!a.hidden}}")
        ok(n + 'nach dem Löschen: Meldung liegt vor der Anmeldung, Anmeldung ist bis oben erreichbar', 'gelöscht' in r['text'] and r['vorn'] and r['oben'] and r['da'], r); ok(n + 'keine Programmfehler', not u.ev("window.__fehler.splice(0)")); u.zu()
    # Zahnrad trifft beim Scrollen nie auf Punkt und Rang. Freunde bei großer Schrift: Namen lesbar, Code ganz da, „⋯“ bleibt rund
    STF = json.loads(json.dumps(ST)); c = STF['test_users/u1/docs/cfg']; c['soc'] = {'on': 1, 'name': 'Max', 'code': 'MWMWMW'}; c['fr'] = [{'uid': 'u2', 'name': 'Eva', 'code': 'EVAEVA'}]
    STF['test_pub/u2'] = {'name': 'Eva', 'code': 'EVAEVA', 'wk': '2026-12-21', 'pts': 2150, 'lvl': 6, 'streak': 5, 'rank': 'Silber I', 'u': 1}; STF['test_zugang/u1/von/u2'] = {'code': 'MWMWMW', 'name': 'Eva', 'at': 5}
    for w, h, z in ((390, 844, 1), (320, 568, 1), (320, 568, 1.5)):
        u = Nutzer(p, 'o', '2026-12-23', w=w, h=h, store=json.loads(json.dumps(STF)), csp=z == 1); z != 1 and gross(u.ctx, z); u.heute('2026-12-23'); n = f'{w} Pixel, Schrift {z * 100:g} %: '; tu(u, 'tab', t='friends', w=1200)
        r = [u.ev("y=>{document.querySelector('#scr').scrollTop=y;const g=document.querySelector('#gear').getBoundingClientRect();return [...document.querySelectorAll('#top .sdot,#top .rankbtn')].filter(e=>{const r=e.getBoundingClientRect();return r.right>g.left||r.left<0}).length}", y) for y in (0, 20, 40, 60, 100)]
        ok(n + 'Zahnrad liegt nie auf Punkt oder Rang', u.da('#top .rankbtn') == 1 and not any(r), r)
        r = u.ev("()=>{const b=[...document.querySelectorAll('.bmehr')].map(e=>Math.round(e.getBoundingClientRect().width)),n=[...document.querySelectorAll('.brow span b')].find(e=>e.textContent=='Eva').getBoundingClientRect(),c=document.querySelector('.frcode'),g=document.createRange();g.selectNodeContents(c);return {mehr:b.length&&b.every(x=>x==44),name:n.width>60,code:g.getBoundingClientRect().right<=c.getBoundingClientRect().right+8,feld:document.querySelector('#fr-code').getBoundingClientRect().width>120}}")
        ok(n + 'Freunde: Name, Code, Feld und „⋯“ haben Platz', all(r.values()), r); u.zu()
    # Leiste unten: Die Schrift malt das Glas, tippen kann man auf die Knöpfe darunter. Beides muss auch nach dem Ein- und Ausblenden von Bereichen übereinander liegen
    u = Nutzer(p, 'o', '2026-12-23', store={'test_users/u1/docs/cfg': {'u': 5, 'ex': [], 'plan': {str(i): [] for i in range(7)}, 'b2': 1, 'set': {'start': 1, 'theme': 'dark'}}}); u.heute('2026-12-23'); u.warte('#nav [data-t=food]'); u.pg.wait_for_timeout(1500)
    def leiste():
        # Spalten mit heller Schrift oder hellem Bild in der Höhe der Symbole, zusammengefasst zu Gruppen, gegen die Mitten der Knöpfe
        import io; r = u.ev("()=>[...document.querySelectorAll('#nav button')].filter(b=>b.getClientRects().length).map(b=>{const q=b.getBoundingClientRect();return [q.left+q.width/2,q.top,q.height]})"); y = r[0][1]
        im = Image.open(io.BytesIO(u.pg.screenshot(clip={'x': 0, 'y': y, 'width': 390, 'height': r[0][2]}))).convert('L'); sp = [x for x in range(25, 365) if max(im.getpixel((x, j)) for j in range(8, 30)) > 135]; G = []
        for x in sp:
            if G and x - G[-1][1] < 14: G[-1][1] = x
            else: G.append([x, x])
        return [round((a + b) / 2) for a, b in G], [round(q[0]) for q in r]
    passt = lambda q: len(q[0]) == len(q[1]) and all(abs(a - b) <= 6 for a, b in zip(*q))
    q = leiste(); ok('Leiste unten: fünf Bereiche, Schrift und Knöpfe liegen übereinander', len(q[1]) == 5 and passt(q), q)
    for k, n in (('food', 4), ('coach', 3), ('food', 4), ('coach', 5)): tu(u, 'berTog', k=k); u.pg.wait_for_timeout(1200); q = leiste(); ok(f'… {k} umgeschaltet, noch {n} Bereiche: Schrift und Knöpfe liegen übereinander', len(q[1]) == n and passt(q), q)
    u.zu()
    # Android: alles kostenlos, also auch kein geschenkter Monat; Überschrift mit Leerzeichen
    os.chdir(T); sys.path[:0] = [os.path.join(T, 'nativ')]; from basis2 import Handy
    u = Handy(p, 'a', '2026-12-23', store=json.loads(json.dumps(ST))); u.heute('2026-12-23'); tu(u, 'tab', t='friends'); t = u.text('#page'); ok('Android: Einladung verspricht keinen Monat Plus', 'Freunde einladen' in t and 'Monat Plus' not in t, t[:200])
    tu(u, 'tab', t='more'); u.ev('()=>__auf()'); u.pg.wait_for_timeout(300); ok('Android: Sicherung nennt nicht iCloud', 'iCloud' not in u.text('#page') and 'Google Drive' in u.text('#page'))
    tu(u, 'aboOpen'); r = u.ev("()=>document.querySelector('#view h1').textContent"); ok('Android: Überschrift „Alles frei“ mit Leerzeichen', ' '.join(r.split()) == 'Alles frei', repr(r)); u.zu()
sys.exit(1 if schlecht else 0)
