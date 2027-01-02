# Freunde: Zugang, sperren, neuer Code, melden, alte und neue Regeln, Konto löschen. Die Regeln selbst prüft werkstatt/regeln/t2.mjs
import os, sys; T = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [T, os.path.join(T, 'sim')]
from basis import *
schlecht = []; TAG = '2026-12-24'; UM = D.datetime(2026, 12, 24, 16, 30).timestamp() * 1000
def ok(n, b, x=''): print(('ok     ' if b else 'FEHLER ') + n, '' if b else str(x)[:900], flush=True); b or schlecht.append(n)
D0 = json.load(open('demo.json')); C0 = dict(D0['cfg'], uhr=None, ok={'v': 9, 't': 1}, fr=[]); C0['set'] = dict(C0.get('set') or {}, start=1)
P = lambda n, c, pts=50: {'name': n, 'code': c, 'wk': '2026-12-21', 'lwk': '2026-12-14', 'pts': pts, 'lpts': 5, 'sets': 5, 'days': 1, 'lvl': 3, 'ri': 1, 'streak': 2, 'rank': 'Bronze', 'u': 1}
def welt(f1=(), f2=(), alle=''):
    kopie = lambda **k: dict(json.loads(json.dumps(C0)), **k); s = {}
    for v in ({'', 'test_'} if alle else {'test_'}):
        s.update({v + 'users/u1/docs/cfg': kopie(soc={'on': 1, 'name': 'Max', 'code': 'MAXMAX'}, fr=list(f1)), v + 'users/u2/docs/cfg': kopie(soc={'on': 1, 'name': 'Eva', 'code': 'EVAEVA'}, fr=list(f2)),
                  v + 'pub/u1': P('Max', 'MAXMAX'), v + 'pub/u2': P('Eva', 'EVAEVA', 900), v + 'fcodes/MAXMAX': {'uid': 'u1'}, v + 'fcodes/EVAEVA': {'uid': 'u2'}})
    return s
EVA = {'uid': 'u2', 'name': 'Eva', 'code': 'EVAEVA'}; MAX = {'uid': 'u1', 'name': 'Max', 'code': 'MAXMAX'}
with sync_playwright() as p:
    u = Nutzer(p, 'freunde', TAG)
    u.ctx.add_init_script("{const g=HTMLCanvasElement.prototype.getContext;HTMLCanvasElement.prototype.getContext=function(t,...a){return /webgl/.test(t)?null:g.call(this,t,...a)}}")
    def neu(st, regeln='neu', wer='u1'):
        u.pg.goto(URL + 'v.txt'); u.ev("([st,r])=>{localStorage.clear();const o={'ht-onb':'1','heimtraining-seen':'999',__regeln:r,__fbstore:JSON.stringify(st)};for(const k in o)localStorage.setItem(k,o[k])}", [st, regeln]); als(wer)
    # als: Konto wechseln oder neu laden, dann die Freunde öffnen
    def als(wer='u1', seite='friends', **ls):
        u.pg.goto(URL + 'v.txt'); u.ev("([w,ls,z])=>{localStorage.setItem('__fbuser',JSON.stringify({uid:w,email:'a@b.de'}));localStorage.setItem('__off',Math.round(z-(window.__R||Date).now()));for(const k in ls)localStorage.setItem(k,ls[k])}", [wer, ls, UM]); u.tag = TAG
        u.pg.goto(URL); u.pg.wait_for_function("()=>document.querySelector('#gear button')&&document.querySelector('#auth').hidden"); u.pg.wait_for_timeout(350); seite and (tu('tab', 350, t=seite), u.pg.wait_for_function("()=>(window.__anfragen||[]).some(x=>/^list.*zugang/.test(x))||!document.querySelector('.frcode')", timeout=5000), u.pg.wait_for_timeout(250))
    # bis: warten, bis etwas stimmt, höchstens s Sekunden. Auf einem vollen Rechner dauert alles länger
    def bis(f, s=8):
        e = time.time() + s
        while time.time() < e:
            try:
                if f(): return True
            except Exception: pass
            u.pg.wait_for_timeout(120)
        return False
    def cloud(f): u.pg.goto(URL + 'v.txt'); s = u.store(); f(s); u.ev("s=>localStorage.setItem('__fbstore',JSON.stringify(s))", s)
    def tu(a, w=250, **d): u.ev("([a,d])=>{const b=document.createElement('button');b.dataset.a=a;Object.assign(b.dataset,d);document.querySelector('#page').append(b);b.click();b.remove()}", [a, d]); u.pg.wait_for_timeout(w)
    def add(code): u.ev("c=>{document.querySelector('#fr-code').value=c}", code); u.k('[data-a=frAdd]', 350)
    toast = lambda: u.text('#toast'); st = lambda: u.store(); seite = lambda: u.text('#page').replace('\n', ' '); cfg = lambda w='u1': st()[f'test_users/{w}/docs/cfg']
    zg = lambda a, b: st().get(f'test_zugang/{a}/von/{b}'); fr = lambda w='u1': [f['uid'] for f in cfg(w).get('fr') or []]
    karte = lambda t: u.ev("t=>{const c=[...document.querySelectorAll('#page .card')].find(c=>(c.querySelector('.label')||{}).innerText===t);return c?c.innerText.replace(/\\n/g,' '):''}", t)
    mehr = lambda uid: u.k(f'#page .bmehr[data-id="{uid}"]', 300); log = lambda: u.ev("window.__anfragen||[]")

    # 1 Neue Regeln: hinzufügen und sehen
    neu(welt()); ok('ohne Freunde: Karte „Diese Leute sehen dich“ ist leer da', 'Noch niemand' in karte('Diese Leute sehen dich'), seite())
    add('EVAEVA'); bis(lambda: fr() == ['u2']); z = zg('u2', 'u1') or {}; ok('hinzufügen trägt Code und Spitznamen ein, Punkte sind da', z.get('code') == 'EVAEVA' and z.get('name') == 'Max' and sorted(z) == ['at', 'code', 'name'] and '900' in seite() and fr() == ['u2'], [z, toast(), seite()[-400:]])
    L = log(); ok('erst eintragen, dann das Profil lesen', L.index('set test_zugang/u2/von/u1') < L.index('get test_pub/u2'), L)
    add('EVAEVA'); ok('zweimal geht nicht', 'schon in deiner Liste' in toast(), toast()); add('MAXMAX'); ok('eigener Code geht nicht', 'eigener Code' in toast(), toast())
    b = u.ev("()=>{const e=document.querySelector('#page .bmehr'),r=e.getBoundingClientRect();return[r.width,r.height,e.getAttribute('aria-label')]}"); ok('Knopf ⋯ ist groß genug und hat einen Namen', b[0] >= 44 and b[1] >= 44 and 'Eva' in b[2], b)
    # 2 Eva sieht Max und sperrt ihn
    als('u2'); ok('Eva sieht, wer sie sieht', 'Max' in karte('Diese Leute sehen dich'), seite()); mehr('u1'); ok('Fenster ohne „Aus der Liste“, weil er nicht in ihrer Liste ist', 'melden' in u.text('#sheet') and 'Sperren' in u.text('#sheet') and 'Aus der Liste' not in u.text('#sheet'), u.text('#sheet'))
    u.k('#sheet [data-a=frSpDo]'); bis(lambda: zg('u2', 'u1').get('sperr') and cfg('u2')['soc'].get('sp')); ok('sperren: Eintrag ohne Namen, Name nur in den eigenen Einstellungen', sorted(zg('u2', 'u1') or {}) == ['at', 'sperr'] and cfg('u2')['soc'].get('sp') == {'u1': 'Max'} and 'Max' in karte('Gesperrt') and 'Max' not in karte('Diese Leute sehen dich'), [zg('u2', 'u1'), cfg('u2')['soc'], seite()])
    add('MAXMAX'); ok('gesperrte Person lässt sich nicht hinzufügen', 'hast du gesperrt' in toast() and fr('u2') == [], toast())
    als('u1'); x = karte('Freund hinzufügen') and u.text('.brow:not(.me)').replace('\n', ' '); n = [q for q in log() if 'zugang/u2' in q]; ok('Max sieht „Nicht mehr sichtbar“, hinten und ohne Punkte', 'Nicht mehr sichtbar' in x and ' P' not in x and u.ev("[...document.querySelectorAll('#page .brow')].findIndex(e=>/Eva/.test(e.innerText))") == 1 and len(n) == 1, [x, n])
    tu('tab', 200, t='stats'); tu('tab', 400, t='friends'); ok('kein zweiter Versuch, höchstens einmal je Minute', [q for q in log() if 'zugang/u2' in q] == n and sum(q == 'get test_pub/u2' for q in log()) == 1, log()); add('EVAEVA'); ok('neu hinzufügen geht nicht', 'nicht hinzufügen' in toast() and (zg('u2', 'u1') or {}).get('sperr') is True, toast())
    # 3 Entsperren
    als('u2'); u.k('[data-a=frFreiDo]'); bis(lambda: zg('u2', 'u1') is None and not cfg('u2')['soc'].get('sp')); ok('entsperren', zg('u2', 'u1') is None and not cfg('u2')['soc'].get('sp') and not karte('Gesperrt'), [zg('u2', 'u1'), cfg('u2')['soc']]); als('u1'); ok('Max kommt von selbst wieder hinein', 'Nicht mehr' not in seite() and 'Eva' in seite() and (zg('u2', 'u1') or {}).get('code') == 'EVAEVA', seite()[-500:])
    # 4 Neuer Code
    als('u2'); u.k('[data-a=frNeu]', 300); ok('neuer Code fragt vorher', 'alter Einladungslink' in u.text('#sheet'), u.text('#sheet')); u.k('#sheet [data-a=frNeuDo]'); bis(lambda: cfg('u2')['soc']['code'] != 'EVAEVA' and 'test_fcodes/EVAEVA' not in st()); c = cfg('u2')['soc']['code']; s = st()
    ok('neuer Code gilt, der alte ist weg', c != 'EVAEVA' and s['test_pub/u2']['code'] == c and s.get('test_fcodes/' + c) == {'uid': 'u2'} and 'test_fcodes/EVAEVA' not in s and zg('u2', 'u1') is None and c in seite(), [c, list(s)])
    u.pg.wait_for_timeout(1900); ok('und bleibt es', st()['test_pub/u2']['code'] == c); als('u1'); ok('mit dem alten Code nicht mehr sichtbar', 'Nicht mehr sichtbar' in seite(), seite()[-500:]); add(c); bis(lambda: cfg()['fr'][0]['code'] == c); ok('mit dem neuen Code wieder da, nur einmal in der Liste', 'Nicht mehr' not in seite() and fr() == ['u2'] and cfg()['fr'][0]['code'] == c, [toast(), cfg()['fr']])
    # 5 Melden
    mehr('u2'); u.k('#sheet [data-a=frMeld]', 300); ok('drei Gründe', all(g in u.text('#sheet') for g in ('Beleidigend', 'Gibt sich als jemand anderes aus', 'Etwas anderes')), u.text('#sheet')); u.k('#sheet [data-k=jemand]'); bis(lambda: u.da('#sheet [data-a=frSpDo]')); m = [v for k, v in st().items() if 'meldungen' in k]
    ok('Meldung ohne Melder', len(m) == 1 and {k: m[0][k] for k in ('art', 'grund', 'name', 'wen')} == {'art': 'name', 'grund': 'jemand', 'name': 'Eva', 'wen': 'u2'} and set(m[0]) == {'art', 'grund', 'name', 'wen', 'at', 'ver'} and m[0]['at'] % 864e5 == 0, m); ok('danach Sperren anbieten', u.da('#sheet [data-a=frSpDo]') == 1 and 'Danke' in u.text('#sheet'), u.text('#sheet'))
    u.k('#sheet [data-a=frSpDo]'); bis(lambda: fr() == [] and zg('u2', 'u1') is None and zg('u1', 'u2')); ok('sperren aus der Meldung: aus der Liste, eigener Eintrag dort weg', fr() == [] and zg('u2', 'u1') is None and (zg('u1', 'u2') or {}).get('sperr') is True, [fr(), zg('u2', 'u1'), zg('u1', 'u2')])
    # 6 Ohne Netz entfernen, später nachholen
    s = welt([EVA]); s['test_zugang/u2/von/u1'] = {'code': 'EVAEVA', 'name': 'Max', 'at': 1}
    BOES = '"><img src=q onerror=__x=1>'; s['test_zugang/u1/von/u9'] = {'code': 'MAXMAX', 'name': BOES, 'at': 1}; s['test_zugang/u1/von/x' + BOES] = {'code': 'MAXMAX', 'name': 'Schlimm', 'at': 1}; s['test_users/u1/docs/cfg']['soc']['sp'] = {'u8': BOES, 'y' + BOES: 'Schlimm'}
    neu(s); mehr('u9'); u.k('#sheet [data-a=frMeld]', 300); ok('Spitznamen und Kennungen mit Programmcode laufen nicht', u.ev("document.querySelectorAll('img[src=q]').length") == 0 and not u.ev('window.__x') and 'img src=q' in seite() and 'Schlimm' not in seite(), seite()[-300:]); tu('close'); u.ev("localStorage.setItem('__netz','0')"); mehr('u2'); u.k('#sheet [data-a=frDel]', 500); ok('ohne Netz entfernt und gemerkt', 'Eva' not in seite() and zg('u2', 'u1') is not None and 'zugang/u2/von/u1' in u.ev("Object.keys(localStorage).filter(k=>/frnach/.test(k)).map(k=>localStorage.getItem(k)).join()"), seite()[-300:])
    u.pg.goto(URL + 'v.txt'); als('u1', None, __netz='1'); bis(lambda: zg('u2', 'u1') is None and not u.ev("Object.keys(localStorage).filter(k=>/frnach/.test(k)).length")); ok('beim nächsten Start nachgeholt', zg('u2', 'u1') is None and not u.ev("Object.keys(localStorage).filter(k=>/frnach/.test(k)).length"), zg('u2', 'u1'))
    # 7 Alte Regeln: alles wie früher
    neu(welt([EVA]), 'alt'); L = log(); ok('alte Regeln: Punkte da, keine neue Karte, kein Eintrag', '900' in seite() and not karte('Diese Leute sehen dich') and not any('zugang/u2' in q for q in L) and sum('zugang' in q for q in L) == 1, [L, seite()[-400:]])
    mehr('u2'); u.k('#sheet [data-a=frDel]'); bis(lambda: fr() == [] and not u.ev("Object.keys(localStorage).filter(k=>/frnach/.test(k)).length")); ok('alte Regeln: entfernen', fr() == [] and not u.ev("Object.keys(localStorage).filter(k=>/frnach/.test(k)).length"), fr()); add('EVAEVA'); bis(lambda: fr() == ['u2']); ok('alte Regeln: hinzufügen', fr() == ['u2'] and 'jetzt in deiner Rangliste' in toast() and '900' in seite() and zg('u2', 'u1') is None, toast())
    mehr('u2'); u.k('#sheet [data-a=frSpDo]'); bis(lambda: fr() == [] and cfg()['soc'].get('sp')); ok('alte Regeln: sperren wirkt in der eigenen Liste', fr() == [] and cfg()['soc']['sp'] == {'u2': 'Eva'} and 'Eva' in karte('Gesperrt'), cfg()['soc']); als('u1', __regeln='neu'); bis(lambda: zg('u1', 'u2')); ok('kommen die neuen Regeln, wird die Sperre nachgetragen', (zg('u1', 'u2') or {}).get('sperr') is True, zg('u1', 'u2'))
    # 8 Von alten zu neuen Regeln: Freund aus Version 30 ohne Eintrag
    neu(welt([EVA])); ok('Freund aus einer alten Version: einmal eingetragen, dann sichtbar', '900' in seite() and (zg('u2', 'u1') or {}).get('code') == 'EVAEVA' and log().count('get test_pub/u2') == 2, log())
    # Einladung annehmen: auch hier zuerst eintragen, dann lesen
    s = welt(); s['test_users/u1/docs/cfg']['soc'] = None; neu(s, wer='u2'); als('u1', None, **{'ht-ref': 'EVAEVA'}); bis(lambda: fr() == ['u2'], 12); L = log(); z = zg('u2', 'u1') or {}; ok('Einladung: eingetragen ohne Spitznamen, dann in der Liste', fr() == ['u2'] and sorted(z) == ['at', 'code'] and L.index('set test_zugang/u2/von/u1') < L.index('get test_pub/u2') and cfg()['fr'][0]['name'] == 'Eva', [fr(), z, toast()])
    # 9 Gesperrter Spitzname: der Admin sperrt, die Person wird einmal gefragt
    s = welt(); s['test_meldungen/' + 'a' * 20] = {'art': 'name', 'grund': 'beleidigend', 'name': 'Max', 'wen': 'u1', 'at': 1, 'ver': 34}; s['test_meldungen/' + 'b' * 20] = {'art': 'ki', 'grund': 'falsch', 'antwort': 'Antwort <b>x', 'at': 1}; s['test_meldungen/' + 'c' * 20] = {'art': 'name', 'grund': 'x', 'name': '<img src=q>', 'wen': '../x', 'at': 1}
    neu(s, wer='ad'); a = u.ctx.new_page(); a.on('dialog', lambda d: d.accept()); a.goto(URL.replace('/test/', '/v.txt')); a.evaluate("()=>{localStorage.setItem('__fbadmin','1');localStorage.setItem('ht-admin-env','t')}"); a.goto(URL + 'admin/'); a.wait_for_selector('#find'); a.evaluate("(v=>{const b=document.createElement('button');b.dataset.a='tab';b.dataset.v=v;document.querySelector('#app').append(b);b.click();b.remove()})('meld')"); a.wait_for_selector('[data-a=nameZu]'); x = a.inner_text('#app')
    ok('Admin: Spitzname, Grund und zwei Knöpfe, KI-Meldung wie bisher', 'Spitzname: Max' in x and 'beleidigend' in x and 'Antwort <b>x' in x and a.locator('[data-a=nameZu]').count() == 1 and a.locator('[data-a=meldDel]').count() == 3 and a.locator('img[src=q]').count() == 0, x[-600:]); os.environ.get('HT_BILD') and a.set_viewport_size({'width': 390, 'height': 844}); os.environ.get('HT_BILD') and a.screenshot(path=os.environ['HT_BILD'] + '/admin.png', full_page=True)
    a.click('[data-a=nameZu]'); a.wait_for_timeout(500); s = json.loads(a.evaluate("localStorage.getItem('__fbstore')")); ok('Namen sperren: Eintrag da, Profil weg, Knopf weg', s.get('test_namen/u1', {}).get('name') == 'Max' and 'test_pub/u1' not in s and a.locator('[data-a=nameZu]').count() == 0 and 'gesperrt' in a.inner_text('#app'), a.inner_text('#app')[-400:]); a.evaluate("localStorage.removeItem('__fbadmin')"); a.close()
    als('u1'); bis(lambda: u.da('#sheet input')); ok('Person wird freundlich gefragt', 'Dein Spitzname wurde gemeldet' in u.text('#sheet') and u.da('#sheet input') == 1, u.text('#sheet')); W = "v=>{const e=document.querySelector('#sheet input');e.value=v;e.dispatchEvent(new Event('input',{bubbles:true}))}"
    u.ev(W, 'Max'); u.k('#sheet [data-a=frNameSave]', 300); ok('derselbe Name geht nicht', 'anderen Spitznamen' in toast(), toast()); tu('close', 250); tu('frKey', 1900, k='pts'); ok('nur einmal gefragt', u.da('#sheet input') == 0 and log().count('get test_namen/u1') - log().count('get test_config/app') == 1, log()); tu('frName', 300); u.ev(W, 'Moritz'); u.k('#sheet [data-a=frNameSave]'); bis(lambda: 'test_pub/u1' in st()); ok('neuer Name: Profil ist wieder da', st().get('test_pub/u1', {}).get('name') == 'Moritz', st().get('test_pub/u1'))
    # 10 Freunde ausschalten und Konto löschen
    s = welt([EVA], alle=1)
    for v in ('', 'test_'): s.update({v + 'zugang/u1/von/u2': {'code': 'MAXMAX', 'name': 'Eva', 'at': 1}, v + 'zugang/u1/von/u3': {'sperr': True, 'at': 1}, v + 'zugang/u2/von/u1': {'code': 'EVAEVA', 'name': 'Max', 'at': 1}, v + 'zugang/u4/von/u1': {'code': 'X', 'name': 'Max', 'at': 1}, v + 'zugang/u5/von/u1': {'sperr': True, 'at': 1}, v + 'namen/u1': {'name': 'Alt', 'at': 1}}); s[v + 'users/u1/docs/cfg']['weg'] = ['fr/u4 20261220', 'fr/u5 20261220']
    neu(s); tu('frOffDo'); bis(lambda: zg('u1', 'u2') is None); ok('Freunde ausschalten: Profil, Code und Einträge weg, Sperren bleiben', 'test_pub/u1' not in st() and 'test_fcodes/MAXMAX' not in st() and zg('u1', 'u2') is None and zg('u1', 'u3') and zg('u2', 'u1'), list(st()))
    neu(s); u.ev("()=>{const a=firebase.auth().currentUser,d=a.delete;let n=1;a.delete=async()=>{if(n-->0)throw{code:'auth/network-request-failed'};return d()}}")
    for i in (1, 2): u.sh = tu('delAccAsk', 300); u.ev("()=>{document.querySelector('#del-pw').value='richtig1'}"); u.k('#sheet [data-a=delAccDo]'); bis(lambda: 'gibt es noch' in u.text('#sheet') or u.ev("localStorage.getItem('__fbweg')")); x = u.text('#sheet'); i == 1 and ok('Konto löschen bricht einmal ab', 'gibt es noch' in x, x); i == 1 and tu('close', 900)
    r = [k for k, v in st().items() if 'u1' in k.split('/') or '"u1"' in json.dumps(v)]; ok('zweiter Versuch: alles weg, nur die Nummer in fremden Sperren bleibt', u.ev("localStorage.getItem('__fbweg')") == '1' and sorted(r) == ['test_zugang/u5/von/u1', 'zugang/u5/von/u1'] and all(sorted(st()[k]) == ['at', 'sperr'] for k in r), r); ok('Eva ist unberührt', st().get('test_pub/u2') and st().get('pub/u2'))
    f = u.ev('__fehler') + [x for x in u.F if 'dialog' in str(x) or 'JS' in str(x) or 'fehlt' in str(x)]; ok('keine Fehler im Programm', not f, f); u.zu()

# 11 Zwei Geräte sperren zugleich, eins entsperrt
import geraete as G
with G.sync_playwright() as p:
    b = p.chromium.launch(args=['--proxy-server=direct://', '--disable-features=LocalNetworkAccessChecks,BlockInsecurePrivateNetworkRequests', '--disable-web-security']); W = G.Wolke(); W.lege('u1', 'cfg', dict(C0, u=1000, soc={'on': 1, 'name': 'Max', 'code': 'MAXMAX'}, fr=[EVA, {'uid': 'u3', 'name': 'Tom', 'code': 'TOMTOM'}]))
    X, Y = G.Geraet(b, W, 'X'), G.Geraet(b, W, 'Y'); ok('zwei Geräte bereit', X.bereit() and Y.bereit()); SP = "([u,n])=>{__t.A.frMehr({id:u,n});__t.A.frSpDo()}"
    X.netz(False); Y.netz(False); X.ev(SP, ['u2', 'Eva']); Y.ev(SP, ['u3', 'Tom']); X.netz(True); Y.netz(True); da = "()=>Object.keys((__t.S.cfg.soc||{}).sp||{}).sort().join()"
    ok('beide Sperren kommen auf beiden Geräten an', X.bis(da + "==='u2,u3'") and Y.bis(da + "==='u2,u3'") and X.ruhe() and Y.ruhe() and X.cfg()['fr'] == [] and Y.cfg()['soc']['sp'] == {'u2': 'Eva', 'u3': 'Tom'}, [X.cfg()['soc'], Y.cfg()['soc'], X.cfg()['fr']])
    X.ev("()=>__t.A.frFreiDo({id:'u2'})"); ok('entsperrt bleibt entsperrt', X.bis(da + "==='u3'") and Y.bis(da + "==='u3'") and X.ruhe() and Y.ruhe() and list((W.lies('u1', 'cfg')['soc'] or {}).get('sp') or {}) == ['u3'], [X.cfg()['soc'], Y.cfg()['soc']]); Y.weg(); Y.bereit(); ok('auch nach einem Neustart', Y.ev(da) == 'u3' and Y.cfg()['soc']['code'] == 'MAXMAX', Y.cfg()['soc']); X.weg(); Y.weg(); ok('keine Fehler auf beiden Geräten', not X.F + Y.F, X.F + Y.F); b.close()
print('alles in Ordnung' if not schlecht else f'{len(schlecht)} FEHLER'); sys.exit(1 if schlecht else 0)
