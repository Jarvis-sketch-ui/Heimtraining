"""Zusammenspiel der Bereiche: krank, schonen, Mitternacht, Skills, unterbrochene Läufe, Konto löschen, Health Connect.
Teil 1 läuft gegen int.html (vorher bauen.py und int.py), Teil 2 gegen den Web-Teil der Android-App (android-app/bauen.py test)."""
import json, os, sys, datetime as D
from zoneinfo import ZoneInfo
T = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [T, os.path.join(T, 'nativ')]
from basis2 import *
schlecht = 0
def ok(n, g, x=''):
    global schlecht
    print(('ok     ' if g else 'FEHLER ') + n + ('' if g else '  -> ' + str(x)[:400]), flush=True); schlecht += 0 if g else 1
UHR = """(()=>{window.__R=window.__R||Date;const R=window.__R;window.__o=+(localStorage.getItem('__off')||0);class N extends R{constructor(...a){if(a.length)super(...a);else super(R.now()+window.__o)}static now(){return R.now()+window.__o}}N.UTC=R.UTC;N.parse=R.parse;window.Date=N;})();"""
MEHR = 'deloadAdvice, addEntry, dayStatus, plannedOn, effItems, tageFest, woQueue, satzPause, calWarm, calStand, hcEintraege, streaks, schonTxt, baseItems, woLog, '
JS = """window.H={leer(cfg){const t=__t;t.S={cfg:t.normCfg(Object.assign({set:{theme:'dark',rest:60}},cfg||{})),m:{},hk:t.normHk()};t.neu()},
 ue(id,name,o){__t.S.cfg.ex.push(Object.assign({id,name,type:'reps',goal:0},o||{}))},
 zeig(tab){__t.ui.tab=tab||'today';__t.S.cfg.u=Date.now()+Math.floor(Math.random()*1e6);__t.neu();__t.render();return document.querySelector('#view').innerText},
 tip(a,o){const e=document.createElement('button');e.dataset.a=a;Object.assign(e.dataset,o||{});document.querySelector('#view').append(e);e.click()},
 alleTage(L){const p={};for(let i=0;i<7;i++)p[i]=JSON.parse(JSON.stringify(L));return p}};"""
with sync_playwright() as p:
    b = p.chromium.launch(args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader"])
    c = b.new_context(viewport={"width": 390, "height": 844}, timezone_id='Europe/Berlin', locale='de-DE', color_scheme='dark', bypass_csp=True); c.add_init_script(UHR)
    pg = c.new_page(); E = []; pg.on('pageerror', lambda e: E.append(str(e)[:300])); ev = pg.evaluate
    html = open('int.html', encoding='utf-8').read(); assert html.count('window.__t = { ') == 1; html = html.replace('window.__t = { ', 'window.__t = { ' + MEHR)
    c.route('**/int.html', lambda r: r.fulfill(body=html, content_type='text/html; charset=utf-8'))
    def uhr(tag, zeit='16:30'):
        z = D.datetime.fromisoformat(f'{tag}T{zeit}:00').replace(tzinfo=ZoneInfo('Europe/Berlin')).timestamp() * 1000
        ev("z=>{const o=Math.round(z-window.__R.now());localStorage.setItem('__off',o);window.__o=o}", z)
    def lad(w=700): pg.goto('http://localhost:8767/int.html'); pg.wait_for_function("window.__t&&__t.S"); pg.wait_for_timeout(w); ev(JS)
    pg.goto('http://localhost:8767/prev.html'); uhr('2026-12-24'); ev("localStorage.setItem('ht-onb','1');localStorage.setItem('heimtraining-seen','999')"); lad()

    # 1 Schmerzen: Coach und „Diese Übungen heute weglassen“ meinen dieselben Übungen
    ev("()=>{H.leer();H.ue('eb','Einbeiniges Beckenheben');H.ue('wh','Wadenheben');H.ue('es','Eselstritte');__t.S.cfg.plan=H.alleTage([{id:'1',x:'eb',sets:3,target:10},{id:'2',x:'wh',sets:3,target:10}]);__t.S.cfg.chk={[__t.today()]:{e:4,s:4,p:'f'}};H.zeig('coach')}")
    t = ev("__t.schonTxt({pain:'f'})"); ok('Fuß tut weh: weglassen nur, was den Fuß belastet', 'Wadenheben' in t and 'Beckenheben' not in t, t)
    ev("H.tip('adjSchm',{k:'f'})"); t = ev("[__t.schonTxt({pain:'f'}),__t.effItems(__t.today()).map(i=>i.x)]"); ok('nach dem Weglassen nennt der Coach nichts mehr', 'Lass heute weg' not in t[0] and t[1] == ['eb'], t)
    ev("()=>{for(let i=2;i<9;i++)__t.addEntry(__t.addDays(__t.today(),-i),'es',10);__t.S.cfg.adj={};__t.S.cfg.plan=H.alleTage([{id:'1',x:'es',sets:3,target:10}]);__t.S.cfg.chk={[__t.today()]:{e:4,s:4,p:'k'}};H.zeig('coach')}")
    t = ev("[__t.schonTxt({pain:'k'}),__t.coAntwort('heute')]"); ok('Knie tut weh: Eselstritte werden genannt, Antwort ist nein', 'Eselstritte' in t[0] and 'besser nicht' in t[1], t)

    # 2 krank: nirgends ein Startknopf
    CAL = "__t.S.cfg.cal={from:__t.addDays(__t.today(),-30),goals:['hs'],days:[0,1,2,3,4,5,6],dur:30,mode:'solo',bar:0,lv:{hs:[[__t.addDays(__t.today(),-30),0]]},pain:{},fertig:{},up:[],off:0};__t.S.cfg=__t.normCfg(__t.S.cfg);"
    ev("()=>{H.leer();" + CAL + "H.zeig('cal')}"); ok('gesund: Skills zeigen „Training starten“', ev("!!document.querySelector('#view [data-a=woStart]')"))
    ev("()=>{__t.S.cfg.chk={[__t.today()]:{k:1}};H.zeig('cal')}"); ok('krank: Skills zeigen keinen Startknopf', not ev("!!document.querySelector('#view [data-a=woStart]')"))
    ev("H.zeig('today')"); ok('krank: Startseite auch nicht', not ev("!!document.querySelector('#view [data-a=woStart]')") and 'Heute ist Pause' in ev("document.querySelector('#view').innerText"))

    # 3 Skill-Tag verschoben: Aufwärmen passt zu dem, was heute dran ist
    ev("()=>{H.leer();" + CAL + "const t=__t.today();__t.S.cfg.cal.days=[__t.wd(__t.addDays(t,-1))];__t.S.cfg.moves=[{from:__t.addDays(t,-1),to:t,a:1}];H.zeig()}")
    t = ev("[__t.effItems(__t.today()).some(i=>i.cal),(__t.calWarm()||[]).length]"); ok('nachgeholter Skill-Tag: Aufwärmen für Skills', t[0] and t[1] > 0, t)
    ev("()=>{const t=__t.today();__t.S.cfg.cal.days=[__t.wd(t)];__t.S.cfg.moves=[{from:t,to:__t.addDays(t,1),a:1}];H.zeig()}"); t = ev("[__t.effItems(__t.today()).length,__t.calWarm()]"); ok('weggeschobener Skill-Tag: normales Aufwärmen', t[0] == 0 and t[1] is None, t)

    ev("()=>{H.leer();" + CAL + "const t=__t.today();__t.S.cfg.moves=[{from:__t.addDays(t,-1),to:t,a:1}];H.zeig()}"); t = ev("(L=>[L.length,new Set(L.map(i=>i.id)).size])(__t.effItems(__t.today()))"); ok('Skill-Tag auf einen Skill-Tag geschoben: jede Übung einmal', t[0] == t[1] > 0, t)

    # 4 Training über Mitternacht: Pause der Skills, Health Connect
    ev("()=>{H.leer();" + CAL + "}"); uhr('2026-12-24', '23:50'); ev("()=>{H.zeig();H.tip('woStart')}"); ev("__t.S.cfg.set.rest=30"); pz = ev("__t.satzPause(__t.woQueue()[0].p)")
    ev("()=>{const n=__t.woQueue()[0].target;__t.woLog(n)}"); uhr('2026-12-24', '23:56'); ev("()=>__t.woLog(20)"); uhr('2026-12-25', '00:04'); ev("__t.tageFest()"); ev("()=>__t.woLog(20)")
    t = ev("[__t.satzPause(__t.S.m['2026-12'].e[0].p),Object.values(__t.S.m).flatMap(m=>m.e.map(e=>e.d))]"); ok('nach Mitternacht gilt weiter die Pause der Skills', pz >= 60 and t[0] == pz and t[1] == ['2026-12-24'] * 3, (pz, t))
    t = ev("__t.hcEintraege(7).filter(x=>x.art==='kraft')"); ok('Health Connect bekommt das ganze Training, auch die Zeit nach Mitternacht', len(t) == 1 and 13 * 60 <= t[0]['s'] <= 17 * 60, t)
    uhr('2026-12-25', '09:00'); ev("()=>{const m=__t.S.m['2026-12'];m.e.push({id:'nach',d:'2026-12-24',x:'pu',v:10,t:Date.now()},{id:'nach2',d:'2026-12-24',x:'pu',v:10,t:Date.now()+3e5});__t.neu()}")
    t = ev("__t.hcEintraege(7).filter(x=>x.art==='kraft').map(x=>x.id)"); ok('Nachgetragenes geht nicht an Health Connect', len(t) == 1 and 'nach' not in t, t)

    # 5 beschädigte Sicherung: festgeschriebene Tage, die niemand lesen kann, legen die App nicht lahm
    ev("()=>{H.leer();const t=__t.today(),v=i=>__t.addDays(t,-i);__t.S.cfg.set.start=Date.now()-9*864e5;__t.S.cfg.plan=H.alleTage([{id:'1',x:'pu',sets:3,target:10}]);const T={p:{kaputt:7,k2:'a:%E0%A4:3'},t:{}};[1,2,3,4].forEach((i,n)=>{const d=v(i);(T.t[d.slice(0,7)]=T.t[d.slice(0,7)]||{})[d.slice(8)]=['kaputt','k2','x:%zz:3',{a:1}][n]});__t.S.cfg.set.tage=T}")
    try: t = ev("()=>{H.zeig('today');H.zeig('stats');H.zeig('coach');return [1,2,3,4].map(i=>__t.dayStatus(__t.addDays(__t.today(),-i)))}")
    except Exception as x: t = str(x)[:200]
    ok('unlesbare Tage werden aus dem Plan ergänzt', t == ['miss'] * 4, t)

    # 5b Plan geändert: Der Coach misst alte Wochen am alten Plan
    TREU = "H.leer();const t=__t.today(),w=__t.wd(__t.addDays(t,-3));__t.S.cfg.set.start=Date.now()-80*864e5;__t.S.cfg.plan[w]=[{id:'1',x:'pu',sets:3,target:10}];for(let i=66;i>0;i--){const d=__t.addDays(t,-i);if(__t.wd(d)===w)for(let k=0;k<3;k++){const e=__t.addEntry(d,'pu',10,'1',2);e.t=__t.parse(d).getTime()+6e7+k*2e5}}__t.neu();__t.tageFest();"
    ev("()=>{" + TREU + "for(let i=0;i<4;i++)if(i!==w)__t.S.cfg.plan[i]=[{id:'n'+i,x:'pu',sets:3,target:10}];H.zeig()}")
    t = ev("(__t.uebungsCheck('pu')||{U:[]}).U.map(u=>u[1]+': '+u[2]).join(' | ')"); ok('mehr Tage geplant: kein „Zu viele Ausfälle“ für die Zeit davor', t and 'Ausfälle' not in t and 'Zu selten' not in t, t)
    ev("()=>{H.leer();const t=__t.today();__t.S.cfg.set.start=Date.now()-60*864e5;for(const w of [0,3])__t.S.cfg.plan[w]=[{id:'p'+w,x:'pu',sets:3,target:10}];for(let i=50;i>0;i--){const d=__t.addDays(t,-i),w=__t.wd(d);if(w===0||w===3)for(let k=0;k<3;k++)__t.addEntry(d,'pu',10,'p'+w,2)}__t.neu();__t.tageFest()}")
    v = ev("__t.deloadAdvice().weeks"); ev("()=>{for(const w of [1,2,4,5])__t.S.cfg.plan[w]=[{id:'p'+w,x:'pu',sets:3,target:10}];H.zeig()}"); t = ev("__t.deloadAdvice().weeks"); ok('konstante Wochen bleiben konstant, auch wenn der Plan wächst', v >= 5 and t == v, (v, t))

    # 6 alles löschen (Website): auch unterbrochene Läufe
    lad(); ev("()=>{const k=localStorage;k.setItem('heimtraining-v1:lauf:5','{}');k.setItem('heimtraining-v1:lauf','{}');k.setItem('heimtraining-v1:u9:lauf:5','{}');H.tip('wipeDo')}"); pg.wait_for_timeout(300)
    t = ev("Object.keys(localStorage).filter(k=>/:lauf/.test(k))"); ok('„Alle Daten löschen“ nimmt unterbrochene Läufe mit, fremde Konten nicht', t == ['heimtraining-v1:u9:lauf:5'], t)
    ok('keine Fehler auf der Seite', not E, E); b.close()

    # ---- Teil 2: Android
    D0 = json.load(open('demo.json')); C0 = dict(D0['cfg'], ok={'v': 9, 't': 1}, uhr={'tok': '', 'an': 0, 'ok': 1}); C0['set'] = dict(C0.get('set') or {}, start=1)
    st = {'test_users/u1/docs/cfg': C0}
    u = Handy(p, 'zus', '2026-12-24', store=st); u.heute('2026-12-24', '16:30'); u.pg.wait_for_timeout(2500)
    LAUF = "()=>{const n=Date.now(),P=[];for(let i=0;i<120;i++)P.push([n-6e5+i*3000,48+i*7e-5,9,5,null,2.6]);__nat.datei={start:n-6e5,auto:true,ton:true,ziel:'',P,pau:false};__nat.dienst=null;__nat.halt()}"
    ls = lambda: u.ev("()=>Object.keys(localStorage).filter(k=>/^ht-nat-hc/.test(k)&&localStorage.getItem(k)!=='{}'&&localStorage.getItem(k)!=='null').map(k=>k+localStorage.getItem(k))")
    u.ev("()=>{localStorage.setItem('ht-nat-hc',JSON.stringify({an:1,w:1,wer:'heimtraining-v1:u1',t:Date.now(),seit:1}));localStorage.setItem('ht-nat-hcw','{\"a\":1}');localStorage.setItem('ht-nat-hckg','{\"2026-12-20\":70}')}"); u.ev(LAUF)
    # Konto auf einem anderen Gerät gelöscht
    u.ev("()=>{const u=firebase.auth().currentUser;u.reload=async()=>{throw{code:'auth/user-token-expired'}};for(const k in __fbstore)delete __fbstore[k];const r=firebase.firestore().collection('test_users').doc('u1').collection('docs').doc('m-2020-01');r.set({u:1,e:[],del:[]});r.delete()}"); u.pg.wait_for_timeout(1500)
    ok('Konto woanders gelöscht: App zeigt die Anmeldung', 'anderen Gerät gelöscht' in u.text('#auth'), u.text('#auth')[:200]); ok('... und auf dem Handy bleiben kein Lauf und keine Gesundheitsdaten', not u.ev("()=>!!__nat.datei") and not ls(), (u.ev("()=>!!__nat.datei"), ls()))
    ok('keine Fehler in der App', not u.F, u.F); u.zu()
sys.exit(1 if schlecht else 0)
