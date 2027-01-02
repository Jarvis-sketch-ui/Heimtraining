# Master-App (admin/index.html) mit der echten Firestore-Bibliothek gegen den Emulator mit den echten Regeln, und ob ihre Einstellungen in der App ankommen. Etwa eine Minute.
#   python3 werkstatt/tests/neu33/master.py [teil …]      Teile: bedien neu app fremd alt          Vorher einmal: bash werkstatt/regeln/test.sh (holt Emulator und Java 25)
import os, sys, json, re, glob, time, socket, subprocess, tempfile, atexit, urllib.request, datetime as D
T = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, T); os.environ.pop('HT_EMU', None); os.chdir(T)
import geraete as G, pfad; from pfad import sync_playwright
SEITE = f'http://localhost:{8765+pfad.PLUS}/'; TEIL = set(sys.argv[1:]) or {'bedien', 'neu', 'app', 'fremd', 'alt'}; schlecht = []; JETZT = int(time.time() * 1000); TAG = 86400000
def ok(n, b, x=''): print(('ok     ' if b else 'FEHLER ') + n, '' if b else str(x)[:500], flush=True); b or schlecht.append(n)
def emulator(fassung):
    v = 'werkstatt/regeln/firestore.rules.vorlage'; t = open(os.path.join(G.WURZEL, v)).read() if fassung == 'neu' else subprocess.run(['git', '-C', G.WURZEL, 'show', '4ba9199:' + v], capture_output=True, check=True).stdout.decode()
    jar = sorted(glob.glob(os.path.expanduser('~/.cache/firebase/emulators/cloud-firestore-emulator-*.jar'))); java = sorted(glob.glob('/usr/lib/jvm/java-2[5-9]-*/bin/java'))
    if not jar or not java: sys.exit('FEHLER Der Emulator fehlt. Einmal ausführen: bash werkstatt/regeln/test.sh')
    for port in range(18300, 18400):
        with socket.socket() as s:
            if s.connect_ex(('127.0.0.1', port)): break
    r = os.path.join(tempfile.mkdtemp(), 'r.rules'); open(r, 'w').write(t.replace('ADMIN-MAIL-HIER', 'chef@b.de'))
    e = subprocess.Popen([java[-1], '-jar', jar[-1], '--host', '127.0.0.1', '--port', str(port), '--rules', r], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); atexit.register(e.terminate); G.EMU = str(port)
    for i in range(80):
        try: urllib.request.urlopen(f'http://127.0.0.1:{port}/', timeout=2); return e
        except OSError: time.sleep(.25)
    sys.exit('FEHLER Der Emulator startet nicht')
def leer(): urllib.request.urlopen(urllib.request.Request(f'http://127.0.0.1:{G.EMU}/emulator/v1/projects/{G.PROJ}/databases/(default)/documents', method='DELETE'))
def lege(**d):
    B = f'projects/{G.PROJ}/databases/(default)/documents'; L = [{'update': {'name': f'{B}/{k}', 'fields': G.zu(v)['mapValue']['fields']}} for k, v in d.items()]
    for i in range(0, len(L), 400): r = G.rest('POST', ':commit', {'writes': L[i:i + 400]}); assert 'fehler' not in r, r
def lies(p): r = G.rest('GET', '/' + p); return {k: G.auf(v) for k, v in r.get('fields', {}).items()} if 'name' in r else None
class Seite: # wer = Konto (Adresse wer@b.de, Admin ist chef). „neu…“ hat eine unbestätigte Adresse
    def __init__(s, b, wo, wer='chef', w=390, h=844, k=1, scale=1, env='t', ls=None):
        s.ctx = b.new_context(viewport={'width': w, 'height': h}, device_scale_factor=scale, service_workers='block', locale='de-DE', timezone_id='Europe/Berlin', bypass_csp=True, has_touch=True, color_scheme='dark')
        fb = os.path.join(G.WURZEL, 'android-app', 'www', 'fb', ''); H = {'access-control-allow-origin': '*'}
        for f in ('app', 'firestore', 'auth'): s.ctx.route(f'**/firebase-{f}-compat.js', (lambda f: lambda r: r.fulfill(path=fb + f'firebase-{f}-compat.js', content_type='text/javascript', headers=H) if f != 'auth' else r.fulfill(body='', content_type='text/javascript', headers=H))(f))
        def html(r):
            x = r.fetch(); t = re.sub(r' integrity="[^"]*"', '', x.text()); i = t.index('</script>', t.index('firebase-firestore-compat.js')) + 9
            a = G.AUTH.replace('__PORT__', '1').replace('__EMU__', G.EMU).replace('__REG__', '1').replace("const mk=u=>u&&({", "const mk=u=>u&&({").replace('emailVerified:true', "emailVerified:!/^neu/.test(u)").replace('email_verified:true', "email_verified:!/^neu/.test(u)"); t = t[:i] + '<script>' + a + '</script>' + t[i:]
            if k != 1: f = lambda m: m[1] + '%gpx' % (float(m[2]) * k); t = re.sub(r'(font-size:\s*)([0-9.]+)px', f, t)
            r.fulfill(response=x, body=t)
        s.ctx.route(SEITE + wo, html); s.ctx.add_init_script("window.__fehler=[];addEventListener('error',e=>__fehler.push(String(e.message)));addEventListener('unhandledrejection',e=>__fehler.push('Promise: '+(e.reason&&(e.reason.message||e.reason.code)||e.reason)));{const g=HTMLCanvasElement.prototype.getContext;HTMLCanvasElement.prototype.getContext=function(t,...a){return /webgl/.test(t)?null:g.call(this,t,...a)}}")
        s.pg = s.ctx.new_page(); s.wo = SEITE + wo; s.frage = []; s.ja = True; s.pg.on('dialog', lambda d: (s.frage.append(d.message), d.accept() if s.ja else d.dismiss()))
        s.pg.goto(SEITE + 'v.txt'); s.ev("o=>{localStorage.clear();for(const k in o)localStorage.setItem(k,o[k])}", {'ht-onb': '1', 'heimtraining-seen': '999', '__u': wer, 'ht-admin-env': env, **(ls or {})}); s.auf()
    def auf(s): s.pg.goto(s.wo)
    def ev(s, js, *a): return s.pg.evaluate(js, *a)
    def bis(s, js, a=None, ms=9000):
        try: s.pg.wait_for_function(js, arg=a, timeout=ms, polling=40); return True
        except Exception: return False
    def text(s, q='#app'): return s.ev("q=>{const e=document.querySelector(q);return e?e.innerText:''}", q)
    def sieht(s, t, q='body', ms=9000): return s.bis("([q,t])=>{const e=document.querySelector(q);return e&&e.innerText.includes(t)}", [q, t], ms)
    def k(s, q, w=60): s.ev("q=>{const e=document.querySelector(q);if(!e)throw Error('fehlt: '+q);e.click()}", q); s.pg.wait_for_timeout(w)
    def tab(s, t): s.ev("t=>{const b=document.createElement('button');b.dataset.a='tab';b.dataset.v=t;document.querySelector('#app').append(b);b.click();b.remove()}", t); s.pg.wait_for_timeout(60) # jede Seite, auch die in den Menüs
    def wert(s, q, v): s.ev("([q,v])=>{const e=document.querySelector(q);if(!e)throw Error('fehlt: '+q);e.value=v;e.dispatchEvent(new Event('input',{bubbles:true}))}", [q, v])
    def toast(s, t, ms=9000): s.ruhe(); return s.sieht(t, '#toast', ms) # erst fertig speichern lassen, sonst zählt die Meldung von vorher
    def meld(s): return s.text('#toast')
    def ruhe(s): return s.bis("()=>!document.body.classList.contains('zu')")
    def wohin(s, e): s.k(f'[data-a=env][data-v={e}]'); return s.bis("()=>!document.querySelector('#tabs').hidden&&!document.querySelector('#app').innerText.includes('Lädt')")
    def da(s): return s.bis("()=>!document.querySelector('#tabs').hidden")
    def zu(s): f = s.ev('window.__fehler||[]'); s.ctx.close(); return f
    def tu(s, a, w=120, **d): s.ev("([a,d])=>{const b=document.createElement('button');b.dataset.a=a;Object.assign(b.dataset,d);document.querySelector('#page').append(b);b.click();b.remove()}", [a, d]); s.pg.wait_for_timeout(w)
P0 = {'plus': [2.99, 24.99], 'pro': [5.99, 49.99]}; C0 = json.load(open('demo.json'))['cfg']; C0 = dict(C0, uhr=None, ok={'v': 9, 't': 1}, set=dict(C0.get('set') or {}, start=1)); FLAGS = ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--proxy-server=direct://', '--disable-features=LocalNetworkAccessChecks,PrivateNetworkAccessChecks,BlockInsecurePrivateNetworkRequests', '--disable-web-security']
MEIN = lambda uid, **k: dict({'uid': uid, 'per': 'm', 'price': 2.99, 'since': JETZT - TAG, 'test': True, 'trial': False, 'renew': True}, **k)
tage = lambda ms: round((ms - JETZT) / TAG)

SEITEN = ('home', 'users', 'app', 'geld', 'more', 'meld', 'msg', 'chal', 'upd', 'feat', 'aus', 'ki', 'price', 'promo', 'rech', 'ios', 'droid', 'weg', 'legal', 'ueb', 'prot', 'sich', 'konto')
def bedien(b):
    leer(); lege(**{'test_config/app': {'test': True, 'price': P0, 'banner': 'alt', 'trial': 7, 'droid': {'pruef': 'https://a.workers.dev/test', 'kauf': False}}, 'config/app': {'test': True, 'price': {'plus': [3.99, 34.99], 'pro': [6.99, 69.99]}, 'banner': 'ECHT'}, 'test_meta/u1': {'last': JETZT}, 'test_meta/u2': {'last': JETZT - 9 * TAG}, 'test_pub/u1': {'name': 'Max', 'code': 'K7M2QX'}, 'test_fcodes/K7M2QX': {'uid': 'u1'},
        'test_subs/kauf1': {'uid': 'kauf1', 'tier': 'plus', 'per': 'm', 'price': 2.99, 'since': JETZT, 'until': JETZT + 20 * TAG, 'renew': True, 'play': True, 'gift': False}}); vor = lies('config/app')
    a = Seite(b, 'admin/index.html'); ok('Master-App öffnet sich', a.da() and 'Übersicht' in a.text(), a.text()); ok('sie sagt, welche Seite offen ist', 'Hier kannst du alles ausprobieren' in a.text())
    # Preise
    alt = Seite(b, 'admin/index.html'); alt.da(); alt.tab('price'); a.tab('price'); C = lambda: lies('test_config/app')
    a.wert('input[data-k="plus.0"]', '3,49'); a.k('[data-a=priceSave]'); ok('Preis mit Komma', a.toast('Gespeichert') and C()['price'] == {'plus': [3.49, 24.99], 'pro': [5.99, 49.99]}, C()); a.ruhe()
    for v in ('0', '', 'abc', '-5', '2,999', '12345'): a.wert('input[data-k="pro.0"]', v); a.k('[data-a=priceSave]'); ok(f'Preis „{v}“ abgelehnt, Eingabe bleibt stehen', 'geht nicht als Preis' in a.meld() and C()['price']['pro'][0] == 5.99 and a.ev("document.querySelector('input[data-k=\"pro.0\"]').value") == v, a.meld())
    a.tab('home'); ok('Hinweis auf nicht gespeicherte Änderung', 'noch nicht gespeichert' in a.meld(), a.meld()); a.tab('price'); ok('Eingabe überlebt den Wechsel der Seite', a.ev("document.querySelector('input[data-k=\"pro.0\"]').value") == '12345')
    a.wert('input[data-k="pro.0"]', '5,99'); a.wert('#trial', '1,5'); a.k('[data-a=priceSave]'); ok('Testtage nur ganze Zahlen', 'ganze Zahl' in a.meld(), a.meld()); a.wert('#trial', '14'); a.k('[data-a=priceSave]'); a.toast('Gespeichert'); a.ruhe()
    alt.wert('input[data-k="pro.1"]', '39,99'); alt.k('[data-a=priceSave]'); alt.toast('Gespeichert'); c = C(); ok('altes Fenster setzt neue Preise und Testtage nicht zurück', c['price'] == {'plus': [3.49, 24.99], 'pro': [5.99, 39.99]} and c['trial'] == 14 and c['banner'] == 'alt', c)
    a.tab('feat'); alt.tab('feat'); a.k('[data-a=featSet][data-k=gps][data-v=free]'); a.toast('Geändert'); a.ruhe(); alt.k('[data-a=featSet][data-k=sleep][data-v=pro]'); alt.toast('Geändert'); ok('altes Fenster setzt Funktionen nicht zurück', C()['feat'] == {'gps': 'free', 'sleep': 'pro'}, C()); alt.zu()
    # Codes
    a.tab('promo'); neu = lambda **f: [a.wert('#' + k, v) for k, v in dict({'pc': 'SOMMER25', 'pv': '25', 'pm': '', 'pe': ''}, **f).items()] and a.k('[data-a=pAdd]')
    gestern = (D.date.today() - D.timedelta(2)).isoformat()
    for f, t in (({'pc': 'KURZ'}, '6 bis 20'), ({'pc': 'X' * 60}, '6 bis 20'), ({'pv': '0'}, '1 bis 100'), ({'pv': '101'}, '1 bis 100'), ({'pv': '12,5'}, '1 bis 100'), ({'pm': '-3'}, 'Wie oft'), ({'pe': gestern}, 'Vergangenheit')): neu(**f); ok(f'Code abgelehnt: {str(f)[:40]}', t in a.meld(), a.meld())
    neu(pm='1'); a.k('[data-a=pAdd]') if a.ev("!!document.querySelector('[data-a=pAdd]')") else None; ok('Code angelegt', a.toast('SOMMER25 angelegt') and a.sieht('0 / 1 eingelöst'), a.text()); c = lies('test_promo/SOMMER25'); ok('Code stimmt', {k: c[k] for k in ('on', 'used', 'pct', 'max')} == {'on': True, 'used': 0, 'pct': 25, 'max': 1}, c); a.ruhe()
    lege(**{'test_promo/WOANDERS1': {'on': True, 'pct': 50, 'used': 3}}); neu(pc='WOANDERS1'); ok('ein Code aus einem anderen Fenster wird nicht überschrieben', a.toast('gibt es schon') and lies('test_promo/WOANDERS1')['pct'] == 50, a.meld()); a.ruhe()
    a.k('[data-a=pTog][data-id=SOMMER25]'); ok('Code ausschalten', a.sieht('Einschalten') and lies('test_promo/SOMMER25')['on'] is False); a.ruhe(); a.ja = False; a.k('[data-a=pDel][data-id=SOMMER25]'); ok('Löschen fragt nach', 'SOMMER25' in a.frage[-1] and lies('test_promo/SOMMER25')); a.ja = True; a.k('[data-a=pDel][data-id=SOMMER25]'); a.toast('Gelöscht'); ok('Code gelöscht', lies('test_promo/SOMMER25') is None); a.ruhe()
    # Leute
    a.tab('users'); a.wert('#su', 'k7m2'); ok('Suche nach dem Freundescode', '1 von 3 gefunden' in a.text('#ul') and 'Max' in a.text('#ul'), a.text('#ul')); a.wert('#su', '')
    for v, t in (('ZZZZZZ', 'Freundescode gibt es nicht'), ('gibtesnicht123', 'Person gibt es nicht'), ('a/b/c', 'Person gibt es nicht'), ('', 'Trag zuerst')): a.wert('#gid', v); a.k('[data-a=gift]'); ok(f'Schenken an „{v}“: klare Meldung', a.toast(t, 4000), a.meld())
    a.wert('#gid', 'k7m2qx'); a.wert('#gm', '99'); a.k('[data-a=gift]'); ok('höchstens 24 Monate', '1 bis 24' in a.meld()); a.wert('#gm', '2'); a.ev("document.querySelector('#gt').value='pro'"); a.k('[data-a=gift]'); ok('Schenken nennt Person und Ende', a.toast('„Max“ hat jetzt Pro bis'), a.meld()); s = lies('test_subs/u1'); ok('Geschenk steht richtig drin', s['gTier'] == 'pro' and tage(s['gBis']) == 61 and s['gift'], s); a.ruhe(); a.sieht('Geschenk', '#ul')
    a.k('[data-a=person][data-id=kauf1]'); a.wert('#gm', '1'); a.ev("document.querySelector('#gt').value='pro'"); a.k('[data-a=gift]'); a.toast('Die Person hat jetzt Pro'); s = lies('test_subs/kauf1'); ok('Geschenk neben einem gekauften Abo lässt den Kauf stehen', s['tier'] == 'plus' and s['renew'] and s['play'] and s['gTier'] == 'pro', s); a.ruhe(); a.sieht('Google Play', '#ul')
    a.bis("()=>document.querySelector('#app').innerText.includes('Geschenk beenden')"); a.k('[data-a=subEnd][data-id=kauf1]'); a.toast('Beendet'); s = lies('test_subs/kauf1'); ok('Beenden nimmt dort nur das Geschenk weg', s['gBis'] == 0 and s['until'] > JETZT + 19 * TAG, s); a.ruhe(); a.bis("()=>document.querySelector('#app').innerText.includes('Abo beenden')"); a.k('[data-a=subEnd][data-id=kauf1]'); ok('gekauftes Abo: Hinweis auf Google Play', 'Play Console' in a.frage[-1], a.frage)
    # KI-Dienst, Impressum, Ankündigung
    a.ctx.route('https://ki.probe.workers.dev/**', lambda r: r.fulfill(body='KI-Coach von Mantaro', headers={'access-control-allow-origin': '*'})); a.ctx.route('https://falsch.workers.dev/**', lambda r: r.fulfill(body='x', headers={'access-control-allow-origin': '*'})); a.tab('price')
    a.tab('ki')
    for v, t in (('https://boese.de', 'auf workers.dev enden'), ('https://falsch.workers.dev', 'antwortet der KI-Dienst nicht')): a.wert('#kiadr', v); a.k('[data-a=kiSave]'); ok('KI-Adresse abgelehnt: ' + v, a.sieht(t, '#ki') and 'ki' not in C(), a.text('#ki'))
    a.wert('#kiadr', 'https://ki.probe.workers.dev/'); a.k('[data-a=kiSave]'); ok('KI-Dienst verbunden', a.sieht('Verbunden', '#ki') and C()['ki'] == 'https://ki.probe.workers.dev', C()); a.ruhe(); a.tab('droid'); a.k('[data-a=droidKi][data-v="1"]'); a.toast('Gespeichert'); a.ruhe(); ok('KI in Android an, Rest bleibt', C()['droid'] == {'pruef': 'https://a.workers.dev/test', 'kauf': False, 'ki': True}, C())
    a.tab('legal'); ok('Impressum: was fehlt, steht da', 'Es fehlt noch: Name, Straße, Ort, E-Mail' in a.text()); a.wert('[data-i=mail]', 'keine'); a.k('[data-a=impSave]'); ok('falsche E-Mail abgelehnt', 'stimmt nicht' in a.meld()); [a.wert(f'[data-i={k}]', v) for k, v in {'name': 'Erika Muster', 'street': 'Musterweg 1', 'city': '70000 Musterstadt', 'mail': 'hallo@beispiel.de'}.items()]; a.k('[data-a=impSave]'); ok('Impressum vollständig', a.sieht('Vollständig') and C()['imp']['name'] == 'Erika Muster', a.text())
    # Kein Netz: sofort eine Meldung, nichts geht verloren, nichts geht später heimlich raus
    a.ruhe(); a.tab('msg'); a.wert('#ban', 'Ohne Netz'); a.ctx.set_offline(True); a.k('[data-a=banSave]'); ok('ohne Netz: Meldung, Eingabe bleibt', 'Keine Verbindung' in a.meld() and a.ev("document.querySelector('#ban').value") == 'Ohne Netz', a.meld()); a.k('[data-a=neu]'); ok('Neu laden ohne Netz behält die Seite', 'letzten Stand' in a.meld() and 'Nachricht an alle' in a.text(), a.meld()); a.ctx.set_offline(False); a.pg.wait_for_timeout(700); ok('und es wird nichts nachgeschickt', C()['banner'] == 'alt', C())
    a.k('[data-a=banSave]'); a.toast('Veröffentlicht', 20000); ok('mit Netz klappt es', C()['banner'] == 'Ohne Netz', C()); ok('Die echte Seite blieb unberührt', lies('config/app') == vor, lies('config/app'))
    a.ruhe(); a.wert('#ban', 'Doppelt'); n = a.ev("()=>{let n=0;const o=__db.runTransaction.bind(__db);__db.runTransaction=f=>{n++;return o(f)};const k=document.querySelector('[data-a=banSave]');k.click();k.click();k.click();return n}"); a.ruhe(); ok('dreimal getippt, einmal gespeichert', n == 1 and C()['banner'] == 'Doppelt', n)
    a.ev("()=>{const o=__db.runTransaction;__db.runTransaction=()=>{__db.runTransaction=o;return Promise.reject({code:'unauthenticated'})}}"); a.wert('#ban', 'x'); a.k('[data-a=banSave]'); ok('Sitzung abgelaufen: klare Meldung', a.toast('Anmeldung ist abgelaufen') and C()['banner'] == 'Doppelt', a.meld()); a.wert('#ban', 'Doppelt')
    # Schnelles Hin und Her: nie die Daten der einen Seite unter dem Namen der anderen
    a.ruhe(); a.tab('home'); [a.k(f'[data-a=env][data-v={v}]', 0) for v in 'ltltl']; a.bis("()=>!document.querySelector('#app').innerText.includes('Lädt')"); a.tab('msg'); a.bis("()=>!document.querySelector('#app').innerText.includes('Lädt')&&document.querySelector('#ban')&&document.querySelector('#ban').value"); a.pg.wait_for_timeout(500); ok('Umschalten: echte Seite zeigt echte Werte', a.ev("document.querySelector('#ban').value") == 'ECHT' and 'Das sehen alle' in a.text(), a.text()[:200]); f = a.zu(); ok('keine Fehler im Code', not f, f)
    x = Seite(b, 'admin/index.html'); x.ctx.route('**/firebase-*-compat.js', lambda r: r.abort()); x.auf(); ok('Firebase nicht erreichbar: Meldung statt leerer Seite', 'Keine Verbindung' in x.text(), x.text()); x.zu()
    for w, t in (('u7', 'hat hier keinen Zugriff'), ('neu7', 'noch nicht bestätigt')): x = Seite(b, 'admin/index.html', wer=w); ok(f'Konto {w}: {t}', x.sieht(t) and x.ev("document.querySelector('#tabs').hidden"), x.text()); x.zu()

def fremd(b):
    X = '<img src=x onerror="window.__boese=1">'; lang = 'W' * 5000; leer(); D1 = {'test_config/app': {'test': True}, 'test_config/admin': {'x': 1}}
    boese = [{'tier': X, 'until': X, 'price': X, 'promo': X}, {'tier': 'constructor', 'until': -5, 'since': {'a': 1}, 'per': 7}, {}, {'tier': 'pro', 'until': 1e300, 'price': 1e300, 'since': 1e300, 'promo': lang, 'test': True}, {'tier': 'plus', 'until': '2027', 'gift': 'ja', 'play': 1, 'renew': 'x'}, {'gTier': '__proto__', 'gBis': JETZT * 2, 'refBis': 'x'}]
    for i, s in enumerate(boese): D1[f'test_subs/boese{i}'] = s; D1[f'test_pub/boese{i}'] = {'name': [X, lang, 5, None, {'a': 1}, 'Ä' * 20][i], 'code': X}; D1[f'test_meta/boese{i}'] = {'last': [X, -1, 1e300, None, {'a': 1}, JETZT][i]}
    for i in range(500): D1[f'test_meta/person{i:020d}abcdefg'] = {'last': JETZT - i * 1e7}; D1[f'test_subs/person{i:020d}abcdefg'] = MEIN('x', tier='plus', until=JETZT + TAG * 30)
    for i in range(60): D1[f'test_meldungen/m{i:019d}'] = {'art': 'ki', 'grund': 'falsch', 'frage': X, 'antwort': lang[:4000 if i < 3 else 40], 'at': JETZT - i}
    D1['test_meldungen/n1'] = {'art': 'name', 'grund': X, 'name': X, 'wen': 'boese0', 'at': X}; D1['test_meldungen/n2'] = {'art': 'name', 'grund': 'jemand', 'name': 'Max', 'wen': '../../config/app', 'at': JETZT}; D1['test_meldungen/n3'] = {'art': ['x'], 'antwort': 7}; D1['test_promo/KAPUTT'] = {'pct': X, 'months': X, 'max': X, 'used': X, 'exp': X, 'tier': X}
    lege(**D1); a = Seite(b, 'admin/index.html', w=320, h=700); ok('500 Leute und kaputte Einträge: Seite öffnet sich', a.da() and (a.tab('meld') or a.sieht('Meldungen (63)')), a.text()[:300]); s = ''
    for t in SEITEN:
        a.tab(t); s += a.text(); w = a.ev("()=>{const W=innerWidth;return [document.documentElement.scrollWidth,[...document.querySelectorAll('#app *')].filter(e=>e.getClientRects().length&&e.getBoundingClientRect().right>W+1).slice(0,3).map(e=>e.className+':'+e.innerText.slice(0,30))]}"); ok(f'320 Pixel, {t}: nichts ragt hinaus', w[0] <= 320 and not w[1], w)
    ok('nichts Fremdes wird ausgeführt', not a.ev('window.__boese') and a.ev("document.querySelectorAll('#app img,#app [onerror],#app script').length") == 0); m = re.search(r'undefined|NaN|null|Invalid|\[object|Infinity|.{0,30}\d{8} ?€', s); ok('kein Unsinn im Text', not m, m)
    a.tab('users'); a.wert('#su', 'person00000000000000000499'); ok('Suche findet auch Nummer 499', '1 von 506 gefunden' in a.text('#ul'), a.text('#ul')[:200]); f = a.zu(); ok('keine Fehler im Code', not f, f)
    a = Seite(b, 'admin/index.html', k=1.5); a.da()
    for t in SEITEN: a.tab(t); w = a.ev("()=>{const W=innerWidth;return [document.documentElement.scrollWidth,[...document.querySelectorAll('#app *')].filter(e=>e.getClientRects().length&&e.getBoundingClientRect().right>W+1).slice(0,3).map(e=>e.className+':'+e.innerText.slice(0,30))]}"); ok(f'150 % Schrift, {t}: nichts ragt hinaus', w[0] <= 390 and not w[1], w)
    a.zu()

# Was in der Master-App eingestellt wird, muss in der App ankommen, und zwar nur auf der gewählten Seite
# Was die Master-App seit Version 36 dazu kann: Nachricht, Challenge, Notschalter, Update-Hinweis, viele Codes, viele Geschenke, Gruß, Liste, Protokoll, Übernehmen, Sicherung
def neues(b):
    leer(); T = lambda n: time.strftime('%Y-%m-%d', time.localtime(time.time() + n * 86400)); mo = T(-time.localtime().tm_wday)
    lege(**{'test_config/app': {'test': True, 'price': P0, 'trial': 14, 'sonst': 5}, 'config/app': {'test': True, 'price': {'plus': [3.99, 34.99], 'pro': [6.99, 69.99]}, 'banner': 'ECHT'}, 'test_meta/u1': {'last': JETZT, 'ver': 36}, 'test_meta/u2': {'last': JETZT - 9 * TAG, 'ver': 33}, 'test_meta/u3': {'last': JETZT - 60 * TAG, 'ver': 33},
        'test_pub/u1': {'name': 'Max', 'code': 'K7M2QX', 'wk': mo, 'pts': 320, 'sets': 24, 'days': 3, 'lvl': 7, 'rank': 'Silber', 'streak': 12}, 'test_pub/u2': {'name': '=Lena', 'code': 'AAAAAA', 'wk': '2020-01-06', 'pts': 9, 'sets': 9}, 'test_subs/u2': {'uid': 'u2', 'tier': 'pro', 'gift': True, 'until': JETZT + 400 * TAG, 'gTier': 'pro', 'gBis': JETZT + 400 * TAG, 'since': JETZT}})
    lege(**{'test_users/u1/docs/cfg': dict(C0, ex=C0['ex']), f'test_users/u1/docs/m-{T(0)[:7]}': {'u': JETZT, 'del': [], 'e': [{'id': f'z{i}', 'd': T(0), 'x': x, 'v': v, 't': JETZT - 9000 + i, 'f': 2} for i, (x, v) in enumerate((('pu', 20), ('pu', 11), ('su', 30), ('pl', 60)))]}})
    C = lambda: lies('test_config/app'); a = Seite(b, 'admin/index.html'); ok('Übersicht: Zahlen', a.da() and all(x in a.text() for x in ('1 von 3 aktiv in 7 Tagen', 'Version 36', 'Max', '320 P', 'Alles ruhig')) and 'Lena' not in a.text(), a.text())
    a.bis("()=>document.querySelector('#kw')"); a.pg.wait_for_timeout(400); v = lies('test_meta/verlauf'); ok('Der heutige Stand wird gemerkt', v and v['t'].get(T(0), {}).get('k') == 3 and v['t'][T(0)]['w'] == 1, v); a.k('[data-a=neu]'); a.pg.wait_for_timeout(900); ok('Eigene Listen zählen nicht als Konto', a.ev("document.querySelector('.stat b').innerText") == '3', a.text())
    a.wert('#find', 'challen'); ok('Suche findet Funktionen', 'Ein Ziel, bei dem alle' in a.text('#fund')); a.wert('#find', 'max'); a.k('#fund [data-a=person]'); ok('Suche findet Leute', all(x in a.text() for x in ('Silber', 'K7M2QX', '12 Tage', 'Training, Essen und Gewicht siehst du hier nicht')), a.text())
    a.wert('#gr', 'Hallo <b>'); a.k('[data-a=grAb]'); ok('Gruß ohne spitze Klammern', 'ohne die Zeichen' in a.meld()); a.wert('#gr', 'Danke fürs Testen!'); a.k('[data-a=grAb]'); ok('Gruß gespeichert', a.toast('Abgeschickt') and lies('test_namen/u1')['gruss']['t'] == 'Danke fürs Testen!'); a.ruhe()
    a.k('[data-a=stern]'); a.tab('users'); a.k('[data-a=filt][data-v=stern]'); ok('Gemerkte Leute', '1 von 3 gefunden' in a.text('#ul') and 'Max' in a.text('#ul'), a.text('#ul')); a.k('[data-a=filt][data-v=weg]'); ok('Länger weg', '1 von 3 gefunden' in a.text('#ul')); a.k('[data-a=filt][data-v=alle]')
    a.k('[data-a=gAlleUm]'); a.ev("document.querySelector('#gt').value='plus'"); a.k('[data-a=giftAlle]'); ok('Allen schenken, Besseres bleibt', a.toast('2 Leute haben jetzt Plus. 1 hatten') and lies('test_subs/u3')['gTier'] == 'plus' and lies('test_subs/u2')['gTier'] == 'pro', a.meld()); a.ruhe()
    a.tab('msg'); a.k('[data-a=vorl][data-v=danke]'); ok('Vorlage und Vorschau', 'Danke, dass du dabei bist' in a.text('#vor')); a.ev("document.querySelector('#mz').value='coach'"); a.wert('#ban', 'Text <i>x</i>'); a.k('[data-a=banSave]'); a.toast('Veröffentlicht'); c = C(); ok('Nachricht gespeichert, Rest bleibt', c['msg']['z'] == 'coach' and c['msg']['k'] == 'Text <i>x</i>' == c['banner'] and c['sonst'] == 5 and c['price'] == P0, c); a.ruhe()
    a.tab('chal'); a.wert('#cz', 'viele'); a.k('[data-a=chalSave]'); ok('Challenge braucht ein Ziel', 'ganze Zahl' in a.meld()); a.wert('#ct', 'Die 50er'); a.wert('#cz', '50'); a.k('[data-a=chalSave]'); a.toast('Challenge ist in der App'); c = C()['chal']; ok('Challenge gespeichert', c['art'] == 'liege' and c['ziel'] == 50 and c['von'] == T(0), c); a.ruhe()
    a.tab('aus'); a.k('[data-a=ausTog][data-v=scan]'); a.toast('Ausgeschaltet'); ok('Notschalter', C()['aus'] == {'scan': True}); a.ruhe(); a.tab('upd'); a.wert('#uv', '99'); a.wert('#uu', 'https://boese.de/app'); a.k('[data-a=updSave]'); ok('Update-Link nur vom App Store', 'apps.apple.com' in a.meld()); a.wert('#uu', 'https://apps.apple.com/de/app/id1'); a.k('[data-a=updSave]'); a.toast('Gespeichert'); ok('Update-Hinweis', C()['neu']['ver'] == 99); a.ruhe()
    x = Seite(b, 'test/index.html', 'u1'); t = x.sieht('Die 50er', '#page', 20000) and x.sieht('Danke fürs Testen!', '#page'); t = x.text('#page'); ok('App: Nachricht, Gruß, Challenge und Update stehen auf „Heute“', all(q in t for q in ('Text <i>x</i>', 'Coach öffnen', 'Danke fürs Testen!', '31 von 50 Liegestütze', 'neue Version', 'Neu laden')), t[:900])
    x.tu('scanOpen'); ok('App: ausgeschaltet heißt Hinweis statt Fenster', 'gerade ausgeschaltet' in x.text('#toast') and not x.ev("!!document.querySelector('#scan-code')"), x.text('#toast')); os.environ.get('HT_BILD') and x.pg.screenshot(path=os.environ['HT_BILD'] + '/app-heute.png')
    n = x.ev("document.querySelectorAll('.kx').length"); [x.k('.kx', 200) for _ in range(n)]; t = x.text('#page'); ok('App: wegtippen', n == 4 and not any(q in t for q in ('Die 50er', 'Danke fürs', 'neue Version')), [n, t[:400]]); x.auf(); x.sieht('Heute', '#page', 20000); x.pg.wait_for_timeout(1200); ok('App: bleibt weg nach dem Neuladen', 'Die 50er' not in x.text('#page')); f = x.zu(); ok('App: keine Fehler', not f, f)
    a.tab('prot'); ok('Protokoll', 'Barcode-Scanner ausgeschaltet' in a.text() and a.ev("document.querySelectorAll('[data-a=protZur]').length") == 4, a.text()); a.k('[data-a=protZur][data-i="1"]'); a.toast('Zurückgenommen'); ok('Zurücknehmen', C()['aus'] == {'scan': False}, C()); a.ruhe(); a.k('[data-a=protZur][data-i="3"]'); a.toast('Zurückgenommen'); ok('Challenge zurückgenommen', C()['chal'] is None, C()); a.ruhe()
    a.tab('ueb'); a.k('[data-a=uebLad]'); ok('Vergleich nennt die Unterschiede', a.sieht('Preise', '#app') and a.sieht('Nachricht', '#app') and a.ev("document.querySelectorAll('[data-a=uebDo]').length") == 3, a.text()); a.k('[data-a=uebDo][data-v=price]'); a.toast('Übernommen'); e = lies('config/app'); ok('Nur die Preise sind übernommen', e['price'] == P0 and e['banner'] == 'ECHT' and 'msg' not in e, e); a.ruhe()
    a.tab('promo'); a.k('[data-a=pKind][data-v=months]'); a.wert('#pn', '51'); a.k('[data-a=pViele]'); ok('höchstens 50 Codes', '1 bis 50' in a.meld()); a.wert('#pn', '12'); a.k('[data-a=pViele]'); a.toast('12 Codes angelegt'); L = a.bis("()=>document.querySelector('#pliste')") and a.ev("document.querySelector('#pliste').value").split(); ok('12 Codes, je einmal', len(L) == 12 and all(lies('test_promo/' + c) ['max'] == 1 for c in L), L); a.ruhe()
    a.tab('weg'); a.k('[data-a=weg][data-v=test]'); a.ruhe(); a.pg.wait_for_timeout(300); ok('Abhaken', 'test' in lies('meta/liste')['h'] and '1 von 13' in a.text(), a.text()[:200]); a.wert('#wn', 'Flyer <b>'); a.k('[data-a=wegNeu]'); a.toast('Hinzugefügt'); ok('Eigener Punkt', 'Flyer <b>' in a.text()); a.ruhe()
    a.tab('rech'); ok('Rechner', 'Die Leute zahlen' in a.text()); [a.wert('#' + k, w) for k, w in {'r1': '100', 'r2': '0', 'r3': '100', 'r4': '0'}.items()]; ok('Rechner stimmt', '427,86 €' in a.text('#rech') and '599,00 €' in a.text('#rech'), a.text('#rech')); a.wert('#r1', 'x'); ok('Rechner: nur Zahlen', 'nur Zahlen' in a.text('#rech'))
    a.tab('ios'); a.k('[data-a=iosTog]'); a.toast('Eingeschaltet'); ok('Abo auf der Testseite zeigen', C()['ios'] == {'kauf': True}); a.ruhe(); a.tab('home'); a.k('[data-a=env][data-v=l]'); a.bis("()=>!document.querySelector('#app').innerText.includes('Lädt')"); a.tab('ios'); ok('Auf der echten Seite geht es noch nicht', not a.ev("!!document.querySelector('[data-a=iosTog]')") and 'Das fehlt noch' in a.text(), a.text()); a.tab('home'); a.k('[data-a=env][data-v=t]'); a.bis("()=>!document.querySelector('#app').innerText.includes('Lädt')")
    a.tab('sich'); a.ev("()=>{navigator.canShare=()=>false}")
    with a.pg.expect_download() as d: a.k('[data-a=sichLeu]')
    t = open(d.value.path(), encoding='utf-8-sig', newline='').read(); ok('Liste: keine Formel aus einem Spitznamen', '"\'=Lena"' in t and t.count('\r\n') == 3, t)
    with a.pg.expect_download() as d: a.k('[data-a=sichEin]')
    f = d.value.path(); lege(**{'test_config/app': {'test': True, 'price': {'plus': [9, 9], 'pro': [9, 9]}}}); urllib.request.urlopen(urllib.request.Request(f'http://127.0.0.1:{G.EMU}/v1/projects/{G.PROJ}/databases/(default)/documents/test_promo/{L[0]}', method='DELETE', headers={'authorization': 'Bearer owner'})); a.k('[data-a=neu]'); a.pg.wait_for_timeout(900)
    g = tempfile.mkdtemp() + '/falsch.json'; open(g, 'w').write('{"a":1}'); a.pg.set_input_files('#datei', g); ok('fremde Datei abgelehnt', a.sieht('keine Sicherung', '#toast')); a.pg.set_input_files('#datei', f); ok('Sicherung eingespielt', a.toast('mit 1 Code') and C()['price'] == P0 and C()['msg']['z'] == 'coach' and lies('test_promo/' + L[0])['months'] == 1, [a.meld(), C()]); a.ruhe()
    a.tab('home'); f = a.zu(); ok('keine Fehler im Code', not f, f)

def app(b):
    for env, v, wo in (('t', 'test_', 'test/'), ('l', '', '')):
        n = 'Testseite: ' if env == 't' else 'Echte Seite: '; leer(); and_ = '' if v else 'test_'; lege(**{v + 'config/app': {'test': True, 'price': P0, 'ios': {'kauf': True}}, and_ + 'config/app': {'test': True, 'banner': 'ANDERE'}, f'{v}users/u1/docs/cfg': C0, f'{v}users/u2/docs/cfg': C0, f'{v}subs/u2': MEIN('u2', tier='pro', until=JETZT + 300 * TAG)}); vor = lies(and_ + 'config/app')
        x = Seite(b, wo, 'u1'); ok(n + 'App läuft', x.sieht('Heute', '#page', 20000) and x.bis("()=>!!window.__db") , x.text('body')[:200]); x.pg.wait_for_timeout(500)
        a = Seite(b, 'admin/index.html', env=env); a.da(); a.tab('price'); a.wert('input[data-k="plus.0"]', '1,49'); a.k('[data-a=priceSave]'); a.toast('Gespeichert'); a.ruhe(); a.tab('feat'); a.k('[data-a=featSet][data-k=gps][data-v=free]'); a.toast('Geändert'); a.ruhe(); a.k('[data-a=featSet][data-k=kamera][data-v=plus]'); a.pg.wait_for_timeout(300); a.ruhe()
        a.tab('msg'); a.wert('#ban', 'Am Samstag <b>Wartung</b>'); a.k('[data-a=banSave]'); a.toast('Veröffentlicht'); a.ruhe(); ganz = env == 't' # Impressum und Code nur einmal, der Weg ist derselbe
        if ganz: a.tab('legal'); [a.wert(f'[data-i={k}]', w) for k, w in {'name': 'Erika Muster', 'street': 'Musterweg 1', 'city': '70000 Musterstadt', 'mail': 'hallo@beispiel.de'}.items()]; a.k('[data-a=impSave]'); a.sieht('Vollständig'); a.ruhe()
        if ganz: a.tab('promo'); a.k('[data-a=pKind][data-v=months]'); a.wert('#pc', 'GRATIS2M'); a.wert('#pv', '2'); a.k('[data-a=pAdd]'); a.toast('angelegt'); a.ruhe()
        x.auf(); ok(n + 'Ankündigung steht auf „Heute“, als Text', x.sieht('Am Samstag <b>Wartung</b>', '#page', 20000), x.text('#page')[:300]); x.tu('aboOpen'); [x.tu('pTog', k='abo_' + k) for k in ('free', 'plus', 'pro')]; t = x.text('#page'); fr, pl, pr = [x.text('.abok.tier-' + k) for k in ('free', 'plus', 'pro')]
        ok(n + 'neuer Preis', '1,49 €' in pl and '5,99 €' in pr, t); ok(n + 'Funktionen sind umgezogen', 'Laufen mit GPS' in fr and 'Laufen mit GPS' not in pl and 'Kamera-Coach' in pl and 'Kamera-Coach' not in pr, [fr, pl]); 
        if ganz: x.tu('info', k='imp', w=500); ok(n + 'Impressum in der App', x.sieht('Erika Muster') and x.sieht('hallo@beispiel.de'), x.text('body')[-400:])
        if ganz: x.tu('close'); x.tu('aboOpen'); x.wert('#promo-in', 'gratis2m'); x.k('#page [data-a=promoCheck]'); ok(n + 'Code wird erkannt', x.sieht('2 Monate', '#sheet'), x.text('#toast') + x.text('#sheet')); [x.k(f'#sheet [data-k={k}]') for k in ('agb', 'par') if x.ev("k=>!!document.querySelector(`#sheet [data-k=${k}]`)", k)]; x.k('#sheet [data-a=payDo]'); x.sieht('Geschenk eingelöst', '#toast'); s = lies(v + 'subs/u1') or {}; x.pg.wait_for_timeout(500); ok(n + 'und eingelöst, der Zähler steht auf 1', s.get('tier') == 'plus' and tage(s['until']) == 61 and lies(v + 'promo/GRATIS2M')['used'] == 1, [s, lies(v + 'promo/GRATIS2M'), x.text('#toast')])
        a.k('[data-a=neu]'); a.pg.wait_for_timeout(500); a.tab('users'); a.wert('#gid', 'u1'); a.ev("document.querySelector('#gt').value='pro'"); a.k('[data-a=gift]'); a.toast('hat jetzt Pro'); a.ruhe(); ok(n + 'Geschenk kommt ohne Neuladen an', x.sieht('Pro geschenkt, endet am', '#page'), x.text('#page')[:200])
        y = Seite(b, wo, 'u2'); y.sieht('Heute', '#page', 20000); y.tu('aboOpen'); ok(n + 'Test-Abo gilt im Testmodus', y.sieht('Pro, verlängert sich', '#page', 4000), y.text('#page')[:200]); a.tab('price'); a.k('[data-a=testSet][data-v="0"]'); a.toast('Gespeichert'); a.ruhe(); a.tab('users'); a.k('[data-a=neu]'); ok(n + 'Testmodus aus: Master-App zeigt das Test-Abo als abgelaufen', a.sieht('abgelaufen', '#ul'), a.text('#ul'))
        y.auf(); y.sieht('Heute', '#page', 20000); y.tu('aboOpen'); ok(n + 'Test-Abo gilt nicht mehr', y.sieht('war nur zum Testen', '#page'), y.text('#page')[:200]); x.auf(); x.sieht('Heute', '#page', 20000); x.tu('aboOpen'); ok(n + 'das Geschenk gilt weiter', x.sieht('Pro geschenkt', '#page'), x.text('#page')[:200]); a.tab('users'); a.k('[data-a=person][data-id=u1]'); a.k('[data-a=subEnd][data-id=u1]'); a.toast('Beendet'); ok(n + 'Geschenk beendet: kommt an', x.bis("()=>!document.querySelector('#page').innerText.includes('Pro geschenkt')"), x.text('#page')[:200])
        ok(n + 'die andere Seite blieb unberührt', lies(and_ + 'config/app') == vor, lies(and_ + 'config/app')); f = [q for s in (a, x, y) for q in s.zu()]; ok(n + 'keine Fehler im Code', not f, f)

# Mit den alten Regeln aus der Zeit vor Version 33 darf die Master-App nicht leer bleiben
def alt(b):
    leer(); lege(**{'test_config/app': {'test': True}, 'test_meta/u1': {'last': JETZT}, 'test_pub/u1': {'name': 'Max', 'code': 'K7M2QX'}, 'test_fcodes/K7M2QX': {'uid': 'u1'}}); a = Seite(b, 'admin/index.html'); ok('alte Regeln: Übersicht mit Hinweis, was fehlt', a.da() and a.sieht('fehlen noch die neuen Regeln') and 'Konten\n1' in a.text(), a.text())
    a.tab('users'); a.wert('#gid', 'K7M2QX'); a.k('[data-a=gift]'); ok('alte Regeln: Schenken geht', a.toast('„Max“ hat jetzt Plus') and lies('test_subs/u1')['gTier'] == 'plus', a.meld()); a.ruhe(); a.tab('msg'); a.wert('#ban', 'Hallo'); a.k('[data-a=banSave]'); a.toast('Veröffentlicht'); ok('alte Regeln: Einstellungen gehen', lies('test_config/app')['banner'] == 'Hallo'); a.ruhe()
    a.tab('promo'); a.wert('#pc', 'ALTEREGEL'); a.k('[data-a=pAdd]'); ok('alte Regeln: Codes gehen', a.toast('angelegt') and lies('test_promo/ALTEREGEL')); f = a.zu(); ok('keine Fehler im Code', not f, f)

if __name__ == '__main__' and TEIL & {'bedien', 'neu', 'app', 'fremd', 'alt'}:
    with sync_playwright() as p:
        b = p.chromium.launch(args=FLAGS)
        for name, f, r in (('bedien', bedien, 'neu'), ('neu', neues, 'neu'), ('app', app, 'neu'), ('fremd', fremd, 'neu'), ('alt', alt, 'alt')):
            if name not in TEIL: continue
            if not globals().get('E') or E[0] != r: globals().get('E') and E[1].terminate(); E = (r, emulator(r))
            t = time.time()
            try: f(b)
            except Exception as x: ok(name + ' lief nicht durch', False, repr(x))
            print(f'       {name}: {time.time() - t:.0f} s')
        b.close()
    print(f'{len(schlecht)} Fehler' if schlecht else 'Master-App: alles in Ordnung'); sys.exit(1 if schlecht else 0)
