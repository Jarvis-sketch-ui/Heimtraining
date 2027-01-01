# Abgemeldet trainiert, dann wieder angemeldet: Die Einträge kommen auf Wunsch ins Konto, nichts wird überschrieben.   HT_PLUS=300 python3 neu33/gast.py [bilder]
import sys; BILD = sys.argv[1] if len(sys.argv) > 1 else ''; sys.argv = sys.argv[:1]
from gbasis import *
TAG = '2026-12-24'; G = 'heimtraining-v1'; ZWEI = {'uid': 'p2', 'email': 'eva@web.de', 'pw': 'richtig1'}
LAUF = {'id': 'laufneu01', 'd': TAG, 'km': 5, 's': 1500, 't': 2}; ESS = {'id': 'essneu01', 't': 2, 'm': 1, 'n': 'Banane', 'g': 120, 'k': 93, 'p': 1, 'c': 20, 'f': 0, 's': 'lib', 'b': ''}
with sync_playwright() as p:
    for dunkel, ges in ((True, True), (False, False)):
        u = Nutzer(p, 'gast', TAG, w=393 if dunkel else 320, h=852, dark=dunkel); W = lambda ms=700: u.pg.wait_for_timeout(ms); n0 = 'mit Okay: ' if ges else 'ohne Gesundheitsdaten: '; O = lambda n, b, x='': ok(n0 + n, b, x)
        cfg = dict(C0, runs=[], weight=[{'d': '2026-12-01', 'v': 80}], food={}, water={}, u=1000, ges={'j': 5, 'n': 0} if ges else {'j': 0, 'n': 5}); cfg.pop('wipe', None)
        if not ges: cfg['weight'] = []
        alt = {'u': 1, 'e': [{'id': 'altkonto1', 'd': '2026-12-20', 'x': 'Liegestütze', 'v': 10, 't': 1}], 'del': ['weg000001']}
        tu = lambda a, ms=700, **d: (u.ev("([a,d])=>{const b=document.createElement('button');b.dataset.a=a;Object.assign(b.dataset,d);document.body.append(b);b.click();b.remove()}", [a, d]), W(ms))
        cl = lambda i='p1': {k: u.store().get(f'test_users/{i}/docs/{k}') or {} for k in ('cfg', 'm-2026-12')}; ls = lambda: u.ev('()=>({...localStorage})'); blatt = lambda: u.text('#sheet').replace('\n', ' ') if u.ev("()=>!document.querySelector('#sheetwrap').hidden") else ''
        def pw(m, ms=3200): u.pg.fill('#fb-mail', m); u.pg.fill('#fb-pass', 'richtig1'); u.ev("()=>document.querySelector('[data-a=fbSubmit]').click()"); W(ms)
        def gast(**mehr): # abmelden, ohne Anmeldung weiter, etwas eintragen (wie die App es speichert)
            tu('logout', 1200); tu('fbGuest', 900); u.pg.goto(URL + 'v.txt')
            u.ev("""([G,x])=>{const s=JSON.parse(localStorage.getItem(G)||'{}');s.cfg=s.cfg||{};s.m=s.m||{};const t=Date.now()+5,m=s.m['2026-12']=s.m['2026-12']||{u:1,e:[],del:[]};(x.e||[]).forEach(e=>m.e.push(Object.assign({t},e)));for(const k of ['runs','weight'])if(x[k])s.cfg[k]=(s.cfg[k]||[]).concat(x[k]);if(x.food)s.cfg.food=Object.assign(s.cfg.food||{},x.food);if(x.water)s.cfg.water=Object.assign(s.cfg.water||{},x.water);s.cfg.ok={v:9,t:1};s.cfg.ges={j:9,n:0};s.cfg.u=t;localStorage.setItem(G,JSON.stringify(s));if(x.rt)localStorage.setItem(G+':rt:'+x.rt,'strecke')}""", [G, mehr]); u.pg.goto(URL); W(1500)
        u.pg.goto(URL + 'v.txt'); u.ev("o=>{localStorage.clear();for(const k in o)localStorage.setItem(k,o[k])}", {'ht-onb': '1', 'heimtraining-seen': '999', '__konten': json.dumps([dict(PW, ok=True), dict(ZWEI, ok=True)]), '__ich': 'p1', '__fbstore': json.dumps({'test_users/p1/docs/cfg': cfg, 'test_users/p1/docs/m-2026-12': alt, 'test_users/p2/docs/cfg': cfg})}); u.pg.goto(URL); W(2500)
        O('angemeldet, keine Frage', not blatt() and ls().get(G + ':owner') == 'p1', blatt())
        gast(); O('Gast: gemerkt, was schon da war', G + ':gb' in ls(), list(ls())); tu('fbLogin', 900); pw('max@web.de'); O('nichts eingetragen: keine Frage', not blatt(), blatt())
        gast(e=[{'id': 'neu000001', 'd': TAG, 'x': 'Liegestütze', 'v': 12}, {'id': 'weg000001', 'd': TAG, 'x': 'Liegestütze', 'v': 5}], runs=[dict(LAUF, rt=1)], weight=[{'d': '2026-12-01', 'v': 99}, {'d': TAG, 'v': 79}], food={TAG: [ESS]}, water={TAG: 500}, rt='laufneu01'); tu('fbLogin', 900); pw('max@web.de'); t = blatt()
        O('fragt nach', 'Ins Konto übernehmen?' in t and 'Training von einem Tag' in t and 'ein Lauf' in t and ('eine Mahlzeit' in t) == ges, t); BILD and u.pg.screenshot(path=f"{BILD}/gast-{'dunkel' if dunkel else 'hell'}.png"); O('noch nichts hochgeladen', 'neu000001' not in json.dumps(cl()), cl())
        O('passt aufs Handy', u.ev("()=>document.documentElement.scrollWidth<=innerWidth&&[...document.querySelectorAll('#sheet *')].every(e=>e.scrollWidth<=e.clientWidth+1||getComputedStyle(e).display==='inline')"))
        tu('gastJa', 4000); c = cl(); ids = [e['id'] for e in c['m-2026-12'].get('e', [])]; O('Training im Konto, altes noch da', sorted(ids) == ['altkonto1', 'neu000001'], ids); O('Gelöschtes kommt nicht zurück', 'weg000001' not in ids, ids); k = c['cfg']; O('Lauf im Konto', [r['id'] for r in k.get('runs', [])] == ['laufneu01'], k.get('runs')); O('Strecke auch', (u.store().get('test_users/p1/routes/laufneu01') or {}).get('p') == 'strecke', [x for x in u.store() if 'routes' in x])
        gw = {x['d']: x['v'] for x in k.get('weight', [])}; es = (k.get('food') or {}).get(TAG) or []
        if ges: O('Gewicht dazu, vorhandener Wert bleibt', gw == {'2026-12-01': 80, TAG: 79}, gw); O('Essen und Trinken dazu', len(es) == 1 and (k.get('water') or {}).get(TAG) == 500 and (k.get('fsum') or {}).get(TAG, {}).get('k') == 112, (es, k.get('water'), k.get('fsum')))
        else: O('Gesundheitsdaten bleiben draußen', not gw and not es and not (k.get('water') or {}), (gw, es, k.get('water')))
        O('Plan unverändert', k.get('plan') == cfg.get('plan'), ''); O('Kopie auf dem Gerät bleibt', 'neu000001' in ls()[G])
        u.pg.goto(URL); W(4000); O('fragt nicht noch einmal', not blatt(), blatt())
        gast(e=[{'id': 'neu000002', 'd': TAG, 'x': 'Liegestütze', 'v': 8}]); tu('fbLogin', 900); pw('eva@web.de', 4000); O('fremdes Konto wird nicht gefragt', 'übernehmen' not in blatt() and 'neu000002' not in json.dumps(cl('p2')), blatt())
        tu('logout', 1200); tu('fbLogin', 500); pw('max@web.de', 4000); t = blatt(); O('später im eigenen Konto: fragt', 'Training von einem Tag' in t, t); tu('gastNein', 900); W(1500); O('Nein: nichts kommt dazu, Kopie bleibt', 'neu000002' not in json.dumps(cl()) and 'neu000002' in ls()[G]); u.pg.goto(URL); W(4000); O('nach Nein keine zweite Frage', not blatt(), blatt())
        O('keine Meldungen', not u.F, u.F); u.zu()
ende()
