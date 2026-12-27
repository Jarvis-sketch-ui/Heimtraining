# Anmelden mit Google mit der ECHTEN Firebase-Bibliothek (10.12.2) gegen den Anmelde- und Datenbank-Emulator, mit den echten Regeln.
# Google selbst ist nachgebaut, der Emulator nimmt erfundene Ausweise an. Spricht nie mit dem echten Projekt.  python3 neu33/googleemu.py
from gbasis import *
import subprocess, tempfile, atexit, glob, signal, urllib.request as R
AP, FP, PR = 18210, 18211, 'demo-ht'; RG = os.path.join(T, '..', 'regeln'); DIR = tempfile.mkdtemp(prefix='ht-gemu-')
open(DIR + '/firestore.rules', 'w').write(open(RG + '/firestore.rules.vorlage', encoding='utf-8').read().replace('ADMIN-MAIL-HIER', 'chef@web.de'))
json.dump({'firestore': {'rules': 'firestore.rules'}, 'emulators': {'auth': {'port': AP, 'host': '127.0.0.1'}, 'firestore': {'port': FP, 'host': '127.0.0.1', 'websocketPort': 18214}, 'hub': {'port': 18212, 'host': '127.0.0.1'}, 'logging': {'port': 18213, 'host': '127.0.0.1'}, 'ui': {'enabled': False}}}, open(DIR + '/firebase.json', 'w'))
j = sorted(glob.glob('/usr/lib/jvm/java-2[5-9]-*/bin')); env = dict(os.environ, PATH=(j[-1] + ':' if j else '') + os.environ['PATH'], NO_UPDATE_NOTIFIER='1', FIREBASE_CLI_DISABLE_ANALYTICS='1')
E = subprocess.Popen([os.path.join(RG, 'node_modules', '.bin', 'firebase'), 'emulators:start', '--only', 'auth,firestore', '--project', PR], cwd=DIR, env=env, stdout=open(DIR + '/log', 'w'), stderr=subprocess.STDOUT, start_new_session=True)
def aus():
    try: os.killpg(E.pid, signal.SIGINT); E.wait(12)
    except Exception:
        try: os.killpg(E.pid, signal.SIGKILL)
        except Exception: pass
atexit.register(aus); signal.signal(signal.SIGTERM, lambda *a: sys.exit(1))
for _ in range(160):
    if 'All emulators ready' in open(DIR + '/log').read(): break
    if E.poll() is not None: break
    time.sleep(.5)
else: E.poll()
if 'All emulators ready' not in open(DIR + '/log').read(): print('FEHLER Emulator startet nicht:', open(DIR + '/log').read()[-900:]); sys.exit(1)
print('Emulator bereit nach', round(time.time() - T0), 's', flush=True)
OP = R.build_opener(R.ProxyHandler({}))
def api(pfad, d=None, m='POST', port=AP): return json.loads(OP.open(R.Request(f'http://127.0.0.1:{port}/{pfad}', method=m, data=json.dumps(d).encode() if d is not None else None, headers={'content-type': 'application/json', 'authorization': 'Bearer owner'}), timeout=20).read() or '{}')
IT = 'identitytoolkit.googleapis.com/v1/'; konten = lambda: {x['localId']: x for x in api(IT + f'projects/{PR}/accounts:query', {}).get('userInfo', [])}
def leeren(): api(f'emulator/v1/projects/{PR}/accounts', m='DELETE'); api(f'emulator/v1/projects/{PR}/databases/(default)/documents', m='DELETE', port=FP)
def konto(mail, pw='richtig1', ok=True): i = api(IT + 'accounts:signUp?key=x', {'email': mail, 'password': pw, 'returnSecureToken': True})['localId']; ok and api(IT + f'projects/{PR}/accounts:update', {'localId': i, 'emailVerified': True}); return i
def cfg(uid, kg): api(f'v1/projects/{PR}/databases/(default)/documents/test_users/{uid}/docs/cfg', {'fields': {'u': {'integerValue': '5'}, 'ok': {'mapValue': {'fields': {'v': {'integerValue': '9'}, 't': {'integerValue': '1'}}}}, 'set': {'mapValue': {'fields': {'start': {'integerValue': '1'}, 'tour': {'integerValue': '1'}}}}, 'weight': {'arrayValue': {'values': [{'mapValue': {'fields': {'d': {'stringValue': '2026-12-01'}, 'kg': {'integerValue': str(kg)}}}}]}}}}, 'PATCH', FP)
def docs(uid): return [x['name'].split('/')[-1] for x in api(f'v1/projects/{PR}/databases/(default)/documents/test_users/{uid}/docs', m='GET', port=FP).get('documents', [])]
arten = lambda uid: sorted(p['providerId'] for p in konten()[uid].get('providerUserInfo', []))
LIB = os.path.join(tempfile.gettempdir(), 'ht-fb-10.12.2'); os.makedirs(LIB, exist_ok=True)
for f in ('app', 'auth', 'firestore'):
    z = f'{LIB}/firebase-{f}-compat.js'
    if not os.path.exists(z): open(z, 'wb').write(R.urlopen(f'https://www.gstatic.com/firebasejs/10.12.2/firebase-{f}-compat.js', timeout=60).read())
def um(t): # nur Projekt und Ziel umbiegen, sonst dieselbe Seite. Die Bibliothek prüft der Browser weiter mit ihrer Prüfsumme
    for a, b in (("projectId: 'heimtraining-d3218'", f"projectId: '{PR}'"), ): assert t.count(a) == 1; t = t.replace(a, b)
    k = f".useEmulator('http://127.0.0.1:{AP}', {{ disableWarnings: true }})"
    z = 'FB.auth = ap.auth(); FB.db = ap.firestore();'
    if z in t: return t.replace(z, f"FB.auth = ap.auth(); FB.auth{k}; FB.db = ap.firestore(); FB.db.useEmulator('127.0.0.1', {FP});")
    if 'FB.auth = firebase.auth(); FB.db = firebase.firestore();' in t: return t.replace('FB.auth = firebase.auth(); FB.db = firebase.firestore();', f"FB.auth = firebase.auth(); FB.auth{k}; FB.db = firebase.firestore(); FB.db.useEmulator('127.0.0.1', {FP});")
    a = 'const auth = firebase.auth(), db = firebase.firestore();'; assert t.count(a) == 1; return t.replace(a, a + f" auth{k}; db.useEmulator('127.0.0.1', {FP});")
with sync_playwright() as p:
    b = p.chromium.launch(args=['--proxy-server=direct://', '--disable-web-security', '--use-angle=swiftshader', '--enable-unsafe-swiftshader']); fremd = []
    class Geraet:
        def __init__(s):
            s.ctx = b.new_context(viewport={'width': 390, 'height': 844}, service_workers='block', bypass_csp=True, locale='de-DE', has_touch=True); s.ctx.add_init_script("localStorage.setItem('ht-onb','1');localStorage.setItem('heimtraining-seen','999')")
            s.ctx.on('request', lambda r: fremd.append(r.url) if re.search(r'(identitytoolkit|securetoken|firestore)\.googleapis\.com/', r.url) and '127.0.0.1' not in r.url else None)
            s.ctx.route('**/*.googleapis.com/**', lambda r: r.continue_() if r.request.url.startswith('http://127.0.0.1') else r.abort()); s.ctx.route('**/fb/firebase-*', lambda r: r.fulfill(path=LIB + '/' + r.request.url.split('/')[-1], content_type='text/javascript', headers={'access-control-allow-origin': '*'}))
            kennung(s.ctx, r'/(test|admin)/(index\.html)?(\?.*)?$', dazu=um); s.G = Google(s.ctx); s.pg = s.ctx.new_page(); s.pg.on('dialog', lambda d: d.accept()); s.F = []; s.pg.on('requestfailed', lambda r: s.F.append((r.url[:120], r.failure))); s.pg.on('console', lambda m: s.F.append(m.text[:200]) if m.type == 'error' else None)
        def ev(s, js, *a): return s.pg.evaluate(js, *a)
        def auf(s, adr=S0 + 'test/', bis="!!document.querySelector('#auth .gbtn')"): s.pg.goto(adr); return warte(s, bis, 20)
        def tu(s, a, bis, z=20): s.ev("a=>{let e=document.querySelector(`[data-a=${a}]`);if(!e||!e.getClientRects().length){e=document.createElement('button');e.dataset.a=a;e.dataset.t='more';document.querySelector('#page').append(e);e.click();e.remove()}else e.click()}", a); return warte(s, bis, z)
        def pw(s, m, w='richtig1'): s.pg.fill('#fb-mail', m); s.pg.fill('#fb-pass', w); return s.tu('fbSubmit', drin)
        def t(s, q='#auth'): return s.ev("q=>(document.querySelector(q)||{}).innerText||''", q).replace('\n', ' ')
        def zu(s): s.ctx.close()
    drin = "document.querySelector('#auth').hidden&&!document.querySelector('#auth').classList.contains('out')"; frage = "!!document.querySelector('[data-a=gNeu]')"; login = "!document.querySelector('#auth').hidden&&!!document.querySelector('#fb-pass')"; zeile = "((document.querySelector('#gzeile')||{}).innerText||'')"
    # neues Konto, Neustart, anlegen
    leeren(); g = Geraet(); g.auf(); r = g.tu('gAnmelden', frage); K = konten(); ok('neue Google-Adresse: Frage, keine Daten angelegt', r and len(K) == 1 and not docs(list(K)[0]), (g.t(), K, g.F)); g.pg.reload(); ok('Neustart: Frage kommt wieder', warte(g, frage, 20), g.t()); g.tu('gNeu', drin); ok('neues Konto ist offen', g.ev(drin) and warte(g, "!!document.querySelector('#zust')", 15), g.t()); g.zu()
    # schon ein Konto mit anderer Adresse: löschen, Passwort, verbinden
    leeren(); alt = konto('max@web.de'); cfg(alt, 80); g = Geraet(); g.auf(); g.tu('gAnmelden', frage); n = len(konten()); g.tu('gSchon', login); ok('leeres Konto ist wieder gelöscht', n == 2 and list(konten()) == [alt], g.t()); r = g.pw('max@web.de'); warte(g, "0", 1.5); ok('Passwort-Anmeldung verbindet Google', r and arten(alt) == ['google.com', 'password'] and konten()[alt]['email'] == 'max@web.de', (g.t(), konten()))
    warte(g, "/80/.test(localStorage.getItem('heimtraining-v1:'+localStorage.getItem('heimtraining-v1:last'))||'')", 12); ok('Daten des alten Kontos sind da', '"kg":80' in g.ev("JSON.stringify(localStorage)").replace('\\', '')); g.zu(); g = Geraet(); g.auf(); r = g.tu('gAnmelden', drin); ok('zweites Gerät: Google führt ins selbe Konto', r and g.ev("localStorage.getItem('heimtraining-v1:last')") == alt, g.t())
    # trennen, verbinden, fremd
    g.tu('tab', f"/Verbunden mit neu@gmail/.test({zeile})"); g.tu('gTrennFrag', "!!document.querySelector('#sheet [data-a=gTrenn]')"); g.tu('gTrenn', f"/Verbinden/.test({zeile})"); ok('trennen', arten(alt) == ['password'], konten()); fr = api(IT + 'accounts:signInWithIdp?key=x', {'postBody': 'id_token=' + token('', 'fremd@gmail.com', '555') + '&providerId=google.com', 'requestUri': 'http://localhost', 'returnSecureToken': True})['localId']
    g.G.wer = ('fremd@gmail.com', '555'); g.tu('gVerbinden', "!!document.querySelector('#page [role=alert]')"); ok('Google-Konto gehört schon jemand anderem', 'anderen Mantaro-Konto' in g.t('#page') and arten(alt) == ['password'] and len(konten()) == 2, g.t('#page')[:300]); g.G.wer = ('zwei@gmail.com', '556'); warte(g, "0", .5); g.tu('gVerbinden', f"/Verbunden mit zwei@gmail/.test({zeile})"); ok('verbinden, E-Mail des Kontos bleibt', arten(alt) == ['google.com', 'password'] and konten()[alt]['email'] == 'max@web.de', (konten(), g.t('#page')[:300])); g.zu()
    # gleiche Adresse: bestätigt und nicht bestätigt
    leeren(); alt = konto('max@gmail.com'); cfg(alt, 81); g = Geraet(); g.G.wer = ('max@gmail.com', '100'); g.auf(); r = g.tu('gAnmelden', drin); ok('gleiche Adresse: verbunden, uid bleibt, Passwort bleibt', r and list(konten()) == [alt] and arten(alt) == ['google.com', 'password'], (g.t(), konten())); g.zu()
    leeren(); alt = konto('max@gmail.com', ok=False); g = Geraet(); g.G.wer = ('max@gmail.com', '100'); g.auf(); g.tu('gAnmelden', f"({drin})||({frage})"); ok('gleiche, nie bestätigte Adresse: uid bleibt', list(konten()) == [alt], (g.t(), konten())); print('       Anmeldewege danach:', arten(alt)); g.zu()
    # Konto löschen mit Google
    leeren(); g = Geraet(); g.G.wer = ('nur@gmail.com', '200'); g.auf(); g.tu('gAnmelden', frage); uid = list(konten())[0]; cfg(uid, 82); g.pg.reload(); ok('inzwischen Daten da: keine Frage mehr', warte(g, drin, 20)); warte(g, "0", 1.5); g.tu('delAccAsk', "!!document.querySelector('#sheet [data-a=gLoesch]')"); g.G.wer = ('neu@gmail.com', '900'); g.tu('gLoesch', "!!document.querySelector('#sheet [role=alert]')"); ok('bestätigen mit anderem Google-Konto abgelehnt', 'anderes Google-Konto' in g.t('#sheet') and list(konten()) == [uid], (g.t('#sheet'), konten()))
    g.G.wer = ('nur@gmail.com', '200'); g.tu('gLoesch', "!!document.querySelector('#sheet [data-a=delAccDo]')"); ok('bestätigt, noch nichts gelöscht', list(konten()) == [uid] and 'cfg' in docs(uid), g.t('#sheet')); g.tu('delAccDo', login, 30); ok('endgültig gelöscht: Konto und Daten', not konten() and not docs(uid), (g.t('#sheet'), konten(), docs(uid))); g.zu()
    # Master-App mit den echten Regeln: Admin-Mail zählt, auch wenn das Google-Konto eine andere Adresse hat
    leeren(); chef = konto('chef@web.de'); g = Geraet(); g.G.wer = ('chef.privat@gmail.com', '1'); kn = "!!document.querySelector('.gbtn:not(:disabled)')"; klick = "document.querySelector('.gbtn').click()"; g.auf(S0 + 'admin/', kn); g.ev(klick); warte(g, "!!document.querySelector('#app [role=alert]')", 20); ok('Master-App: neues Google-Konto entsteht nicht', list(konten()) == [chef] and 'Verbinden' in g.t('#app'), (g.t('#app'), konten()))
    g.auf(); g.pw('chef@web.de'); warte(g, "0", 1.5); g.tu('tab', f"/Verbinden/.test({zeile})"); g.tu('gVerbinden', f"/Verbunden mit chef/.test({zeile})"); g.ev("firebase.auth().signOut()"); warte(g, "0", .6); g.auf(S0 + 'admin/', kn); g.ev(klick); ok('Master-App: verbundener Admin kommt hinein', warte(g, "!document.querySelector('#tabs').hidden", 20) and 'Übersicht' in g.t('#app'), g.t('#app'))
    g.ev("firebase.auth().signOut()"); warte(g, kn, 5); nur = konto('eva@web.de'); g.pg.fill('#m', 'eva@web.de'); g.pg.fill('#pw', 'richtig1'); g.ev("document.querySelector('[data-a=in]').click()"); ok('Master-App: kein Admin bleibt draußen', warte(g, "/keinen Zugriff/.test(document.querySelector('#app').innerText)", 15), g.t('#app')); g.zu()
    # Zwei Fenster im selben Browser: die App als Gast mit Daten, daneben die Master-App oder ein zweites App-Fenster
    leeren(); chef = konto('chef@web.de'); g = Geraet(); g.auf(); gd = "localStorage.getItem('heimtraining-v1')||''"; g.tu('fbGuest', "document.querySelector('#auth').hidden"); g.ev("()=>{const s=JSON.parse(localStorage.getItem('heimtraining-v1')||'{\"cfg\":{},\"m\":{}}');s.cfg.weight=[{d:'2026-12-01',kg:71}];localStorage.setItem('heimtraining-v1',JSON.stringify(s))}"); g.auf(bis="document.querySelector('#auth').hidden")
    app = g.pg; g.G.wer = ('chef.privat@gmail.com', '1'); g.pg = g.ctx.new_page(); g.auf(S0 + 'admin/', kn); g.ev(klick); warte(g, "!!document.querySelector('#app [role=alert]')", 20); warte(g, "0", 3); adm = g.pg; g.pg = app
    ok('Master-App neben offener App: Gast-Daten gehen nicht in das kurz entstandene Konto', list(konten()) == [chef] and '"kg":71' in g.ev(gd) and not g.ev("localStorage.getItem('heimtraining-v1:owner')") and not g.ev("localStorage.getItem('ht-gneu')"), (g.ev("Object.keys(localStorage)"), konten())); adm.close()
    g.G.wer = ('neu@gmail.com', '900'); z2 = g.ctx.new_page(); g.pg = z2; g.auf(bis="document.querySelector('#auth').hidden"); g.tu('fbLogin', "!!document.querySelector('#auth .gbtn')"); g.tu('gAnmelden', frage); g.pg = app; r = warte(g, frage, 8); ok('zweites Fenster stellt dieselbe Frage, nichts übernommen', r and not g.ev("localStorage.getItem('heimtraining-v1:owner')") and '"kg":71' in g.ev(gd), g.t()); g.pg = z2; g.tu('gSchon', login); g.pg = app; r = warte(g, f"document.querySelector('#auth').hidden||!({frage})", 8); ok('… leeres Konto weg, beide Fenster ohne Frage, Gast-Daten da', r and list(konten()) == [chef] and '"kg":71' in g.ev(gd), (g.t(), konten())); g.zu()
    ok('nie mit dem echten Firebase gesprochen', not fremd, fremd[:3]); b.close()
ende()
