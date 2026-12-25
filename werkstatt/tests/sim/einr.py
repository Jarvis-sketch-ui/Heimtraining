from basis import *
import sys
W,H=(int(x) for x in (sys.argv[1] if len(sys.argv)>1 else '390x844').split('x')); dark=len(sys.argv)<3 or sys.argv[2]=='d'
with sync_playwright() as p:
    n=Nutzer(p,'Neu','2026-12-24',onb=True,scale=2,w=W,h=H,dark=dark); n.heute('2026-12-24','17:00'); L=[]; n.pg.wait_for_timeout(500)
    print('Einführung zuerst:',n.da('#onb')); 
    for _ in range(3): n.k('[data-a=onbNext]',300)
    n.k('[data-a=onbEnd]',600); n.pg.wait_for_timeout(2600); n.k('[data-a=zuTog][data-k=a]',150); n.k('[data-a=zuTog][data-k=b]',150); n.k('[data-a=zuOk]',2200); print('Einrichtung da:',n.da('#einr')); L.append(n.shot('e0'))
    n.k('[data-a=einNext]',200); print('Fehler:',n.text('#einr .uerr')); n.pg.fill('#ein-age','12'); n.k('[data-a=einNext]',200); print('Fehler 12:',n.text('#einr .uerr')); n.pg.fill('#ein-age','15'); n.pg.fill('#ein-h','172'); n.pg.fill('#ein-kg','61,5'); L.append(n.shot('e1'))
    n.k('[data-a=einNext]',450); L.append(n.shot('e2')); n.k("[data-a=einSet][data-k=pu][data-v='10']",800); L.append(n.shot('e3')); n.k("[data-a=einSet][data-k=goal][data-v=kraft]",150); n.k('[data-a=einNext]',450); L.append(n.shot('e4')); n.k('[data-a=einNext]',450); n.k('[data-a=einGer][data-k=stuhl]',100); n.k('[data-a=einGer][data-k=rucksack]',100); L.append(n.shot('e5')); n.k('[data-a=einNext]',500); n.pruef('Plan'); print(n.text('#einr')[:900].replace('\n',' | ')); L.append(n.shot('e6'))
    n.k('[data-a=einOk]',1800); n.pruef('Start der Führung'); L.append(n.shot('e7')); n.k('[data-a=tourGo]',900)
    for i in range(30):
        if not n.da('#tour .tkarte') or n.ev("()=>{const e=document.querySelector('#tour');return !e||e.classList.contains('out')}"): break
        t=n.text('#tour'); n.pruef(f'Führung {i}'); L.append(n.shot(f'f{i:02d}')); 
        g=n.ev("()=>{const a=document.querySelector('.tloch').getBoundingClientRect(),b=document.querySelector('.tkarte').getBoundingClientRect();return [Math.round(a.x),Math.round(a.y),Math.round(a.width),Math.round(a.height),Math.round(b.y),Math.round(b.bottom),(a.bottom>b.top+1&&a.top<b.bottom-1)?'ÜBERLAPPT':'',b.bottom>innerHeight||b.top<0?'RAUS':'']}"); print(i,[x for x in t.split('\n') if x][1:2],g); n.k('[data-a=tourNext]',900,False)
    n.pg.wait_for_timeout(900); L.append(n.shot('f99')); st=n.store()['test_users/u1/docs/cfg']; print('gespeichert:',st['prof'],st['weight'],st['eq'],{k:v for k,v in st['set'].items() if k in('start','tour','stufe')},{d:len(v) for d,v in st['plan'].items()})
    n.heute('2026-12-25'); n.pg.wait_for_timeout(2600); print('kommt nicht nochmal:',n.da('#einr'),n.da('#tour')); print(n.F); print(bogen(L,f'einr_{W}{"d" if dark else "l"}',9,W,H,.5)); n.zu()
