# Gemeinsames für google.py und google2.py: nachgebautes Google (accounts.google.com wird im Browser abgefangen), Kennung beim Ausliefern eingesetzt
import os, sys; T = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [T, os.path.join(T, 'sim'), os.path.join(T, 'nativ')]
import base64, hashlib, re, time, json, urllib.parse as U
from basis import *
PL = int(os.environ.get('HT_PLUS') or 0); S0 = f'http://localhost:{8765+PL}/'; ID = '123456-abc.apps.googleusercontent.com'; schlecht = []; T0 = time.time()
def ok(n, b, x=''): print(('ok     ' if b else 'FEHLER ') + n, '' if b else str(x)[:900], flush=True); b or schlecht.append(n)
def ende(): print(f'{len(schlecht)} Fehler, {time.time()-T0:.0f} Sekunden'); sys.exit(1 if schlecht else 0)
b64 = lambda o: base64.urlsafe_b64encode(json.dumps(o).encode()).decode().rstrip('=')
def token(nonce, mail, sub, **k): return b64({'alg': 'RS256'}) + '.' + b64(dict({'iss': 'https://accounts.google.com', 'aud': ID, 'sub': sub, 'email': mail, 'email_verified': True, 'nonce': nonce, 'exp': int(time.time()) + 3600}, **k)) + '.x'
SUM = lambda t: ["'sha256-" + base64.b64encode(hashlib.sha256(x.encode()).digest()).decode() + "'" for x in re.findall(r'<script>(.*?)</script>', t, re.S)]
def kennung(ctx, muster, an=lambda: ID, dazu=lambda t: t):
    # setzt die Kennung ein und rechnet die Prüfsummen der Schutzregel neu, sie gilt also auch im Test
    fertig = {}
    def f(r):
        k = (r.request.url.split('?')[0], an())
        if k in fertig: return r.fulfill(content_type='text/html; charset=utf-8', body=fertig[k])
        a = r.fetch(); t = a.text(); assert t.count("const GOOGLE_ID = '';") == 1; n = dazu(t.replace("const GOOGLE_ID = '';", f"const GOOGLE_ID = '{an()}';"))
        for x, y in zip(SUM(t), SUM(n)): n = n.replace(x, y, 1)
        fertig[k] = n; r.fulfill(response=a, body=n)
    ctx.route(re.compile(muster), f)
class Google:
    """Antwortet wie Google. wer = (Mail, Nummer), art: gut, ab, fehler, state, nonce, aud, exp"""
    def __init__(s, ctx): s.wer = ('neu@gmail.com', '900'); s.art = 'gut'; s.auf = []; s.ant = ''; ctx.route('https://accounts.google.com/**', s.f)
    def f(s, r):
        q = {k: v[0] for k, v in U.parse_qs(U.urlparse(r.request.url).query).items()}; s.auf.append(q); a = s.art; k = {}
        if a in ('ab', 'fehler'): h = {'error': 'access_denied' if a == 'ab' else 'server_error', 'state': q['state']}
        else:
            if a == 'aud': k['aud'] = 'fremd'
            if a == 'exp': k['exp'] = int(time.time()) - 9
            h = {'state': 'x' * 32 if a == 'state' else q['state'], 'id_token': token('0' * 64 if a == 'nonce' else q['nonce'], *s.wer, **k), 'authuser': '0'}
        s.ant = q['redirect_uri'] + '#' + U.urlencode(h); r.fulfill(content_type='text/html', body=f'<script>location.replace({json.dumps(s.ant)})</script>')
def warte(u, js, s=6):
    e = time.time() + s
    while time.time() < e:
        try:
            if u.ev(js): return True
        except Exception: pass
        u.pg.wait_for_timeout(60)
    return False
PW = {'uid': 'p1', 'email': 'max@web.de', 'pw': 'richtig1'}; PG = dict(PW, g={'sub': '100', 'email': 'max@gmail.com'}); NG = {'uid': 'g200', 'email': 'nur@gmail.com', 'g': {'sub': '200', 'email': 'nur@gmail.com'}}
D0 = json.load(open('demo.json'))['cfg']; C0 = dict(D0, uhr=None, ok={'v': 9, 't': 1}); C0['set'] = dict(C0.get('set') or {}, start=1, tour=1)
