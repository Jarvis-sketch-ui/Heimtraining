# Abgleich, Konto löschen, Sicherung: nichts darf verloren gehen. Ohne Emulator mit dem Nachbau aus geraete.py:  python3 neu33/daten.py [Name ...]
# Gegen die echte Firestore-Bibliothek mit Emulator:  HT_EMU=1 python3 neu33/daten.py
import sys,os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from geraete import *
import time,random,datetime as D
SEED=int(os.environ.get('HT_SEED') or 7); rnd=random.Random(SEED); f=0; T0=time.time()
def ok(n,b,mehr=''):
    global f
    print(('ok     ' if b else 'FEHLER ')+n+('' if b else '  '+str(mehr)[:700]),flush=True); f+=not b
HEUTE=D.datetime.now(__import__('zoneinfo').ZoneInfo('Europe/Berlin')).date().isoformat(); MON=HEUTE[:7]; NOW=int(time.time()*1000)
def tag(n): return (D.date.today()-D.timedelta(days=n)).isoformat()
def cfg(**k):
    c={'u':1000,'ok':{'v':9,'t':1},'b2':1,'ex':[{'id':i,'name':n,'type':t,'goal':0} for i,n,t in (('pu','Liegestütze','reps'),('su','Sit-ups','reps'),('pl','Plank','time'),('kb','Kniebeugen','reps'))],
       'plan':{str(d):([{'id':'a%d'%d,'x':'pu','sets':3,'target':10}] if d in (0,2) else []) for d in range(7)},'set':{'start':1,'tour':1,'theme':'auto','accent':'blue','rest':60},'seenB':[]}; c.update(k); return c
LAUF="(id)=>{__t.S.cfg.runs=__t.S.cfg.runs.concat({id,d:__t.today(),km:5,s:1500,t:Date.now(),g:1,rt:1,hm:40,sp:[300,300]});__t.touchCfg()}"
RAUS="(id)=>{__t.S.cfg.runs=__t.S.cfg.runs.filter(r=>r.id!==id);__t.touchCfg()}"
ids=lambda c:sorted(r['id'] for r in (c or {}).get('runs',[]))
def bis(fn,s=10):
    e=time.time()+s
    while time.time()<e:
        if fn(): return True
        G0[0].pg.wait_for_timeout(120)
    return False
G0=[None]
def neu(b,W,n,**k): g=Geraet(b,W,n,**k); G0[0]=g; return g

def t_liste(b,W):
    W.lege('u1','cfg',cfg()); A=neu(b,W,'A'); A.bereit(); c=A.cfg(); ok('Frisches Gerät bekommt den Plan aus der Wolke',[i['id'] for d in c['plan'].values() for i in d]==['a0','a2'],c['plan'])
    A.ev("()=>{__t.S.cfg.prof={age:20,h:180,sex:'m',hs:[['2026-01-05',179],['2026-06-05',180]]};__t.S.cfg.cal={from:__t.today(),goals:['hs'],days:[0,3],dur:30,mode:'solo',bar:1,lv:{hs:[['2026-02-01',0],['2026-03-01',1]]},pain:{},fertig:{},up:[],off:0};__t.touchCfg()}"); A.ev(LAUF,'l1')
    ok('Größe und Lernplan (Listen in Listen) kommen in die Wolke',A.ruhe() and ids(W.lies('u1','cfg'))==['l1'] and W.lies('u1','cfg')['prof']['h']==180,(A.ev('__t.sync()'),W.lies('u1','cfg').get('prof')))
    B=neu(b,W,'B'); B.bereit(); c=B.cfg(); ok('... und auf dem zweiten Gerät wieder heraus',c['prof'].get('hs')==[['2026-01-05',179],['2026-06-05',180]] and c['cal'] and c['cal']['lv']=={'hs':[['2026-02-01',0],['2026-03-01',1]]},(c['prof'],c.get('cal'))); A.zu(); B.zu()
def t_alt(b,W):
    h=alt30()
    if not h: return print('ok     Version 30 übersprungen: Die alte Fassung (aaa96f0) fehlt in diesem Git-Stand')
    W.lege('u1','cfg',cfg()); A=neu(b,W,'A'); A.bereit(); A.ev("()=>{__t.S.cfg.prof={age:20,h:180,sex:'m',hs:[['2026-01-05',180]]};__t.S.cfg.ki={ok:5,w:1};__t.S.cfg.cal={from:__t.today(),goals:['hs'],days:[0,3],dur:30,mode:'solo',bar:1,lv:{hs:[['2026-02-01',1]]},pain:{},fertig:{},up:[],off:0};__t.touchCfg()}"); A.ev(LAUF,'l1'); A.ev(LAUF,'l2'); A.ruhe(); A.ev(RAUS,'l2'); A.ruhe()
    V=neu(b,W,'V30',alt=h); V.bereit(); ok('Version 30 liest den neuen Stand',ids(V.cfg())==['l1'] and V.cfg()['prof']['h']==180,V.cfg()['prof']); [V.ev("t=>{__t.ui.tab=t;__t.render()}",t) for t in ('coach','plan','today')]
    V.ev("()=>{__t.A.theme({v:'dark'});__t.S.cfg.runs.push({id:'v1',d:__t.today(),km:3,s:900,t:1,g:0});__t.touchCfg()}"); g=bis(lambda:'v1' in ids(A.cfg())); A.ruhe(); c=A.cfg(); l1=[r for r in c['runs'] if r['id']=='l1']
    ok('Version 30 schreibt: Änderung kommt an, nichts verschwindet',g and ids(c)==['l1','v1'] and l1[0].get('sp')==[300,300] and l1[0].get('rt')==1 and c['prof']['hs']==[['2026-01-05',180]] and c['cal']['lv']['hs'] and c['ki'] and c['ok'] and c['set']['theme']=='dark',c)
    w=W.lies('u1','cfg'); ok('... auch nicht in der Wolke, und Gelöschtes bleibt gelöscht',bis(lambda:'ki' in (W.lies('u1','cfg') or {}) and W.lies('u1','cfg')['ki']) and ids(W.lies('u1','cfg'))==['l1','v1'] and any(z.startswith('runs/l2 ') for z in W.lies('u1','cfg').get('weg',[])),W.lies('u1','cfg'))
    V.weg(); A.ev(LAUF,'l3'); A.ruhe(); V.netz(False); V.los(); V.ev("()=>{__t.S.cfg.runs=[];__t.A.theme({v:'light'})}"); V.pg.wait_for_timeout(300); V.netz(True); g=bis(lambda:A.cfg()['set']['theme']=='light',14); A.ruhe()
    ok('Version 30 mit veraltetem Stand: Läufe bleiben',ids(A.cfg())==['l1','l3','v1'],(g,ids(A.cfg()))); ok('keine Fehler im Programm (Version 30 dabei)',not (A.ev('__fehler')+V.ev('__fehler')),(A.ev('__fehler'),V.ev('__fehler'))); A.zu(); V.zu()
def t_zwei(b,W):
    W.lege('u1','cfg',cfg()); W.lege('u1','m-'+MON,{'u':1000,'e':[{'id':f'e{i}','d':MON+'-01','x':'pu','v':10,'t':1000+i} for i in range(30)],'del':[]})
    A=neu(b,W,'A'); A.bereit(); B=neu(b,W,'B'); B.bereit(); A.weg(); B.ev(LAUF,'b1'); B.ev(LAUF,'b2'); B.ruhe()
    A.los(); st=A.ev('__t.sync()'); A.ev("()=>{__t.S.cfg.b2=0;__t.checkBadges(true);__t.A.theme({v:'dark'})}"); A.ruhe(); B.ruhe(); ok('Zweites Gerät nur öffnen und gleich tippen: Läufe des ersten bleiben',ids(A.cfg())==['b1','b2']==ids(W.lies('u1','cfg')) and bis(lambda:B.cfg()['set']['theme']=='dark'),(st,ids(A.cfg()),ids(W.lies('u1','cfg'))))
    A.netz(False); A.ev(LAUF,'a1'); A.ev(RAUS,'b1'); A.ev("()=>{const c=__t.S.cfg;c.water={[__t.today()]:500};c.chk={[__t.today()]:{e:4}};c.set.rest=90;c.plan[2].push({id:'neu1',x:'su',sets:2,target:9});__t.touchCfg()}"); A.pg.wait_for_timeout(500); A.weg()
    B.ev("()=>{const c=__t.S.cfg;c.water={[__t.today()]:250};c.chk={[__t.today()]:{m:2}};c.plan[2].push({id:'neu2',x:'kb',sets:2,target:9});__t.A.theme({v:'light'})}"); B.ruhe(); A.netz(True); A.bereit(); A.ruhe(); bis(lambda:'a1' in ids(B.cfg()) and len(B.cfg()['plan']['2'])==3); a,c=A.cfg(),B.cfg()
    ok('Offline-Lauf bleibt, Gelöschtes bleibt weg, auf beiden Geräten',ids(a)==ids(c)==['a1','b2'],(ids(a),ids(c)))
    ok('Einzelne Werte: Thema vom einen, Pause vom anderen, Tagescheck, Wasser und Plan zusammen',a['set']['theme']==c['set']['theme']=='light' and a['set']['rest']==c['set']['rest']==90 and c['chk'][HEUTE]=={'e':4,'m':2} and c['water'][HEUTE]>=500 and {'a2','neu1','neu2'}=={i['id'] for i in c['plan']['2']},(a['set'],c['set'],c['chk'],c['water'],c['plan']['2']))
    C=neu(b,W,'C'); C.los(); C.ev("()=>__t.addEntry(__t.today(),'pu',12)"); C.ruhe(); n=len(W.lies('u1','m-'+MON)['e']); ok('Neues Gerät, Satz bevor die Wolke geladen ist: Monat bleibt ganz',n==31,n); ok('... und das Profil des neuen Geräts ist das aus der Wolke',ids(C.cfg())==['a1','b2'] and C.cfg()['set']['theme']=='light',C.cfg()['set'])
    n0=W.n; C.pg.wait_for_timeout(1800); ok('Danach ist Ruhe, die Geräte schreiben nicht im Kreis',W.n==n0 or EMU,W.n-n0)
    A.ev("()=>__t.A.wipeDo()"); A.ruhe(); bis(lambda:not C.cfg()['runs'] and not B.cfg()['runs']); C.ruhe(); B.ruhe(); w=W.lies('u1','cfg'); ok('„Alle Daten löschen“ gilt für alle Geräte',not ids(w) and not ids(B.cfg()) and not ids(C.cfg()) and not W.lies('u1','m-'+MON)['e'] and not any(w['plan'].values()),(ids(w),ids(B.cfg()),ids(C.cfg()))); [g.zu() for g in (A,B,C)]
def t_update(b,W):
    # Gerät kommt aus Version 32 (kein gemeinsamer Stand gemerkt) mit altem lokalem Stand
    alt=cfg(u=2000,runs=[{'id':'r1','d':tag(20),'km':4,'s':1300,'t':1,'g':0},{'id':'nurhier','d':tag(9),'km':4,'s':1300,'t':1,'g':0}]); neuc=cfg(u=3000,runs=[alt['runs'][0],{'id':'r2','d':tag(1),'km':4,'s':1300,'t':1,'g':0}],plan={str(d):([{'id':'z','x':'kb','sets':4,'target':20}] if d==4 else []) for d in range(7)}); neuc['set']['theme']='dark'
    W.lege('u1','cfg',neuc); A=neu(b,W,'A'); A.ev("c=>{localStorage.setItem('heimtraining-v1:u1',JSON.stringify({cfg:c,m:{},hk:{}}));localStorage.setItem('heimtraining-v1:owner','u1')}",alt); A.bereit(); A.ruhe(); c=A.cfg()
    ok('Update mit altem Stand: Läufe zusammen, Plan und Thema vom neueren',ids(c)==['nurhier','r1','r2'] and [i['id'] for d in c['plan'].values() for i in d]==['z'] and c['set']['theme']=='dark' and ids(W.lies('u1','cfg'))==['nurhier','r1','r2'],(ids(c),c['plan'],c['set'])); A.zu()
def t_konto(b,W):
    G=neu(b,W,'Gast',uid=''); G.los(); G.ev("()=>{localStorage.setItem('heimtraining-v1:rt:g1','_p~iF~ps|U??_ulLnnqC_c@?');__t.addEntry(__t.today(),'pu',11)}"); G.ev(LAUF,'g1'); G.pg.wait_for_timeout(400); G.weg(); G.ev("()=>{localStorage.setItem('__u','u7');localStorage.removeItem('heimtraining-v1:guest')}"); G.los(); G.ja(); G.ruhe()
    ok('Gast legt Konto an: Lauf und Satz sind im Konto',ids(W.lies('u7','cfg'))==['g1'] and len(W.lies('u7','m-'+MON)['e'])==1,W.alle('u7')); ok('... und die Strecke auch, auf dem Gerät und in der Wolke',bis(lambda:W.lies('u7','g1','routes')) and G.ev("()=>!!localStorage.getItem('heimtraining-v1:u7:rt:g1')"),W.alle('u7'))
    Z=neu(b,W,'Zweites',uid='u7'); Z.bereit(); G.ev("()=>{__t.A.delAccAsk();document.querySelector('#del-pw').value='richtig1';return __t.A.delAccDo()}"); Z.pg.wait_for_timeout(300)
    if Z.ev("()=>!!__t.FB.user"): Z.ev("()=>__t.addEntry(__t.today(),'pu',9)")
    g=Z.bis("()=>!__t.FB.user",15000); Z.pg.wait_for_timeout(1500); ok('Konto gelöscht: das zweite offene Gerät lädt nichts wieder hoch',not W.alle('u7'),W.alle('u7')); ok('... und meldet sich mit Hinweis ab',g and 'gelöscht' in Z.ev("()=>document.querySelector('#auth').innerText") and not Z.ev("()=>Object.keys(localStorage).filter(k=>k.includes('u7')).length"),Z.ev("()=>document.querySelector('#auth').innerText"))
    r=G.ev("()=>Object.keys(localStorage).filter(k=>k.startsWith('heimtraining-v1'))"); ok('Auf dem Gerät bleibt nichts vom Konto und keine Gastdaten',not r,r); G.weg(); G.ev("()=>localStorage.setItem('__u','u8')"); G.bereit(); G.pg.wait_for_timeout(500); ok('Das nächste neue Konto ist leer',not ids(G.cfg()) and not G.ev("()=>Object.keys(__t.S.m).length"),ids(G.cfg())); G.zu(); Z.zu()
def t_sicherung(b,W):
    W.lege('u1','cfg',cfg()); A=neu(b,W,'A'); A.bereit(); A.ev("()=>{__t.rtLege('l1','_p~iF~ps|U??_ulLnnqC_c@?');__t.rtLege('l2','_p~iF~ps|U??_ulLnnqC_c@?')}"); A.ev(LAUF,'l1'); A.ev(LAUF,'l2'); A.ruhe(); bis(lambda:W.lies('u1','l2','routes')); A.ev("()=>localStorage.removeItem(__t.RTK('l2'))"); t=A.ev('()=>__t.bkMitWegen()'); o=json.loads(t)
    ok('Sicherungsdatei enthält die Strecken, auch die nur aus der Wolke',set(o.get('rt',{}))=={'l1','l2'},o.get('rt')); B=neu(b,W,'B',uid='u2'); B.bereit(); B.ev(LAUF,'eigen'); B.ev("t=>__t.restoreData(JSON.parse(t))",t); B.ruhe()
    ok('Datei laden: Läufe und Strecken sind da, eigene Einträge bleiben',ids(B.cfg())==['eigen','l1','l2'] and B.ev("()=>localStorage.getItem(__t.RTK('l1'))")==o['rt']['l1'] and bis(lambda:W.lies('u2','l2','routes')),ids(B.cfg()))
    del o['rt']; o['cfg']['runs']=o['cfg']['runs'][:1]; B.ev("t=>__t.restoreData(JSON.parse(t))",json.dumps(o)); B.ruhe(); ok('Alte Datei ohne Strecken geht weiter',ids(B.cfg())==['eigen','l1','l2'] and ids(W.lies('u2','cfg'))==['eigen','l1','l2'],ids(B.cfg()))
    h=alt30()
    if h: V=neu(b,W,'V30',uid='u3',alt=h); V.bereit(); V.ev("t=>__t.restoreData(JSON.parse(t))",t); V.pg.wait_for_timeout(300); ok('Neue Datei stört Version 30 nicht',ids(V.cfg())==['l1','l2'] and not V.ev('__fehler'),V.ev('__fehler')); V.zu()
    A.zu(); B.zu()
def t_hinweis(b,W):
    if EMU: return
    W.lege('u1','cfg',cfg()); A=neu(b,W,'A'); A.bereit(); W.bremse='permission-denied'; A.ev(LAUF,'l1'); g=A.bis("()=>document.querySelector('#synchinw')&&document.querySelector('#toast').classList.contains('on')"); ok('Speichern klappt nicht: Meldung und Karte auf der Startseite',g and 'Noch nicht im Konto' in A.ev("()=>document.querySelector('#synchinw').innerText")); W.bremse=''; A.ev("()=>document.querySelector('[data-a=syncNeu]').click()"); g=A.ruhe(); ok('Noch einmal versuchen: gespeichert, Karte weg',g and ids(W.lies('u1','cfg'))==['l1'] and A.bis("()=>!document.querySelector('#synchinw')"))
    A.netz(False); A.ev(LAUF,'l2'); A.pg.wait_for_timeout(300); a=A.ev("()=>{__t.render();return !!document.querySelector('#synchinw')}"); A.ev("()=>{__t.S.off=Date.now()-9e7;__t.render()}"); ok('Kurz ohne Netz: kein Alarm. Länger als ein Tag: Karte',not a and A.ev("()=>!!document.querySelector('#synchinw')"),a); A.netz(True); ok('... wieder im Netz: von selbst nachgeholt',A.ruhe() and ids(W.lies('u1','cfg'))==['l1','l2'] and A.bis("()=>!document.querySelector('#synchinw')"),ids(W.lies('u1','cfg'))); A.zu()
def t_gross(b,W):
    # drei Jahre fleißig: Größe des Dokuments und Dauer des Vergleichs
    W.lege('u1','cfg',cfg()); A=neu(b,W,'A'); A.bereit(); r=A.ev("""()=>{const c=__t.S.cfg,d=i=>new Date(Date.now()-i*864e5).toISOString().slice(0,10);for(let i=0;i<600;i++)c.runs.push({id:'r'+i+'abcdefgh',d:d(i*2),km:5.2,s:1600,t:i,g:1,rt:1,hm:40,sp:[300,301,302,303,304]});c.food={};c.chk={};c.suppLog={};for(let i=0;i<118;i++){c.food[d(i)]=Array.from({length:12},(_,j)=>({id:'f'+i+'x'+j+'abcdefg',t:j,m:j%4,n:'Vollkornbrot mit Käse',g:95,k:215,p:7,c:39,f:1.5,s:'lib'}));c.chk[d(i)]={e:4,m:2,st:3,n:4,h:8,s:90};c.suppLog[d(i)]={dw:{c:1,t:0},dk:{c:1,t:0}}}c.weg=Array.from({length:1200},(_,i)=>'food/'+d(i%110)+'/w'+i+'abcdefghij 20261201');__t.touchCfg();const R=JSON.parse(JSON.stringify(c)),t=performance.now();for(let i=0;i<5;i++)__t.cfgMerge(c,R,__t.S.b);return[Math.round((performance.now()-t)/5),JSON.stringify(c).length,JSON.stringify(__t.S.b||{}).length]}"""); g=A.ruhe(); A.pg.wait_for_timeout(400)
    w=len(json.dumps(W.lies('u1','cfg'),ensure_ascii=False)); ok(f'Drei Jahre Daten: {w//1000} KB von höchstens 1048 KB in der Wolke, {r[0]} ms je Vergleich, gemerkter Stand {A.ev("()=>JSON.stringify(__t.S.b).length")//1000} KB',g and w<600000 and r[0]<700,(g,w,r)); A.zu()
RECHNEN=r"""([N,schritte,start])=>{const T=__t,kl=o=>JSON.parse(JSON.stringify(o)),t0=T.today(),out=[];
const kan=v=>Array.isArray(v)?v.map(kan):v&&typeof v==='object'?Object.fromEntries(Object.keys(v).sort().map(k=>[k,kan(v[k])])):v;
for(let nr=start;nr<start+N;nr++){let z=nr*7919+13;const R=n=>{z=(z*1103515245+12345)%2147483648;return Math.floor(z/65536)%n},W=L=>L[R(L.length)];let uhr=1000,n=0,serv=null;const alt=nr%3===0,soll=new Set(),weg=new Set(),prot=[];
const G=[0,1,2].map(i=>({cfg:T.normCfg({}),b:null,alt:alt&&i===2}));G.forEach(g=>{g.b=Object.assign(T.merkB(T.flach(g.cfg,g.cfg)),{neu:1,u0:0})});
const holen=g=>{if(!serv)return;if(g.alt){if((serv.u||0)>(g.cfg.u||0)){g.cfg=T.normCfg(kl(serv));g.cfg.runs=g.cfg.runs.map(r=>({id:r.id,d:r.d,km:r.km,s:r.s,t:r.t,g:r.g}));for(const k of['weg','ok','ki'])delete g.cfg[k];g.sch=0}return}const r=T.cfgMerge(g.cfg,kl(serv),g.b);g.b=T.merkB(T.flach(serv,serv),serv.u);if(r.ch)g.cfg=r.cfg;else{g.cfg.u=Math.max(g.cfg.u||0,r.cfg.u);g.cfg.weg=r.cfg.weg}g.sch=g.sch||r.push};
const senden=g=>{if(g.alt){if(g.sch&&(!serv||g.cfg.u>serv.u))serv=kl(g.cfg);g.sch=0;return}if(!serv){const c=T.normCfg(g.cfg);serv=kl(c);g.b=T.merkB(T.flach(serv,serv),serv.u);g.sch=0;return}const r=T.cfgMerge(g.cfg,kl(serv),g.b);if(r.push)serv=kl(r.cfg);if(r.ch)g.cfg=T.normCfg(kl(r.cfg));g.cfg.u=r.cfg.u;g.cfg.weg=r.cfg.weg;g.b=T.merkB(T.flach(serv,serv),serv.u);g.sch=0};
const alle=c=>[...c.runs.map(x=>x.id),...c.weight.map(x=>'w'+x.d),...c.tests.map(x=>'t'+x.d+x.x),...Object.keys(c.food).flatMap(d=>c.food[d].map(x=>x.id)),...(c.plans.length?c.plans:[{plan:c.plan}]).flatMap(p=>[p.id&&p.id!=='p1'?p.id:0,...[0,1,2,3,4,5,6].flatMap(d=>(p.id===c.activePlan?c.plan:p.plan)[d].map(x=>x.id))]).filter(Boolean),...Object.keys(c.chk).flatMap(d=>Object.keys(c.chk[d]).map(k=>'c'+d+k)),...c.supp.map(x=>x.id),...c.fr.map(x=>x.uid)];
for(let i=0;i<schritte;i++){const g=W(G),d=T.addDays(t0,-R(5)),was=R(12);if(R(3)===0){holen(g);continue}if(R(3)===0){if(!g.alt||g.sch){if(g.alt){/* alte Fassung online: erst holen */if(!g.sch)holen(g)}senden(g)}continue}
if(g.alt){holen(g);if(was>5)continue}const c=g.cfg;let k='';n++;uhr+=1+R(5);
if(was===0){k='r'+n;c.runs.push(Object.assign({id:k,d,km:3+R(5),s:900,t:n,g:1},g.alt?{}:{rt:1,sp:[300,310]}))}else if(was===1){k='f'+n;(c.food[d]=c.food[d]||[]).push({id:k,t:n,n:'x',g:1})}else if(was===2){k='w'+d;c.weight=c.weight.filter(w=>w.d!==d);c.weight.push({d,kg:60+R(9)})}else if(was===3){k='i'+n;c.plan[R(7)].push({id:k,x:'pu',sets:3,target:R(20)})}else if(was===4){const q=W(['e','m','st']);k='c'+d+q;(c.chk[d]=c.chk[d]||{})[q]=1+R(5)}else if(was===5){k='t'+d+'pu';c.tests=c.tests.filter(r=>r.d!==d).concat({d,x:'pu',v:R(50)})}
else if(was===6){const L=c.runs.filter(x=>soll.has(x.id));if(L.length){const x=W(L);c.runs=c.runs.filter(y=>y!==x);soll.delete(x.id);weg.add(x.id)}}else if(was===7){for(let q=0;q<7;q++){const x=c.plan[q].find(y=>soll.has(y.id));if(x){c.plan[q]=c.plan[q].filter(y=>y!==x);soll.delete(x.id);weg.add(x.id);break}}}
else if(was===8){if(!c.plans.length){c.plans=[{id:'p1',name:'Normal',plan:c.plan}];c.activePlan='p1'}const a=c.plans.find(p=>p.id===c.activePlan)||c.plans[0];a.plan=c.plan;if(R(2)&&c.plans.length>1){const p=W(c.plans);c.activePlan=p.id;c.plan=p.plan}else{k='p'+n+'x';const p={id:k,name:k,plan:{0:[],1:[],2:[],3:[],4:[],5:[],6:[]}};c.plans.push(p);c.activePlan=k;c.plan=p.plan}}
else if(was===9){c.set[W(['theme','rest','x'])]=n;if(R(2))c.prof={age:20+R(9),h:170+R(9),sex:'m',hs:c.prof.hs.filter(h=>h[0]!==d).concat([[d,170+R(9)]]).sort()}}else if(was===10){k='s'+n;c.supp.push({id:k,name:k})}else{k='u'+n;c.fr=c.fr.concat({uid:k,name:k})}
if(k)soll.add(k);c.u=Math.max(uhr,0);g.sch=1;if(g.alt){if((serv&&serv.u||0)>=c.u)c.u=serv.u+1;senden(g)}prot.push(G.indexOf(g)+':'+was+k)}
for(let q=0;q<2;q++)for(const g of G){holen(g);senden(g)}G.forEach(holen);const S=JSON.stringify(serv);const E=G.map(g=>JSON.stringify(kan(Object.assign({},g.cfg,{u:0,weg:0,ok:0,ki:0,plans:g.cfg.plans.map(p=>p.id===g.cfg.activePlan?Object.assign({},p,{plan:g.cfg.plan}):p),runs:g.cfg.runs.map(r=>g.alt||alt?{id:r.id}:r).sort((a,b)=>a.id<b.id?-1:1),weight:g.cfg.weight.slice().sort((a,b)=>a.d<b.d?-1:1),tests:g.cfg.tests.slice().sort((a,b)=>a.d<b.d?-1:1),food:Object.fromEntries(Object.keys(g.cfg.food).filter(d=>g.cfg.food[d].length).map(d=>[d,g.cfg.food[d].slice().sort((a,b)=>a.id<b.id?-1:1)]))}))));
const A=G.map(g=>new Set(alle(g.cfg))),f=[];if(new Set(E).size>1)f.push('ungleich');for(const a of A){const x=[...soll].filter(k=>!a.has(k));if(x.length)f.push('fehlt '+x);const y=[...weg].filter(k=>a.has(k));if(y.length&&!alt)f.push('wieder da '+y)}
G.forEach(g=>{if(!g.alt&&T.cfgMerge(g.cfg,kl(serv),g.b).push)f.push('keine Ruhe')});if(f.length)out.push([nr,f.slice(0,3),new Set(E).size<2?'':(i=>E.map(e=>e.slice(Math.max(0,i-60),i+60)))([...E[0]].findIndex((c,i)=>E.some(e=>e[i]!==c))),prot.slice(-12)])}return out}"""
def t_rechnen(b,W):
    # nur das Zusammenführen, ohne Oberfläche: viele kurze Geschichten mit drei Geräten, jede dritte mit einer Version 30
    W.lege('u1','cfg',cfg()); A=neu(b,W,'A'); A.bereit(); n=int(os.environ.get('HT_N') or 240); r=A.ev(RECHNEN,[n,60,SEED*1000]); ok(f'{n} Zufallsgeschichten gerechnet: gleich, vollständig, Gelöschtes weg, danach Ruhe',not r,(len(r),r[:3])); A.zu()
AKT=dict(
  lauf="id=>{__t.S.cfg.runs.push({id,d:__t.today(),km:5,s:1500,t:Date.now(),g:1});__t.touchCfg()}", essen="id=>{const c=__t.S.cfg,t=__t.today();c.food[t]=(c.food[t]||[]).concat({id,t:Date.now(),m:0,n:'Brot',g:50,k:100,p:3,c:20,f:1,s:'my'});__t.touchCfg()}",
  plan="id=>{__t.S.cfg.plan[id.length*7%5].push({id,x:'pu',sets:3,target:9,ch:1});__t.touchCfg()}", satz="id=>{const t=__t.today(),k=t.slice(0,7);const S=__t.S;S.m[k]=S.m[k]||{u:0,e:[],del:[]};S.m[k].e.push({id,d:t,x:'pu',v:9,t:Date.now()});__t.touchM(k)}")
WEG="id=>{const S=__t.S,c=S.cfg;let n=0;const f=L=>{const i=L.findIndex(x=>x.id===id);if(i>=0){L.splice(i,1);n=1}};f(c.runs);for(const d in c.food)f(c.food[d]);for(let d=0;d<7;d++)f(c.plan[d]);if(n)__t.touchCfg();for(const k in S.m){n=0;f(S.m[k].e);if(n){S.m[k].del.push(id);__t.touchM(k);return 1}}return n}"
ALLE="()=>{const S=__t.S,c=S.cfg,o=[];c.runs.forEach(x=>o.push(x.id));for(const d in c.food)c.food[d].forEach(x=>o.push(x.id));for(let d=0;d<7;d++)c.plan[d].forEach(x=>o.push(x.id));for(const k in S.m)S.m[k].e.forEach(x=>o.push(x.id));return o.sort()}"
def t_zufall(b,W,runden=int(os.environ.get('HT_RUNDEN') or 14)):
    h=alt30(); W.lege('u1','cfg',cfg(food={})); G=[neu(b,W,'A'),neu(b,W,'B')]+([neu(b,W,'V30',alt=h)] if h else []); [g.bereit() for g in G]; soll={'a0','a2'}; geloescht=set(); n=0; prot=[]
    for i in range(runden):
        g=rnd.choice(G+G[:2]); was=rnd.choice(['neu','neu','neu','neu','weg','wert','netz','zu'])
        if was=='netz': g.netz(not g.an)
        elif was=='zu': g.weg(); g.los() if rnd.random()<.8 else g.bereit()
        elif was=='wert': v=rnd.choice(['dark','light','auto']); g.ev("v=>{__t.S.cfg.set.theme=v;__t.S.cfg.set['x'+v]=Date.now();__t.touchCfg()}",v)
        elif was=='neu': a=rnd.choice(list(AKT)); n+=1; k=a+'x'*rnd.randrange(4)+str(n); g.ev(AKT[a],k); soll.add(k); was+=' '+k
        elif not g.alt:
            da=[k for k in g.ev(ALLE) if k in soll]
            if da: k=rnd.choice(da); g.ev(WEG,k); soll.discard(k); geloescht.add(k); was+=' '+k
        # Version 30 verliert Offline-Einträge selbst, wenn sie zugeht oder etwas Neueres kommt. Darum bleibt sie nach einem Eintrag offen, bis er in der Wolke ist.
        if g.alt and was.startswith('neu'): g.netz(True); g.ruhe(); g.bis("()=>__t.sync()==='ok'"); k=was[4:]; (g.pg.wait_for_timeout(250), soll.discard(k) if k not in g.ev(ALLE) else None)
        g.pg.wait_for_timeout(rnd.choice([0,250,1100])); prot.append(f'{g.name}:{was}')
    [g.netz(True) for g in G]; [g.weg() for g in G]; [g.bereit() for g in G]; [g.ruhe() for g in G]
    norm="()=>{const S=__t.S,c=S.cfg,s=v=>Array.isArray(v)?v.map(s):v&&typeof v==='object'?Object.fromEntries(Object.keys(v).sort().map(k=>[k,s(v[k])])):v;return JSON.stringify([c.runs,c.food,c.plan,c.set,Object.keys(S.m).map(k=>S.m[k].e)].map(s).map(x=>JSON.stringify(x).split('},{').sort()))}"
    e=bis(lambda:len({g.ev(ALLE).__str__() for g in G})==1 and len({json.dumps(g.cfg()['set'],sort_keys=True) for g in G})==1,20); L=[set(g.ev(ALLE)) for g in G]
    ok(f'Zufall (Start {SEED}, {runden} Schritte, {len(G)} Geräte): alle Geräte gleich',e,[sorted(L[0]^x) for x in L]+prot); ok('... nichts fehlt, was nicht gelöscht wurde',all(soll<=x for x in L),[sorted(soll-x) for x in L]+prot)
    w=[k for x in L[:1] for k in x&geloescht]; ok('... Gelöschtes bleibt gelöscht',not w,w+prot); F=sum([g.ev('__fehler')+g.F for g in G],[]); ok('... ohne Fehler im Programm',not F,F[:4]); [g.zu() for g in G]
with sync_playwright() as p:
    b=p.chromium.launch(args=["--use-angle=swiftshader","--enable-unsafe-swiftshader","--proxy-server=direct://","--disable-features=LocalNetworkAccessChecks,BlockInsecurePrivateNetworkRequests","--disable-web-security"]); W=Wolke()
    for n in sys.argv[1:] or [k[2:] for k in list(globals()) if k.startswith('t_')]:
        W.leer(); t=time.time()
        try: globals()['t_'+n](b,W)
        except Exception as e: ok(n+' läuft durch',False,repr(e))
        if os.environ.get('HT_ZEIT'): print('  ',n,round(time.time()-t,1),'s')
    b.close()
print('Dauer',round(time.time()-T0),'s'); sys.exit(1 if f else 0)
