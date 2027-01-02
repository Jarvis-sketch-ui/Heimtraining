# Erster Start mit neuem Konto (16 Jahre): Tour, Einwilligung, vier Fragen, Plan, Startseite, erste Schritte, Führung auf Wunsch
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); from geb import geb
from basis import *
import sys
W,H=(int(x) for x in (sys.argv[1] if len(sys.argv)>1 else '390x844').split('x')); dark=len(sys.argv)<3 or sys.argv[2]=='d'; ok=0; L=[]
def soll(b,t):
    global ok
    if b: ok+=1
    else: print('  !! ',t)
with sync_playwright() as p:
    n=Nutzer(p,'Neu','2026-12-24',onb=True,scale=2,w=W,h=H,dark=dark); n.heute('2026-12-24','17:00'); n.warte('#onb [data-a=onbVor]')
    # Kurze Tour zum Wischen, jederzeit überspringbar
    soll(n.ev("()=>document.querySelectorAll('#onb section').length")>=2 and n.da('#onb .okopf [data-a=onbEnd]')==1 and n.da('#onb [data-a=onbEnd][data-m=login]')==1,'Tour: Bilder, Überspringen, Anmelden '+n.text('#onb')); n.pruef('Tour'); L.append(n.shot('e00'))
    for i in range(6):
        if n.text('#onb [data-a=onbVor]')!='Weiter': break
        n.k('#onb [data-a=onbVor]',700); L.append(n.shot(f'e0{i+1}'))
    soll(n.text('#onb [data-a=onbVor]')=='Los geht’s','letztes Bild: Los geht’s'); n.k('#onb [data-a=onbVor]',100); n.warte('#onb',weg=True)
    n.warte('#zust'); n.k('[data-a=zuTog][data-k=a]',150); n.k('[data-a=zuTog][data-k=b]',150); n.k('[data-a=zuOk]',100); n.warte('#einr .ebar'); n.pg.wait_for_timeout(500); L.append(n.shot('e0'))
    bar=lambda: n.ev("()=>{const e=document.querySelector('#einr .ebar');return e?e.getAttribute('aria-valuenow')+'/'+e.getAttribute('aria-valuemax'):''}"); er=lambda: n.text('#einr .uerr')
    # Frage 1: Ziel. Ein Tipp reicht, dann geht es von selbst weiter
    soll(bar()=='1/6' and n.da('#einr [data-a=einEnd]')==1,'sechs Fragen, die erste, mit „Später“: '+bar()); n.k('[data-a=einNext]',200); soll(er()!='' and bar()=='1/6','ohne Ziel geht es nicht weiter'); n.k("[data-a=einSet][data-k=goal][data-v=kraft]",100); soll(n.warte('#einr .ebar[aria-valuenow="2"]'),'nach der Wahl geht es von selbst weiter'); n.pg.wait_for_timeout(400); L.append(n.shot('e2'))
    # Frage 2: Schwerpunkt
    n.k('[data-a=einNext]',200); soll(er()!='' and bar()=='2/6','ohne Schwerpunkt geht es nicht weiter'); n.k("[data-a=einSet][data-k=fok][data-v=ruecken]",100); soll(n.warte('#einr .ebar[aria-valuenow="3"]'),'weiter zum Geburtsdatum'); n.pg.wait_for_timeout(400)
    # Frage 3: Geburtsdatum, Frage 4: Liegestütze
    n.k('[data-a=einNext]',200); soll('Geburtsdatum' in er() and bar()=='3/6','ohne Geburtsdatum geht es nicht weiter: '+er())
    for a,b,c,w in (('31','2','2000','prüf'),('5','5','99','vier Ziffern'),('5','','2000','füll'),('1','1','2031','prüf'),('1','1','1900','prüf')):
        for k,v in (('gt',a),('gm',b),('gj',c)): n.pg.fill('#ein-'+k,v)
        n.k('[data-a=einNext]',150); soll(w in er() and bar()=='3/6',f'{a}.{b}.{c} wird nicht angenommen: '+er())
    for k in ('gt','gm','gj'): n.pg.fill('#ein-'+k,'')
    n.pg.focus('#ein-gt'); n.pg.keyboard.type('24121990'); soll(n.ev("()=>['gt','gm','gj'].map(k=>document.querySelector('#ein-'+k).value).join()")=='24,12,1990' and n.text('#einr .gebalt')=='36 Jahre','ohne Pause getippt, Geburtstag ist heute: '+n.text('#einr .gebalt')); L.append(n.shot('e2g')); geb(n.pg,15); n.k('[data-a=einNext]',200); soll('ab 16' in er() and bar()=='3/6','mit 15 geht es nicht weiter: '+er())
    geb(n.pg,16); soll(not n.da('#einr .uerr'),'beim Tippen verschwindet die Meldung'); n.k('[data-a=einNext]',500); soll(bar()=='4/6','Frage 4 '+bar()); n.k('[data-a=einNext]',200); soll(n.da('#einr .uerr')==1 and bar()=='4/6','ohne Auswahl bei den Liegestützen geht es nicht weiter'); n.k("[data-a=einSet][data-k=pu][data-v='10']",100); soll(n.warte('#einr .ebar[aria-valuenow="5"]'),'Frage 5 kommt von selbst'); n.pg.wait_for_timeout(400)
    # Frage 5: Was ist zu Hause? Kommt vor dem Plan
    ger=lambda: n.ev("()=>[...document.querySelectorAll('#einr [data-a=einGer][aria-pressed=true]')].map(b=>b.dataset.k)"); soll('zu Hause' in n.text('#einr h1') and ger()==[''],('nach den Geräten wird gefragt, vorgewählt ist „Nichts davon“',ger())); n.k('[data-a=einGer][data-k=stuhl]',120); n.k('[data-a=einGer][data-k=rucksack]',120); soll(sorted(ger())==['rucksack','stuhl'],('Geräte gewählt',ger())); n.k('[data-a=einGer][data-k=""]',120); soll(ger()==[''],'„Nichts davon“ nimmt alles zurück'); n.k('[data-a=einGer][data-k=stuhl]',120); n.k('[data-a=einGer][data-k=rucksack]',120); n.pruef('Geräte'); L.append(n.shot('e3g')); n.k('[data-a=einNext]',500); soll(bar()=='6/6','danach kommen die Tage '+bar()); L.append(n.shot('e3'))
    # Frage 6: Tage
    tag=lambda: n.ev("()=>[...document.querySelectorAll('#einr [data-a=einTag][aria-pressed=true]')].map(b=>+b.dataset.d)"); soll(tag()==[0,2,4],('Montag, Mittwoch, Freitag sind vorgewählt',tag()))
    for d in 0,2,4: n.k(f'#einr [data-a=einTag][data-d="{d}"]',80)
    n.k('[data-a=einNext]',200); soll(n.da('#einr .uerr')==1 and bar()=='6/6','ohne Trainingstag geht es nicht weiter')
    for d in 0,2,4: n.k(f'#einr [data-a=einTag][data-d="{d}"]',80)
    n.k('[data-a=einBack]',400); soll(bar()=='5/6' and sorted(ger())==['rucksack','stuhl'],'Zurück: die Geräte sind noch da'); n.k('[data-a=einBack]',400); n.k('[data-a=einBack]',400); soll(bar()=='3/6' and n.text('#einr .gebalt')=='16 Jahre','Zurück: die Antwort ist noch da '+bar())
    for _ in range(3): n.k('[data-a=einNext]',400)
    # Der Coach baut den Plan sichtbar, dann steht er da
    n.k('[data-a=einNext]',250); soll(n.da('#einr .ebau')==1 and 'Dein Plan entsteht' in n.text('#einr'),'der Plan entsteht sichtbar'); n.pg.wait_for_timeout(1500); L.append(n.shot('e4')); soll(n.warte('#einr [data-a=einOk]',20000),'der Plan kommt von selbst'); n.pg.wait_for_timeout(500); n.pruef('Plan'); t=n.text('#einr'); print(t[:700].replace('\n',' | ')); soll(t.count(' Min')>=3 and all(x in t for x in ('Dein Plan','Montag','Mittwoch','Freitag')),'Plan für Montag, Mittwoch und Freitag'); L.append(n.shot('e5'))
    soll(not n.da('#einr [data-a=einGer]'),'im fertigen Plan wird nicht mehr nach Geräten gefragt'); alt=n.text('#einr .eplan'); n.k('[data-a=einMix]',300); n.warte('#einr [data-a=einOk]',20000); soll(n.text('#einr .eplan')!=alt and n.da('#einr .eplan')==1,'andere Übungen ändern den Plan')
    # Zum Start ist alles kostenlos, kein Abo-Hinweis, es geht direkt zur Startseite
    n.k('[data-a=einOk]',100); soll(n.warte('#einr',weg=True),'Einrichtung ist zu'); soll(n.warte('#tour .tkarte') and 'So funktioniert die App' in n.text('#tour'),'das Tutorial kommt von selbst'); L.append(n.shot('e7')); n.k('#tour [data-a=tourNein]',300) if n.da('#tour [data-a=tourNein]') else n.k('#tour [data-a=tourEnd]',300); n.pg.wait_for_timeout(1200); soll(not n.da('.eabo') and n.da('#page .card.tag [data-a=woStart]')+n.da('#page .ruhe')==1,'mit 15 kein Abo-Hinweis, gleich die Startseite '+n.text('#page')[:120]); n.pruef('Startseite'); L.append(n.shot('e8'))
    leiste=lambda: n.ev("()=>[...document.querySelectorAll('#nav button')].filter(b=>b.getClientRects().length).map(b=>b.dataset.t)"); soll(leiste()==['today','plan','coach','stats'],('Leiste ohne Essen',leiste()))
    # Erste Schritte: Plan ist schon abgehakt, die Führung startet nicht von selbst. Laufen kommt über „Aussuchen, was du noch nutzt“ dazu
    soll('Erste Schritte' in n.text('#page') and n.da('.schr .ok')>=1 and not n.da('#tour') and not n.da('.neuhier'),'Karte mit den ersten Schritten '+n.text('.schr')); n.k('.schr [data-a=berAuf]',500); soll(n.da('#sheet [data-a=berWahl]')==4,'vier Bereiche zur Wahl'); n.pruef('Bereiche'); L.append(n.shot('e9')); n.k('#sheet [data-a=berWahl][data-k=run]',200); n.k('#sheet [data-a=berFertig]',700); soll(n.da('#page [data-a=runNew],#page [data-a=runLive]')>=1,'Laufen ist an: Knopf auf der Startseite')
    n.k('#gear',900,False); n.ev("()=>{const b=document.createElement('button');b.dataset.a='hiAuf';document.querySelector('#page').append(b);b.click();b.remove()}"); n.pg.wait_for_timeout(600); n.k('[data-a=tourAb][data-k=""]',900); U=[]
    for i in range(30):
        if not n.da('#tour .tkarte') or n.ev("()=>{const e=document.querySelector('#tour');return !e||e.classList.contains('out')}"): break
        n.pruef(f'Führung {i}'); L.append(n.shot(f'f{i:02d}'))
        g=n.ev("()=>{const a=document.querySelector('.tloch').getBoundingClientRect(),b=document.querySelector('.tkarte').getBoundingClientRect();return [Math.round(a.x),Math.round(a.y),Math.round(a.width),Math.round(a.height),Math.round(b.y),Math.round(b.bottom),(a.bottom>b.top+1&&a.top<b.bottom-1)?'ÜBERLAPPT':'',b.bottom>innerHeight||b.top<0?'RAUS':'']}"); U.append(n.text('#tour h2')); print(i,U[-1],g); soll(not g[6] and not g[7] and g[2]>8 and g[3]>8,('Führung: Karte und Ausschnitt liegen richtig',U[-1],g)); n.k('[data-a=tourNext]',900,False)
    soll(U[:1]==['Training starten'] or U[:1]==['Deine Übungen'],('die Führung beginnt beim Training',U)); soll('Laufen' in U and 'Einstellungen' in U and not set(U)&{'Essen und Trinken','Eintragen geht schnell'},('die Führung zeigt nur, was zu sehen ist',U)); soll(len(U)==len(set(U)),('jede Stelle nur einmal',U))
    n.pg.wait_for_timeout(900); soll(not n.da('#tour') and not n.da('.neuhier'),'nach der Führung ist die Karte weg'); L.append(n.shot('f99')); n.pg.wait_for_timeout(1500); st=n.store()['test_users/u1/docs/cfg']; s=st['set']
    soll(st['prof']['age']==16 and st['prof']['geb'].endswith('-01-01') and not st['prof']['h'] and not st['weight'] and sorted(st['eq'])==['rucksack','stuhl'],('Angaben gespeichert',st['prof'],st['weight'],st['eq'])); soll(bool(s.get('start')) and s.get('stufe') and not s.get('aboV'),('Start, Führung und Stufe gemerkt',{k:s.get(k) for k in ('start','tour','stufe','aboV')}))
    soll([s.get('aus_'+k) for k in ('coach','food','run','fr')]==[0,1,0,1],('Bereiche gespeichert',{k:v for k,v in s.items() if k.startswith('aus_')})); soll([len(st['plan'][str(i)])>0 for i in range(7)]==[True,False,True,False,True,False,False],('Plan gespeichert',{d:len(v) for d,v in st['plan'].items()}))
    n.heute('2026-12-25'); n.pg.wait_for_timeout(2600); soll(not n.da('#einr') and not n.da('#tour') and not n.da('.neuhier') and not n.da('#onb'),'am nächsten Tag kommt nichts davon noch einmal'); soll(leiste()==['today','plan','coach','stats'],('Leiste auch am nächsten Tag ohne Essen',leiste()))
    for f in n.F: print('  !! ',f)
    print('ok',ok); print(bogen(L,f'einr_{W}{"d" if dark else "l"}',9,W,H,.5)); n.zu()
