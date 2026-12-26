# Datenschutz: Löschen lässt nichts liegen, ohne Zustimmung geht nichts ins Konto, Widerruf. Aufbau wie daten.py:  python3 neu33/schutz.py [Name ...]
import sys,os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from geraete import *
import time,datetime as D
f=0; T0=time.time()
def ok(n,b,mehr=''):
    global f
    print(('ok     ' if b else 'FEHLER ')+n+('' if b else '  '+str(mehr)[:700]),flush=True); f+=not b
HEUTE=D.date.today().isoformat(); MON=HEUTE[:7]; NOW=int(time.time()*1000); G0=[None]
def cfg(**k):
    c={'u':1000,'ok':{'v':1,'t':1},'b2':1,'ex':[{'id':i,'name':n,'type':t,'goal':0} for i,n,t in (('pu','Liegestütze','reps'),('su','Sit-ups','reps'),('pl','Plank','time'),('kb','Kniebeugen','reps'))],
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
def einwilligen(g,a=True):
    if not g.bis("()=>document.querySelector('#zust [data-a=zuOk]')",6000): return False
    g.pg.wait_for_timeout(150); [g.ev("k=>{const b=document.querySelector(`#zust [data-a=zuTog][data-k=${k}]`);if(b)b.click()}",k) for k in (('a','b') if a else ('b',))]; g.pg.wait_for_timeout(120); g.ev("()=>document.querySelector('#zust [data-a=zuOk]').click()"); return True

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
