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
class U(Nutzer):
    def __init__(s, p, st=None, tag=TAG, uhr='16:30', glas=False, **k):
        s.uhr = uhr; ls = k.pop('ls', None) or {}; super().__init__(p, 'liste19', tag, store=st if st is not None else grund(), **k); s.ctx.add_init_script(NETZ); glas or s.ctx.add_init_script(OHNEGLAS)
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
for(const r of g.getClientRects()){if(r.width<2||r.height<2)continue;let aus=r.right>W+1||r.left<-1,z=0;for(let p=e;p&&p!==document.body;p=p.parentElement){const c=getComputedStyle(p),b=p.getBoundingClientRect();if(/auto|scroll/.test(c.overflowX)&&p.scrollWidth>p.clientWidth+1){aus=0;z=1;break}if(c.textOverflow==='ellipsis'&&/hidden|clip/.test(c.overflowX)){aus=0;break}if(/hidden|clip/.test(c.overflowX)&&(r.right>b.right+1.5||r.left<b.left-1.5)){aus=1;break}
if(/hidden|clip/.test(c.overflowY)&&!c.webkitLineClamp.match(/\d/)&&r.bottom>b.bottom+3&&r.top<b.bottom-3){aus=2;break}}if(aus)o.push((aus===2?'Text unten abgeschnitten: ':'Text abgeschnitten: ')+k.data.trim().slice(0,40));else if(!z)T.push([r,k,e])}}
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
        vor = u.ev("()=>document.querySelector('#einr').innerHTML"); u.da('#einr [data-k=pu]') and u.k('#einr [data-a=einSet][data-k=pu][data-v="1"]', 60)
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
    u.pg.fill('#fb-mail', ' ' + MAIL + ' '); u.k('#auth [data-a=fbReset]', 200); fertig(u); ok('mit Leerzeichen davor und dahinter geht es', 'unterwegs' in u.text('#auth') and u.ev('__ruf').count('vergessen ' + MAIL) == 1, u.ev('__ruf')); modus(u, 'login'); anmeld(u, MAIL, 'richtig1'); ok('danach klappt die Anmeldung ganz normal', u.ev("document.querySelector('#auth').hidden")); u.fehler(); u.zu()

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
    modus(u, 'login'); ok('beim Wechsel zu „Anmelden“ bleibt die Adresse stehen', u.ev("document.querySelector('#fb-mail').value").strip().lower() == MAIL); anmeld(u, MAIL, 'neuesPasswort9'); ok('das neue Passwort gilt nicht für das alte Konto', 'stimmt nicht' in u.text('#auth'), u.text('#auth')); anmeld(u, MAIL, 'richtig1'); ok('das alte schon', u.ev("document.querySelector('#auth').hidden")); u.fehler(); u.zu()
    u = konten(p, ls=None); u.ls(__lahm='700'); modus(u, 'signup'); u.pg.fill('#fb-mail', 'neu@beispiel.de'); u.pg.fill('#fb-pass', 'richtig1'); u.pg.fill('#fb-pass2', 'richtig1'); u.ev("()=>{for(let i=0;i<4;i++){const b=document.querySelector('#auth [data-a=fbSubmit]');b&&b.click()}}"); ok('beim Warten sieht man, dass etwas passiert', 'Bitte warten' in u.text('#auth'), u.text('#auth')); u.pg.wait_for_timeout(200); fertig(u)
    ok('viermal schnell getippt: ein Konto, eine Anfrage', u.ev("__ruf.filter(x=>x.startsWith('neu')).length") == 1 and 'gibt es schon' not in u.text('#auth') and 'Bestätige' in u.text('#auth'), (u.ev('__ruf'), u.text('#auth')))
    u.ls(__lahm='0'); u.lade(); u.bis("()=>document.querySelector('#auth [data-a=fbCheck]')"); ok('App zu und wieder auf: wartet weiter auf die Bestätigung', 'Bestätige deine E-Mail' in u.text('#auth'), u.text('#auth')[:200]); u.k('#auth [data-a=logout]', 300); modus(u, 'signup'); t = anmeld(u, 'neu@beispiel.de', 'richtig1'); ok('unbestätigt noch einmal registrieren: Hinweis statt zweitem Konto', 'gibt es schon ein Konto' in t and len(K()) == 1, t)
    modus(u, 'login'); t = anmeld(u, 'neu@beispiel.de', 'richtig1'); ok('mit Anmelden kommt man zurück zum Bestätigen', 'Bestätige' in t, t); ok('und dann in die App', bestaetigt(u)); u.fehler(); u.zu()

def p15(p):
    'Passwort nur aus Leerzeichen'
    u = konten(p, [{'uid': 'u1', 'email': MAIL, 'pw': ' mit Rand '}]); modus(u, 'signup'); K = lambda: len(u.ev("JSON.parse(localStorage.getItem('__konten'))"))
    for q in (' ' * 8, ' ' * 40, '\t' * 9, '\u00a0' * 10, '\u2003' * 10): t = anmeld(u, 'neu@beispiel.de', q); ok(f'{len(q)} Mal {q[0]!r}: kein Konto, klarer Hinweis', K() == 1 and u.da('#auth [role=alert]') and 'Passwort' in u.text('#auth [role=alert]'), t)
    ok('der Hinweis passt: 40 Leerzeichen sind nicht „weniger als 8 Zeichen“', 'mindestens 8 Zeichen' not in (anmeld(u, 'neu@beispiel.de', ' ' * 40) and u.text('#auth [role=alert]')) or 'Leerzeichen' in u.text('#auth [role=alert]'), u.text('#auth [role=alert]'))
    anmeld(u, 'neu@beispiel.de', 'kurz'); ok('zu kurz: Hinweis', '8 Zeichen' in u.text('#auth')); anmeld(u, 'neu@beispiel.de', 'richtig1', 'richtig2'); ok('zwei verschiedene: Hinweis', 'nicht gleich' in u.text('#auth')); modus(u, 'login'); anmeld(u, MAIL, ' ' * 8); ok('Anmelden mit Leerzeichen: Hinweis statt Absturz', u.da('#auth [role=alert]') == 1); anmeld(u, MAIL, 'mit Rand'); ok('Leerzeichen am Rand gehören zum Passwort', 'stimmt nicht' in u.text('#auth')); anmeld(u, MAIL, ' mit Rand '); ok('genau so eingegeben klappt es', u.ev("document.querySelector('#auth').hidden")); zustimmen(u)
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

if __name__ == '__main__':
    P = {int(k[1:]): f for k, f in list(globals().items()) if re.fullmatch(r'p\d+', k)}; W = [int(x) for x in sys.argv[1:]] or sorted(P)
    with sync_playwright() as p:
        for n in W:
            PUNKT[0] = n; t = time.time(); print(f'--- {n} {P[n].__doc__}', flush=True)
            try: P[n](p)
            except Exception as e: ok(f'Test läuft bis zum Ende ({type(e).__name__})', False, str(e)[:500] + ' | Zeile ' + str(e.__traceback__.tb_next.tb_lineno if e.__traceback__.tb_next else ''))
            print(f'    {time.time() - t:.0f} s', flush=True)
    print('alles in Ordnung' if not schlecht else f'{len(schlecht)} FEHLER in Punkt ' + ', '.join(map(str, sorted({n for n, _ in schlecht})))); sys.exit(1 if schlecht else 0)
