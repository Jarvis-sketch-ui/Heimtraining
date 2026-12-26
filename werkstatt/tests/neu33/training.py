# v33, Bereich Training: Doppeltipp-Sperre, Plan wiederherstellen, Nachtragen, Grenzen, Übung entfernen, Bibliothek, Schonen, Tests unter 18
import os,sys; T=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); sys.path[:0]=[T,os.path.join(T,'sim')]
from basis import *
HEUTE='2026-12-24'; schlecht=0
def ok(gut,was,mehr=''):
    global schlecht
    if gut: print('ok    ',was)
    else: schlecht+=1; print('FEHLER',was,str(mehr)[:300])
EX=[{'id':'pu','name':'Liegestütze','type':'reps','goal':0},{'id':'su','name':'Sit-ups','type':'reps','goal':0},{'id':'pl','name':'Plank','type':'time','goal':0},{'id':'kb','name':'Kniebeugen','type':'reps','goal':0}]
def it(i,x,s=2,t=10): return {'id':i,'x':x,'sets':s,'target':t}
def plan(**k): P={str(i):[] for i in range(7)}; P.update({a[1:]:v for a,v in k.items()}); return P
def cfg(pl,rest=60,**k):
    c={'u':1,'ex':json.loads(json.dumps(EX)),'plan':pl,'b2':1,'set':{'theme':'dark','accent':'blue','rest':rest,'start':1700000000000}}; c.update(k); return c
def start(p,c,E=()):
    n=Nutzer(p,'t',HEUTE,store={'test_users/u1/docs/cfg':c,'test_users/u1/docs/m-2026-12':{'u':1,'e':[dict({'id':f'e{i}','t':1000+i},**e) for i,e in enumerate(E)],'del':[]}}); n.heute(HEUTE); n.pg.wait_for_timeout(500); return n
def daten(n): n.pg.wait_for_timeout(250); return n.ev("()=>JSON.parse(localStorage.getItem(Object.keys(localStorage).find(k=>/heimtraining.*v1/.test(k)&&(localStorage.getItem(k)||'').includes('\"cfg\"'))))")
def saetze(n): return [(e['x'],e['v']) for m in daten(n)['m'].values() for e in m['e']]
def ort(n,sel): return n.ev("s=>{const e=[...document.querySelectorAll(s)].find(x=>x.getClientRects().length);if(!e)return null;e.scrollIntoView({block:'center',behavior:'instant'});const r=e.getBoundingClientRect();return [r.left+r.width/2,r.top+r.height/2]}",sel)
def mitte(n,sel):
    # warten, bis der Knopf still steht und im Bild ist
    a=None
    for _ in range(25):
        b=ort(n,sel)
        if b and b==a and 0<b[1]<844: return b
        a=b; n.pg.wait_for_timeout(120)
    return a
def finger(n,b,g):
    # Fingertipps in der Seite selbst auslösen: So stimmt der Abstand auch, wenn der Rechner gerade viel zu tun hat
    # und jeder weitere Tipp trägt genau den gewünschten Abstand als Zeit
    n.ev("""([x,y,g])=>new Promise(f=>{let z=0;const t=s=>{const e=new MouseEvent('click',{bubbles:true,cancelable:true,detail:1,clientX:x,clientY:y});if(s)Object.defineProperty(e,'timeStamp',{value:s});document.elementFromPoint(x,y).dispatchEvent(e);z=performance.now()};t();let i=0;const w=()=>{if(i>=g.length)return f();const s=z+g[i];setTimeout(()=>{t(s);i++;w()},g[i])};w()})""",[*b,g])
def tap2(n,sel,gap=150): finger(n,mitte(n,sel),[gap]); n.pg.wait_for_timeout(700)
def tap(n,sel,w=700): finger(n,mitte(n,sel),[]); n.pg.wait_for_timeout(w)
def setz(n,sel,v): n.ev("([s,v])=>{const i=document.querySelector(s);i.value=v;i.dispatchEvent(new Event('input',{bubbles:true}))}",[sel,str(v)])
def knopf(n,a,**d): n.ev("([a,d])=>{const b=document.createElement('button');b.dataset.a=a;Object.assign(b.dataset,d);document.querySelector('#page').append(b);b.click();b.remove()}",[a,d]); n.pg.wait_for_timeout(300)
def coach(n): n.tab('coach'); n.k('[data-a=ctab][data-k=training]',400)
def ende(n): 
    if n.F: ok(False,'keine Fehler in der Seite',n.F)
    n.zu()
P2=lambda: plan(_3=[it('p3','pu'),it('s3','su',2,20)])
with sync_playwright() as p:
    # Doppeltipp
    n=start(p,cfg(P2(),0)); n.k('[data-a=woStart]',900); tap2(n,'[data-a=woDone][data-v="2"]',120); ok(len(saetze(n))==1,'Doppeltipp auf die Bewertung trägt bei Pause 0 einen Satz ein',saetze(n))
    v=int(n.text('#wo-v')); b=mitte(n,'[data-a=woStep][data-d="1"]')
    finger(n,b,[50]*4)
    ok(int(n.text('#wo-v'))==v+5,'Plus lässt sich schnell tippen',n.text('#wo-v')); tap(n,'[data-a=woDone][data-v="2"]'); ok(len(saetze(n))==2,'Bewertung direkt nach Plus zählt',saetze(n)); ende(n)
    n=start(p,cfg(P2(),plans=[{'id':'a','name':'A','plan':P2()},{'id':'b','name':'B','plan':plan(_1=[it('b1','kb',5,33)],_3=[it('b3','pu')])}],activePlan='a',prog={'id':'x1','k':'pu','x':'pu','start':'2026-12-21','mon':'2026-12-21','days':[0,3,4],'m':10,'g':20}))
    n.k('[data-a=woStart]',900); tap2(n,'[data-a=woDone][data-v="3"]'); ok(n.ev("()=>document.querySelector('#wo').classList.contains('resting')"),'Doppeltipp auf „Hart“ überspringt die Pause nicht')
    n.k('[data-a=woExit]',300); n.k('[data-a=woClose]',400); n.tab('plan')
    for g in (120,350):
        n.k('[data-a=planManage]',600); tap2(n,'[data-a=planDel]',g); ok(len(daten(n)['cfg']['plans'])==2 and n.da('[data-a=planDelDo]'),f'Doppeltipp auf „Plan löschen“ ({g} ms) fragt nur nach'); n.k('[data-a=close]',400)
    # Vorherigen Plan wiederherstellen
    coach(n); n.k('[data-a=planAsk]',400); n.k('[data-a=planGen]',600); n.k('[data-a=planApply]',500); ok(n.da('[data-a=planUndo]'),'Wiederherstellen ist beim ersetzten Plan da')
    n.tab('plan'); n.k('[data-a=planSwitch][data-id=b]',400); coach(n); ok(not n.da('[data-a=planUndo]'),'Wiederherstellen fehlt bei einem anderen Plan')
    knopf(n,'planUndo'); q=daten(n)['cfg']; ok(q['plan']['1'] and q['plan']['1'][0]['target']==33,'Der andere Plan bleibt, wie er war',q['plan'])
    n.tab('plan'); n.k('[data-a=planSwitch][data-id=a]',400); coach(n); n.k('[data-a=planUndo]',400); q=daten(n)['cfg']['plan']; ok([i['id'] for i in q['3']]==['p3','s3'] and not q['0'],'Zurück beim ersten Plan stellt der Knopf ihn wieder her',q)
    # Bibliothek und Übung entfernen
    n.tab('plan'); n.k('[data-a=libList]',500); L=n.ev("()=>[...document.querySelectorAll('#lib-list button')].filter(b=>/Im Plan/.test(b.innerText)).map(b=>b.dataset.n)"); ok(sorted(L)==['Liegestütze','Sit-ups'],'„Im Plan“ steht nur bei Übungen aus dem Plan',L); n.k('[data-a=close]',400)
    n.auf('ueb'); n.k('[data-a=exEdit][data-x=pu]',400); tap2(n,'[data-a=exDel]'); t=n.text('#sheet'); ok('allen deinen Plänen' in t and '8-Wochen-Programm' in t and not any(x.get('arch') for x in daten(n)['cfg']['ex'] if x['id']=='pu'),'Übung entfernen fragt nach und sagt, was passiert',t)
    n.k('[data-a=exDelDo]',400); q=daten(n)['cfg']; ok(not q.get('prog') and not any(i['x']=='pu' for r in [q['plan']]+[z['plan'] for z in q['plans']] for l in r.values() for i in l) and any(i['x']=='kb' for i in q['plans'][1]['plan']['1']),'Entfernte Übung ist aus allen Plänen und dem Programm weg',q['plans']); ok(len(saetze(n))==1,'Eingetragene Sätze bleiben'); ende(n)
    # Einen Satz machen, den Rest überspringen
    n=start(p,cfg(P2())); n.k('[data-a=woStart]',600); n.k('[data-a=woDone]',300)
    for i in range(9):
        if n.da('[data-a=woGo]'): n.k('[data-a=woGo]',150)
        if n.da('[data-a=woSkip]'): n.k('[data-a=woSkip]',120)
    t=n.text('#wo'); ok('Gut gemacht' in t and 'übersprungen' in t and 'Stark!' not in t and 'geschafft' not in t.lower(),'Übersprungene Sätze stehen ehrlich am Ende',t); n.k('[data-a=woClose]',400); ende(n)
    # Alles überspringen, Zukunft, Grenzen
    n=start(p,cfg(P2()),[{'d':HEUTE,'x':'kb','v':5000}]); n.k('[data-a=woStart]',600)
    for i in range(4): n.k('[data-a=woSkip]',80)
    t=n.text('#wo'); ok('Stark' not in t and 'geschafft' not in t.lower() and 'Kein Satz gemacht' in t,'Alles übersprungen ist kein geschafftes Training',t); n.k('[data-a=woClose]',400)
    n.tab('stats',500); n.k('[data-a=day][data-d="2026-12-26"]',400); ok(n.da('#sheet h2') and not n.da('[data-a=logFree]'),'Kein Nachtragen in der Zukunft'); n.k('[data-a=close]',300); knopf(n,'logFree',d='2026-12-26'); ok(not n.da('[data-a=logSave]'),'Nachtragen für morgen öffnet nichts')
    n.k('[data-a=day][data-d="2026-12-23"]',400); n.k('[data-a=logFree]',300)
    for v in ('1000','0.4','0','-3','99999999'): setz(n,'#sh-v',v); n.k('[data-a=logSave]',200)
    ok(len(saetze(n))==1 and n.da('[data-a=logSave]'),'1000, 0,4, 0 und −3 Wiederholungen werden abgelehnt',saetze(n)); ok('999' in n.text('#toast'),'Meldung nennt die Grenze',n.text('#toast')); setz(n,'#sh-v',999); n.k('[data-a=logSave]',500); ok(('pu',999) in saetze(n),'999 Wiederholungen gehen',saetze(n))
    knopf(n,'edit',id='e0'); n.k('[data-a=shEff][data-v="2"]',150); n.k('[data-a=logSave]',500); ok(('kb',5000) in saetze(n) and not n.da('[data-a=logSave]'),'Alter großer Eintrag bleibt und lässt sich bewerten',saetze(n))
    n.k('[data-a=unlockOk]',300,False)
    knopf(n,'testStart',x='pl'); setz(n,'#sh-v',7201); n.k('[data-a=testSave]',200); a=daten(n)['cfg'].get('tests') or []; setz(n,'#sh-v',7200); n.k('[data-a=testSave]',500); ok(not a and [r['v'] for r in daten(n)['cfg']['tests']]==[7200],'Test: 7200 Sekunden gehen, 7201 nicht',a); n.k('[data-a=unlockOk]',300,False)
    knopf(n,'weight')
    for v in ('675','19'): setz(n,'#sh-kg',v); n.k('[data-a=weightSave]',150)
    a=daten(n)['cfg'].get('weight'); setz(n,'#sh-kg','67,5'); n.k('[data-a=weightSave]',400); ok(not a and daten(n)['cfg']['weight'][0]['kg']==67.5,'Gewicht 675 und 19 abgelehnt, 67,5 gespeichert',a); ende(n)
    # Schonen und unter 18
    n=start(p,cfg(plan(_3=[it('p3','kb')]),prof={'age':14,'h':170,'sex':'m','hs':[]},chk={HEUTE:{'p':'k','e':5,'s':5,'m':5}})); knopf(n,'adjSchm',k='k'); n.tab('today'); q=daten(n)['cfg']; er=q['adj'][HEUTE].get('er'); na=[x['name'] for x in q['ex'] if x['id'] in (er or [])]; ok(len(na)==3 and 'Kniebeugen' not in na,'Belastet alles die Stelle, stehen schonende Übungen bereit',q['adj']); ok(n.da('[data-a=woStart]'),'Der Tag ist nicht leer')
    n.k('[data-a=adjOpen]',400); n.k('[data-a=adjE][data-v="1"]',200,False); n.k('[data-a=adjSave]',400); ok(daten(n)['cfg']['adj'][HEUTE].get('er')==er,'Schonende Übungen bleiben beim Anpassen')
    coach(n); t=n.text('#page'); ok('wie möglich' not in t and 'sauberer Satz' in t,'Test-Karte unter 18 ohne Maximalversuch',t[:200]); knopf(n,'testStart',x='pu'); t=n.text('#sheet'); ok('wie möglich' not in t and '1 bis 2 saubere' in t,'Test-Blatt unter 18 mit Reserve',t); ende(n)
    # innere Funktionen
    b=p.chromium.launch(); g=b.new_page(); g.goto('http://localhost:8767/int.html'); g.wait_for_function('window.__t&&__t.S&&__t.S.cfg')
    F=g.evaluate("""()=>{const T=__t,o={};const V={k:['Kniebeugen','Hocke halten','Skater-Sprünge','Hockstrecksprünge','Rucksack-Thruster','Wandsitzen','Seilspringen ohne Seil'],f:['Skater-Sprünge','Hockstrecksprünge','Kniehebelauf','Wadenheben','Sprungkniebeugen'],s:['Kurzhantel-Bankdrücken am Boden','Kurzhantel-Fliegende','Kurzhantel-Seitheben','Seitheben mit Flaschen','Frontheben mit Rucksack','Rucksack-Thruster','Bärengang','Pike-Liegestütze'],h:['Bärengang','Schulterklopfen','Inchworm','Liegestütze','Hohe Plank'],e:['Klimmzüge'],l:['Sit-ups','Good Mornings']};
      o.fehlt=[];for(const k in V)for(const n of V[k])if(!T.belastet(k,{name:n}))o.fehlt.push(k+n);
      o.zuviel=[['h','Plank'],['k','Crunches'],['l','Beckenheben'],['h','Kniebeugen'],['f','Liegestütze'],['s','Kniebeugen']].filter(([k,n])=>T.belastet(k,{name:n}));
      o.liste=T.LIB.filter(l=>T.SLAST[l.n]==null).map(l=>l.n).concat(Object.keys(T.SLAST).filter(n=>!T.LIB.some(l=>l.n===n)));
      o.eigen=[['k','Tiefe Hocke'],['s','Bench Press'],['k','jump squats'],['h','Krähe'],['s','Aktiv hängen']].filter(([k,n])=>!T.belastet(k,{name:n}));
      o.ersatz=[...'hseklf'].filter(k=>T.schonend(k).length<2||T.schonend(k).some(n=>T.belastet(k,{name:n})));
      const x=T.S.cfg.ex.find(e=>e.type==='reps');T.S.cfg.prof=Object.assign({},T.S.cfg.prof,{age:17});o.wie=T.testWie(false)+T.testWie(true)+T.testCard();T.S.cfg.prof.age=30;o.alt=T.testWie(false);return o}""")
    ok(not F['fehlt'],'Belastende Übungen werden erkannt',F['fehlt']); ok(not F['zuviel'],'Schonende Übungen bleiben drin',F['zuviel']); ok(not F['liste'],'Jede Übung der Bibliothek ist zugeordnet',F['liste']); ok(not F['eigen'],'Eigene Übungen werden am Namen erkannt',F['eigen']); ok(not F['ersatz'],'Für jede Stelle gibt es Ersatz',F['ersatz'])
    ok('wie möglich' not in F['wie'] and 'wie möglich' in F['alt'],'Mit 17 kein Maximalversuch, mit 30 wie bisher',F['wie'][:200]); b.close()
print('Fehler:',schlecht); sys.exit(1 if schlecht else 0)
