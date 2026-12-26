# 30 Tage wie echte Nutzer. Aufruf: monat.py lena|marco|ute [tage]
from basis import *
import random,sys
wer=sys.argv[1]; N=int(sys.argv[2]) if len(sys.argv)>2 else 30; R=random.Random(wer); START='2026-12-24'
P={'lena':dict(w=360,h=740,dark=True,pro=0,alter=15,h_cm=165,kg='54,5',sex='w',fit=.5,plan='sample'),
   'marco':dict(w=412,h=915,dark=True,pro=1,alter=34,h_cm=181,kg='84',sex='m',fit=.8,plan='coach'),
   'ute':dict(w=390,h=844,dark=False,pro=0,alter=62,h_cm=168,kg='71,2',sex='w',fit=.35,plan='coach')}[wer]
ESSEN={'lena':['2 Scheiben Toastbrot, 1 Banane','200 g Nudeln, 1 Apfel','Pizza Margherita','1 Joghurt','3 Eier, 2 Brötchen','Müsli'],'marco':['250 g Reis, 200 g Hähnchenbrust, Brokkoli','4 Eier, 3 Scheiben Vollkornbrot, 30 g Gouda','500 g Magerquark, 1 Banane','Döner','200 g Lachs, 300 g Kartoffeln','Proteinshake'],'ute':['1 Brötchen, Marmelade','Gemüsesuppe','1 Apfel','Kartoffeln mit Quark','2 Scheiben Mischbrot, 20 g Butter']}[wer]
with sync_playwright() as p:
    n=Nutzer(p,wer,START,w=P['w'],h=P['h'],dark=P['dark'],onb=True,scale=1,store={'test_subs/u1':{'tier':'pro','until':9e12,'test':True,'uid':'u1'}} if P['pro'] else {}); L=[]; saetze={}; laeufe=0; kcal={}; F0=0
    def zu(): 
        for _ in range(3):
            if n.ev("()=>{const u=document.querySelector('#unlock');return u&&!u.hidden&&u.getClientRects().length?1:0}"): n.k('[data-a=unlockOk]',400,False)
            elif n.da('#sheet [data-a=close]'): n.k('#sheet [data-a=close]',350,False)
            else: break
    def meld(t):
        global F0
        n.pruef(t)
        if len(n.F)>F0:
            for f in n.F[F0:]: print('  !!',f)
            F0=len(n.F)
    for i,tag in enumerate(tage(START,N)):
        wt=D.date.fromisoformat(tag).weekday(); uhr=R.choice(['06:50','12:30','16:45','18:20','21:15']); n.heute(tag,uhr)
        if i==0:
            n.warte('#onb [data-a=onbEnd]'); n.k('#onb .okopf [data-a=onbEnd]',100); n.warte('#onb',weg=True); meld('nach Einführung')
            n.warte('#zust'); n.pg.wait_for_timeout(300); n.k('[data-a=zuTog][data-k=a]',150); n.k('[data-a=zuTog][data-k=b]',150); n.k('[data-a=zuOk]',100)
            if not n.warte('#einr',muss=False): print('  !! Einrichtung kommt nicht')
            soll=dict(lena=[0,2,4],marco=[0,1,3,4,5],ute=[1,4])[wer]
            einrichten(n,P['alter'],P['h_cm'],P['kg'],P['sex'],pu=dict(lena=3,marco=22,ute=0)[wer],goal=dict(lena='all',marco='kraft',ute='ausdauer')[wer],tage=soll,dur=dict(lena=30,marco=45,ute=15)[wer],
                geraete=dict(lena=['stuhl'],marco=['stange','hantel','stuhl'],ute=['band','stuhl'])[wer],ber=('coach','food','run','fr') if wer=='marco' else ('coach','food','run'),fertig=False)
            meld('Plan-Vorschlag'); L.append(n.shot(f'm_{wer}_plan')); print(n.text('#einr .eplan').replace('\n',' ')[:700]); n.k('[data-a=einOk]',600)
            # Hinweis auf Plus: nur für Ute (62, kostenlos). Lena ist 15, Marco hat schon Pro
            abo=n.da('#einr .eabo'); print('Hinweis auf Plus:',abo)
            if abo!=(wer=='ute'): print('  !! Hinweis auf Plus',wer,abo)
            if abo: meld('Hinweis auf Plus'); n.k('[data-a=aboNein]',100)
            n.warte('#einr',weg=True); nachtrag(n,P['h_cm'],P['kg'],P['sex'],('coach','food','run','fr') if wer=='marco' else ('coach','food','run')); n.ev("()=>{const b=document.createElement('button');b.dataset.a='tab';b.dataset.t='hilfe';document.body.append(b);b.click();b.remove()}"); n.pg.wait_for_timeout(500); n.k('[data-a=tourAb][data-k=""]',900)
            for _ in range(20):
                if not n.da('#tour .tkarte') : break
                n.k('[data-a=tourNext]',450,False); 
            n.pg.wait_for_timeout(500); meld('nach der Führung')
        zu(); n.tab('today'); meld('Heute')
        # Tagescheck an den meisten Tagen
        if R.random()<.8:
            if n.da('[data-a=pTog][data-k=chk]'): n.k('[data-a=pTog][data-k=chk]',250,False)
            for k in 'e','m','st': n.k(f"[data-a=chk][data-k={k}][data-v='{R.choice([2,3,4,5])}']",120,False)
            for _ in range(R.randint(1,3)): n.k("[data-a=chkH][data-d='1']",80,False)
            if R.random()<.06: n.k('[data-a=chkSick]',200,False)
            meld('Tagescheck')
        zu()
        # Training
        if n.da('[data-a=woStart]') and R.random()<.8:
            n.k('[data-a=woStart]',700); s=0
            for schritt in range(60):
                if not n.da('#wo'): break
                if n.da('#wo [data-a=woDone]'):
                    if R.random()<.3: n.k(f"#wo [data-a=woStep][data-d='{R.choice([-1,1])}']",60,False)
                    n.k(f"#wo [data-a=woDone][data-v='{R.choice([1,2,2,3])}']" if n.da("#wo [data-a=woDone][data-v]") else '#wo [data-a=woDone]',200); s+=1
                elif n.da('#wo [data-a=woGo]'): n.k('#wo [data-a=woGo]',150)
                elif n.da('#wo [data-a=woTimer]'): n.k('#wo [data-a=woTimer]',1300); n.k('#wo [data-a=woEarly]',250,False) if n.da('#wo [data-a=woEarly]') else n.k('#wo [data-a=woTimer]',200,False); s+=0
                elif n.da('#wo [data-a=woEarly]'): n.pg.wait_for_timeout(1500); n.k('#wo [data-a=woEarly]',300,False)
                elif n.da('#wo [data-a=woRate]'): n.k('#wo [data-a=woRate]',200); s+=1
                elif 'BEREIT' in n.text('#wo').upper() and 'MACH' in n.text('#wo').upper(): n.pg.wait_for_timeout(1200)
                elif n.da('#wo [data-a=woClose]'): meld('Training fertig'); L.append(n.shot(f'm_{wer}_fertig{i}')) if i in (0,1,2,4,7) else 0; n.k('#wo [data-a=woClose]',400); break
                elif schritt%3!=2: n.pg.wait_for_timeout(700)
                else: print('  ?? Training hängt:',n.text('#wo')[:120].replace('\n','|')); n.k('#wo [data-a=woExit]',300,False); n.k('#wo [data-a=woClose]',300,False); break
                if schritt%7==0: meld(f'Training Schritt {schritt}')
            saetze[tag]=s; zu(); meld('nach Training')
        elif n.da('[data-a=log]') and R.random()<.5: n.k('[data-a=log]',300); n.k('#sheet [data-a=logSave]',400,False); zu(); meld('Satz von Hand')
        # Essen und Trinken
        if R.random()<(.9 if wer=='marco' else .6):
            n.tab('food'); 
            for m in range(R.randint(1,3)):
                t=R.choice(ESSEN); n.k(f"[data-a=fAdd][data-m='{m}']",400,False)
                if n.da('#fq'):
                    n.pg.fill('#fq',t); n.pg.wait_for_timeout(200)
                    if n.da('[data-a=fAlle]'): n.k('[data-a=fAlle]',400)
                    elif n.da('[data-a=fGib]'): n.k('[data-a=fGib]',400)
                    else: print('  ?? Essen nicht gefunden:',t)
                    meld('Essen '+t); zu()
            for _ in range(R.randint(1,5)): n.k("[data-a=water][data-v='250']",80,False)
            meld('Essen-Seite')
        # Laufen
        if R.random()<(.35 if wer=='marco' else .15):
            n.tab('today'); n.k('[data-a=runNew]',400); 
            if n.da('#sh-km'): km=round(R.uniform(2,9),1); n.pg.fill('#sh-km',str(km).replace('.',',')); n.pg.fill('#sh-min',str(int(km*R.uniform(5,7.5)))); n.pg.fill('#sh-sec',str(R.randint(0,59))); n.k('[data-a=runSave]',400); laeufe+=1; meld('Lauf'); zu()
        # einmal pro Woche Gewicht, Maße; Seiten ansehen
        if wt==6: n.tab('stats'); n.k('[data-a=weight]',400,False); 
        if wt==6 and n.da('#sheet input'): n.ev("v=>{const e=document.querySelector('#sheet input');e.value=v;e.dispatchEvent(new Event('input',{bubbles:true}))}",str(float(P['kg'].replace(',','.'))+R.uniform(-1,1))[:4]); n.k('[data-a=weightSave]',400,False); meld('Gewicht'); zu()
        for t in R.sample(['plan','coach','stats','food'],2): n.tab(t,500); meld('Seite '+t)
        if i in (3,10,20):
            for c in ('koerper','analyse','training','fragen','heute'): n.tab('coach',200); n.k(f'[data-a=ctab][data-k={c}]',400); meld('Coach '+c)
            for t in ('recs','friends','more','cal','supp'): n.ev("t=>{}",t); 
        if wer=='marco' and i==1: n.tab('coach'); n.k('[data-a=ctab][data-k=training]',400); n.k('[data-a=progPick]',500,False); meld('Programm wählen'); L.append(n.shot('m_marco_prog')); 
        if wer=='marco' and i==1:
            for _ in range(8):
                if n.da('#sheet [data-a=progGo]'): n.k('#sheet [data-a=progGo]',600); break
                if n.da('#sheet [data-a=progStep]'): n.k('#sheet [data-a=progStep]',300)
                else: break
            meld('Programm gestartet'); zu()
        if i in (0,1,6,13,20,29): n.tab('today'); zu(); L.append(n.shot(f'm_{wer}_t{i}')); n.tab('coach'); L.append(n.shot(f'm_{wer}_c{i}'))
        n.pg.wait_for_timeout(1300)
    st=n.store(); es={}
    for k,v in st.items():
        if '/docs/m-' in k:
            for e in v['e']: es[e['d']]=es.get(e['d'],0)+1
    print('Tage mit Training:',len(es),'Sätze',sum(es.values()),'geklickt',sum(saetze.values())); ab=[(d,saetze[d],es.get(d,0)) for d in saetze if es.get(d,0)<saetze[d]]; print('weniger gespeichert als geklickt:',ab[:8])
    c=st['test_users/u1/docs/cfg']; print('Läufe',laeufe,len(c.get('runs',[])),'| Größe cfg',len(json.dumps(c)),'Monate',[len(json.dumps(v)) for k,v in st.items() if '/docs/m-' in k],'| localStorage',n.ev("()=>Object.keys(localStorage).filter(k=>!k.startsWith('__')).reduce((a,k)=>a+localStorage[k].length,0)"))
    n.tab('stats',900); L.append(n.shot(f'm_{wer}_stats')); print('FEHLER gesamt',len(n.F)); print(bogen(L,f'monat_{wer}',7,P['w'],P['h'])); n.zu()
