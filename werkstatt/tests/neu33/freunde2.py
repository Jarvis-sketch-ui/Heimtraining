# Freunde auf mehreren Geräten: Spitzname und neuer Code zugleich, anderes Konto am selben Gerät, Sicherung mit Gesperrten, Zahl der Abfragen
import os, sys, json; T = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(T); sys.path[:0] = [T, os.path.join(T, 'sim')]
import geraete as G
schlecht = []
def ok(n, b, x=''): print(('ok     ' if b else 'FEHLER ') + n, '' if b else str(x)[:900], flush=True); b or schlecht.append(n)
C0 = dict(json.load(open('demo.json'))['cfg'], uhr=None, ok={'v': 9, 't': 1}); C0['set'] = dict(C0.get('set') or {}, start=1)
P = lambda n, c: {'name': n, 'code': c, 'wk': '2026-12-21', 'lwk': '2026-12-14', 'pts': 50, 'lpts': 5, 'sets': 5, 'days': 1, 'lvl': 3, 'ri': 1, 'streak': 2, 'rank': 'Bronze', 'u': 1}
EVA = {'uid': 'u2', 'name': 'Eva', 'code': 'EVAEVA'}; NAME = "n=>{__t.A.frName();const e=document.querySelector('#sheet input');e.value=n;e.dispatchEvent(new Event('input',{bubbles:true}));__t.A.frNameSave()}"
ZAEHL = "()=>{window.__q=[];const C=__t.FB.db.collection.bind(__t.FB.db);const um=(r,p)=>new Proxy(r,{get(z,k){const v=z[k];if(typeof v!=='function')return v;return(...a)=>{if(k==='get'||k==='set')__q.push(k+' '+p);const n=v.apply(z,a);return k==='doc'||k==='collection'?um(n,p+'/'+a[0]):k==='limit'?um(n,p):n}}});__t.FB.db.collection=n=>um(C(n),n)}"
with G.sync_playwright() as p:
    b = p.chromium.launch(args=['--proxy-server=direct://', '--disable-features=LocalNetworkAccessChecks,BlockInsecurePrivateNetworkRequests', '--disable-web-security']); W = G.Wolke()
    leg = lambda pfad, o: (setattr(W, 'v', W.v + 1), W.d.__setitem__(pfad, (o, W.v)))
    # 1 Ein Gerät ohne Netz ändert den Spitznamen, das andere macht einen neuen Code: beides gilt, der alte Code kommt nicht zurück
    W.lege('u1', 'cfg', dict(C0, u=1000, soc={'on': 1, 'name': 'Max', 'code': 'MAXMAX', 'sp': {'u7': 'Kim'}}, fr=[EVA]))
    X, Y = G.Geraet(b, W, 'X'), G.Geraet(b, W, 'Y'); ok('zwei Geräte bereit', X.bereit() and Y.bereit()); X.netz(False)
    Y.ev("()=>__t.A.frNeuDo()"); Y.bis("()=>__t.S.cfg.soc.code!=='MAXMAX'"); Y.ruhe(); c = Y.cfg()['soc']['code']; X.pg.wait_for_timeout(200); X.ev(NAME, 'Maxi'); X.netz(True)
    J = f"()=>__t.S.cfg.soc.code==='{c}'&&__t.S.cfg.soc.name==='Maxi'"; g = c != 'MAXMAX' and X.bis(J) and Y.bis(J) and X.ruhe() and Y.ruhe(); s = W.lies('u1', 'cfg')['soc']; ok('neuer Code und neuer Spitzname gelten beide', g and s == {'on': 1, 'name': 'Maxi', 'code': c, 'sp': {'u7': 'Kim'}}, [c, X.cfg()['soc'], Y.cfg()['soc'], s])
    # 2 Freunde ausschalten bleibt aus, auch wenn das andere Gerät nur den Namen geändert hat
    X.netz(False); Y.ev("()=>__t.A.frOffDo()"); Y.ruhe(); X.pg.wait_for_timeout(200); X.ev(NAME, 'Moritz'); X.netz(True); J = "()=>!__t.S.cfg.soc.on&&__t.S.cfg.soc.name==='Moritz'"; ok('ausgeschaltet bleibt aus', X.bis(J) and Y.bis(J) and X.ruhe() and not W.lies('u1', 'cfg')['soc']['code'], [X.cfg()['soc'], Y.cfg()['soc']]); X.zu(); Y.zu(); ok('keine Fehler', not X.F + Y.F, X.F + Y.F)
    # 3 Zwanzig Freunde: was ein Öffnen kostet. Dann ein anderes Konto am selben Gerät
    L = [{'uid': f'f{i}', 'name': f'F{i}', 'code': f'CODE{i:02d}'} for i in range(20)]; W.lege('u1', 'cfg', dict(C0, u=1000, soc={'on': 1, 'name': 'Max', 'code': 'MAXMAX'}, fr=L)); W.lege('u2', 'cfg', dict(C0, u=1000, soc={'on': 1, 'name': 'Eva', 'code': 'EVAEVA'}, fr=[EVA]))
    for f in L: leg('test_pub/' + f['uid'], P(f['name'], f['code']))
    leg('test_zugang/u1/von/u9', {'code': 'MAXMAX', 'name': 'Geheimer Gast', 'at': 5}); leg('test_zugang/u1/von/u8', {'sperr': True, 'at': 5}); X = G.Geraet(b, W, 'X'); X.bereit(); X.ev(ZAEHL); X.ev("()=>{__t.ui.tab='friends';__t.render()}")
    X.bis("()=>/Geheimer Gast/.test(document.querySelector('#page').innerText)"); q = X.ev("()=>__q.filter(x=>/pub|zugang/.test(x)&&!/set test_pub/.test(x))"); print('       Abfragen je Öffnen mit 20 Freunden:', len(q)); ok('20 Freunde: je einmal lesen und eine Liste', 0 < len(q) <= 21 and sum('zugang' in x for x in q) == 1, q)
    X.ev("()=>{__q.length=0;for(let i=0;i<5;i++)__t.render()}"); X.pg.wait_for_timeout(300); ok('gleich noch einmal zeichnen fragt nicht neu', not X.ev("()=>__q.filter(x=>/^get/.test(x)&&/pub|zugang/.test(x)).length"), X.ev('()=>__q'))
    X.ev("()=>__t.A.logout()"); X.pg.wait_for_timeout(300); X.ev("()=>__t.FB.auth.signInWithEmailAndPassword('u2@b.de')"); X.bis("()=>__t.FB.user&&__t.FB.user.uid==='u2'&&__t.sync()==='ok'&&__t.S.cfg.soc.code==='EVAEVA'"); X.ev("()=>{__t.ui.tab='friends';__t.render()}"); X.bis("()=>/EVAEVA/.test(document.querySelector('#page').innerText)")
    t = X.ev("()=>document.querySelector('#page').innerText"); ok('anderes Konto sieht nichts vom ersten', 'EVAEVA' in t and 'Geheimer Gast' not in t and 'Gesperrt' not in t, t[-600:])
    # 4 Eine alte Sicherung holt Gesperrte nicht in die Liste zurück
    X.pg.set_viewport_size({'width': 320, 'height': 700}); X.ev("()=>{__t.A.frMehr({id:'u4',n:'W'.repeat(20)});__t.A.frMeld()}"); X.pg.wait_for_timeout(300); r = X.ev("()=>{const s=document.querySelector('#sheet'),p=s.querySelector('p'),g=document.createRange();g.selectNodeContents(p);return[g.getBoundingClientRect().right,p.getBoundingClientRect().right]}"); ok('langer Spitzname bleibt bei 320 Pixel im Melde-Fenster', r[0] <= r[1] + 1, r); X.ev("()=>__t.A.close()")
    X.ev("()=>{const z=JSON.parse(__t.backup());window.__z=z;__t.A.frMehr({id:'u2',n:'Eva'});__t.A.frSpDo();__t.restoreData(z)}"); s = X.cfg(); ok('Sicherung laden: gesperrt bleibt gesperrt und draußen', s['fr'] == [] and s['soc'].get('sp') == {'u2': 'Eva'} and s['soc']['code'] == 'EVAEVA', [s['fr'], s['soc']]); X.zu(); ok('keine Fehler am Gerät', not X.F, X.F); b.close()
print('alles in Ordnung' if not schlecht else f'{len(schlecht)} FEHLER'); sys.exit(1 if schlecht else 0)
