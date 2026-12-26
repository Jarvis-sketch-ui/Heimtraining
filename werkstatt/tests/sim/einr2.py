# Neues Konto ohne Gesundheitsdaten (17 Jahre): Einrichtung fragt nur Alter und Geschlecht, danach einmal der Hinweis auf Plus, dann läuft die App
from basis import *
import sys
W,H=(int(x) for x in (sys.argv[1] if len(sys.argv)>1 else '390x844').split('x')); dark=len(sys.argv)<3 or sys.argv[2]=='d'; ok=0; L=[]
def soll(b,t):
    global ok
    if b: ok+=1
    else: print('  !! ',t)
with sync_playwright() as p:
    n=Nutzer(p,'Ohne','2026-12-24',w=W,h=H,dark=dark,onb=False); n.heute('2026-12-24','17:00'); n.warte('#zust'); n.pg.wait_for_timeout(400); n.k('[data-a=zuTog][data-k=b]',150); L.append(n.shot('o1')); soll('ohne Gesundheitsdaten' in n.text('[data-a=zuOk]'),'Knopf sagt, was passiert'); n.k('[data-a=zuOk]',300); n.warte('#einr .ebar')
    soll(n.da('#zust')==0 and n.da('#einr')==1,'Einrichtung kommt'); L.append(n.shot('o2')); soll(n.da('#ein-h')==0 and n.da('#ein-kg')==0,'fragt nicht nach Größe und Gewicht'); # Alle Bereiche an, damit unten jede Seite einmal ohne Gesundheitsdaten geprüft wird
    einrichten(n,17,goal='kraft',ber=('coach','food','run','fr'),fertig=False,schritt=lambda x: L.append(n.shot('o3')) if x=='pu' else 0)
    n.pruef('Plan'); L.append(n.shot('o4')); soll(n.da('[data-a=einOk]')==1,'Plan ist da: '+n.text('#einr')[:120]); n.k('[data-a=einOk]',400)
    # Mit 17 kommt einmal der Hinweis auf Plus, mit dem Satz für unter 18-Jährige
    soll(n.warte('#einr .eabo') and 'Du bist unter 18: Frag vorher deine Eltern.' in n.text('#einr') and n.da('[data-a=aboJa]')==1 and n.da('[data-a=aboNein]')==1,'Hinweis auf Plus mit 17: '+n.text('#einr')[:200]); n.pruef('Hinweis auf Plus'); L.append(n.shot('o5')); n.k('[data-a=aboNein]',100); soll(n.warte('#einr',weg=True),'„Erst mal kostenlos“ schließt den Hinweis'); nachtrag(n,ber=('coach','food','run','fr')); n.pg.wait_for_timeout(1500); c=n.store()['test_users/u1/docs/cfg']; soll(c['prof'].get('age')==17 and not c['prof'].get('h') and not c['weight'] and sum(len(v) for v in c['plan'].values())>0,('gespeichert',c['prof'],c['weight']))
    n.ev("()=>{localStorage.setItem('heimtraining-seen','999')}"); n.heute('2026-12-24','18:00'); n.pg.wait_for_timeout(1800); soll(n.da('#sheet h2')==0 or 'Okay' not in n.text('#sheet'),'keine Frage von selbst'); soll(not n.da('#einr') and not n.da('.eabo') and not n.da('#tour'),'Einrichtung, Hinweis auf Plus und Führung kommen nicht von selbst wieder')
    for t in ('today','plan','food','coach','stats'):
        n.tab(t,700); n.pruef('Seite '+t); L.append(n.shot('o-'+t))
        if t=='today': soll(n.da('.card.chk')==0 and n.da('#page h1')==1,'kein Tagescheck auf der Startseite')
    for f in n.F: print('  !! ',f)
    print(n.ev("()=>window.__fehler"),'ok',ok); print(bogen(L,f'einr2_{W}{"d" if dark else "l"}',6,W,H,.5)); n.zu()
