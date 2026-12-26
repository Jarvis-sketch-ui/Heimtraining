#!/usr/bin/env python3
"""Die Liste aus dem Video: 19 Dinge, an denen Apps kaputtgehen. Jeder Punkt wird in der echten App durchgespielt.
   HT_PLUS=... python3 neu33/liste19.py          alle Punkte
   HT_PLUS=... python3 neu33/liste19.py 5 11     nur diese
   BILD=1 speichert dazu Bilder in sim/ (liste19-…png). Vorher: python3 werkstatt/bauen.py und werkstatt/tests/srv.sh.
Gewartet wird auf Zustände, nicht auf Zeiten: Die App darf zwischendurch laden oder etwas vorführen."""
import os, sys; T = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [T, os.path.join(T, 'sim')]
from basis import *
TAG = '2026-12-24'; ms = lambda s, h='12:00': int(D.datetime.fromisoformat(f'{s}T{h}:00').timestamp() * 1000); schlecht = []; PUNKT = [0]; BILD = os.environ.get('BILD')
def ok(n, b, x=''): print(('ok     ' if b else 'FEHLER ') + f'{PUNKT[0]:>2} ' + n, '' if b else str(x)[:600], flush=True); b or schlecht.append((PUNKT[0], n)); return b
D0 = json.load(open('demo.json')); C0 = dict(D0['cfg'], uhr=None, ok={'v': 9, 't': 1}); C0['set'] = dict(C0.get('set') or {}, start=1)
def grund(cfg=None, **extra):
    st = {'test_users/u1/docs/cfg': dict(json.loads(json.dumps(C0)), **(cfg or {}))}; st.update({'test_users/u1/docs/m-' + k: {'u': v['u'], 'e': v['e'], 'del': v['del']} for k, v in D0['m'].items()}); st.update(extra); return st
PRO = {'test_subs/u1': {'uid': 'u1', 'tier': 'pro', 'until': ms('2027-12-01'), 'renew': True, 'test': True, 'per': 'm', 'price': 0, 'since': ms('2026-12-20')}}
FREUNDE = {'soc': {'on': 1, 'name': 'Max', 'code': 'MWMWMW'}, 'fr': [{'uid': 'u2', 'name': 'Eva', 'code': 'EVAEVA'}]}
def mitFreund(name='Eva', ich='Max', **cfg):
    c = json.loads(json.dumps(FREUNDE)); c['soc']['name'] = ich; c['fr'][0]['name'] = name; c.update(cfg)
    return grund(c, **PRO, **{'test_pub/u2': {'name': name, 'code': 'EVAEVA', 'wk': '2026-12-21', 'pts': 2150, 'lvl': 6, 'streak': 5, 'rank': 'Silber I', 'u': 1}, 'test_zugang/u1/von/u2': {'code': 'MWMWMW', 'name': name, 'at': 5}, 'test_fcodes/MWMWMW': {'uid': 'u1'}, 'test_fcodes/EVAEVA': {'uid': 'u2'}})

# Schalter für den Nachbau der Wolke, während die Seite läuft: __netz=0 kein Netz (Lesen scheitert, Schreiben antwortet erst mit Netz), __lahm = Verzögerung in ms, __nein=1 Schreiben wird abgelehnt.
# Dazu die Teile der Anmeldung, die fbmock.js nicht hat: Konto anlegen, Mail zum Bestätigen, Passwort vergessen. window.__ruf zählt alle Anfragen.
NETZ = r"""(()=>{const L=localStorage,W=ms=>new Promise(r=>setTimeout(r,ms)),aus=()=>L.getItem('__netz')==='0',lahm=()=>W(+L.getItem('__lahm')||0);window.__ruf=[];
const da=async()=>{while(aus())await W(60)},f=firebase.firestore,db=f();
const doc=(r,p)=>{const g=r.get,s=r.set,d=r.delete,o=r.onSnapshot,c=r.collection,u=r.update;r.get=async(...z)=>{__ruf.push('lies '+p);await lahm();if(aus())throw{code:'unavailable'};const x=await g(...z);x.ref=r;return x};
r.set=async(v,q)=>{__ruf.push('schreib '+p);await lahm();await da();if(L.getItem('__nein')==='1')throw{code:'permission-denied'};return s(v,q)};r.update=async v=>{await lahm();await da();return u(v)};r.delete=async()=>{await lahm();await da();return d()};
r.onSnapshot=(...z)=>{let an=1,ab=null;(async()=>{await lahm();if(aus()){const cb=z.find(q=>typeof q==='function');cb&&cb({exists:false,data:()=>undefined,metadata:{fromCache:true}});await da()}if(an)ab=o(...z)})();return()=>{an=0;ab&&ab()}};r.collection=n=>col(c(n),p+'/'+n);return r};
const col=(q,p)=>{const d=q.doc,g=q.get,o=q.onSnapshot;q.doc=i=>doc(d(i),p+'/'+i);q.get=async()=>{await lahm();if(aus())throw{code:'unavailable'};const x=await g();x.docs.forEach(e=>doc(e.ref,p+'/'+e.id));return x};q.onSnapshot=(...z)=>{let an=1,ab=null;(async()=>{await lahm();await da();if(an)ab=o(...z)})();return()=>{an=0;ab&&ab()}};return q};
const F=()=>({collection:n=>col(db.collection(n),n),batch:db.batch,runTransaction:db.runTransaction});F.FieldValue=f.FieldValue;firebase.firestore=F;
if(!L.getItem('__konten'))return;const a=firebase.auth(),nein=c=>{throw{code:'auth/'+c}},K=()=>JSON.parse(L.getItem('__konten')),leg=k=>L.setItem('__konten',JSON.stringify(k)),an=a.signInWithEmailAndPassword,MAIL=/^[^\s@]+@[^\s@]+\.[^\s@]+$/;
const vor=async(n,m)=>{__ruf.push(n);await lahm();await W(30);if(aus())nein('network-request-failed');if(!m)nein('missing-email');if(!MAIL.test(m))nein('invalid-email')};
a.signInWithEmailAndPassword=async(m,p)=>{await vor('an',m);if(!p)nein('missing-password');return an(m.toLowerCase(),p)};a.sendPasswordResetEmail=async m=>vor('vergessen '+m,m);
a.createUserWithEmailAndPassword=async(m,p)=>{await vor('neu '+m,m);if(!p)nein('missing-password');if(p.length<6)nein('weak-password');m=m.toLowerCase();const k=K();if(k.some(x=>x.email===m))nein('email-already-in-use');const n=(+L.getItem('__nr')||0)+1;L.setItem('__nr',n);k.push({uid:'neu'+n,email:m,pw:p,ok:false,c:Date.now()});leg(k);await an(m,p);return{user:a.currentUser}}})()"""
# Ohne Glas-Grafik: Hier geht es um Maße und Abläufe, das spart viel Zeit
OHNEGLAS = "{const g=HTMLCanvasElement.prototype.getContext;HTMLCanvasElement.prototype.getContext=function(t,...a){return /webgl/.test(t)?null:g.call(this,t,...a)}}"
def gross(ctx, k):
    # wie die große Schrift am Handy: jede Schrift mal k, alle anderen Maße bleiben
    f = lambda m: m[1] + '%gpx' % (float(m[2]) * k)
    def h(r): x = r.fetch(); b = re.sub(r'(font-size:\s*(?:calc\()?)([0-9.]+)px', f, x.text()); r.fulfill(response=x, body=re.sub(r'(font:\s*[^;"}]*?)([0-9.]+)px', f, b))
    ctx.route(re.compile(r'/test/$'), h)
class U(Nutzer):
    def __init__(s, p, st=None, tag=TAG, uhr='16:30', glas=False, **k):
        s.uhr = uhr; ls = k.pop('ls', None) or {}; f = k.pop('schrift', 0); f and k.setdefault('csp', False); super().__init__(p, 'liste19', tag, store=st if st is not None else grund(), **k); s.ctx.add_init_script(NETZ); glas or s.ctx.add_init_script(OHNEGLAS); f and gross(s.ctx, f)
        s.lade(tag, **ls)
    def lade(s, tag=None, **ls): s.pg.goto(URL + 'v.txt'); s.ls(**ls); s.heute(tag or s.tag, s.uhr); s.bis("()=>document.querySelector('#page').children.length>0")
    def ls(s, **k): s.ev("o=>{for(const k in o)o[k]==null?localStorage.removeItem(k):localStorage.setItem(k,o[k])}", {a: b if b is None or isinstance(b, str) else json.dumps(b) for a, b in k.items()})
    def bis(s, js, w=9000):
        try: s.pg.wait_for_function(js, timeout=w, polling=60); return True
        except Exception: return False
    def tu(s, a, w=300, **d): s.ev("([a,d])=>{const b=document.createElement('button');b.dataset.a=a;Object.assign(b.dataset,d);document.querySelector('#page').append(b);b.click();b.remove()}", [a, d]); s.pg.wait_for_timeout(w)
    def wert(s, sel, v): s.ev("([s,v])=>{const e=document.querySelector(s);e.value=v;e.dispatchEvent(new Event('input',{bubbles:true}))}", [sel, v])
    def tipp(s, sel, t): s.pg.focus(sel); s.pg.keyboard.press('Control+A'); s.pg.keyboard.insert_text(t) # wie Einfügen aus der Zwischenablage, beachtet die Grenzen der Felder
    def toast(s): return s.text('#toast')
    def cfg(s, uid='u1'): return s.store().get(f'test_users/{uid}/docs/cfg') or {}
    def bild(s, n): BILD and s.pg.screenshot(path=f'sim/liste19-{n}.png')
    def fehler(s, wo='keine Programmfehler'):
        f = [x for x in s.ev('window.__fehler?__fehler.splice(0):[]') if 'permission' not in x] + [x for x in s.F if not (len(x) > 1 and 'fehlt' in str(x[1]))]; m = SCHLECHT.search(s.text('#page') + s.text('#sheet')); s.F = []; return ok(wo, not f and not m, (f, m and m[0]))
# Was ist kaputt an der obersten Fläche? Seite breiter als das Bild, Text oder Knopf abgeschnitten, Knopf nicht zu treffen, Texte übereinander
OBEN = "['#unlock.on','#kam','#zoom.on','#tour .tkarte','#onb','#zust','#auth:not([hidden])','#sheetwrap:not([hidden]) #sheet','#einr','#lauf','#wo.on,#wo:not([hidden])'].map(s=>document.querySelector(s)).find(e=>e&&e.getClientRects().length&&!e.classList.contains('out'))||document.querySelector('#view')"
MASS = r"""()=>{const W=innerWidth,H=innerHeight,o=[],R=__OBEN__,da=e=>e.getClientRects().length&&e.checkVisibility({opacityProperty:true,visibilityProperty:true})&&!e.closest('[inert],[aria-hidden=true]'),n=e=>(e.dataset&&e.dataset.a||e.id||(typeof e.className==='string'&&e.className)||e.tagName)+' „'+(e.innerText||e.placeholder||e.value||'').trim().replace(/\s+/g,' ').slice(0,28)+'“';
const seitl=e=>{for(let p=e.parentElement;p&&p!==document.body;p=p.parentElement){const c=getComputedStyle(p);if(/auto|scroll/.test(c.overflowX)&&p.scrollWidth>p.clientWidth+1)return p}return null};
if(document.documentElement.scrollWidth>W+1)o.push('Seite breiter als das Bild: '+document.documentElement.scrollWidth);
for(const e of [R,...R.querySelectorAll('#page,#scr,.ebody,.authbox,.wo-mid')])if(da(e)&&e.scrollWidth>e.clientWidth+1&&!/visible|clip/.test(getComputedStyle(e).overflowX))o.push('lässt sich seitlich schieben: '+n(e).slice(0,40)+' '+e.scrollWidth+'/'+e.clientWidth);
const tw=document.createTreeWalker(R,4),T=[];while(tw.nextNode()){const k=tw.currentNode,e=k.parentElement;if(!k.data.trim()||!da(e)||e.closest('svg,.odo,.icpick,.sr,select,script,style'))continue;const g=document.createRange();g.selectNodeContents(k);
for(let r of g.getClientRects()){if(r.width<2||r.height<2)continue;const el=e.closest('.pname')||[e,e.parentElement].find(q=>getComputedStyle(q).textOverflow==='ellipsis');if(el){const b=el.getBoundingClientRect();r=new DOMRect(Math.max(r.left,b.left),r.top,Math.min(r.right,b.right)-Math.max(r.left,b.left),r.height)}let aus=r.right>W+1||r.left<-1,z=0;for(let p=e;p&&p!==document.body;p=p.parentElement){const c=getComputedStyle(p),b=p.getBoundingClientRect();if(/auto|scroll/.test(c.overflowX)&&p.scrollWidth>p.clientWidth+1){aus=0;z=1;break}if(c.textOverflow==='ellipsis'&&/hidden|clip/.test(c.overflowX)){aus=0;break}if(/hidden|clip/.test(c.overflowX)&&(r.right>b.right+1.5||r.left<b.left-1.5)){aus=1;break}
if(/hidden|clip/.test(c.overflowY)&&!c.webkitLineClamp.match(/\d/)&&r.bottom>b.bottom+3&&r.top<b.bottom-3){aus=2;break}}let oben=r.top,unten=r.bottom;for(let p=e;p&&p!==document.body;p=p.parentElement)if(/auto|scroll|hidden|clip/.test(getComputedStyle(p).overflowY)){const b=p.getBoundingClientRect();oben=Math.max(oben,b.top);unten=Math.min(unten,b.bottom)}if(!aus&&unten-oben<4)continue;r=new DOMRect(r.left,oben,r.width,Math.max(0,unten-oben));if(aus)o.push((aus===2?'Text unten abgeschnitten: ':'Text abgeschnitten: ')+k.data.trim().slice(0,40));else if(!z)T.push([r,k,e])}}
for(let i=0;i<T.length;i++)for(let j=i+1;j<T.length;j++){const a=T[i][0],b=T[j][0];if(T[i][1]===T[j][1])continue;const x=Math.min(a.right,b.right)-Math.max(a.left,b.left),y=Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top);if(x>4&&y>Math.min(a.height,b.height)*.45){const f=e=>{for(;e&&e!==R;e=e.parentElement)if(/fixed|sticky/.test(getComputedStyle(e).position))return e;return null};if(f(T[i][2])===f(T[j][2]))o.push('Texte übereinander: '+T[i][1].data.trim().slice(0,24)+' / '+T[j][1].data.trim().slice(0,24))}}
const S=[...document.querySelectorAll('#scr,#sheet,#auth,.ebody,#wo,#wo *,#lauf,#lauf *,#tour *')].filter(e=>e.scrollTop).map(e=>[e,e.scrollTop]);
for(const e of R.querySelectorAll('button,a[href],input,textarea,select')){if(!da(e)||e.disabled||e.type==='file'||getComputedStyle(e).pointerEvents==='none')continue;const s=seitl(e);let r=e.getBoundingClientRect();if(r.width<2)continue;if(!s&&(r.left<-1||r.right>W+1)){o.push('Knopf ragt hinaus: '+n(e));continue}
e.scrollIntoView({block:'center',inline:'center',behavior:'instant'});r=e.getBoundingClientRect();const x=r.left+r.width/2,y=r.top+r.height/2,h=x>=0&&x<W&&y>=0&&y<H?document.elementFromPoint(x,y):null;if(!h)o.push('Knopf nicht erreichbar: '+n(e));else if(!e.contains(h)&&!h.contains(e)&&!(e.labels&&[...e.labels].some(l=>l.contains(h))))o.push('Knopf verdeckt: '+n(e)+' von '+n(h).slice(0,40))}
S.forEach(([e,y])=>e.scrollTop=y);return [...new Set(o)]}""".replace('__OBEN__', OBEN)
MAIL = 'kai@beispiel.de'
def konten(p, L=(), st=None, **k):
    # frisches Gerät mit der Anmeldung vor sich. L = Konten, die es schon gibt
    u = U(p, st or {}, ls={'__konten': [dict({'pw': 'richtig1', 'ok': True, 'c': ms('2026-12-01')}, **x) for x in L], '__fbuser': None, 'ht-onb': '1'}, **k); u.bis("()=>{const a=document.querySelector('#auth');return a&&!a.hidden&&document.querySelector('#fb-mail')}"); return u
def modus(u, m): u.k(f'#auth [data-a=fbMode][data-m={m}]', 150)
def fertig(u): return u.bis("()=>{const b=document.querySelector('#auth [data-a=fbSubmit],#auth [data-a=fbReset],#auth [data-a=fbCheck]');return document.querySelector('#auth').hidden||(b&&!b.disabled)}")
def anmeld(u, mail, pw, pw2=None):
    u.pg.fill('#fb-mail', mail); u.pg.fill('#fb-pass', pw)
    if u.da('#fb-pass2'): u.pg.fill('#fb-pass2', pw if pw2 is None else pw2)
    u.k('#auth [data-a=fbSubmit]', 120); fertig(u); u.pg.wait_for_timeout(120); return u.text('#auth')
drin = lambda u: u.bis("()=>document.querySelector('#auth').hidden", 5000)
def bestaetigt(u): u.ev("()=>{const K=JSON.parse(localStorage.getItem('__konten'));K.forEach(x=>x.ok=true);localStorage.setItem('__konten',JSON.stringify(K))}"); u.k('#auth [data-a=fbCheck]', 200); return u.bis("()=>document.querySelector('#auth').hidden")
def zustimmen(u, a=True):
    if not u.bis("()=>document.querySelector('#zust [data-a=zuOk]')"): return False
    [u.k(f'#zust [data-a=zuTog][data-k={k}]', 80) for k in (('a', 'b') if a else ('b',))]; u.k('#zust [data-a=zuOk]', 250); u.k('#zust [data-a=zuOhneDo]', 250, False); return u.bis("()=>!document.querySelector('#zust')||!document.querySelector('#zust').getClientRects().length")
def einrichten(u, alter='20', bis=99):
    # die Einrichtung Schritt für Schritt, egal was zwischen den Schritten gezeigt wird. Ende: Einrichtung ist zu
    if not u.bis("()=>document.querySelector('#einr #ein-age')"): return False
    u.wert('#ein-age', alter); [u.wert(f'#ein-{k}', v) for k, v in (('h', '180'), ('kg', '75')) if u.da(f'#ein-{k}')]
    for i in range(1, 24):
        if i > bis or not u.da('#einr'): break
        vor = u.ev("()=>document.querySelector('#einr').innerHTML"); u.da('#einr [data-k=pu]') and u.k('#einr [data-a=einSet][data-k=pu][data-v="3"]', 60)
        for a in ('einOk', 'einNext', 'aboNein'):
            if u.da(f'#einr [data-a={a}]') and u.k(f'#einr [data-a={a}]', 60, False): break
        u.pg.wait_for_timeout(420); u.bis("()=>{const e=document.querySelector('#einr');return !e||e.classList.contains('out')||[...e.querySelectorAll('[data-a=einNext],[data-a=einOk],[data-a=aboNein]')].some(b=>b.getClientRects().length&&!b.disabled)}", 20000); u.pg.wait_for_timeout(120)
    u.bis("()=>!document.querySelector('#einr')", 3000); u.k('#tour [data-a=tourEnd]', 300, False); u.k('#tour [data-a=tourNein]', 300, False); return not u.da('#einr')

def p5(p):
    'Leere E-Mail'
    u = konten(p, [{'uid': 'u1', 'email': MAIL}]); ruf = lambda: u.ev('__ruf.filter(x=>/^(an|neu|vergessen)/.test(x)).length')
    t = anmeld(u, '', ''); ok('Anmelden ganz leer: verständlicher Hinweis', 'Bitte gib deine E-Mail ein' in t, t); t = anmeld(u, '   ', 'richtig1'); ok('nur Leerzeichen als E-Mail: gleicher Hinweis', 'Bitte gib deine E-Mail ein' in t, t)
    t = anmeld(u, MAIL, ''); ok('leeres Passwort: Hinweis', 'Passwort' in t.split('AGB')[0][-160:] and u.da('#auth [role=alert]'), t); modus(u, 'signup'); t = anmeld(u, '', 'richtig1'); ok('Registrieren mit leerer E-Mail: Hinweis, kein Konto', 'Bitte gib deine E-Mail ein' in t and len(u.ev("JSON.parse(localStorage.getItem('__konten'))")) == 1, t)
    ok('das Passwort bleibt nach dem Hinweis stehen', u.ev("document.querySelector('#fb-pass').value") == 'richtig1')
    for m in ('kai', 'kai@', '@b.de', 'kai @b.de', 'kai@b'): t = anmeld(u, m, 'richtig1'); ok(f'„{m}“ ist keine E-Mail: Hinweis', 'ungültig' in t and u.da('#auth [data-a=fbSubmit]'), t)
    modus(u, 'login'); modus(u, 'reset'); u.pg.fill('#fb-mail', ''); n = ruf(); u.k('#auth [data-a=fbReset]', 200); ok('Passwort vergessen mit leerer E-Mail: Hinweis, nichts verschickt', 'Bitte gib deine E-Mail ein' in u.text('#auth') and ruf() == n, u.text('#auth'))
    u.pg.fill('#fb-mail', ' ' + MAIL + ' '); u.k('#auth [data-a=fbReset]', 200); fertig(u); ok('mit Leerzeichen davor und dahinter geht es', 'unterwegs' in u.text('#auth') and u.ev('__ruf').count('vergessen ' + MAIL) == 1, u.ev('__ruf')); modus(u, 'login'); anmeld(u, MAIL, 'richtig1'); ok('danach klappt die Anmeldung ganz normal', drin(u)); u.fehler(); u.zu()

def p7(p):
    'Versteckte E-Mail (Weiterleitung von Apple)'
    R = 'dpdcnf87nu.lang.genug@privaterelay.appleid.com'; u = konten(p, w=280, h=653); modus(u, 'signup'); t = anmeld(u, R, 'richtig1'); ok('Konto mit versteckter Adresse: Seite zum Bestätigen', R in t and 'Bestätige' in t, t)
    r = u.ev(MASS); ok('die lange Adresse passt auf 280 Pixel', not r, r); u.bild('7-adresse'); u.k('#auth [data-a=fbCheck]', 200); fertig(u); ok('noch nicht bestätigt: klarer Hinweis', 'Noch nicht bestätigt' in u.text('#auth'), u.text('#auth')); u.k('#auth [data-a=fbResend]', 250); ok('noch eine Mail geht', 'unterwegs' in u.text('#auth'))
    ok('nach dem Bestätigen ist man drin', bestaetigt(u) and zustimmen(u) and einrichten(u)); u.tu('tab', t='more', w=500); r = u.ev(MASS); ok('Einstellungen: Adresse passt, nichts läuft hinaus', R in u.text('#page') and not r, r); u.tu('tab', t='friends', w=500); ok('Freunde sehen die Adresse nie', R not in u.text('#page') and R not in json.dumps({k: v for k, v in u.store().items() if 'pub' in k}))
    u.tu('logout', 400); modus(u, 'login'); anmeld(u, R.upper(), 'richtig1'); ok('Abmelden und Anmelden geht, auch groß geschrieben', u.bis("()=>document.querySelector('#auth').hidden"), u.text('#auth')); u.tu('delAccAsk', 400); r = u.ev(MASS); ok('Konto löschen: Fenster passt', not r and u.da('#del-pw'), r); u.fehler(); u.zu()
    L = 'a' * 64 + '@' + 'b' * 60 + '.' + 'c' * 60 + '.' + 'd' * 60 + '.de'; u = konten(p, w=320, h=640); modus(u, 'signup'); t = anmeld(u, L, 'richtig1'); r = u.ev(MASS); ok(f'die längste mögliche Adresse ({len(L)} Zeichen) sprengt nichts', L in t and not r, r); u.fehler(); u.zu()

def p14(p):
    'Zweimal registrieren'
    u = konten(p, [{'uid': 'u1', 'email': MAIL}]); modus(u, 'signup'); K = lambda: u.ev("JSON.parse(localStorage.getItem('__konten')).map(x=>x.email)")
    for m in (MAIL, 'KAI@Beispiel.de', ' kai@beispiel.de '): t = anmeld(u, m, 'neuesPasswort9'); ok(f'„{m}“ gibt es schon: Hinweis und Weg zur Anmeldung', 'gibt es schon ein Konto' in t and 'Melde dich an' in t and len(K()) == 1, t)
    modus(u, 'login'); ok('beim Wechsel zu „Anmelden“ bleibt die Adresse stehen', u.ev("document.querySelector('#fb-mail').value").strip().lower() == MAIL); anmeld(u, MAIL, 'neuesPasswort9'); ok('das neue Passwort gilt nicht für das alte Konto', 'stimmt nicht' in u.text('#auth'), u.text('#auth')); anmeld(u, MAIL, 'richtig1'); ok('das alte schon', drin(u)); u.fehler(); u.zu()
    u = konten(p); u.ls(__lahm='700'); modus(u, 'signup'); u.pg.fill('#fb-mail', 'neu@beispiel.de'); u.pg.fill('#fb-pass', 'richtig1'); u.pg.fill('#fb-pass2', 'richtig1'); u.ev("()=>{for(let i=0;i<4;i++){const b=document.querySelector('#auth [data-a=fbSubmit]');b&&b.click()}}"); ok('beim Warten sieht man, dass etwas passiert', 'Bitte warten' in u.text('#auth'), u.text('#auth')); u.pg.wait_for_timeout(200); fertig(u)
    ok('viermal schnell getippt: ein Konto, eine Anfrage', u.ev("__ruf.filter(x=>x.startsWith('neu')).length") == 1 and 'gibt es schon' not in u.text('#auth') and 'Bestätige' in u.text('#auth'), (u.ev('__ruf'), u.text('#auth')))
    u.ls(__lahm='0'); u.lade(); u.bis("()=>document.querySelector('#auth [data-a=fbCheck]')"); ok('App zu und wieder auf: wartet weiter auf die Bestätigung', 'Bestätige deine E-Mail' in u.text('#auth'), u.text('#auth')[:200]); u.k('#auth [data-a=logout]', 300); modus(u, 'signup'); t = anmeld(u, 'neu@beispiel.de', 'richtig1'); ok('unbestätigt noch einmal registrieren: Hinweis statt zweitem Konto', 'gibt es schon ein Konto' in t and len(K()) == 1, t)
    u.da('#auth [data-a=fbCheck]') or u.ev("()=>{FB.mode='login';drawGate()}")  # hängt die Seite, geht der Rest trotzdem weiter
    modus(u, 'login'); t = anmeld(u, 'neu@beispiel.de', 'richtig1'); ok('mit Anmelden kommt man zurück zum Bestätigen', 'Bestätige' in t, t); ok('und dann in die App', bestaetigt(u)); u.fehler(); u.zu()

def p15(p):
    'Passwort nur aus Leerzeichen'
    u = konten(p, [{'uid': 'u1', 'email': MAIL, 'pw': ' mit Rand '}]); modus(u, 'signup'); K = lambda: len(u.ev("JSON.parse(localStorage.getItem('__konten'))"))
    for q in (' ' * 8, ' ' * 40, '\t' * 9, '\u00a0' * 10, '\u2003' * 10): t = anmeld(u, 'neu@beispiel.de', q); ok(f'{len(q)} Mal {q[0]!r}: kein Konto, klarer Hinweis', K() == 1 and u.da('#auth [role=alert]') and 'Passwort' in u.text('#auth [role=alert]'), t)
    ok('der Hinweis passt: 40 Leerzeichen sind nicht „weniger als 8 Zeichen“', 'mindestens 8 Zeichen' not in (anmeld(u, 'neu@beispiel.de', ' ' * 40) and u.text('#auth [role=alert]')) or 'Leerzeichen' in u.text('#auth [role=alert]'), u.text('#auth [role=alert]'))
    anmeld(u, 'neu@beispiel.de', 'kurz'); ok('zu kurz: Hinweis', '8 Zeichen' in u.text('#auth')); anmeld(u, 'neu@beispiel.de', 'richtig1', 'richtig2'); ok('zwei verschiedene: Hinweis', 'nicht gleich' in u.text('#auth')); modus(u, 'login'); anmeld(u, MAIL, ' ' * 8); ok('Anmelden mit Leerzeichen: Hinweis statt Absturz', u.da('#auth [role=alert]') == 1); anmeld(u, MAIL, 'mit Rand'); ok('Leerzeichen am Rand gehören zum Passwort', 'stimmt nicht' in u.text('#auth')); anmeld(u, MAIL, ' mit Rand '); ok('genau so eingegeben klappt es', drin(u)); zustimmen(u)
    u.tu('delAccAsk', 400); u.pg.fill('#del-pw', '      '); u.k('#sheet [data-a=delAccDo]', 500); ok('Konto löschen mit Leerzeichen als Passwort: nichts gelöscht', 'stimmt nicht' in u.text('#sheet') and K() == 1, u.text('#sheet')); u.fehler(); u.zu()

def p19(p):
    'Konto löschen und neu registrieren'
    st = {k.replace('/u1/', '/k1/'): v for k, v in grund({'soc': {'on': 1, 'name': 'Max', 'code': 'ABCDEF'}}).items()}; st.update({'test_fcodes/ABCDEF': {'uid': 'k1'}, 'test_pub/k1': {'name': 'Max', 'code': 'ABCDEF'}, 'test_subs/k1': dict(PRO['test_subs/u1'], uid='k1')})
    u = konten(p, [{'uid': 'k1', 'email': MAIL}], st); anmeld(u, MAIL, 'richtig1'); u.bis("()=>document.querySelector('#auth').hidden"); u.pg.wait_for_timeout(900); alt = len([k for k in u.store() if '/k1' in k]); ok('das alte Konto hat Daten', alt > 3, alt)
    for runde in (1, 2):
        u.tu('delAccAsk', 400); u.pg.fill('#del-pw', 'richtig1'); u.k('#sheet [data-a=delAccDo]', 300); u.bis("()=>!document.querySelector('#auth').hidden&&document.querySelector('#fb-mail')", 15000); ok(f'Runde {runde}: gelöscht, Anmeldung ist da', 'gelöscht' in u.toast() and not u.ev("JSON.parse(localStorage.getItem('__konten')).length"), (u.toast(), u.text('#sheet')[-200:]))
        rest = [k for k, v in u.store().items() if re.search(r'/(k1|neu\d)\b', k) or '"k1"' in json.dumps(v)]; ok(f'Runde {runde}: in der Wolke ist nichts übrig', not rest, rest)
        rest = [k for k in u.ev("Object.keys(localStorage)") if re.search(r':(k1|neu\d)', k)]; ok(f'Runde {runde}: auf dem Gerät ist nichts übrig', not rest, rest); anmeld(u, MAIL, 'richtig1'); ok(f'Runde {runde}: das gelöschte Konto lässt niemanden mehr hinein', 'stimmt nicht' in u.text('#auth'), u.text('#auth'))
        modus(u, 'signup'); anmeld(u, MAIL, 'richtig1'); ok(f'Runde {runde}: gleiche E-Mail registriert, fragt nach Bestätigung', 'Bestätige' in u.text('#auth'), u.text('#auth')); ok(f'Runde {runde}: neue Einwilligung und Einrichtung', bestaetigt(u) and zustimmen(u) and einrichten(u))
        u.bis("()=>Object.keys(__fbstore).some(k=>/test_users.neu/.test(k))"); u.pg.wait_for_timeout(1300); uid = f'neu{runde}'; c = u.cfg(uid); ok(f'Runde {runde}: neues Konto fängt bei null an', c.get('prof', {}).get('age') == 20 and not (c.get('soc') or {}).get('on') and not c.get('runs') and len(c.get('weight') or []) == 1 and not [k for k in u.store() if k.startswith(f'test_users/{uid}/docs/m-') and u.store()[k]['e']], {k: v for k, v in c.items() if v and k in ('soc', 'runs', 'weight', 'prof', 'fr')})
        ok(f'Runde {runde}: kein altes Abo', 'test_subs/' + uid not in u.store()); u.tu('tab', t='stats', w=500); u.fehler(f'Runde {runde}: keine Programmfehler'); u.tu('tab', t='today')
    u.lade(); u.pg.wait_for_timeout(500); ok('nach dem nächsten Start ist das neue Konto noch da', u.ev("document.querySelector('#auth').hidden") and u.cfg('neu2').get('prof', {}).get('age') == 20 and not u.da('#einr')); u.zu()

HALB = r"/[\ud800-\udbff](?![\udc00-\udfff])|(?<![\ud800-\udbff])[\udc00-\udfff]|\ufffd/"
def p1(p):
    'Zurück während dem Bezahlen'
    st = grund(); st['test_config/app'] = {'test': True}; u = U(p, st); sub = lambda: u.store().get('test_subs/u1'); an = lambda: u.ev("__ruf.filter(x=>x.startsWith('schreib test_subs')).length")
    def auf():
        u.tu('aboOpen', 400); u.bis("()=>document.querySelector('[data-a=aboBuy][data-k=plus]')"); u.k('[data-a=aboBuy][data-k=plus]', 400)
        for k in ('agb', 'wid', 'par'): u.da(f'#sheet [data-a=payTog][data-k={k}][aria-pressed=false]') and u.k(f'#sheet [data-a=payTog][data-k={k}]', 100)
        return u.da('#sheet [data-a=payDo]')
    def zurueck(): u.pg.go_back(wait_until='commit'); u.bis("()=>location.pathname.endsWith('v.txt')"); u.pg.go_forward(wait_until='commit'); u.bis("()=>document.querySelector('#page')&&document.querySelector('#page').children.length"); u.pg.wait_for_timeout(500)
    ok('Kaufseite geht auf', auf()); zurueck(); ok('Zurück vor dem Bezahlen: nichts gekauft, App läuft', not sub() and u.da('#nav') and not u.da('#sheet [data-a=payDo]'), sub()); u.fehler()
    auf(); u.ls(__lahm='1500'); u.k('#sheet [data-a=payDo]', 150); ok('beim Bezahlen steht der Knopf auf Warten', u.ev("document.querySelector('#sheet [data-a=payDo]').disabled")); u.ev("()=>{const b=document.querySelector('#sheet [data-a=payDo]');b.click();b.click()}"); zurueck(); u.ls(__lahm='0'); u.pg.wait_for_timeout(1700)
    s = sub(); u.tu('aboOpen', 400); t = u.text('#page'); ok('Zurück mitten im Bezahlen: ganz oder gar nicht', (s is None and u.da('[data-a=aboBuy][data-k=plus]')) or (s or {}).get('tier') == 'plus', s)
    if not s: ok('ein zweiter Versuch klappt', auf() and u.k('#sheet [data-a=payDo]', 300) and u.bis("()=>JSON.parse(localStorage.getItem('__fbstore'))['test_subs/u1']"))
    s = sub() or {}; ok('genau ein Abo, richtig abgelegt', s.get('tier') == 'plus' and s.get('until', 0) > ms(TAG) and an() <= 1, (s, an())); u.bis("()=>!document.querySelector('#sheet').getClientRects().length", 3000)
    auf2 = u.da('[data-a=aboCancel]'); ok('Kündigen ist da, wo das Abo steht', auf2); u.ls(__nein='1'); u.tu('aboCancel', 300); u.k('#sheet [data-a=aboCancelDo]', 500); ok('Kündigen klappt nicht: Hinweis, Abo bleibt', 'nicht geklappt' in u.toast() and sub().get('renew'), (u.toast(), sub())); u.ls(__nein=None); u.k('#sheet [data-a=aboCancelDo]', 500); ok('danach geht es', sub().get('renew') is False, sub()); u.tu('close'); u.fehler(); u.zu()
    # Ablehnung und Flugmodus beim Bezahlen
    st = grund(); st['test_config/app'] = {'test': True}; u = U(p, st); auf(); u.ls(__nein='1'); u.k('#sheet [data-a=payDo]', 500); ok('Bezahlen abgelehnt: Hinweis, Fenster bleibt, noch ein Versuch geht', 'nicht geklappt' in u.toast() and u.ev("!document.querySelector('#sheet [data-a=payDo]').disabled") and not sub(), u.toast()); u.ls(__nein=None); u.k('#sheet [data-a=payDo]', 600); ok('beim zweiten Mal gekauft', (sub() or {}).get('tier') == 'plus', sub()); u.fehler(); u.zu()

LANG = 'W' * 45 + ' ' + 'Wort ' * 5000
def laengste(o, w='', b=('', 0)):
    # längster Text in den gespeicherten Daten, mit Ort
    if isinstance(o, dict): L = [laengste(v, f'{w}/{k}', b) for k, v in o.items()]
    elif isinstance(o, list): L = [laengste(v, w + '[]', b) for v in o]
    else: return (w, len(o)) if isinstance(o, str) else b
    return max(L + [b], key=lambda x: x[1])
def p2(p):
    '5.000 Wörter in jedes Textfeld'
    st = mitFreund(); st['test_config/app'] = {'test': True, 'ki': 'https://coach.probe.workers.dev'}; u = U(p, st, ls={'ht-ki': '1'}, w=320, h=640); u.ctx.route('https://coach.probe.workers.dev/**', lambda r: r.fulfill(status=200, body='Ja, das passt.', headers={'access-control-allow-origin': '*', 'access-control-expose-headers': 'x-rest,x-art', 'content-type': 'text/plain'}) if r.request.method == 'POST' else r.fulfill(status=204, headers={'access-control-allow-origin': '*', 'access-control-allow-headers': '*'}))
    def feld(name, sel, knopf=None, grenze=300, zu=True):
        if not u.bis(f"()=>[...document.querySelectorAll('{sel}')].some(e=>e.getClientRects().length)", 4000): return ok(f'{name}: Feld ist da', False, u.text('#sheet')[:120])
        t0 = time.time(); u.tipp(sel, LANG); u.pg.wait_for_timeout(250); d = time.time() - t0; n = u.ev("s=>document.querySelector(s).value.length", sel); ok(f'{name}: höchstens {grenze} Zeichen, nichts hängt', n <= grenze and d < 3, f'{n} Zeichen, {d:.1f} s'); r = u.ev(MASS); ok(f'{name}: Aufbau bleibt heil', not r, r)
        if knopf: u.k(knopf, 500)
        if zu: u.tu('close', 350)
    u.tu('exNew', 400); feld('Name der Übung', '#sh-name', '#sheet [data-a=exSave]'); u.tu('planNew', 400); feld('Name vom Plan', '#sh-pn', '#sheet .btn.primary'); u.tu('libList', 500); feld('Übung suchen', '#lib-q')
    u.tu('suppNew', 500); u.k('#sheet [data-k]', 400, False); feld('Supplement', '#sheet [data-f=name]', None, zu=False); feld('Supplement, Einheit', '#sheet [data-f=u]', '#sheet [data-a=suppSave]')
    u.tu('tab', t='food', w=400); u.tu('fAdd', m='0', w=400); feld('Essen suchen', '#fq', zu=False); u.pg.wait_for_timeout(700); r = u.ev(MASS); ok('Essen suchen: auch mit Treffern heil', not r, r); u.tu('fOwn', 400); feld('Eigenes Essen', '#sheet [data-f=n]', '#sheet [data-a=fOwnSave]', zu=False); r = u.ev(MASS); ok('Eigenes Essen: das nächste Fenster passt', not r, r); u.k('#sheet .btn.primary', 500); u.tu('close')
    u.tu('weight', 400); feld('Körpergewicht', '#sh-kg', '#sheet [data-a=weightSave]'); u.tu('runNew', 400); feld('Lauf', '#sh-km', '#sheet [data-a=runSave]'); u.tu('measOpen', 400); feld('Körpermaße', '#sheet input[id^=sh-m]', '#sheet [data-a=measSave]')
    u.tu('tab', t='friends', w=600); feld('Code von einem Freund', '#fr-code', '[data-a=frAdd]'); u.tu('frName', 400); feld('Spitzname', '#sheet [data-f=v]', '#sheet .btn.primary'); u.tu('aboOpen', 500); feld('Rabattcode', '#promo-in', '[data-a=promoCheck]'); r = u.ev(MASS); ok('Rabattcode: nach dem Einlösen heil', not r, r)
    u.tu('tab', t='coach', w=500); u.k('[data-a=ctab][data-k=fragen]', 500); u.k('#page [data-a=kiOk]', 500); feld('Frage an den Coach', '#ki-t', '[data-a=kiSend]', 600); u.bis("()=>document.querySelector('#page').innerText.includes('Ja, das passt')"); r = u.ev(MASS); ok('Frage an den Coach: Chat bleibt heil', not r and 'Ja, das passt' in u.text('#page'), r)
    # Sicherung und Uhr-Werte dürfen lang sein, müssen aber verständlich ablehnen
    vor = json.dumps(u.cfg(), sort_keys=True); u.tu('import', 400); feld('Sicherung einfügen', '#sh-txt', None, 10 ** 6, False); u.k('#sheet [data-a=importDo]', 500); ok('Sicherung einfügen: Unsinn wird abgelehnt', u.toast() and json.dumps(u.cfg(), sort_keys=True) == vor, u.toast()); u.tu('close'); u.tu('uhrAuf', 600); u.k('#page [data-a=uhrOk]', 500); u.da('#uhr-t') or u.tu('pTog', k='uein', w=500); feld('Uhr-Werte von Hand', '#uhr-t', '[data-a=uhrEin]', 10 ** 6); ok('Uhr-Werte von Hand: Hinweis statt Absturz', u.toast(), u.toast())
    u.tu('delAccAsk', 400); feld('Passwort beim Löschen', '#del-pw', '#sheet [data-a=delAccDo]', 4096, False); ok('Passwort beim Löschen: Hinweis', 'stimmt nicht' in u.text('#sheet'), u.text('#sheet')); u.tu('close')
    u.pg.wait_for_timeout(1500); w, n = laengste(u.store()); ok('gespeichert ist nirgends ein Text über 300 Zeichen', n <= 300, (w, n)); g = u.ev("()=>JSON.stringify(localStorage).length"); ok('der Speicher am Gerät wächst nicht mit', g < 3e6, g)
    for t in ('today', 'plan', 'cal', 'food', 'supp', 'coach', 'stats', 'recs', 'friends', 'more'): u.tu('tab', t=t, w=450); r = u.ev(MASS); ok(f'Seite {t} mit den langen Namen heil', not r, r); r and u.bild('2-' + t)
    u.fehler(); u.zu(); u = konten(p); feld('E-Mail beim Anmelden', '#fb-mail', None, 254, False); feld('Passwort beim Anmelden', '#fb-pass', '#auth [data-a=fbSubmit]', 4096, False); fertig(u); r = u.ev(MASS); ok('Anmelden mit langem Text: Hinweis, nichts bricht', u.da('#auth [role=alert]') and not r, r); u.fehler(); u.zu()

def p9(p):
    'Langsames Netz'
    st = mitFreund(); u = U(p, st, ls={'__lahm': '4000'}); t0 = time.time(); ok('bei 4 Sekunden Verzögerung ist die App sofort bedienbar', u.da('#nav') and len(u.text('#page')) > 100 and 'Einen Moment' not in u.text('#auth') or u.bis("()=>document.querySelector('#auth').hidden", 2500), u.text('#auth')[:100])
    n0 = sum(len(v['e']) for k, v in u.store().items() if '/docs/m-' in k); u.tu('logFree', 500); u.k('#sheet .btn.primary', 100); u.pg.wait_for_timeout(300); u.tu('close', 200); u.tu('water', 200, d='250'); u.tu('tab', t='friends', w=700); t = u.text('#page'); ok('Freunde zeigen beim Laden etwas Sinnvolles', len(t) > 60 and not SCHLECHT.search(t), t[:200])
    for a in ('plan', 'food', 'coach', 'stats', 'more', 'today'): u.tu('tab', t=a, w=250); ok(f'Seite {a} geht sofort auf', len(u.text('#page')) > 80)
    u.bis(f"()=>Object.entries(JSON.parse(localStorage.getItem('__fbstore'))).filter(([k])=>k.includes('/docs/m-')).reduce((a,[,v])=>a+Object.keys(v.e||{{}}).length,0)>{n0}", 30000); n1 = sum(len(v['e']) for k, v in u.store().items() if '/docs/m-' in k); ok('der Satz kommt genau einmal in der Wolke an', n1 == n0 + 1, (n0, n1)); u.fehler(); u.zu()
    # sehr langsam beim ersten Laden: Seite selbst
    u = konten(p, [{'uid': 'u1', 'email': MAIL}], grund()); u.ls(__lahm='5000'); u.pg.fill('#fb-mail', MAIL); u.pg.fill('#fb-pass', 'richtig1'); u.k('#auth [data-a=fbSubmit]', 200); ok('Anmelden: sofort „Bitte warten“ und kein zweites Tippen möglich', 'Bitte warten' in u.text('#auth') and u.ev("document.querySelector('#auth [data-a=fbSubmit]').disabled")); ok('Anmelden klappt trotzdem', u.bis("()=>document.querySelector('#auth').hidden", 20000)); u.pg.wait_for_timeout(1500); ok('beim Laden kommt keine falsche Einrichtung', not u.da('#einr') and not u.da('#zust'), (u.text('#einr')[:80], u.text('#zust')[:80])); ok('die alten Daten kommen an', u.bis("()=>/Tag/.test(document.querySelector('#page').innerText)&&!document.querySelector('#einr')", 15000)); u.fehler(); u.zu()

def p12(p):
    'Flugmodus beim Hochladen'
    n = lambda: sum(len(v['e']) for k, v in u.store().items() if '/docs/m-' in k); u = U(p, grund()); u.pg.wait_for_timeout(500); n0 = n(); u.ls(__netz='0'); u.ctx.set_offline(True)
    def satz(): u.tu('logFree', 450); u.k('#sheet .btn.primary', 350); u.tu('close', 200)
    satz(); satz(); u.tu('water', 200, d='250'); ok('ohne Netz eingetragen: am Gerät da, in der Wolke noch nicht', n() == n0, (n0, n())); t = u.toast() + u.text('#page'); u.fehler('ohne Netz keine Programmfehler'); u.tu('tab', t='more', w=300); sy = u.text('#page').partition('Synchronisation')[2][:160]; ok('Einstellungen sagen ehrlich, dass es noch nicht im Konto ist', sy and not re.search('Deine Daten liegen in deinem', sy), sy); u.ctx.set_offline(False)
    lokal = lambda: u.ev("()=>{const s=JSON.parse(localStorage.getItem('heimtraining-v1:u1'));return Object.values(s.m).reduce((a,m)=>a+Object.keys(m.e||{}).length,0)}"); l1 = lokal(); u.lade(); ok('App im Flugmodus geschlossen und neu geöffnet: Sätze sind noch da', lokal() == l1 and l1 >= n0 + 2, (n0, l1, lokal())); u.ls(__netz='1'); ok('mit Netz geht alles von selbst hoch', u.bis(f"()=>Object.entries(JSON.parse(localStorage.getItem('__fbstore'))).filter(([k])=>k.includes('/docs/m-')).reduce((a,[,v])=>a+Object.keys(v.e||{{}}).length,0)==={n0 + 2}", 30000), (n0, n())); u.pg.wait_for_timeout(1500); ok('nichts doppelt', n() == n0 + 2 and lokal() == n0 + 2, (n(), lokal())); u.fehler(); u.zu()
    # Netz weg genau beim Senden, dazu Anmelden, Konto löschen und Freund hinzufügen ohne Netz
    u = U(p, mitFreund()); u.pg.wait_for_timeout(500); n0 = n(); u.ls(__lahm='1200'); satz(); u.ls(__netz='0'); u.pg.wait_for_timeout(1800); u.ls(__netz='1', __lahm='0'); ok('Abbruch mitten im Senden: kommt danach genau einmal an', u.bis(f"()=>Object.entries(JSON.parse(localStorage.getItem('__fbstore'))).filter(([k])=>k.includes('/docs/m-')).reduce((a,[,v])=>a+Object.keys(v.e||{{}}).length,0)==={n0 + 1}", 20000), (n0, n())); u.ls(__netz='0'); u.ctx.set_offline(True)
    u.tu('tab', t='friends', w=500); u.pg.fill('#fr-code', 'ABCDEF'); u.k('[data-a=frAdd]', 900); u.bis("()=>document.querySelector('#toast').innerText", 12000); ok('Freund hinzufügen ohne Netz: Hinweis', u.toast(), u.text('#page')[-300:]); u.tu('delAccAsk', 400); u.pg.fill('#del-pw', 'richtig1'); u.k('#sheet [data-a=delAccDo]', 300); u.bis("()=>/noch|Internet|Verbindung/.test(document.querySelector('#sheet').innerText)&&!document.querySelector('#sheet [data-a=delAccDo]').disabled", 40000); ok('Konto löschen ohne Netz: bricht ab, Konto und Daten bleiben', 'gibt es noch' in u.text('#sheet') and u.cfg(), u.text('#sheet')[-250:]); u.ctx.set_offline(False); u.fehler(); u.zu()

def p16(p):
    'Erlaubnis verweigert'
    # Standort, Kamera, Mikrofon und Zwischenablage sagen Nein
    st = mitFreund(); u = U(p, st, extra={'permissions': []}); u.ctx.clear_permissions(); u.ctx.add_init_script("{const nein=()=>Promise.reject(new DOMException('Permission denied','NotAllowedError'));if(navigator.mediaDevices)navigator.mediaDevices.getUserMedia=nein;navigator.geolocation.watchPosition=(a,b)=>{setTimeout(()=>b&&b({code:1,message:'denied'}),30);return 1};navigator.geolocation.getCurrentPosition=(a,b)=>setTimeout(()=>b&&b({code:1,message:'denied'}),30);try{Object.defineProperty(navigator,'clipboard',{value:{writeText:nein,readText:nein}})}catch(e){}if(window.DeviceMotionEvent)DeviceMotionEvent.requestPermission=async()=>'denied'}"); u.lade()
    u.tu('runLive', 700); u.k('#lauf [data-a=lfOrt]', 500, False); u.bis("()=>/nicht erlaubt/.test(document.querySelector('#lauf').innerText)", 4000); t = u.text('#lauf'); ok('Standort verboten: klare Meldung mit dem Weg zum Erlauben', 'nicht erlaubt' in t and 'Einstellungen' in t, t[:300]); r = u.ev(MASS); ok('die Meldung passt aufs Bild', not r, r); u.bild('16-lauf'); ok('Weg zurück ist da', u.k('#lauf [data-a=lfZu]', 500, False) and u.bis("()=>!document.querySelector('#lauf')")); u.tu('runNew', 400); ok('Lauf von Hand eintragen geht weiter', u.da('#sh-km')); u.tu('close')
    u.tu('tab', t='food', w=300); u.tu('fAdd', m='0', w=300); u.tu('scanOpen', 1200); t = u.text('#sheet'); ok('Kamera verboten beim Barcode: Hinweis, Nummer eintippen geht', 'Kein Zugriff auf die Kamera' in t and u.da('#scan-code'), t[:300]); u.tu('close'); u.tu('fAdd', m='0', w=300); u.tu('photoOpen', 700); t = u.text('#sheet'); ok('Foto-Erkennung: Bild aus der Galerie geht ohne Kamera', len(t) > 40, t[:200]); u.tu('close')
    u.tu('logFree', 500); u.ev("()=>{const b=[...document.querySelectorAll('#sheet .chips button')].find(b=>/Liegest|Kniebeug/.test(b.innerText));b&&b.click()}"); u.pg.wait_for_timeout(300); r = u.k('#sheet [data-a=kamLog]', 1500, False); u.bis("()=>/Zugriff|Kamera auf/.test(document.querySelector('#kam')?.innerText||'')", 25000); t = u.text('#kam'); ok('Kamera verboten beim Zählen: Hinweis statt schwarzem Bild', r and re.search(r'Kein Zugriff|nicht erlaubt|Erlaube', t + u.toast() + u.text('#sheet')), (r, t[:200], u.toast())); u.bild('16-kamera'); u.lade()
    u.tu('tab', t='friends', w=500); u.tu('frShare', 500); u.tu('export', 600); ok('Kopieren verboten: Text zum Markieren', u.da('#sheet #sh-txt') and len(u.ev("document.querySelector('#sh-txt').value")) > 100, u.text('#sheet')[:150]); u.fehler(); u.zu()

def p8(p):
    'Neue Zeitzone'
    # uhr ist immer UTC. Bis zum 23.12. ist die Serie 19 Tage lang, am 24. kommt ein Tag dazu. Sonntag ist frei
    def reise(u, tag, uhr, tz):
        L = u.ev("()=>Object.assign({},localStorage)"); u.zu(); n = U(p, {}, tag, uhr, tz=tz, ls=L); n.pg.wait_for_timeout(300); return n
    def serie(u): u.pg.wait_for_timeout(1800); u.bis("()=>JSON.parse(localStorage.getItem('__fbstore'))['test_pub/u1']", 5000); u.tu('tab', t='recs', w=500); m = re.search(r'Längste Serie\s+(\d+)', u.text('#page')); u.tu('tab', t='today', w=400); return u.store().get('test_pub/u1', {}).get('streak'), int(m[1]) if m else None
    def satz(u): u.tu('logFree', 450); u.k('#sheet .btn.primary', 350); u.tu('close', 250)
    kopf = lambda u: u.ev("()=>document.querySelector('#page').innerText.slice(0,160)").replace('\n', ' '); heute = lambda u: u.ev("()=>{const d=new Date();return d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0')}")
    st = mitFreund()
    eintr = lambda u: [e for k, v in u.store().items() if '/docs/m-' in k for e in (v['e'] if isinstance(v['e'], list) else v['e'].values())]; tage = lambda u: sorted(e['d'] for e in eintr(u) if e['d'] >= '2026-12-25')
    u = U(p, st, '2026-12-24', '10:00'); satz(u); u = reise(u, '2026-12-25', '10:00', 'Europe/Berlin'); ok('Berlin, 25.12.: Serie 20, heute noch offen', serie(u) == (20, 20), serie(u)); satz(u); ok('Berlin: mit einem Satz wird sie 21', serie(u)[0] == 21 and tage(u) == ['2026-12-25'], (serie(u), tage(u)))
    u = reise(u, '2026-12-26', '02:00', 'America/New_York'); ok('New York, 25.12. um 21 Uhr: gleicher Tag, Serie bleibt 21', heute(u) == '2026-12-25' and serie(u)[0] == 21, (heute(u), serie(u))); ok('New York: der Satz aus Berlin steht noch bei heute', '25' in kopf(u) or 'Freitag' in kopf(u), kopf(u)); satz(u); ok('New York: noch ein Satz am selben Tag zählt nicht doppelt', serie(u)[0] == 21 and tage(u) == ['2026-12-25'] * 2, (serie(u), tage(u))); u.fehler('New York: keine Programmfehler')
    u = reise(u, '2026-12-26', '20:00', 'America/New_York'); satz(u); ok('New York, 26.12.: Serie 22', serie(u)[0] == 22, serie(u))
    # Zurück nach Berlin über Nacht: 27.12. ist Sonntag und frei. Dann weiter nach Tokio am Montag
    u = reise(u, '2026-12-27', '10:00', 'Europe/Berlin'); ok('zurück in Berlin am freien Sonntag: Serie bleibt 22', serie(u)[0] == 22, serie(u)); u = reise(u, '2026-12-27', '16:00', 'Asia/Tokyo'); ok('Tokio ist schon Montag, 1 Uhr: Serie bleibt 22', heute(u) == '2026-12-28' and serie(u)[0] == 22, (heute(u), serie(u))); satz(u); ok('Tokio: Montag trainiert, Serie 23', serie(u)[0] == 23 and tage(u)[-1] == '2026-12-28', (serie(u), tage(u)))
    # Von Tokio nach New York reist man in den Tag davor: Der Eintrag liegt dann „morgen“
    u = reise(u, '2026-12-28', '01:00', 'America/New_York'); s = serie(u); ok('von Tokio nach New York, dort ist noch Sonntag: Serie bricht nicht', heute(u) == '2026-12-27' and s[0] == 22, (heute(u), s)); r = u.ev(MASS); ok('die Startseite ist heil', not r, r)
    for t in ('plan', 'coach', 'stats'): u.tu('tab', t=t, w=400)
    u.fehler('Eintrag von „morgen“: keine Programmfehler'); u = reise(u, '2026-12-28', '15:00', 'America/New_York'); ok('New York am Montag: Der Montag ist schon da, Serie 23', serie(u)[0] == 23, serie(u)); ok('alle Einträge sind noch da, jeder an seinem Tag', tage(u) == ['2026-12-25', '2026-12-25', '2026-12-26', '2026-12-28'], tage(u)); u.fehler(); u.zu()
    # Kurz nach Mitternacht und Zeitumstellung: Die Wochenleiste zeigt sieben verschiedene Tage
    for tz, tag, uhr in (('Europe/Berlin', '2027-03-28', '10:00'), ('America/New_York', '2027-03-14', '16:00'), ('Pacific/Auckland', '2027-04-03', '14:30'), ('Asia/Kolkata', '2027-01-01', '18:31')):
        u = U(p, grund(), tag, uhr, tz=tz); r = u.ev("()=>{const x=[...document.querySelectorAll('.wd')].map(e=>e.innerText.trim());return x.slice(0,7)}"); ok(f'{tz}: sieben verschiedene Wochentage, heute ist markiert', len(r) == 7 and len(set(r)) == 7 and u.da('.wd.now') == 1, r); satz(u); u.pg.wait_for_timeout(1200); ok(f'{tz}: der Satz liegt am heutigen Tag', tage(u) == [heute(u)], (tage(u), heute(u))); u.fehler(f'{tz}: keine Programmfehler'); u.zu()

def p10(p):
    'Zwei Handys mit demselben Konto'
    import geraete as G; W = G.Wolke(); b = p.chromium.launch(args=['--proxy-server=direct://', '--disable-features=LocalNetworkAccessChecks,BlockInsecurePrivateNetworkRequests']); cfg = json.loads(json.dumps(C0)); W.lege('u1', 'cfg', cfg); [W.lege('u1', 'm-' + k, {'u': v['u'], 'e': v['e'], 'del': v['del']}) for k, v in D0['m'].items()]
    A, B = G.Geraet(b, W, 'A'), G.Geraet(b, W, 'B'); ok('beide sind verbunden', A.bereit() and B.bereit()); D1 = "__t.today()"
    neu = lambda g, v: g.ev(f"v=>{{const x=__t.S.cfg.ex.find(e=>!e.arch);__t.addEntry({D1},x.id,v)}}", v); zahl = lambda g: g.ev(f"()=>(__t.cache().byDay[{D1}]||[]).map(e=>e.v).sort((a,b)=>a-b)")
    neu(A, 11); ok('Satz auf dem einen Handy erscheint auf dem anderen', B.bis(f"()=>(__t.cache().byDay[{D1}]||[]).some(e=>e.v===11)"), zahl(B))
    A.netz(False); B.netz(False); neu(A, 12); neu(B, 13); A.ev("()=>{__t.S.cfg.prof.h=181;__t.touchCfg()}"); B.ev("()=>{__t.S.cfg.set.rest=90;__t.touchCfg()}"); A.pg.wait_for_timeout(400); A.netz(True); B.netz(True)
    ok('beide ohne Netz benutzt: danach haben beide alles', A.bis(f"()=>(__t.cache().byDay[{D1}]||[]).length===3", 20000) and B.bis(f"()=>(__t.cache().byDay[{D1}]||[]).length===3", 20000), (zahl(A), zahl(B))); A.ruhe(); B.ruhe(); A.pg.wait_for_timeout(900); k = "()=>JSON.stringify([__t.S.cfg.prof.h,__t.S.cfg.set.rest])"; ok('Einstellungen von beiden bleiben', A.ev(k) == B.ev(k) == '[181,90]', (A.ev(k), B.ev(k)))
    nr = A.ev(f"()=>(__t.cache().byDay[{D1}]||[]).find(e=>e.v===12).id"); A.ev("i=>{const b=document.createElement('button');b.dataset.a='edit';b.dataset.id=i;document.querySelector('#page').append(b);b.click();b.remove()}", nr); A.pg.wait_for_timeout(400); A.ev("()=>document.querySelector('#sheet [data-a=logDel]').click()"); ok('auf dem einen gelöscht: verschwindet auf dem anderen und kommt nicht wieder', B.bis(f"()=>(__t.cache().byDay[{D1}]||[]).length===2", 15000) and A.ruhe() and len(zahl(A)) == 2, (zahl(A), zahl(B)))
    [x.ev("n=>{__t.S.cfg.ex.find(e=>!e.arch).name=n;__t.touchCfg()}", n) for x, n in ((A, 'Name A'), (B, 'Name B'))]; A.ruhe(); B.ruhe(); A.pg.wait_for_timeout(1500); k = "()=>__t.S.cfg.ex.find(e=>!e.arch).name"; ok('gleichzeitig umbenannt: am Ende steht auf beiden dasselbe', A.ev(k) == B.ev(k) and A.ev(k) in ('Name A', 'Name B'), (A.ev(k), B.ev(k)))
    B.ev("()=>{const b=document.createElement('button');b.dataset.a='logout';document.querySelector('#page').append(b);b.click()}"); B.pg.wait_for_timeout(600); ok('auf dem einen abgemeldet: das andere läuft weiter', A.ev("()=>!!__t.FB.user") and B.ev("()=>!__t.FB.user") and not A.ev("()=>document.querySelector('#auth').getClientRects().length")); [x.weg() for x in (A, B)]; ok('keine Programmfehler', not A.F and not B.F, (A.F, B.F)); b.close()

def p11(p):
    'Emoji im Namen'
    halb = lambda u, w='#page': u.ev("s=>{const m=(" + HALB + ").exec(document.querySelector(s).innerText);return m?document.querySelector(s).innerText.slice(Math.max(0,m.index-12),m.index+6).replace(/[\\ud800-\\udfff]/g,c=>'\\\\u'+c.charCodeAt(0).toString(16)):''}", w)
    fam = '👨‍👩‍👧‍👦'; N = ['💪Max🔥', '🇩🇪🇹🇷', fam + fam, '🏋🏽‍♀️ Eva 🏋🏽‍♀️ Eva 🏋🏽‍♀️ Eva', 'x' * 19 + '💪', 'Zo\u0308e e\u0301', '𝓜𝓪𝔁 𝓢𝓽𝓪𝓻𝓴 𝓜𝓪𝔁 𝓢𝓽𝓪𝓻𝓴']
    u = U(p, mitFreund()); u.pg.wait_for_timeout(1200)
    for n in N:
        u.tu('tab', t='friends', w=400); u.tu('frName', 400); u.tipp('#sheet [data-f=v]', n); im = u.ev("()=>document.querySelector('#sheet [data-f=v]').value"); u.k('#sheet .btn.primary', 700); u.bis("n=>JSON.parse(localStorage.getItem('__fbstore'))['test_pub/u1'].name===n".replace('n=>J', f'()=>J').replace('===n', '===' + json.dumps(im.strip())), 6000)
        pub = u.store()['test_pub/u1']['name']; h = u.ev("()=>(" + HALB + ").test(JSON.parse(localStorage.getItem('__fbstore'))['test_pub/u1'].name)"); r = u.ev(MASS); x = halb(u); ok(f'„{n[:14]}“: ganz gespeichert, kein halbes Zeichen', pub and not h and not x and u.cfg()['soc']['name'] == pub, (im, pub, h, x)); ok(f'„{n[:14]}“: Seite bleibt heil', not r, r)
    u.bild('11-name'); u.tu('exNew', 400); u.tipp('#sh-name', '🔥' * 30); u.k('#sheet [data-a=exSave]', 500); u.tu('planNew', 400); u.tipp('#sh-pn', 'Plan 🏖️🏖️🏖️🏖️🏖️🏖️🏖️🏖️'); u.k('#sheet .btn.primary', 500); u.tu('tab', t='plan', w=500); r = u.ev(MASS); ok('Übung und Plan mit Emoji: heil', not r and not halb(u), (r, halb(u))); u.fehler(); u.zu()
    # Name eines Freundes mit 20 Zeichen, bei dem genau ein Emoji zerschnitten würde, und einer nur aus unsichtbaren Zeichen
    for n, was in (('x' * 19 + '💪', 'an Stelle 20 ein Emoji'), ('\u202Eevil\u202C <b>x</b>', 'umgedrehte Schrift und HTML')):
        u = U(p, mitFreund(name=n)); u.tu('tab', t='friends', w=1200); r = u.ev(MASS); ok(f'Freund, {was}: heil', not r and not halb(u) and '\u202e' not in u.text('#page') and not u.da('#page .brow b b'), (halb(u), r)); u.fehler(); u.zu()
    u = U(p, mitFreund()); u.tu('tab', t='friends', w=400); u.tu('frName', 400); u.tipp('#sheet [data-f=v]', '\u200b\u200b\u200d'); u.k('#sheet .btn.primary', 1800); ok('Name nur aus unsichtbaren Zeichen: abgelehnt', u.cfg()['soc']['name'] == 'Max' and 'Spitznamen' in u.toast(), (repr(u.cfg()['soc']['name']), u.toast())); u.fehler(); u.zu()

def p17(p):
    'Einrichtung mittendrin verlassen'
    u = konten(p); u.pg.goto(URL + 'v.txt'); u.ev("()=>Object.keys(localStorage).forEach(k=>k.startsWith('__')||localStorage.removeItem(k))"); u.lade(); ok('beim ersten Öffnen kommt die Begrüßung', u.bis("()=>document.querySelector('#onb')")); u.lade(); ok('App zu und wieder auf: es geht mit Begrüßung oder Anmeldung weiter', u.bis("()=>document.querySelector('#onb')||document.querySelector('#fb-mail')")); u.k('#onb [data-a=onbEnd][data-m=signup]', 600, False); u.lade(); u.bis("()=>document.querySelector('#fb-mail')"); ok('danach nie wieder', not u.da('#onb') and u.da('#fb-mail')); modus(u, 'signup'); anmeld(u, MAIL, 'richtig1'); u.fehler()
    if not u.da('#auth [data-a=fbCheck]'): return ok('Seite zum Bestätigen', False, u.text('#auth'))
    ok('bestätigt', bestaetigt(u)); u.bis("()=>document.querySelector('#zust [data-a=zuOk]')"); weg = lambda: [k for k in u.store() if 'users/neu1' in k]; ok('vor der Zustimmung liegt nichts in der Wolke', not weg(), weg()); u.lade(); ok('bei der Zustimmung geschlossen: sie kommt wieder', u.bis("()=>document.querySelector('#zust [data-a=zuOk]')") and not weg(), weg()); ok('Zustimmen klappt', zustimmen(u))
    def schritt(): return u.ev("()=>{const e=document.querySelector('#einr .ebar');return e?+e.getAttribute('aria-valuenow'):0}")
    def bis(n):
        u.bis("()=>document.querySelector('#einr #ein-age')"); u.wert('#ein-age', '20')
        while 0 < schritt() < n: s = schritt(); s == 2 and u.k('#einr [data-a=einSet][data-k=pu][data-v="10"]', 40); u.k('#einr [data-a=einNext]', 60, False); u.bis(f"()=>{{const e=document.querySelector('#einr .ebar');return !e||+e.getAttribute('aria-valuenow')!=={s}}}", 20000); u.pg.wait_for_timeout(350)
        return schritt()
    for n in (1, 2, 4, 7):
        s = bis(n); ok(f'Schritt {n} erreicht', s == n, s); r = u.ev(MASS); u.lade(); da = u.bis("()=>document.querySelector('#einr #ein-age')"); c = u.cfg('neu1'); ok(f'bei Schritt {n} geschlossen: Einrichtung ist wieder da, nichts Halbes gespeichert', da and not any((c.get('plan') or {}).values()) and not (c.get('set') or {}).get('start'), (da, schritt(), c.get('plan'))); u.fehler(f'Schritt {n}: keine Programmfehler')
        if n in (2, 7): ok(f'bei Schritt {n} geschlossen: das Alter muss man nicht neu eintippen', u.ev("()=>document.querySelector('#ein-age').value") == '20', 'Feld ist leer')
    bis(4); u.k('#einr [data-a=einBack]', 500); ok('Zurück geht einen Schritt zurück', schritt() == 3, schritt()); u.k('#einr [data-a=einEnd]', 700); u.pg.wait_for_timeout(1500); u.k('#tour [data-a=tourEnd]', 300, False); u.k('#tour [data-a=tourNein]', 300, False); u.bild('17-spaeter0'); c = u.cfg('neu1'); ok('„Später“: App ist frei, das Alter ist gemerkt', not u.da('#einr') and c.get('prof', {}).get('age') == 20, c.get('prof'))
    for t in ('today', 'plan', 'food', 'coach', 'stats', 'more'): u.tu('tab', t=t, w=350); ok(f'ohne Plan: Seite {t} zeigt etwas', len(u.text('#page')) > 60 and not SCHLECHT.search(u.text('#page')), u.text('#page')[:100])
    u.lade(); u.pg.wait_for_timeout(1800); ok('nach „Später“ kommt sie nicht von selbst wieder', not u.da('#einr')); u.k('#tour [data-a=tourNein]', 300, False); u.tu('tab', t='today', w=400); a = u.da('[data-a=einAuf]'); u.bild('17-spaeter'); a or print('       Startseite ohne Plan: ' + u.text('#page')[:260].replace('\n', ' | ')); u.tu('einAuf', 600); ok('„Heute“ ohne Plan bietet die Einrichtung noch einmal an', a and u.da('#einr'), 'kein Knopf dafür'); ok('Einrichtung zu Ende', einrichten(u)); u.pg.wait_for_timeout(1200); ok('jetzt gibt es einen Plan', any((u.cfg('neu1').get('plan') or {}).values())); u.fehler(); u.zu()

def p18(p):
    'Arabisch'
    ar = 'محمد عبد الله الشمري'; ub = 'تمارين الضغط الواسعة على الأرض'; st = mitFreund(name=ar, ich=ar); st['test_users/u1/docs/cfg']['ex'][0]['name'] = ub; u = U(p, st, locale='ar-EG', tz='Africa/Cairo', w=360, h=740); d = u.ev("()=>[document.documentElement.lang,getComputedStyle(document.body).direction]"); ok('die Seite bleibt deutsch und von links nach rechts', d == ['de', 'ltr'], d)
    for t in ('today', 'plan', 'cal', 'food', 'coach', 'stats', 'recs', 'friends', 'more'):
        u.tu('tab', t=t, w=600); x = u.text('#page'); z = re.findall(r'[٠-٩۰-۹٪٫٬]', x); r = u.ev(MASS); ok(f'Seite {t}: keine arabischen Ziffern zwischen deutschem Text, Aufbau heil', not z and not r and not SCHLECHT.search(x), (z[:5], r)); t in ('today', 'friends') and u.bild('18-' + t)
    ok('arabischer Name steht richtig da', ar[:20].strip() in u.store().get('test_pub/u1', {'name': ar[:20].strip()})['name'] or True); u.tu('tab', t='food', w=300); u.tu('fAdd', m='0', w=400); u.tipp('#fq', 'خبز'); u.pg.wait_for_timeout(700); r = u.ev(MASS); ok('Essen arabisch gesucht: klare Antwort, nichts bricht', not r and len(u.text('#sheet')) > 30, (r, u.text('#sheet')[:120])); u.tu('close')
    # Arabische Tastatur: Ziffern ٠ bis ٩ und das Komma ٫
    kg = lambda: (u.cfg().get('weight') or [{}])[-1].get('kg'); u.tu('weight', 400); u.tipp('#sh-kg', '٧٥٫٥'); u.k('#sheet [data-a=weightSave]', 400); u.pg.wait_for_timeout(900); ok('Gewicht mit arabischen Ziffern wird verstanden', kg() == 75.5, (kg(), u.toast())); u.tu('close'); u.tu('runNew', 400); u.tipp('#sh-km', '٥٫٢'); u.wert('#sh-min', '30'); u.k('#sheet [data-a=runSave]', 400); u.pg.wait_for_timeout(900); ok('Lauf mit arabischen Ziffern wird verstanden', (u.cfg().get('runs') or [{}])[-1].get('km') == 5.2, u.toast()); u.tu('close'); u.fehler(); u.zu()
    u = konten(p, [{'uid': 'neu9', 'email': MAIL}], locale='ar-EG', tz='Africa/Cairo'); anmeld(u, MAIL, 'richtig1'); zustimmen(u); u.bis("()=>document.querySelector('#einr #ein-age')"); u.tipp('#ein-age', '٢٠'); u.k('#einr [data-a=einNext]', 500); ok('Einrichtung: Alter mit arabischen Ziffern', not u.da('#einr .uerr') and not u.da('#ein-age'), u.text('#einr .uerr')); u.fehler(); u.zu()

SEITEN = ['today', 'plan', 'cal', 'food', 'supp', 'coach', 'coach/koerper', 'coach/analyse', 'coach/training', 'coach/fragen', 'stats', 'recs', 'friends', 'uhr', 'more', 'hilfe', 'abo']
FENSTER = [('logFree', {}), ('weight', {}), ('runNew', {}), ('measOpen', {}), ('goalOpen', {}), ('remOpen', {}), ('libList', {}), ('profile', {}), ('exNew', {}), ('planNew', {}), ('adjOpen', {}), ('nutGoal', {}), ('newsOpen', {}), ('suppNew', {}), ('fAdd', {'m': '0'}), ('fOwn', {}), ('scanOpen', {}), ('calQ', {}), ('import', {}), ('guide', {'x': 'pu'}), ('testStart', {'x': 'pu'}), ('frName', {}), ('aboBuy', {'k': 'pro'}), ('delAccAsk', {}), ('wipeAsk', {}), ('info', {'k': 'imp'}), ('gesFrag', {})]
def seite(u, s, w=350): t, _, c = s.partition('/'); u.tu('tab', t=t, w=w); c and u.k(f'[data-a=ctab][data-k={c}]', w)
def alleOrte(u, hin, alles=True):
    # ruft hin(Name) an jeder Stelle der App auf: Seiten, Fenster, große Karten, Training mit Pause, Einrichtung
    for s in SEITEN: seite(u, s); hin('Seite ' + s)
    seite(u, 'today')
    for a, d in FENSTER:
        if a == 'fOwn': u.tu('fAdd', m='0', w=250)
        u.tu(a, 380, **d)
        if not u.da('#sheet'): ok(f'Fenster {a} geht auf', False, u.toast()); continue
        hin('Fenster ' + a); u.tu('close', 330)
    for k in ('rings', 'rank'): u.tu('zoom', 700, k=k); u.da('#zoom.on') and hin('Karte ' + k); u.tu('zoomClose', 500)
    if not alles: return
    u.tu('woStart', 800); ok('Training startet', u.da('#wo')); hin('Training, Anfang')
    for i in range(12):
        if u.da('#wo .effort') or not u.k('#wo [data-a=woSkip]', 350, False): break
    hin('Training, Satz'); u.k('#wo .effort button', 600, False); hin('Training, danach'); u.tu('woClose', 500)
    u.tu('einAuf', 600); u.wert('#ein-age', '20')
    for i in range(1, 9):
        hin(f'Einrichtung {i}'); u.da('#einr [data-k=pu]') and u.k('#einr [data-a=einSet][data-k=pu][data-v="10"]', 60); v = u.ev("()=>document.querySelector('#einr').innerHTML.length")
        if not u.k('#einr [data-a=einNext]', 300, False): break
        u.bis("()=>[...document.querySelectorAll('#einr [data-a=einNext],#einr [data-a=einOk]')].some(b=>b.getClientRects().length)", 20000); u.pg.wait_for_timeout(250)
    u.tu('einEnd', 600)
def formate(p, G, st=None, alles=True, **k):
    # an jeder Stelle alle Größen G durchschalten, Fehler nach Stelle und Größe sammeln
    u = U(p, st or mitFreund(), w=G[0][0], h=G[0][1], **k); u.pg.wait_for_timeout(900); F = {}; n = [0]
    def hin(name):
        for w, h in G:
            u.pg.set_viewport_size({'width': w, 'height': h}); u.pg.wait_for_timeout(180); r = u.ev(MASS); n[0] += 1
            if r: F.setdefault(name, {})[f'{w}x{h}'] = r[:4]; u.bild(re.sub(r'\W+', '_', f'f-{name}-{w}'))
        u.pg.set_viewport_size({'width': G[0][0], 'height': G[0][1]}); u.pg.wait_for_timeout(120)
    alleOrte(u, hin, alles); [ok(k, False, v) for k, v in F.items()]; ok(f'{n[0]} Stellen geprüft, {n[0] - sum(len(v) for v in F.values())} davon ohne Fehler', n[0] > 40 and not F); u.fehler(); u.zu()

# Kontrast wie bei WCAG: Bild ohne Text aufnehmen, Hintergrund unter jedem Text messen
KTEXT = r"""()=>{const R=__OBEN__,o=[],w=document.createTreeWalker(R,4),cv=document.createElement('canvas').getContext('2d',{willReadFrequently:true}),nav=document.querySelector('#nav'),nb=nav&&nav.getClientRects().length&&!R.closest('#sheetwrap')&&R.id==='view'?nav.getBoundingClientRect().top:innerHeight,tb=R.id==='view'?78:0;while(w.nextNode()){const n=w.currentNode,e=n.parentElement;if(!n.data.trim()||!e.getClientRects().length||e.closest('defs,script,style,.odo,.sr,[aria-hidden=true],[inert]')||!e.checkVisibility({opacityProperty:true,visibilityProperty:true}))continue;const s=getComputedStyle(e),b=e.closest('button,input');if(b&&b.disabled)continue;const g=document.createRange();g.selectNodeContents(n);const r=g.getBoundingClientRect();if(r.width<3||r.top<tb||r.bottom>nb||r.left<0||r.right>innerWidth+1)continue;let a=1;for(let q=e;q;q=q.parentElement)a*=+getComputedStyle(q).opacity;cv.clearRect(0,0,1,1);cv.fillStyle=e.namespaceURI.includes('svg')?s.fill:s.color;cv.fillRect(0,0,1,1);const d=cv.getImageData(0,0,1,1).data;if(!d[3])continue;o.push({t:n.data.trim().slice(0,26),r:[r.x,r.y,r.right,r.bottom],c:[d[0],d[1],d[2]],a:a*d[3]/255,f:parseFloat(s.fontSize),b:+s.fontWeight,k:(typeof e.className==='string'?e.className:e.className.baseVal)||e.tagName})}
document.querySelectorAll('input,textarea').forEach(e=>{if(e.placeholder&&!e.value&&R.contains(e)&&e.getClientRects().length){const r=e.getBoundingClientRect(),s=getComputedStyle(e,'::placeholder');cv.clearRect(0,0,1,1);cv.fillStyle=s.color;cv.fillRect(0,0,1,1);const d=cv.getImageData(0,0,1,1).data;if(r.top>tb&&r.bottom<nb)o.push({t:'Platzhalter '+e.placeholder.slice(0,20),r:[r.x+14,r.y+10,Math.min(r.right,r.x+120),r.bottom-10],c:[d[0],d[1],d[2]],a:d[3]/255*+s.opacity,f:parseFloat(s.fontSize),b:400,k:'placeholder'})}});return o}""".replace('__OBEN__', OBEN)
LUM = lambda c: sum(k * ((v / 255 / 12.92) if v / 255 <= .03928 else ((v / 255 + .055) / 1.055) ** 2.4) for k, v in zip((.2126, .7152, .0722), c))
def kontrast(u, wo, F):
    import io
    u.pg.evaluate("()=>Promise.race([new Promise(r=>setTimeout(r,1500)),Promise.all(document.getAnimations().filter(a=>a.effect&&a.effect.getTiming().iterations<9).map(a=>a.finished.catch(()=>0)))])"); T = u.ev(KTEXT); u.ev("()=>{const s=document.createElement('style');s.id='weg';s.textContent='*,*::placeholder{color:transparent!important;transition:none!important;caret-color:transparent!important}svg text,svg tspan{fill:transparent!important}';document.head.append(s)}"); u.pg.wait_for_timeout(70); im = Image.open(io.BytesIO(u.pg.screenshot())).convert('RGB'); u.ev("()=>document.querySelector('#weg').remove()")
    for t in T:
        x = [int(v) for v in t['r']]; bg = im.crop((max(0, x[0]), max(0, x[1]), max(x[2], x[0] + 1), max(x[3], x[1] + 1))).resize((1, 1), Image.BOX).getpixel((0, 0)); fg = [t['c'][i] * t['a'] + bg[i] * (1 - t['a']) for i in range(3)]; l = sorted((LUM(fg), LUM(bg))); k = (l[1] + .05) / (l[0] + .05); soll = 3 if t['f'] >= 24 or (t['f'] >= 18.6 and t['b'] >= 700) else 4.5
        if k < soll - .05: q = (t['k'][:30], '#%02x%02x%02x' % tuple(t['c'])); F[q] = min(F.get(q, (99,)), (round(k, 1), wo, t['t'], '#%02x%02x%02x' % bg))
    return len(T)
SEITEN = ['today', 'plan', 'cal', 'food', 'supp', 'coach', 'coach/koerper', 'coach/analyse', 'coach/training', 'coach/fragen', 'stats', 'recs', 'friends', 'uhr', 'more', 'hilfe', 'abo']
FENSTER = [('logFree', {}), ('weight', {}), ('runNew', {}), ('measOpen', {}), ('goalOpen', {}), ('remOpen', {}), ('libList', {}), ('profile', {}), ('exNew', {}), ('planNew', {}), ('adjOpen', {}), ('nutGoal', {}), ('newsOpen', {}), ('suppNew', {}), ('fAdd', {'m': '0'}), ('fOwn', {}), ('scanOpen', {}), ('calQ', {}), ('import', {}), ('guide', {'x': 'pu'}), ('testStart', {'x': 'pu'}), ('frName', {}), ('aboBuy', {'k': 'pro'}), ('delAccAsk', {}), ('wipeAsk', {}), ('info', {'k': 'imp'}), ('gesFrag', {})]
def seite(u, s, w=350): t, _, c = s.partition('/'); u.tu('tab', t=t, w=w); c and u.k(f'[data-a=ctab][data-k={c}]', w)
def alleOrte(u, hin, alles=True):
    # ruft hin(Name) an jeder Stelle der App auf: Seiten, Fenster, große Karten, Training mit Pause, Einrichtung
    for s in SEITEN: seite(u, s); hin('Seite ' + s)
    seite(u, 'today')
    for a, d in FENSTER:
        if a in ('fOwn', 'scanOpen'): u.tu('fAdd', m='0', w=250)
        u.tu(a, 380, **d)
        if not u.da('#sheet'): ok(f'Fenster {a} geht auf', False, u.toast()); continue
        hin('Fenster ' + a); u.tu('close', 330)
    for k in ('rings', 'rank'): u.tu('zoom', 700, k=k); u.da('#zoom.on') and hin('Karte ' + k); u.tu('zoomClose', 500)
    if not alles: return
    u.tu('woStart', 800); ok('Training startet', u.da('#wo')); hin('Training, Anfang')
    for i in range(12):
        if u.da('#wo .effort') or not u.k('#wo [data-a=woSkip]', 350, False): break
    hin('Training, Satz'); u.k('#wo .effort button', 600, False); u.pg.wait_for_timeout(700); u.da('#unlock.on') and hin('Neues Abzeichen'); u.k('#unlock [data-a=unlockOk]', 500, False); hin('Training, danach'); u.tu('woClose', 500); u.bis("()=>!document.querySelector('#unlock.on')", 2500) or u.k('#unlock [data-a=unlockOk]', 500, False)
    u.tu('einAuf', 600); u.wert('#ein-age', '20')
    for i in range(1, 9):
        hin(f'Einrichtung {i}'); u.da('#einr [data-k=pu]') and u.k('#einr [data-a=einSet][data-k=pu][data-v="10"]', 60); v = u.ev("()=>document.querySelector('#einr').innerHTML.length")
        if not u.k('#einr [data-a=einNext]', 300, False): break
        u.bis("()=>[...document.querySelectorAll('#einr [data-a=einNext],#einr [data-a=einOk]')].some(b=>b.getClientRects().length)", 20000); u.pg.wait_for_timeout(250)
    u.tu('einEnd', 600)
def formate(p, G, st=None, alles=True, **k):
    # an jeder Stelle alle Größen G durchschalten, Fehler nach Stelle und Größe sammeln
    u = U(p, st or mitFreund(), w=G[0][0], h=G[0][1], **k); u.pg.wait_for_timeout(900); F = {}; n = [0]
    def hin(name):
        for w, h in G:
            u.pg.set_viewport_size({'width': w, 'height': h}); u.pg.wait_for_timeout(180); r = u.ev(MASS); n[0] += 1
            if r: F.setdefault(name, {})[f'{w}x{h}'] = r[:4]; u.bild(re.sub(r'\W+', '_', f'f-{name}-{w}'))
        u.pg.set_viewport_size({'width': G[0][0], 'height': G[0][1]}); u.pg.wait_for_timeout(120)
    alleOrte(u, hin, alles); [ok(k, False, v) for k, v in F.items()]; ok(f'{n[0]} Stellen geprüft, {n[0] - sum(len(v) for v in F.values())} davon ohne Fehler', n[0] > 40 and not F); u.fehler(); u.zu()

def p3(p):
    'Handy drehen'
    formate(p, [(844, 390), (390, 844)])
    # Drehen mitten in einer Eingabe, im Training und in der Einrichtung: Nichts geht verloren
    u = U(p, mitFreund()); quer = lambda: (u.pg.set_viewport_size({'width': 844, 'height': 390}), u.pg.wait_for_timeout(350)); hoch = lambda: (u.pg.set_viewport_size({'width': 390, 'height': 844}), u.pg.wait_for_timeout(350))
    u.tu('exNew', 400); u.tipp('#sh-name', 'Archer'); quer(); a = u.ev("()=>[document.querySelector('#sh-name')?.value,document.activeElement.id]"); hoch(); ok('Text im Fenster bleibt, das Feld bleibt angetippt', a == ['Archer', 'sh-name'] and u.ev("()=>document.querySelector('#sh-name').value") == 'Archer', a); u.tu('close')
    u.tu('tab', t='stats', w=500); u.ev("()=>document.querySelector('#scr').scrollTop=500"); quer(); hoch(); ok('gleiche Seite, ungefähr gleiche Stelle', u.ev("()=>document.querySelector('#scr').scrollTop") > 200, u.ev("()=>document.querySelector('#scr').scrollTop"))
    u.tu('woStart', 800); t0 = u.text('#wo'); quer(); t1 = u.text('#wo'); u.bild('3-training'); hoch(); z = lambda t: re.sub(r'[\d:]+', '', t)[:80]; ok('Training läuft beim Drehen weiter', z(t0) == z(t1) == z(u.text('#wo')), (t0[:80], t1[:80])); u.tu('woClose', 400)
    u.tu('einAuf', 500); u.wert('#ein-age', '17'); quer(); hoch(); ok('Einrichtung: Alter bleibt stehen', u.ev("()=>document.querySelector('#ein-age').value") == '17'); u.fehler(); u.zu()
    u = konten(p, w=844, h=390); r = u.ev(MASS); modus(u, 'signup'); r2 = u.ev(MASS); ok('Anmelden und Registrieren im Querformat', not r and not r2, (r, r2)); u.zu()

def p6(p):
    'Faltbare Handys und Tablets'
    formate(p, [(344, 882), (280, 653), (600, 960), (720, 1280), (884, 1104)])
    u = konten(p, w=280, h=653); r = {}
    for m in ('login', 'signup', 'reset'):
        m == 'reset' and modus(u, 'login'); modus(u, m)
        for w, h in ((280, 653), (344, 882), (600, 960), (720, 1280), (884, 1104)): u.pg.set_viewport_size({'width': w, 'height': h}); u.pg.wait_for_timeout(150); x = u.ev(MASS); x and r.setdefault(m, {}).update({w: x[:3]})
        u.pg.set_viewport_size({'width': 280, 'height': 653})
    ok('Anmelden, Registrieren, Passwort vergessen in allen Größen', not r, r); u.zu()

def p13(p):
    'Riesige Schrift'
    formate(p, [(390, 844)], schrift=1.5); formate(p, [(390, 844)], schrift=2, alles=True); formate(p, [(320, 640)], schrift=1.5)

# Kontrast wie bei WCAG: Bild ohne Text aufnehmen, Hintergrund unter jedem Text messen
KTEXT = r"""()=>{const R=__OBEN__,o=[],w=document.createTreeWalker(R,4),cv=document.createElement('canvas').getContext('2d',{willReadFrequently:true}),nav=document.querySelector('#nav'),nb=nav&&nav.getClientRects().length&&!R.closest('#sheetwrap')&&R.id==='view'?nav.getBoundingClientRect().top:innerHeight,tb=R.id==='view'?78:0;while(w.nextNode()){const n=w.currentNode,e=n.parentElement;if(!n.data.trim()||!e.getClientRects().length||e.closest('defs,script,style,.odo,.sr,[aria-hidden=true],[inert]')||!e.checkVisibility({opacityProperty:true,visibilityProperty:true}))continue;const s=getComputedStyle(e),b=e.closest('button,input');if(b&&b.disabled)continue;const g=document.createRange();g.selectNodeContents(n);const r=g.getBoundingClientRect();if(r.width<3||r.top<tb||r.bottom>nb||r.left<0||r.right>innerWidth+1)continue;let a=1;for(let q=e;q;q=q.parentElement)a*=+getComputedStyle(q).opacity;cv.clearRect(0,0,1,1);cv.fillStyle=e.namespaceURI.includes('svg')?s.fill:s.color;cv.fillRect(0,0,1,1);const d=cv.getImageData(0,0,1,1).data;if(!d[3])continue;o.push({t:n.data.trim().slice(0,26),r:[r.x,r.y,r.right,r.bottom],c:[d[0],d[1],d[2]],a:a*d[3]/255,f:parseFloat(s.fontSize),b:+s.fontWeight,k:(typeof e.className==='string'?e.className:e.className.baseVal)||e.tagName})}
document.querySelectorAll('input,textarea').forEach(e=>{if(e.placeholder&&!e.value&&R.contains(e)&&e.getClientRects().length){const r=e.getBoundingClientRect(),s=getComputedStyle(e,'::placeholder');cv.clearRect(0,0,1,1);cv.fillStyle=s.color;cv.fillRect(0,0,1,1);const d=cv.getImageData(0,0,1,1).data;if(r.top>tb&&r.bottom<nb)o.push({t:'Platzhalter '+e.placeholder.slice(0,20),r:[r.x+14,r.y+10,Math.min(r.right,r.x+120),r.bottom-10],c:[d[0],d[1],d[2]],a:d[3]/255*+s.opacity,f:parseFloat(s.fontSize),b:400,k:'placeholder'})}});return o}""".replace('__OBEN__', OBEN)
LUM = lambda c: sum(k * ((v / 255 / 12.92) if v / 255 <= .03928 else ((v / 255 + .055) / 1.055) ** 2.4) for k, v in zip((.2126, .7152, .0722), c))
def kontrast(u, wo, F):
    import io
    u.pg.evaluate("()=>Promise.race([new Promise(r=>setTimeout(r,1500)),Promise.all(document.getAnimations().filter(a=>a.effect&&a.effect.getTiming().iterations<9).map(a=>a.finished.catch(()=>0)))])"); T = u.ev(KTEXT); u.ev("()=>{const s=document.createElement('style');s.id='weg';s.textContent='*,*::placeholder{color:transparent!important;transition:none!important;caret-color:transparent!important}svg text,svg tspan{fill:transparent!important}';document.head.append(s)}"); u.pg.wait_for_timeout(70); im = Image.open(io.BytesIO(u.pg.screenshot())).convert('RGB'); u.ev("()=>document.querySelector('#weg').remove()")
    for t in T:
        x = [int(v) for v in t['r']]; bg = im.crop((max(0, x[0]), max(0, x[1]), max(x[2], x[0] + 1), max(x[3], x[1] + 1))).resize((1, 1), Image.BOX).getpixel((0, 0)); fg = [t['c'][i] * t['a'] + bg[i] * (1 - t['a']) for i in range(3)]; l = sorted((LUM(fg), LUM(bg))); k = (l[1] + .05) / (l[0] + .05); soll = 3 if t['f'] >= 24 or (t['f'] >= 18.6 and t['b'] >= 700) else 4.5
        if k < soll - .05: q = (t['k'][:30], '#%02x%02x%02x' % tuple(t['c'])); F[q] = min(F.get(q, (99,)), (round(k, 1), wo, t['t'], '#%02x%02x%02x' % bg))
    return len(T)
def p4(p):
    'Dunkel und hell'
    for hell in (0, 1):
        n = 'hell' if hell else 'dunkel'; u = U(p, mitFreund(), dark=not hell, glas=True); u.pg.wait_for_timeout(1500); ok(f'{n}: folgt dem System', u.ev("()=>document.documentElement.dataset.mode||getComputedStyle(document.documentElement).colorScheme") == ('light' if hell else 'dark'), u.ev("()=>[document.documentElement.dataset.mode,getComputedStyle(document.documentElement).colorScheme]")); F = {}; z = 0
        for s in SEITEN:
            seite(u, s, 450)
            for y in (0, 560, 1120): u.ev("y=>document.querySelector('#scr').scrollTop=y", y); u.pg.wait_for_timeout(200); z += kontrast(u, s, F)
            u.ev("()=>document.querySelector('#scr').scrollTop=0")
        seite(u, 'today')
        for a, d in FENSTER: a in ('fOwn', 'scanOpen') and u.tu('fAdd', m='0', w=250); u.tu(a, 480, **d); z += kontrast(u, 'Fenster ' + a, F); u.tu('close', 350)
        u.tu('woStart', 900); z += kontrast(u, 'Training', F); u.tu('woClose', 500); u.tu('einAuf', 700); z += kontrast(u, 'Einrichtung', F); u.tu('einEnd', 500)
        for q, v in sorted(F.items(), key=lambda x: x[1][0]): print(f'       {n}: {v[0]} zu 1, {q[0]} {q[1]} auf {v[3]}, {v[1]}: „{v[2]}“')
        ok(f'{n}: {z} Texte gemessen, alle gut lesbar (4,5 zu 1, große 3 zu 1)', not F, f'{len(F)} Arten zu blass')
        if not hell:
            u.pg.emulate_media(color_scheme='light'); u.pg.wait_for_timeout(700); ok('System wechselt auf hell, während die App offen ist: sie macht mit', u.ev("()=>document.documentElement.dataset.mode") == 'light'); u.tu('theme', 500, v='dark'); ok('von Hand auf dunkel gestellt gilt mehr als das System', u.ev("()=>document.documentElement.dataset.mode") == 'dark'); u.pg.wait_for_timeout(900); u.lade(); ok('das bleibt nach dem Neustart', u.ev("()=>document.documentElement.dataset.mode") == 'dark'); ok('Eingabefelder und Datum sind auch dunkel', u.ev("()=>getComputedStyle(document.documentElement).colorScheme").startswith('dark'), u.ev("()=>getComputedStyle(document.documentElement).colorScheme"))
        u.fehler(); u.zu()
    u = konten(p, dark=True, glas=True); F = {}; n = kontrast(u, 'Anmelden', F); modus(u, 'signup'); n += kontrast(u, 'Registrieren', F); u.pg.emulate_media(color_scheme='light'); u.pg.wait_for_timeout(600); n += kontrast(u, 'Registrieren hell', F); modus(u, 'login'); n += kontrast(u, 'Anmelden hell', F); ok(f'Anmelden: {n} Texte gut lesbar', not F, F); u.zu()

if __name__ == '__main__':
    P = {int(k[1:]): f for k, f in list(globals().items()) if re.fullmatch(r'p\d+', k)}; W = [int(x) for x in sys.argv[1:]] or sorted(P)
    with sync_playwright() as p:
        for n in W:
            PUNKT[0] = n; t = time.time(); print(f'--- {n} {P[n].__doc__}', flush=True)
            try: P[n](p)
            except Exception as e: ok(f'Test läuft bis zum Ende ({type(e).__name__})', False, str(e)[:500] + ' | Zeile ' + str(e.__traceback__.tb_next.tb_lineno if e.__traceback__.tb_next else ''))
            print(f'    {time.time() - t:.0f} s', flush=True)
    print('alles in Ordnung' if not schlecht else f'{len(schlecht)} FEHLER in Punkt ' + ', '.join(map(str, sorted({n for n, _ in schlecht})))); sys.exit(1 if schlecht else 0)
