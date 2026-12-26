# Datenschutz: Löschen lässt nichts liegen, ohne Zustimmung geht nichts ins Konto, Widerruf. Aufbau wie daten.py:  python3 neu33/schutz.py [Name ...]
import sys,os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from geraete import *
import time,datetime as D
f=0; T0=time.time()
def ok(n,b,mehr=''):
    global f
    print(('ok     ' if b else 'FEHLER ')+n+('' if b else '  '+str(mehr)[:700]),flush=True); f+=not b
HEUTE=D.datetime.now(__import__('zoneinfo').ZoneInfo('Europe/Berlin')).date().isoformat(); MON=HEUTE[:7]; NOW=int(time.time()*1000); G0=[None]
def cfg(**k):
    c={'u':1000,'ok':{'v':9,'t':1},'b2':1,'ex':[{'id':i,'name':n,'type':t,'goal':0} for i,n,t in (('pu','Liegestütze','reps'),('su','Sit-ups','reps'),('pl','Plank','time'),('kb','Kniebeugen','reps'))],
       'plan':{str(d):([{'id':'a%d'%d,'x':'pu','sets':3,'target':10}] if d in (0,2) else []) for d in range(7)},'set':{'start':1,'tour':1,'theme':'auto','accent':'blue','rest':60},'seenB':[]}; c.update(k); return c
def neu(b,W,n,**k): g=Geraet(b,W,n,**k); G0[0]=g; return g
def bis(fn,s=10):
    e=time.time()+s
    while time.time()<e:
        if fn(): return True
        G0[0].pg.wait_for_timeout(120)
    return False
# Gesundheit, Training und ein Lauf mit Strecke, alles mit gut auffindbaren Werten
VOLL="""([lauf,satz])=>{const t=__t,c=t.S.cfg,h=t.today();c.weight=[{d:t.addDays(h,-3),kg:77.7},{d:h,kg:76.6}];c.meas={[h]:{bauch:88.8}};c.chk={[h]:{e:4,s:7.5}};c.food={[h]:[{id:'f'+satz,n:'Spezialsuppe',k:333,t:1}]};c.water={[h]:750};
  c.supp=[{id:'s'+satz,name:'Magnesium',dose:'1',t:'08:00'}];c.suppLog={[h]:{['s'+satz]:1}};c.runs=(c.runs||[]).concat({id:lauf,d:h,km:5,s:1500,t:Date.now(),g:1,rt:1,sp:[300,300]});t.rtLege(lauf,'_p~iF~ps|U_ulLnnqC_mqNvxq`@');t.touchCfg();t.addEntry(h,'pu',12)}"""
SPUR=re.compile(r'77\.7|76\.6|88\.8|Spezialsuppe|Magnesium|_ulLnnqC')
def spuren(g): return g.ev("()=>Object.keys(localStorage).filter(k=>k.startsWith('heimtraining')).map(k=>[k,localStorage.getItem(k)])")
def reste(g): return sorted({k for k,v in spuren(g) if SPUR.search(v) or ':rt:' in k})
def staende(g): g.ev("()=>{const L=__t.LS(),s=JSON.stringify([{d:__t.today(),n:1,data:__t.backup()}]);localStorage.setItem(L+':snap',s);localStorage.setItem(L+':pre',JSON.stringify({d:__t.today(),t:Date.now(),data:__t.backup()}))}")
def anmelden(g,u): g.ev("u=>firebase.auth().signInWithEmailAndPassword(u+'@b.de','x')",u); return g.bis("()=>__t.FB.user&&__t.LS()!=='heimtraining-v1'")
def einwilligen(g,a=True): return g.ja(a)

def t_leer(b,W):
    W.lege('u1','cfg',cfg()); A=neu(b,W,'A'); A.bereit(); A.ev(VOLL,['l1','q1']); A.ruhe(); bis(lambda:W.lies('u1','l1','routes')); B=neu(b,W,'B'); B.bereit(); bis(lambda:len(B.cfg()['runs'])==1)
    B.ev("()=>localStorage.setItem(__t.RTK('l1'),'_p~iF~ps|U_ulLnnqC_mqNvxq`@')"); [staende(g) for g in (A,B)]; ok('Vorher liegen die Daten auf beiden Geräten, auch in den automatischen Ständen',all(any(k.endswith(':snap') for k in reste(g)) and any(':rt:' in k for k in reste(g)) for g in (A,B)),(reste(A),reste(B)))
    A.ev("()=>__t.A.wipeDo()"); A.ruhe(); bis(lambda:not B.cfg()['runs']); B.ruhe(); [g.pg.wait_for_timeout(600) for g in (A,B)]
    ok('Alle Daten löschen: auf diesem Gerät bleibt nichts liegen',not reste(A),reste(A)); ok('... auf dem zweiten auch nicht',not reste(B),reste(B)); ok('... und in der Wolke auch nicht',not SPUR.search(json.dumps([W.lies('u1','cfg'),W.lies('u1','m-'+MON)])) and not W.lies('u1','l1','routes'),W.lies('u1','cfg'))
    A.ev(VOLL,['l2','q2']); A.ruhe(); bis(lambda:len(B.cfg()['runs'])==1); ok('Danach neu Eingetragenes bleibt auf beiden Geräten',[r['id'] for r in A.cfg()['runs']]==[r['id'] for r in B.cfg()['runs']]==['l2'] and A.ev("()=>!!localStorage.getItem(__t.RTK('l2'))"),(A.cfg()['runs'],B.cfg()['runs'])); A.zu(); B.zu()
def t_lauf(b,W):
    W.lege('u1','cfg',cfg()); A=neu(b,W,'A'); A.bereit(); A.ev(VOLL,['l1','q1']); A.ev(VOLL,['l2','q2']); A.ruhe(); bis(lambda:W.lies('u1','l2','routes')); B=neu(b,W,'B'); B.bereit(); bis(lambda:len(B.cfg()['runs'])==2)
    B.ev("()=>{for(const i of ['l1','l2'])localStorage.setItem(__t.RTK(i),'_p~iF~ps|U_ulLnnqC_mqNvxq`@')}"); A.ev("()=>{__t.A.runEdit({id:'l1'});__t.A.runDel()}"); A.ruhe(); bis(lambda:len(B.cfg()['runs'])==1); B.pg.wait_for_timeout(700); r=[k for k in reste(B) if ':rt:' in k]
    ok('Lauf gelöscht: Strecke verschwindet auch vom zweiten Gerät, die andere bleibt',len(r)==1 and r[0].endswith('l2'),r); ok('... und aus der Wolke',bis(lambda:not W.lies('u1','l1','routes')) and bool(W.lies('u1','l2','routes')))
    A.netz(False); A.ev("()=>{__t.A.runEdit({id:'l2'});__t.A.runDel()}"); A.pg.wait_for_timeout(500); A.weg(); A.netz(True); A.bereit(); ok('Ohne Netz gelöscht und App geschlossen: Beim nächsten Start geht die Strecke auch aus der Wolke',bis(lambda:not W.lies('u1','l2','routes')) and bis(lambda:not B.cfg()['runs']),W.lies('u1','l2','routes')); A.zu(); B.zu()
def t_gast(b,W):
    A=neu(b,W,'A',uid=None); A.los(); einwilligen(A); A.pg.wait_for_timeout(300); A.ev(VOLL,['g1','q1']); A.pg.wait_for_timeout(500); staende(A); ok('Ohne Konto: Zustimmung ist gegeben, Daten liegen nur auf dem Gerät',bool(A.cfg().get('ok')) and len(A.cfg()['runs'])==1 and not W.alle('u1'),A.cfg().get('ok'))
    ok('Anmelden mit neuem Konto',anmelden(A,'u1')); da=A.bis("()=>document.querySelector('#zust')",8000); A.pg.wait_for_timeout(2500); t=A.ev("()=>{const e=document.querySelector('#zust');return e?e.innerText:''}"); alle=W.alle('u1'); ok('Die App fragt neu und lädt vorher nichts hoch',da and not alle,(da,alle)); ok('... und sagt, dass das bisherige Training mitkommt','Dein bisheriges Training kommt mit' in t and 'Frankfurt' in t,t[:400])
    A.weg(); A.los(); ok('App zu und wieder auf: Sie fragt weiter und hat nichts hochgeladen',A.bis("()=>document.querySelector('#zust')",8000) and not W.alle('u1'),W.alle('u1'))
    einwilligen(A); A.ruhe(); ok('Nach dem Okay ist alles im Konto: Einträge, Training und Strecke',bis(lambda:W.lies('u1','cfg') and len(W.lies('u1','cfg').get('runs',[]))==1 and W.lies('u1','cfg')['weight'] and W.lies('u1','m-'+MON)) and bis(lambda:W.lies('u1','g1','routes')),(W.alle('u1'),A.ev("__t.sync()")))
    ok('... und die Frage kommt nicht wieder',not A.bis("()=>document.querySelector('#zust')",3000)); ok('Die Kopie aus der Zeit ohne Konto liegt noch da','heimtraining-v1' in reste(A),reste(A))
    A.ev("()=>__t.A.wipeDo()"); A.ruhe(); A.pg.wait_for_timeout(600); ok('Alle Daten löschen nimmt auch die Kopie aus der Zeit ohne Konto mit',not reste(A),reste(A)); A.zu()
def t_gast2(b,W): # Gastdaten, die nie im Konto waren, dürfen nicht verschwinden
    A=neu(b,W,'A',uid=None); A.los(); einwilligen(A); A.pg.wait_for_timeout(300); A.ev(VOLL,['g1','q1']); A.pg.wait_for_timeout(400); anmelden(A,'u1'); einwilligen(A); A.ruhe()
    A.ev("()=>__t.A.logout()"); A.pg.wait_for_timeout(400); A.ev("()=>__t.A.fbGuest()"); A.bis("()=>__t.LS()==='heimtraining-v1'"); A.pg.wait_for_timeout(400); A.ev("()=>__t.addEntry(__t.today(),'pu',33)"); A.pg.wait_for_timeout(500); anmelden(A,'u1'); A.bereit()
    ok('Mit altem Konto wieder da, die neuen Gastdaten sind nicht darin',33 not in [e['v'] for e in W.lies('u1','m-'+MON)['e']]); A.ev("()=>__t.A.wipeDo()"); A.ruhe(); A.pg.wait_for_timeout(500); g=A.ev("()=>localStorage.getItem('heimtraining-v1')") or ''
    ok('Alle Daten löschen im Konto lässt Einträge stehen, die nie im Konto waren','"v":33' in g,g[:300]); A.zu()
def t_frage(b,W): # bestehendes Konto
    W.lege('u1','cfg',cfg()); A=neu(b,W,'A'); A.bereit(); ok('Neues Gerät, Konto hat schon zugestimmt: keine Frage',not A.bis("()=>document.querySelector('#zust')",3000)); A.zu()
    A=neu(b,W,'A',uid=None); A.los(); einwilligen(A); A.pg.wait_for_timeout(300); A.ev(VOLL,['g1','q1']); A.pg.wait_for_timeout(400); vor=json.dumps(W.lies('u1','cfg')); anmelden(A,'u1'); da=A.bis("()=>document.querySelector('#zust')",8000); A.pg.wait_for_timeout(1500)
    ok('Mit Gastdaten in ein altes Konto: erst fragen, dann zusammenführen',da and json.dumps(W.lies('u1','cfg'))==vor,(da,len(W.lies('u1','cfg').get('runs',[])))); einwilligen(A); A.ruhe(); c=W.lies('u1','cfg'); ok('... danach ist beides im Konto',bis(lambda:len(W.lies('u1','cfg').get('runs',[]))==1) and [i['id'] for d in c['plan'].values() for i in d]==['a0','a2'],c['plan']); A.zu()
    W.leer(); A=neu(b,W,'A',uid=None); A.los(); einwilligen(A); A.pg.wait_for_timeout(300); A.ev(VOLL,['g1','q1']); A.pg.wait_for_timeout(400); anmelden(A,'u2'); A.bis("()=>document.querySelector('#zust')",8000); A.ev("()=>document.querySelector('#zust [data-a=zuNein]').click()"); A.pg.wait_for_timeout(500); A.ev("()=>__t.A.fbGuest()"); A.pg.wait_for_timeout(700)
    ok('Frage abgelehnt: nichts hochgeladen, ohne Konto ist alles noch da',not W.alle('u2') and len(A.cfg()['runs'])==1 and A.cfg()['weight'][0]['kg']==77.7,(W.alle('u2'),A.cfg()['runs'])); A.zu()
SKILL='zug'
# ---- Einwilligung für Gesundheitsdaten zurücknehmen
# Drei Wochen Training mit einem kranken Tag, dazu jede Art von Gesundheitsdaten
GES="""lauf=>{const t=__t,c=t.S.cfg,h=t.today();c.prof={age:30,h:181,sex:'m',hs:[[h,181]]};c.weight=[{d:t.addDays(h,-3),kg:77.7},{d:h,kg:76.6}];c.meas={[h]:{bauch:88.8}};c.food={[h]:[{id:'f1',n:'Spezialsuppe',k:333,t:1}]};c.fsum={[t.addDays(h,-20)]:{k:3331,p:1}};c.water={[h]:751};c.nut={ziel:'ab',kg:66.6};
  c.supp=[{id:'s1',name:'Magnesium',dose:'1',t:'08:00'}];c.suppLog={[h]:{s1:1}};c.adj={[h]:{m:20,e:0,no:[],s:'k'}};c.chk={[h]:{e:4,s:4,h:7.5}};c.cal={from:h,goals:[SKILL],days:[1],dur:15,mode:'add',bar:0,lv:{},pain:{h},fertig:{},up:[]};c.set.start=1;let krank=0;
  for(let i=21;i>0;i--){const d=t.addDays(h,-i),w=(new Date(d+'T12:00').getDay()+6)%7;if(w!==0&&w!==2)continue;if(i<12&&!krank){krank=1;c.chk[d]={k:1};continue}for(let j=0;j<3;j++)t.addEntry(d,'pu',10,'a'+w)}
  c.runs=(c.runs||[]).concat({id:lauf,d:h,km:5,s:1500,t:Date.now(),g:1,rt:1,sp:[300,300]});t.rtLege(lauf,'_p~iF~ps|U_ulLnnqC_mqNvxq`@');c.ki={ok:1,w:1};localStorage.setItem(t.LS()+':ki',JSON.stringify([{v:'ich',t:'Spezialsuppe?'}]));t.tageFest();t.touchCfg();t.hkRein({d:{[h]:{hv:57.7,sl:6.5}},w:{}})}""".replace('SKILL',json.dumps(SKILL))
GSP=re.compile(r'77\.7|76\.6|88\.8|66\.6|57\.7|:751|3331|Spezialsuppe|Magnesium|"h":181|,181\]|"pain":\{"h"|"s":"k"|"!|71\.1|70\.7')
TRAIN="""()=>{const t=__t,c=t.S.cfg,h=t.today(),T=[];for(let i=1;i<22;i++)T.push(t.dayStatus(t.addDays(h,-i)));return JSON.stringify([t.streaks(),T,c.plan,c.ex.map(x=>x.id),c.runs,Object.values(t.S.m).flatMap(m=>m.e.map(e=>e.id)).sort(),c.prof.age,c.prof.sex,c.cal&&c.cal.goals,Object.keys((c.set.tage||{t:{}}).t).length])}"""
def gspur(g): return sorted({k+' '+str(GSP.findall(v)[:4]) for k,v in spuren(g) if GSP.search(v)})
def wolke(W,u='u1'): return json.dumps([W.lies(u,d.split('/')[-1]) for d in W.alle(u) if '/docs/' in d])
def frage(g): return g.bis("()=>__t.sh&&__t.sh.kind==='gesfrage'",2500)
def html33():
    if not hasattr(html33,'h'): html33.h=fassung('cb13f9c')
    return html33.h
def t_wider(b,W):
    W.lege('u1','cfg',cfg()); A=neu(b,W,'A'); A.bereit(); A.ev(GES,'l1'); A.ruhe(); bis(lambda:W.lies('u1','l1','routes') and W.lies('u1','hk')); B=neu(b,W,'B'); B.bereit(); bis(lambda:len(B.cfg()['runs'])==1 and B.ev("()=>__t.S.hk.d[__t.today()]")); [g.ev("()=>__t.persistJetzt()") for g in (A,B)]; [staende(g) for g in (A,B)]
    vor=[g.ev(TRAIN) for g in (A,B)]; ok('Vorher: beide Geräte gleich, mit Gesundheitsdaten in Speicher und Ständen',vor[0]==vor[1] and all(len(gspur(g))>=3 for g in (A,B)),(vor,gspur(A),gspur(B)))
    A.ev("()=>__t.A.gesFrag()"); t=A.ev("()=>document.querySelector('#sheet').innerText"); ok('Die App sagt vorher, was gelöscht wird und was bleibt','Gewicht' in t and 'Trainings' in t and 'bleiben' in t and 'Datei' in t,t); ok('... noch ist nichts weg',len(A.cfg()['weight'])==2)
    A.ev("()=>__t.A.gesDo()"); A.ruhe(); bis(lambda:B.ev("()=>__t.ohneG(__t.S.cfg)")); B.ruhe(); [g.pg.wait_for_timeout(700) for g in (A,B)]
    for g in (A,B): ok('Gerät '+g.name+': keine Gesundheitsdaten mehr, auch nicht in Ständen und Chat',not gspur(g) and not g.ev("()=>__t.gesDrin()"),(gspur(g),g.ev("()=>__t.gesListe(__t.S.cfg)")))
    for g,v in zip((A,B),vor): ok('Gerät '+g.name+': Plan, Trainings, Läufe, Serie und vergangene Tage sind gleich',g.ev(TRAIN)==v,(g.ev(TRAIN),v))
    c=W.lies('u1','cfg'); ok('In der Wolke auch nichts mehr',not GSP.search(wolke(W)),GSP.findall(wolke(W))); ok('... Lauf und Strecke sind noch da',len(c['runs'])==1 and bool(W.lies('u1','l1','routes')) and len(c['weg'])<=1200)
    n=W.n; A.pg.wait_for_timeout(3500); ok('Danach ist Ruhe, die Geräte schreiben nicht im Kreis',W.n==n,(n,W.n))
    s=A.ev("()=>{const s=JSON.parse(localStorage.getItem(__t.LS()+':snap'))[0].data,p=JSON.parse(s);return [p.cfg.runs.length,Object.values(p.m).reduce((a,m)=>a+m.e.length,0),p.cfg.plan[0].length]}"); ok('Die automatischen Stände haben die Trainings noch',s[0]==1 and s[1]>=9 and s[2]==1,s)
    ok('Tagescheck ist nicht mehr zu sehen',A.ev("()=>{__t.ui.tab='today';__t.render();return !document.querySelector('.card.chk')}")); A.weg(); A.bereit(); ok('Nach neuem Öffnen immer noch weg, keine Frage',not gspur(A) and not A.bis("()=>document.querySelector('#zust')||__t.sh",1500)); [g.zu() for g in (A,B)]
def t_wider2(b,W): # Geräte ohne Netz, danach neu zugestimmt
    W.lege('u1','cfg',cfg()); A=neu(b,W,'A'); A.bereit(); A.ev(GES,'l1'); A.ruhe(); G=[neu(b,W,n) for n in 'BC']; [g.bereit() for g in G]; B,C=G; [bis(lambda:len(g.cfg()['runs'])==1) for g in G]; [g.ruhe() for g in G]; [g.netz(False) for g in G]
    B.ev("()=>{const t=__t;t.S.cfg.weight.push({d:t.addDays(t.today(),-1),kg:71.1});t.touchCfg();t.addEntry(t.today(),'pu',44)}"); A.ev("()=>__t.A.gesDo()"); A.ruhe(); B.netz(True); B.ev("()=>dispatchEvent(new Event('online'))"); bis(lambda:B.ev("()=>__t.ohneG(__t.S.cfg)")); B.ruhe(); bis(lambda:'44' in wolke(W)); B.pg.wait_for_timeout(500)
    ok('Gerät war ohne Netz: sein Training kommt an, seine Gesundheitsdaten nicht','"v": 44' in wolke(W) and not GSP.search(wolke(W)) and not gspur(B),(GSP.findall(wolke(W)),gspur(B)))
    A.ev("()=>{__t.A.gesAn();__t.A.gesJa()}"); A.ev("()=>{const t=__t;t.S.cfg.weight.push({d:t.today(),kg:65.5});t.touchCfg()}"); A.ruhe(); bis(lambda:B.cfg()['weight']); ok('Neu zugestimmt: neues Gewicht kommt auf beide Geräte',[x['kg'] for x in B.cfg()['weight']]==[65.5]==[x['kg'] for x in A.cfg()['weight']],B.cfg()['weight'])
    C.ev("()=>{const t=__t;t.S.cfg.meas={[t.today()]:{arm:33.3}};t.touchCfg()}"); C.netz(True); C.ev("()=>dispatchEvent(new Event('online'))"); bis(lambda:'65.5' in json.dumps(C.cfg()['weight'])); C.ruhe(); [g.pg.wait_for_timeout(700) for g in (A,C)]; A.ruhe()
    ok('Das dritte Gerät war die ganze Zeit ohne Netz: Alte Gesundheitsdaten kommen nicht zurück',not GSP.search(wolke(W)) and not gspur(C) and not gspur(A),(GSP.findall(wolke(W)),gspur(C),gspur(A))); ok('... was es danach neu eingetragen hat, bleibt','33.3' in wolke(W) and '33.3' in json.dumps(A.cfg()['meas']),A.cfg()['meas'])
    ok('... und alle haben die gleichen Trainings',len({g.ev("()=>JSON.stringify(Object.values(__t.S.m).flatMap(m=>m.e.map(e=>e.id)).sort())") for g in (A,B,C)})==1); [g.zu() for g in (A,B,C)]
def t_wider3(b,W): # ohne Konto abgelehnt oder widerrufen, dann in ein altes Konto
    voll=cfg(weight=[{'d':(D.date.today()-D.timedelta(3)).isoformat(),'kg':82.2},{'d':HEUTE,'kg':83.3}],water={HEUTE:900},u=NOW-9000)
    for antwort in (True,False):
        W.leer(); W.lege('u1','cfg',voll); A=neu(b,W,'A',uid=None); A.los(); A.ja(False); A.ev("()=>{__t.S.cfg.set.start=1;__t.touchCfg()}"); A.pg.wait_for_timeout(300); ok('Ohne Konto ohne Gesundheitsdaten weiter: Die App läuft',A.ev("()=>__t.ohneG(__t.S.cfg)&&!document.querySelector('#zust')&&!!__t.S.cfg.ok"))
        A.ev("()=>{const t=__t;t.S.cfg.weight.push({d:t.today(),kg:71.1});t.touchCfg()}"); ok('Gewicht eingetragen: Die App fragt, gespeichert ist noch nichts',frage(A) and not A.cfg()['weight'] and not gspur(A),A.cfg()['weight']); A.ev("()=>document.querySelector('#sheet [data-a=gesJa]').click()"); ok('Einverstanden: Das Gewicht ist gespeichert',[x['kg'] for x in A.cfg()['weight']]==[71.1]); A.pg.wait_for_timeout(300)
        A.ev("()=>__t.A.gesDo()"); A.ev("()=>__t.addEntry(__t.today(),'pu',37)"); A.pg.wait_for_timeout(400); ok('Widerrufen ohne Konto: weg, Training bleibt',not gspur(A) and A.ev("()=>__t.cache().all.length")==1); anmelden(A,'u1'); da=A.bis("()=>document.querySelector('#zust')",8000); A.pg.wait_for_timeout(1500)
        ok('Anmelden im alten Konto: Die App fragt neu, im Konto fehlt nichts',da and '82.2' in wolke(W) and '83.3' in wolke(W) and [x['kg'] for x in A.cfg()['weight']]==[82.2,83.3] and A.cfg()['water'].get(HEUTE)==900,(A.cfg()['weight'],A.cfg()['water'])); A.ja(antwort); A.ruhe(); bis(lambda:'"v": 37' in wolke(W)); A.pg.wait_for_timeout(500); t=wolke(W)
        if antwort: ok('Zugestimmt: Gewicht und Training sind im Konto','82.2' in t and '83.3' in t and '900' in t and '"v": 37' in t,t[:600])
        else: ok('Ohne Gesundheitsdaten weiter: Im Konto bleibt nur das Training','82.2' not in t and '83.3' not in t and '"v": 37' in t and not A.cfg()['weight'],t[:600])
        A.zu()
def t_wider4(b,W): # was die Frage auslöst und was nicht
    W.lege('u1','cfg',cfg(ges={'j':0,'n':5})); A=neu(b,W,'A'); A.bereit(); A.ev("()=>__t.addEntry(__t.today(),'pu',20)"); A.pg.wait_for_timeout(700); ok('Training eintragen: keine Frage',not A.ev("()=>!!__t.sh"))
    for name,js in (('Gewicht',"c.weight.push({d:h,kg:71.1})"),('Tagescheck',"t.A.chk({k:'e',v:4})"),('Krank',"t.A.chkSick({})"),('Schmerzen',"t.A.adjSchm({k:'k'})"),('Wasser',"t.A.water({d:250})"),('Maße',"c.meas={[h]:{bauch:88.8}}"),('Größe',"c.prof.h=181"),('Uhr',"t.A.uhrOk()"),('KI-Coach',"t.A.kiOk()"),('Werte der Uhr',"t.hkRein({d:{[h]:{hv:57.7}},w:{}})")):
        A.ev("()=>{const t=__t,c=t.S.cfg,h=t.today();%s;t.touchCfg()}"%js); f=frage(A); A.pg.wait_for_timeout(300); ok(name+': Die App fragt vorher',f and not A.ev("()=>__t.gesDrin()") and not gspur(A),(f,gspur(A),A.ev("()=>__t.gesListe(__t.S.cfg)")))
        A.ev("()=>document.querySelector('#sheet [data-a=close]').click()"); A.pg.wait_for_timeout(260); ok('... Nein: nicht gespeichert',not A.ev("()=>__t.gesDrin()||!!__t.sh")); A.ruhe()
    ok('In der Wolke kam nichts davon an',not GSP.search(wolke(W)),GSP.findall(wolke(W))); d=A.ev("()=>{const p=JSON.parse(__t.backup());p.cfg.weight=[{d:__t.today(),kg:77.7}];p.cfg.runs=[{id:'rx',d:__t.today(),km:3,s:900,t:1,g:0}];p.hk={u:1,w0:0,d:{[__t.today()]:{hv:57.7}},w:{}};return p}")
    A.ev("p=>__t.restoreData(p)",d); f=frage(A); ok('Sicherung mit Gesundheitsdaten geladen: Die App fragt, der Lauf ist schon da',f and len(A.cfg()['runs'])==1 and not A.ev("()=>__t.gesDrin()")); A.ev("()=>document.querySelector('#sheet [data-a=gesJa]').click()"); A.ruhe(); bis(lambda:'77.7' in wolke(W) and '57.7' in wolke(W)); ok('... Ja: auch Gewicht und Uhr-Werte sind da, auch in der Wolke',A.cfg()['weight'] and '77.7' in wolke(W) and '57.7' in wolke(W),wolke(W)[:300])
    A.ev("()=>__t.A.chkSick({})"); A.pg.wait_for_timeout(700); ok('Danach fragt die App nicht mehr',not A.ev("()=>!!__t.sh") and bool(A.cfg()['chk'])); A.zu()
def t_wider5(b,W): # Version 33 läuft auf einem zweiten Gerät weiter, mit mehr Einträgen, als Löschvermerke passen
    W.lege('u1','cfg',cfg()); A=neu(b,W,'A'); A.bereit(); A.ev(GES,'l1'); A.ev("()=>{const t=__t,h=t.today();for(let i=0;i<100;i++){const d=t.addDays(h,-i);t.S.cfg.food[d]=Array.from({length:15},(_,j)=>({id:'e'+i+'x'+j,n:'Spezialsuppe',k:100+j,t:j+2}))}t.touchCfg()}"); A.ruhe(); V=neu(b,W,'V',alt=html33(),neu=True); V.bereit(); bis(lambda:len(V.cfg()['runs'])==1); V.ruhe(); vt=V.ev("()=>JSON.stringify(Object.values(__t.S.m).flatMap(m=>m.e.map(e=>e.id)).sort())")
    A.ev("()=>{const t=__t;t.S.cfg.runs.push({id:'weg1',d:t.today(),km:2,s:700,t:1,g:0});t.touchCfg()}"); A.ruhe(); A.ev("()=>{const t=__t;t.S.cfg.runs=t.S.cfg.runs.filter(r=>r.id!=='weg1');t.touchCfg()}"); A.ruhe(); A.ev("()=>__t.A.gesDo()"); A.ruhe(); n0=W.n; z=[]
    for i in range(16):
        A.pg.wait_for_timeout(2000); z.append(W.n)
        if len(z)>2 and z[-1]==z[-3]: break
    ok('Neben Version 33 schreiben die Geräte nicht endlos hin und her',len(z)<16 and z[-1]-n0<30,(n0,z))
    ok('Neues Gerät: ohne Gesundheitsdaten, egal was Version 33 hochlädt',not GSP.search(json.dumps(A.cfg())) and not A.ev("()=>__t.gesDrin()"),GSP.findall(json.dumps(A.cfg()))); ok('... gelöschter Lauf kommt nicht zurück',[r['id'] for r in A.cfg()['runs']]==['l1']==[r['id'] for r in V.cfg()['runs']] and 'runs/weg1' in ' '.join(W.lies('u1','cfg')['weg'])); ok('... Trainings auf dem alten Gerät sind alle da',V.ev("()=>JSON.stringify(Object.values(__t.S.m).flatMap(m=>m.e.map(e=>e.id)).sort())")==vt)
    V.zu(); V=neu(b,W,'V2'); V.bereit(); V.ruhe(); A.ev("()=>__t.addEntry(__t.today(),'pu',55)"); A.ev("()=>__t.touchCfg()"); A.ruhe(); V.ruhe(); V.pg.wait_for_timeout(1500); ok('Ist Version 33 weg, ist auch die Wolke sauber',not GSP.search(wolke(W)) and not gspur(V),(GSP.findall(wolke(W))[:5],gspur(V))); [g.zu() for g in (A,V)]
def t_wider6(b,W): # Gast mit Strecke, das Konto wurde früher einmal geleert
    W.lege('u1','cfg',cfg(wipe=NOW-5000,u=NOW-5000,weg=[])); A=neu(b,W,'A',uid=None); A.los(); A.ja(); A.pg.wait_for_timeout(300); A.ev(VOLL,['g1','q1']); A.pg.wait_for_timeout(500); anmelden(A,'u1'); A.bis("()=>document.querySelector('#zust')",8000); A.pg.wait_for_timeout(1500)
    ok('Frage ist offen: Die Kopie aus der Zeit ohne Konto liegt noch ganz da','heimtraining-v1' in reste(A) and 'heimtraining-v1:rt:g1' in reste(A),reste(A)); A.ja(); A.ruhe(); ok('Zugestimmt: Lauf und Strecke sind im Konto',bis(lambda:bool(W.lies('u1','g1','routes'))) and len(W.lies('u1','cfg')['runs'])==1,W.alle('u1')); A.zu()
def t_wider7(b,W): # Fenster: nicht einverstanden, sichern oder Konto löschen
    W.lege('u1','cfg',cfg(ok={'v':1,'t':1},weight=[{'d':HEUTE,'kg':77.7}])); A=neu(b,W,'A'); A.los(); da=A.bis("()=>document.querySelector('#zust')",9000); t=A.ev("()=>document.querySelector('#zust').innerText"); ok('Neue Fassung der AGB: Die App fragt einmal neu und sagt warum',da and 'überarbeitet' in t,t[:300]); ok('Ohne Häkchen geht es nicht weiter',A.ev("()=>document.querySelector('#zust [data-a=zuOk]').disabled"))
    A.ev("()=>document.querySelector('#zust [data-a=zuWeg]').click()"); s=A.ev("()=>document.querySelector('#sheet').innerText"); ok('Nicht einverstanden: Daten sichern und Konto löschen gehen','Datei' in s and 'Konto löschen' in s and not A.ev("()=>!!document.querySelector('#zust')"),s); A.pg.wait_for_timeout(1500); ok('... solange stört das große Fenster nicht',not A.ev("()=>!!document.querySelector('#zust')")); A.ev("()=>document.querySelector('#sheet [data-a=close]').click()"); ok('... danach ist die Frage wieder da',A.bis("()=>document.querySelector('#zust')",4000))
    A.ev("()=>{const q=k=>document.querySelector(k);q('#zust [data-k=b]').click();q('#zust [data-a=zuOk]').click()}"); t=A.ev("()=>document.querySelector('#zust').innerText"); ok('Ohne Gesundheitsdaten weiter: Vor dem Löschen fragt die App nach','löschen' in t and len(A.cfg()['weight'])==1,t[:200]); A.ev("()=>document.querySelector('#zust .efuss [data-a=zuDoch]').click()"); ok('... Zurück geht',A.ev("()=>!!document.querySelector('#zust [data-a=zuOk]')") and len(A.cfg()['weight'])==1)
    A.ev("()=>{const q=k=>document.querySelector(k);q('#zust [data-k=a]').click();q('#zust [data-a=zuOk]').click()}"); A.ruhe(); c=W.lies('u1','cfg'); ok('Zugestimmt: alles bleibt, die neue Fassung ist gemerkt',c['ok']['v']==2 and c['weight'][0]['kg']==77.7 and c['ges']['j']>0,(c['ok'],c.get('ges'))); A.zu()
FUZZ="""saat=>{const t=__t,F=[];let z=saat;const R=n=>{z=(Math.imul(z,1103515245)+12345)&0x7fffffff;return(z>>>12)%n},K=o=>JSON.parse(JSON.stringify(o)),fl=c=>[...t.flach(c,c).m].sort().join('|');let uhr=1e6;
  const dev=[0,1,2].map(()=>{const c=t.normCfg({});return{c,b:Object.assign(t.merkB(t.flach(c,c)),{neu:1,u0:0})}});let W=null,nr=0;const runs=new Set(),weg=new Set(),tot=new Set(),alt=t.S.gf;
  const mark=d=>{d.c.u=++uhr},sync=d=>{if(!W){W=K(d.c);W.weg=W.weg||[];d.b=t.merkB(t.flach(W,W),W.u);return 0}const r=t.cfgMerge(d.c,K(W),d.b);d.c=r.cfg;if(r.push)W=K(r.cfg);d.b=t.merkB(t.flach(W,W),W.u);return r.push?1:0};
  for(let i=0;i<120;i++){const d=dev[R(3)],o=R(12);
    if(o<3){const id='r'+ ++nr;d.c.runs.push({id,d:'2026-12-0'+(1+R(9)),km:1+R(9),s:900,t:nr,g:0});runs.add(id);mark(d)}
    else if(o<4&&d.c.runs.length){const x=d.c.runs.splice(R(d.c.runs.length),1)[0];weg.add(x.id);mark(d)}
    else if(o<7&&!t.ohneG(d.c)){const h=t.addDays(t.today(),-R(5));(d.c.food[h]=d.c.food[h]||[]).push({id:'f'+ ++nr,n:'x',k:nr,t:nr});mark(d)}
    else if(o<8&&R(3)===0){for(const h in d.c.food)d.c.food[h].forEach(x=>tot.add(x.id));const g=d.c.ges||{j:0,n:0};d.c=t.gesLeer(d.c);d.c.ges={j:g.j,n:Math.max(++uhr,g.n+1,g.j+1)};mark(d)}
    else if(o<9&&t.ohneG(d.c)){const g=d.c.ges;d.c.ges={j:Math.max(++uhr,g.n+1),n:g.n};mark(d)}
    else sync(d)}
  for(let k=0;k<4;k++)dev.forEach(sync);const letzte=dev.map(sync).reduce((a,b)=>a+b,0);
  if(letzte)F.push('schreibt weiter');if(new Set(dev.map(d=>fl(d.c))).size>1)F.push('Geräte ungleich');const c=dev[0].c,da=new Set(c.runs.map(r=>r.id));
  for(const r of runs)if(!weg.has(r)&&!da.has(r))F.push('Lauf fehlt '+r);for(const r of weg)if(da.has(r))F.push('Lauf wieder da '+r);const E=Object.values(c.food).flat().map(x=>x.id);if(t.ohneG(c)&&t.gesListe(c).length)F.push('Gesundheit trotz Nein');for(const x of E)if(tot.has(x))F.push('altes Essen wieder da '+x);
  return [F,t.ohneG(c)?1:0,E.length]}"""
def t_wuerfel(b,W): # viele zufällige Abläufe mit drei Geräten, nur das Zusammenführen
    W.lege('u1','cfg',cfg()); A=neu(b,W,'A'); A.bereit(); v=int(os.environ.get('HT_VON') or 1); L=[A.ev(FUZZ,s) for s in range(v,v+int(os.environ.get('HT_RUNDEN') or 1500))]; F=[(v+i,x[0]) for i,x in enumerate(L) if x[0]]; ok(f'{len(L)} zufällige Abläufe: kein Lauf fehlt, nichts Altes kommt zurück, alle Geräte gleich',not F,(len(F),F[:4])); ok('... dabei kam beides oft vor',sum(x[1] for x in L)>50 and sum(x[2]>0 for x in L)>50,(sum(x[1] for x in L),sum(x[2]>0 for x in L))); A.zu()
with sync_playwright() as p:
    b=p.chromium.launch(args=["--use-angle=swiftshader","--enable-unsafe-swiftshader","--proxy-server=direct://","--disable-features=LocalNetworkAccessChecks,BlockInsecurePrivateNetworkRequests","--disable-web-security"]); W=Wolke()
    for n in sys.argv[1:] or [k[2:] for k in list(globals()) if k.startswith('t_')]:
        W.leer(); t=time.time()
        try: globals()['t_'+n](b,W)
        except Exception as e: ok(n+' läuft durch',False,repr(e))
        if G0[0]:
            try: F=[x for x in G0[0].F+(G0[0].ev('window.__fehler||[]') if not G0[0].pg.is_closed() else [])]
            except Exception: F=G0[0].F
            ok(n+': keine Fehler im Programm',not F,F[:4])
        if os.environ.get('HT_ZEIT'): print('  ',n,round(time.time()-t,1),'s')
    b.close()
print('Dauer',round(time.time()-T0),'s'); sys.exit(1 if f else 0)
