"""Abos sind vorerst weg (config/app, ios.kauf fehlt): alles frei, nirgends Plus, Pro oder Abo. Mit ios.kauf ist alles wieder da.  HT_PLUS=... python3 neu33/ohne_abo.py"""
import os, sys; T = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [T, os.path.join(T, 'sim')]
from basis import *
schlecht = 0
def ok(n, b, x=''):
    global schlecht; print(('ok     ' if b else 'FEHLER ') + n, '' if b else x, flush=True); schlecht += not b
D0 = json.load(open('demo.json')); C0 = dict(D0['cfg'], ok={'v': 9, 't': 1}); C0['set'] = dict(C0.get('set') or {}, start=1); C0['prof'] = dict(C0.get('prof') or {}, age=25)
def neu(p, kauf=False):
    st = {'test_users/u1/docs/cfg': C0, **{'test_users/u1/docs/m-' + k: {'u': v['u'], 'e': v['e'], 'del': v['del']} for k, v in D0['m'].items()}}
    if kauf: st['test_config/app'] = {'test': True, 'ios': {'kauf': True}}; c = st['test_users/u1/docs/cfg'] = dict(C0); c['plans'] = [{'id': 'p1', 'name': 'Mein Plan', 'plan': c['plan']}]; c['activePlan'] = 'p1'
    u = Nutzer(p, 'a', '2026-12-23', store=json.loads(json.dumps(st)), csp=False); u.heute('2026-12-23'); u.pg.wait_for_timeout(600); return u
def tu(u, a, w=450, **d): u.ev("([a,d])=>{const b=document.createElement('button');b.dataset.a=a;Object.assign(b.dataset,d);document.querySelector('#page').append(b);b.click();b.remove()}", [a, d]); u.pg.wait_for_timeout(w)
WORT = re.compile(r'.{0,40}(?:\bPlus\b|\bPro\b(?! (?:Woche|Tag|Monat|Satz|Kilometer))|\bAbos?\b|Premium|[Ff]reischalten|kostenlos).{0,40}')
with sync_playwright() as p:
    u = neu(p); F = []
    for s in ('today', 'plan', 'cal', 'food', 'supp', 'coach', 'coach/koerper', 'coach/analyse', 'coach/training', 'coach/fragen', 'stats', 'recs', 'friends', 'uhr', 'more', 'hilfe'):
        t, _, k = s.partition('/'); tu(u, 'tab', t=t); k and tu(u, 'ctab', k=k); u.ev('()=>__auf()'); u.pg.wait_for_timeout(250); x = u.text('#page'); w = WORT.findall(x); len(x) < 60 and F.append((s, 'leer')); w and F.append((s, w[:3]))
        u.ev("()=>document.querySelectorAll('.lockc').length") and F.append((s, 'Schloss'))
    ok('kein Wort von Plus, Pro oder Abo, kein Schloss auf 16 Seiten', not F, F)
    for a in ('newsOpen', 'delAccAsk', 'profile', 'planNew', 'inviteShare'): tu(u, a, 600); x = u.text('body').split('Ältere')[0]; w = WORT.findall(u.text('#sheet') + ' ' + u.text('#toast')); ok(f'{a}: kein Abo', not w, w[:3]); tu(u, 'close', 300)
    u.pg.click('#gear button'); u.pg.wait_for_timeout(800); ok('Schnellmenü ohne Abo-Knopf', not u.ev("()=>!!document.querySelector('#qm-abo').getClientRects().length")); u.pg.keyboard.press('Escape'); u.pg.wait_for_timeout(400)
    ok('in der Nutzerliste steht „free“', u.store().get('test_meta/u1', {}).get('tier') == 'free', u.store().get('test_meta/u1')); ok('keine Fehler', not u.fehler() if hasattr(u, 'fehler') else True); u.zu()
    u = neu(p, True); tu(u, 'tab', t='more'); ok('Schalter an: Zeile „Abo“ ist wieder da', 'Pro ansehen' in u.text('#page')); tu(u, 'tab', t='coach'); ok('Schalter an: Funktionen sind wieder gesperrt', u.ev("()=>document.querySelectorAll('.lockc').length") > 0)
    tu(u, 'planNew'); ok('Einzahl und Mehrzahl beim Abo-Hinweis', 'Mehrere Pläne gehören' in u.text('#toast'), u.text('#toast'))
    u.pg.click('#gear button'); u.pg.wait_for_timeout(800); ok('Schnellmenü wieder mit Abo-Knopf', u.ev("()=>!!document.querySelector('#qm-abo').getClientRects().length")); u.pg.keyboard.press('Escape'); u.pg.wait_for_timeout(500)
    tu(u, 'aboOpen', 900); n = "()=>[...document.querySelectorAll('.adots button')].findIndex(b=>b.getAttribute('aria-current')==='true')"; m = u.ev("()=>{const r=[...document.querySelectorAll('.aslot')].map(e=>e.getBoundingClientRect());return {b:r.map(x=>Math.round(x.width)),mitte:Math.round(r[1].left+r[1].width/2-innerWidth/2)}}")
    ok('Abo: Pro steht in der Mitte und ist am größten', u.ev(n) == 1 and abs(m['mitte']) <= 1 and m['b'][1] > m['b'][0] and m['b'][1] > m['b'][2], m); u.pg.click('.adots button:nth-child(3)'); u.pg.wait_for_timeout(1000); ok('Abo: weiter zu Kostenlos', u.ev(n) == 2, u.ev(n))
    u.ev("()=>document.querySelector('.apos').children[2].querySelector('.aboi').click()"); u.pg.wait_for_timeout(700); ok('Aufklappen bleibt auf der Karte', u.ev(n) == 2 and u.ev("()=>document.querySelector('.apos').children[2].querySelectorAll('.alle li').length>5")); u.zu()
print('alles gut' if not schlecht else f'{schlecht} Fehler'); sys.exit(1 if schlecht else 0)
