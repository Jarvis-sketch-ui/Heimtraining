# Erster Start mit neuem Konto (15 Jahre): Einführung, Einwilligung, Einrichtung in sieben Schritten, Startseite, Führung auf Wunsch
from basis import *
import sys
W,H=(int(x) for x in (sys.argv[1] if len(sys.argv)>1 else '390x844').split('x')); dark=len(sys.argv)<3 or sys.argv[2]=='d'; ok=0; L=[]
def soll(b,t):
    global ok
    if b: ok+=1
    else: print('  !! ',t)
with sync_playwright() as p:
    n=Nutzer(p,'Neu','2026-12-24',onb=True,scale=2,w=W,h=H,dark=dark); n.heute('2026-12-24','17:00'); n.warte('#onb [data-a=onbEnd]')
    soll(n.ev("()=>[...document.querySelectorAll('#onb button')].map(b=>b.dataset.a+':'+b.dataset.m)")==['onbEnd:signup','onbEnd:login'] and n.da('#onb .onbcard')==1,'Einführung: eine Seite mit zwei Knöpfen '+n.text('#onb')); n.pruef('Einführung'); L.append(n.shot('e-1'))
    n.k('[data-a=onbEnd][data-m=signup]',100); n.warte('#onb',weg=True)
    n.warte('#zust'); n.k('[data-a=zuTog][data-k=a]',150); n.k('[data-a=zuTog][data-k=b]',150); n.k('[data-a=zuOk]',100); n.warte('#einr #ein-age'); n.pg.wait_for_timeout(500); L.append(n.shot('e0'))
    bar=lambda: n.ev("()=>{const e=document.querySelector('#einr .ebar');return e?e.getAttribute('aria-valuenow')+'/'+e.getAttribute('aria-valuemax'):''}")
    # Schritt 1: ohne Alter und unter 13 geht es nicht weiter
    soll(bar()=='1/7','sieben Schritte, der erste: '+bar()); n.k('[data-a=einNext]',200); soll('Alter' in n.text('#einr .uerr') and bar()=='1/7','ohne Alter geht es nicht weiter: '+n.text('#einr .uerr')); n.pg.fill('#ein-age','12'); n.k('[data-a=einNext]',200); soll('13' in n.text('#einr .uerr') and bar()=='1/7','mit 12 geht es nicht weiter: '+n.text('#einr .uerr'))
    n.pg.fill('#ein-age','15'); n.pg.fill('#ein-h','300'); n.k('[data-a=einNext]',200); soll('Größe' in n.text('#einr .uerr') and bar()=='1/7','300 cm geht nicht: '+n.text('#einr .uerr')); n.pg.fill('#ein-h','172'); n.pg.fill('#ein-kg','61,5'); soll(not n.da('#einr .uerr'),'beim Tippen verschwindet die Meldung'); L.append(n.shot('e1'))
    n.k('[data-a=einNext]',450); soll(bar()=='2/7','Schritt 2: '+bar()); L.append(n.shot('e2')); n.k('[data-a=einNext]',200); soll(n.da('#einr .uerr')==1 and bar()=='2/7','ohne Auswahl bei den Liegestützen geht es nicht weiter')
    n.k("[data-a=einSet][data-k=pu][data-v='10']",100); soll(n.warte('#einr .ebar[aria-valuenow="3"]'),'nach der Wahl geht es von selbst weiter'); n.pg.wait_for_timeout(400); L.append(n.shot('e3')); n.k("[data-a=einSet][data-k=goal][data-v=kraft]",150); n.k('[data-a=einNext]',450); soll(bar()=='4/7','Schritt 4: '+bar()); L.append(n.shot('e4'))
    tag=lambda: n.ev("()=>[...document.querySelectorAll('#einr [data-a=einTag][aria-pressed=true]')].map(b=>+b.dataset.d)"); soll(tag()==[0,2,4],('Montag, Mittwoch, Freitag sind vorgewählt',tag()))
    for d in 0,2,4: n.k(f'#einr [data-a=einTag][data-d="{d}"]',80)
    n.k('[data-a=einNext]',200); soll(n.da('#einr .uerr')==1 and bar()=='4/7','ohne Trainingstag geht es nicht weiter')
    for d in 0,2,4: n.k(f'#einr [data-a=einTag][data-d="{d}"]',80)
    n.k('[data-a=einNext]',450); soll(bar()=='5/7','Schritt 5: '+bar()); n.k('[data-a=einGer][data-k=stuhl]',100); n.k('[data-a=einGer][data-k=rucksack]',100); L.append(n.shot('e5')); n.k('[data-a=einNext]',450)
    # Schritt 6: was die App außer dem Training zeigt. Neue Konten starten nur mit dem Coach
    ber=lambda: n.ev("()=>Object.fromEntries([...document.querySelectorAll('#einr [data-a=einBer]')].map(b=>[b.dataset.k,b.getAttribute('aria-pressed')]))")
    soll(bar()=='6/7' and 'Was willst du noch nutzen?' in n.text('#einr'),'Schritt 6: '+bar()+' '+n.text('#einr')[:60]); soll(ber()=={'coach':'true','food':'false','run':'false','fr':'false'},('am Anfang ist nur der Coach an',ber())); n.k('[data-a=einBer][data-k=run]',120); soll(ber()=={'coach':'true','food':'false','run':'true','fr':'false'},('ein Tipp schaltet nur das Laufen dazu',ber())); n.pruef('Bereiche'); L.append(n.shot('e6'))
    # Zurück und wieder vor: Die Wahl bleibt
    n.k('[data-a=einBack]',400); soll(bar()=='5/7','Zurück: '+bar()); n.k('[data-a=einNext]',400); soll(ber()['run']=='true','nach Zurück und Weiter ist die Wahl noch da')
    n.k('[data-a=einNext]',100); soll(n.warte('#einr [data-a=einOk]',20000),'der Plan kommt von selbst'); n.pg.wait_for_timeout(500); soll(bar()=='7/7','Schritt 7: '+bar()); n.pruef('Plan'); t=n.text('#einr'); print(t[:900].replace('\n',' | ')); soll(t.count(' Min')>=3 and all(x in t for x in ('Dein Plan','Montag','Mittwoch','Freitag')),'Plan für Montag, Mittwoch und Freitag'); L.append(n.shot('e7'))
    alt=n.text('#einr .eplan'); n.k('[data-a=einMix]',100); n.warte('#einr [data-a=einOk]',20000); n.pg.wait_for_timeout(300); soll(n.text('#einr .eplan')!=alt and n.da('#einr .eplan')==1,'„Andere Übungen vorschlagen“ ändert den Plan')
    # Mit 15 gibt es keinen Abo-Hinweis, es geht direkt zur Startseite
    n.k('[data-a=einOk]',100); soll(n.warte('#einr',weg=True),'Einrichtung ist zu'); n.pg.wait_for_timeout(1500); soll(not n.da('.eabo') and n.da('#page .card.tag [data-a=woStart]')+n.da('#page .ruhe')==1,'mit 15 kein Abo-Hinweis, gleich die Startseite '+n.text('#page')[:120]); n.pruef('Startseite'); L.append(n.shot('e8'))
    # Die Führung kommt nicht von selbst, nur eine Karte bietet sie an
    n.pg.wait_for_timeout(2600); soll(not n.da('#tour') and n.da('.neuhier [data-a=tourAb]')==1 and n.da('.neuhier [data-a=tourNein]')==1,'die Führung startet nicht von selbst, die Karte bietet sie an')
    leiste=lambda: n.ev("()=>[...document.querySelectorAll('#nav button')].filter(b=>b.getClientRects().length).map(b=>b.dataset.t)"); soll(leiste()==['today','plan','coach','stats'],('Leiste ohne Essen',leiste())); soll(n.da('#page [data-a=runNew]')==1,'Laufen ist an: Knopf auf der Startseite')
    n.k('.neuhier [data-a=tourAb]',900); U=[]
    for i in range(30):
        if not n.da('#tour .tkarte') or n.ev("()=>{const e=document.querySelector('#tour');return !e||e.classList.contains('out')}"): break
        n.pruef(f'Führung {i}'); L.append(n.shot(f'f{i:02d}'))
        g=n.ev("()=>{const a=document.querySelector('.tloch').getBoundingClientRect(),b=document.querySelector('.tkarte').getBoundingClientRect();return [Math.round(a.x),Math.round(a.y),Math.round(a.width),Math.round(a.height),Math.round(b.y),Math.round(b.bottom),(a.bottom>b.top+1&&a.top<b.bottom-1)?'ÜBERLAPPT':'',b.bottom>innerHeight||b.top<0?'RAUS':'']}"); U.append(n.text('#tour h2')); print(i,U[-1],g); soll(not g[6] and not g[7] and g[2]>8 and g[3]>8,('Führung: Karte und Ausschnitt liegen richtig',U[-1],g)); n.k('[data-a=tourNext]',900,False)
    soll(U[:1]==['Training starten'] or U[:1]==['Deine Übungen'],('die Führung beginnt beim Training',U)); soll('Laufen' in U and 'Der Tagescheck' in U and 'Einstellungen' in U and not set(U)&{'Essen und Trinken','Eintragen geht schnell'},('die Führung zeigt nur, was zu sehen ist',U)); soll(len(U)==len(set(U)),('jede Stelle nur einmal',U))
    n.pg.wait_for_timeout(900); soll(not n.da('#tour') and not n.da('.neuhier'),'nach der Führung ist die Karte weg'); L.append(n.shot('f99')); n.pg.wait_for_timeout(1500); st=n.store()['test_users/u1/docs/cfg']; s=st['set']
    soll(st['prof']['age']==15 and st['prof']['h']==172 and st['weight'][-1]['kg']==61.5 and sorted(st['eq'])==['rucksack','stuhl'],('Angaben gespeichert',st['prof'],st['weight'],st['eq'])); soll(bool(s.get('start')) and bool(s.get('tour')) and s.get('stufe') and not s.get('aboV'),('Start, Führung und Stufe gemerkt',{k:s.get(k) for k in ('start','tour','stufe','aboV')}))
    soll([s.get('aus_'+k) for k in ('coach','food','run','fr')]==[0,1,0,1],('Bereiche gespeichert',{k:v for k,v in s.items() if k.startswith('aus_')})); soll([len(st['plan'][str(i)])>0 for i in range(7)]==[True,False,True,False,True,False,False],('Plan gespeichert',{d:len(v) for d,v in st['plan'].items()}))
    n.heute('2026-12-25'); n.pg.wait_for_timeout(2600); soll(not n.da('#einr') and not n.da('#tour') and not n.da('.neuhier') and not n.da('#onb'),'am nächsten Tag kommt nichts davon noch einmal'); soll(leiste()==['today','plan','coach','stats'],('Leiste auch am nächsten Tag ohne Essen',leiste()))
    for f in n.F: print('  !! ',f)
    print('ok',ok); print(bogen(L,f'einr_{W}{"d" if dark else "l"}',9,W,H,.5)); n.zu()
