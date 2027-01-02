# v33: Konto löschen (ganzer Weg in der Oberfläche), Abos, Geschenke, Einladungen, Freunde, Alter
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); from geb import geb
import os, sys; T = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [T, os.path.join(T, 'sim')]
from basis import *
TAG = '2026-12-24'; ms = lambda s: int(D.datetime.fromisoformat(s + 'T12:00:00').timestamp() * 1000); schlecht = []
def ok(n, b, x=''): print(('ok     ' if b else 'FEHLER ') + n, '' if b else x, flush=True); b or schlecht.append(n)
D0 = json.load(open('demo.json')); C0 = dict(D0['cfg'], uhr=None, ok={'v': 9, 't': 1}); C0['set'] = dict(C0.get('set') or {}, start=1)
def grund(cfg=None, **extra):
    st = {'test_users/u1/docs/cfg': dict(json.loads(json.dumps(C0)), **(cfg or {}))}; st.update({'test_users/u1/docs/m-' + k: {'u': v['u'], 'e': v['e'], 'del': v['del']} for k, v in D0['m'].items()}); st.update(extra); return st
# Schalter für den Nachbau: __weg = so oft scheitert das Löschen des Kontos, __netz=0 = ohne Netz, __lahm = langsame Antworten; dazu Regeln wie in der echten Datenbank
ART = """(()=>{const L=localStorage,a=firebase.auth().currentUser;if(a){const d=a.delete;a.delete=async()=>{const n=+L.getItem('__weg')||0;if(n){L.setItem('__weg',n-1);throw{code:'auth/network-request-failed'}}return d()}}
const f=firebase.firestore,aus=()=>L.getItem('__netz')==='0',lahm=+L.getItem('__lahm')||0,W=ms=>new Promise(r=>setTimeout(r,ms)),nie=()=>new Promise(()=>{}),nein=()=>Promise.reject({code:'permission-denied'});
const doc=(r,p)=>{const g=r.get,s=r.set,d=r.delete,o=r.onSnapshot,c=r.collection;r.get=async()=>{if(aus())throw{code:'unavailable'};await W(lahm);const x=await g();x.ref=r;return x};r.set=(v,q)=>aus()?nie():/pub|rewards/.test(p)&&/[<>]/.test(v.name||'')?nein():s(v,q);
r.delete=()=>aus()?nie():/watch|fcodes/.test(p)&&!(p in __fbstore)?nein():d();r.onSnapshot=(...z)=>{if(!aus())return o(...z);const cb=z.find(q=>typeof q==='function');setTimeout(()=>cb({exists:false,data:()=>undefined,metadata:{fromCache:true}}),300);return()=>{}};r.collection=n=>col(c(n),p+'/'+n);return r};
const col=(q,p)=>{const d=q.doc,g=q.get,o=q.onSnapshot;q.doc=i=>doc(d(i),p+'/'+i);q.get=async()=>{if(aus())throw{code:'unavailable'};await W(lahm);const x=await g();x.docs.forEach(e=>doc(e.ref,p+'/'+e.id));return x};q.onSnapshot=(...z)=>aus()?()=>{}:o(...z);return q};
const F=()=>{const x=f();return{collection:n=>col(x.collection(n),n),batch:x.batch}};F.FieldValue=f.FieldValue;firebase.firestore=F})()"""
with sync_playwright() as p:
    u = Nutzer(p, 'konto', TAG); u.ctx.add_init_script(ART)
    def neu(st, warte=900, **ls):
        u.pg.goto(URL + 'v.txt'); u.ev("([st,ls])=>{localStorage.clear();const o={'ht-onb':'1','heimtraining-seen':'999',__fbuser:JSON.stringify({uid:'u1',email:'a@b.de'}),__fbstore:JSON.stringify(st),...ls};for(const k in o)localStorage.setItem(k,o[k])}", [st, ls]); lade(warte)
    def lade(warte=900, tag=TAG, **ls):
        u.pg.goto(URL + 'v.txt'); u.ev("ls=>{for(const k in ls)localStorage.setItem(k,ls[k])}", ls); u.heute(tag); u.pg.wait_for_timeout(warte)
    def live(k, d): u.ev("([k,d])=>{const [c,i]=k.split('/'),r=firebase.firestore().collection('test_'+c).doc(i);return d?r.set(d):r.delete()}", [k, d]); u.pg.wait_for_timeout(150)
    def cloud(f): u.pg.goto(URL + 'v.txt'); s = u.store(); f(s); u.ev("s=>localStorage.setItem('__fbstore',JSON.stringify(s))", s)
    def tu(a, w=350, **d): u.ev("([a,d])=>{const b=document.createElement('button');b.dataset.a=a;Object.assign(b.dataset,d);document.querySelector('#page').append(b);b.click();b.remove()}", [a, d]); u.pg.wait_for_timeout(w)
    def wert(sel, v): u.ev("([s,v])=>{const e=document.querySelector(s);e.value=v;e.dispatchEvent(new Event('input',{bubbles:true}))}", [sel, v])
    toast = lambda: u.text('#toast'); sub = lambda: u.store().get('test_subs/u1') or {}; tage = lambda t: round((t - ms(TAG)) / 864e5)
    def zahl(): [u.k(f'#sheet [data-k={k}]', 80, False) for k in ('agb', 'wid', 'par')]; u.k('#sheet [data-a=payDo]', 450)
    def abo(): tu('aboOpen'); return u.text('#page').replace('\n', ' ')
    def loesch(w): # warten, bis das Löschen wirklich fertig ist, auch auf einem vollen Rechner
        u.k('#sheet [data-a=delAccDo]', w)
        for _ in range(60):
            if 'Wird gelöscht' not in u.text('#sheet'): break
            u.pg.wait_for_timeout(150)
        u.pg.wait_for_timeout(150)

    # 1 Konto löschen: von den Einstellungen bis nichts mehr da ist, auch nach einem Abbruch
    st = grund({'soc': {'on': 1, 'name': 'Max', 'code': 'ABCDEF'}, 'uhr': {'ok': 1, 'tok': 'x' * 40, 'an': 1}, 'refUsed': 'EVAEVA'})
    for v in ('', 'test_'):
        st.update({v + 'fcodes/ABCDEF': {'uid': 'u1'}, v + 'fcodes/ZWEITE': {'uid': 'u1'}, v + 'fcodes/EVAEVA': {'uid': 'u9'}, v + 'pub/u1': {'name': 'Max'}, v + 'pub/u9': {'name': 'Eva'}, v + 'subs/u1': {'tier': 'plus', 'until': 1}, v + 'meta/u1': {'last': 1}, v + 'rewards/u9/items/u1': {'from': 'u1', 'name': 'Max', 'at': 1}, v + 'users/u1/routes/r1': {'p': 'abc'}, v + 'watch/' + 'x' * 40: {'uid': 'u1', 't': ''}, v + 'watch/' + 'y' * 40: {'uid': 'u1', 't': ''}})
    st.update({'rewards/u1/items/u7': {'from': 'u7', 'name': 'Bo', 'at': 1}, 'users/u1/docs/cfg': dict(C0, refUsed='EVAEVA'), 'users/u1/docs/m-2026-11': {'u': 1, 'e': [], 'del': []}, 'test_users/u9/docs/cfg': {'u': 1}})
    neu(st, __weg='1'); u.pg.click('#gear button'); u.pg.wait_for_timeout(700); u.pg.click('#qm [data-a=tab]'); u.pg.wait_for_timeout(700); u.k('[data-a=delAccAsk]', 400); ok('Zahnrad, Alle Einstellungen, Konto und Daten löschen', u.da('#del-pw') == 1)
    wert('#del-pw', 'falsch'); loesch(500); ok('falsches Passwort: Meldung, nichts gelöscht', 'stimmt nicht' in u.text('#sheet') and len(u.store()) >= len(st), u.text('#sheet')[-200:])
    wert('#del-pw', 'richtig1'); loesch(700); ok('Abbruch: Konto gibt es noch, verständliche Meldung', 'Dein Konto gibt es noch' in u.text('#sheet') and not u.ev("localStorage.getItem('__fbweg')"), u.text('#sheet')[-250:])
    u.pg.wait_for_timeout(1500); wert('#del-pw', 'richtig1'); loesch(900); s = u.store(); ok('zweiter Versuch: Konto weg', u.ev("localStorage.getItem('__fbweg')") == '1' and 'gelöscht' in toast(), u.text('#sheet')[-200:])
    rest = [k for k, v in s.items() if 'u1' in k.split('/') or '"u1"' in json.dumps(v)]; ok('in der Cloud ist nichts mehr von dieser Person', not rest, rest); ok('andere Personen unberührt', set(s) == {k for k in st if 'u9' in k and 'items' not in k or 'EVAEVA' in k}, list(s))
    ok('auf dem Gerät ist nichts mehr davon', not [k for k in u.ev("Object.keys(localStorage)") if 'u1' in k], u.ev("Object.keys(localStorage)")); u.pg.wait_for_timeout(1200); ok('bleibt auch danach leer', not [k for k in u.store() if '/u1' in k], list(u.store()))
    # 2 Alle Daten löschen
    neu(grund({'soc': {'on': 1, 'name': 'Max M.', 'code': 'ABCDEF'}}, **{'test_fcodes/ABCDEF': {'uid': 'u1'}, 'test_fcodes/ZWEITE': {'uid': 'u1'}, 'test_pub/u1': {'name': 'Max M.'}})); tu('wipeDo', 2500); s = u.store()
    ok('Alle Daten löschen: Profil und Codes sind auch weg', not [k for k in s if 'pub' in k or 'fcodes' in k] and not (s['test_users/u1/docs/cfg'].get('soc') or {}).get('on'), list(s))
    # 3 Freunde: Spitzname und Einschalten
    neu(grund({'soc': None})); tu('tab', 400, t='friends'); wert('#fr-name', 'Max <3'); u.k('[data-a=frStart]', 350); ok('Spitzname mit <: klare Meldung, nichts gespeichert', '< und >' in toast() and not [k for k in u.store() if 'fcodes' in k], toast())
    wert('#fr-name', 'Max'); u.ev("localStorage.setItem('__netz','0')"); u.k('[data-a=frStart]', 500); ok('ohne Netz bleiben Freunde aus', u.da('#fr-name') == 1 and not u.da('.frcode'), toast())
    u.ev("localStorage.setItem('__netz','1')"); u.k('[data-a=frStart]', 600); ok('mit Netz sind sie an und das Profil ist da', u.da('.frcode') == 1 and u.store().get('test_pub/u1', {}).get('name') == 'Max', toast())
    tu('frName', 300); u.ev("()=>{const e=document.querySelector('#sheet input');e.value='A<b';e.dispatchEvent(new Event('input',{bubbles:true}))}"); u.k('#sheet [data-a=frNameSave]', 300); ok('Ändern: gleiche Meldung', '< und >' in toast(), toast()); tu('close', 200); u.ev("localStorage.setItem('__netz','0')"); tu('frOffDo', 300); lade(2800, __netz='1'); ok('ohne Netz ausgeschaltet: Profil und Code sind nach dem nächsten Start weg', not [k for k in u.store() if 'pub' in k or 'fcodes' in k], list(u.store()))
    # 4 Alter
    tu('profile'); geb(u.pg, 15, 'sh'); u.ev("document.querySelector('#sheet .btn.primary').click()"); u.pg.wait_for_timeout(300); ok('unter 16 wird nicht gespeichert', 'ab 16' in toast() and u.da('#sh-gt') == 1, toast()); geb(u.pg, 16, 'sh'); u.ev("document.querySelector('#sheet .btn.primary').click()"); u.pg.wait_for_timeout(1500); ok('16 geht', u.store()['test_users/u1/docs/cfg']['prof']['age'] == 16, toast())
    # 5 Einladungen: nie doppelt, gelten nach dem Testmodus weiter
    neu(grund({'soc': {'on': 1, 'name': 'Max', 'code': 'QQQQQQ'}}, **{'test_rewards/u1/items/u7': {'from': 'u7', 'name': 'Bo', 'at': 1}, 'test_fcodes/ABCDEF': {'uid': 'u9'}, 'test_pub/u9': {'name': 'Eva'}}), 3000, __lahm='250', **{'ht-ref': 'ABCDEF'})
    for _ in range(20):
        if u.store()['test_users/u1/docs/cfg'].get('refN'): break
        u.pg.wait_for_timeout(400)
    u.pg.wait_for_timeout(1500); s = u.store(); a = sub(); c = s['test_users/u1/docs/cfg']; ok('eingeladen und eingeladen worden: je ein Monat, einmal gezählt', c.get('refN') == 1 and c['set'].get('refBy') == 'u9' and tage(a.get('refBis', 0)) == 61 and tage(a['until']) == 61 and 'test_rewards/u9/items/u1' in s and 'test_rewards/u1/items/u7' not in s, [c.get('refN'), c['set'].get('refBy'), a])
    tu('aboOpen'); tu('aboYr', 150, v='1'); u.k('[data-a=aboBuy][data-k=pro]', 350); zahl(); ok('Test-Pro gilt im Testmodus', 'Pro' in abo().split('Monatlich')[0]); cloud(lambda s: s.update({'test_config/app': {'test': False, 'ios': {'kauf': True}}})); lade(__lahm='0'); x = abo().split('Monatlich')[0]
    ok('nach dem Testmodus bleibt nur der echte Monat Plus', 'Plus geschenkt, endet am 23.2.2027' in x and 'Pro' not in x, x)
    # 6 Selbst gesetzte Markierung und Geschenk vom Admin
    A = {'uid': 'u1', 'test': True, 'per': 'm', 'price': 0, 'since': ms('2026-12-20'), 'renew': False}; aus = {'test_config/app': {'test': False, 'ios': {'kauf': True}}}
    neu(grund(**{**aus, 'test_subs/u1': dict(A, tier='pro', until=ms('2028-01-01'), ref=True)})); x = abo().split('Monatlich')[0]; ok('ref:true allein gilt nach dem Testmodus nicht', 'gilt nicht mehr' in x and u.da('.tier-free.cur') == 1, x)
    live('subs/u1', dict(A, tier='plus', until=ms('2028-01-01'), gift=True, gTier='pro', gBis=ms('2027-03-01'))); x = abo().split('Monatlich')[0]; ok('Geschenk vom Admin gilt weiter', 'Pro geschenkt, endet am 1.3.2027' in x, x)
    # 7 Ohne Netz und Kündigen ohne Testmodus
    live('subs/u1', dict(A, test=False, tier='plus', until=ms('2027-12-01'), renew=True)); tu('aboCancelDo', 400); a = sub(); ok('Kündigen ändert nur die Verlängerung', a['renew'] is False and a['test'] is False and a['tier'] == 'plus', a); u.tab('coach'); n = u.da('.lockc'); lade(__netz='0'); u.tab('coach'); ok('ohne Netz bleibt alles offen wie mit Netz', u.da('.lockc') == n, (n, u.text('.lockc'))); ok('Abo ohne Netz noch da', 'endet am 1.12.2027' in abo())
    lade(tag='2027-01-02'); ok('nach 7 Tagen ohne Netz nicht mehr', 'endet am' not in abo().split('Monatlich')[0] and u.da('.tier-free.cur') == 1)
    # 8 Abgelaufen, Geschenkcode, Rabattcode
    P = {'test_config/app': {'test': True, 'ios': {'kauf': True}}, 'test_promo/PLUSMONAT': {'on': True, 'months': 1, 'tier': 'plus', 'used': 0}, 'test_promo/PROMONAT': {'on': True, 'months': 1, 'tier': 'pro', 'used': 0}, 'test_promo/PLUS50': {'on': True, 'pct': 50, 'tier': 'plus', 'used': 0}}
    neu(grund(**{**P, 'test_subs/u1': dict(A, tier='plus', until=ms('2026-11-24'), renew=True)})); x = abo().split('Monatlich')[0]; ok('abgelaufenes Abo heißt abgelaufen', 'abgelaufen am 24.11.2026' in x and 'verlängert' not in x and not u.da('[data-a=aboCancel]'), x)
    def code(c): abo(); wert('#promo-in', c); u.k('[data-a=promoCheck]', 350)
    live('subs/u1', dict(A, tier='pro', per='y', until=ms('2027-12-01'), renew=True)); vor = sub(); code('PLUSMONAT'); ok('Geschenk Plus neben Pro: Abo und Code bleiben', 'schon Pro bis 1.12.2027' in toast() and sub() == vor and not u.da('#sheet [data-a=payDo]'), toast())
    code('PROMONAT'); ok('gleiches Abo: Blatt zeigt das neue Ende', '1 Monat mehr, bis 31.12.2027' in u.text('#sheet'), u.text('#sheet')); zahl(); a = sub(); ok('gleiches Abo wird länger', a['tier'] == 'pro' and tage(a['until']) == 372 and a['renew'] and a['per'] == 'y' and u.store()['test_promo/PROMONAT']['used'] == 1, a)
    code('PLUS50'); u.k('[data-a=aboBuy][data-k=plus]', 350); ok('Rabatt für Plus wird bei Plus gezeigt', '50 %' in u.text('#sheet')); tu('close', 200)
    live('subs/u1', None); code('PLUS50'); u.k('[data-a=aboBuy][data-k=pro]', 350); ok('Rabatt nur für Plus steht nicht bei Pro', '50 %' not in u.text('#sheet'), u.text('#sheet')); zahl(); ok('und wird dort nicht verbraucht', u.store()['test_promo/PLUS50']['used'] == 0 and sub()['promo'] == '' and sub()['tier'] == 'pro', sub())
    live('subs/u1', dict(A, tier='plus', until=ms('2027-12-01'))); code('PROMONAT'); ok('Pro-Monat neben langem Plus: nichts geht verloren', 'schon Plus bis' in toast(), toast())
    f = [x for x in u.ev('__fehler') if 'permission' not in x] + [x for x in u.F if 'dialog' in str(x) or 'JS' in str(x)]; ok('keine Fehler im Programm', not f, f); u.zu()
print('alles in Ordnung' if not schlecht else f'{len(schlecht)} FEHLER'); sys.exit(1 if schlecht else 0)
