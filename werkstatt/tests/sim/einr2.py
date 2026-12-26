# Neues Konto ohne Gesundheitsdaten: Einrichtung fragt nur Alter und Geschlecht, danach läuft die App
from basis import *
import sys
W,H=(int(x) for x in (sys.argv[1] if len(sys.argv)>1 else '390x844').split('x')); dark=len(sys.argv)<3 or sys.argv[2]=='d'; ok=0; L=[]
def soll(b,t):
    global ok
    if b: ok+=1
    else: print('  !! ',t)
with sync_playwright() as p:
    n=Nutzer(p,'Ohne','2026-12-24',w=W,h=H,dark=dark,onb=False); n.heute('2026-12-24','17:00'); n.pg.wait_for_timeout(2600); n.k('[data-a=zuTog][data-k=b]',150); L.append(n.shot('o1')); soll('ohne Gesundheitsdaten' in n.text('[data-a=zuOk]'),'Knopf sagt, was passiert'); n.k('[data-a=zuOk]',2200)
    soll(n.da('#zust')==0 and n.da('#einr')==1,'Einrichtung kommt'); L.append(n.shot('o2')); soll(n.da('#ein-age')==1 and n.da('#ein-h')==0 and n.da('#ein-kg')==0,'fragt nur Alter und Geschlecht'); n.pg.fill('#ein-age','17'); n.k('[data-a=einNext]',450); L.append(n.shot('o3'))
    n.k("[data-a=einSet][data-k=pu][data-v='10']",800); n.k("[data-a=einSet][data-k=goal][data-v=kraft]",150)
    for _ in range(3): n.k('[data-a=einNext]',500,muss=False)
    n.pruef('Plan'); L.append(n.shot('o4')); soll(n.da('[data-a=einOk]')==1,'Plan ist da: '+n.text('#einr')[:120]); n.k('[data-a=einOk]',1800); n.k('[data-a=tourEnd]',500,muss=False); n.k('#tour [data-a]',500,muss=False); c=n.store()['test_users/u1/docs/cfg']; soll(c['prof'].get('age')==17 and not c['prof'].get('h') and not c['weight'] and sum(len(v) for v in c['plan'].values())>0,('gespeichert',c['prof'],c['weight']))
    n.ev("()=>{localStorage.setItem('heimtraining-seen','999')}"); n.heute('2026-12-24','18:00'); n.pg.wait_for_timeout(1800); soll(n.da('#sheet h2')==0 or 'Okay' not in n.text('#sheet'),'keine Frage von selbst'); n.k('#tour [data-a=tourEnd]',500,muss=False)
    for t in ('today','plan','food','coach','progress'): n.tab(t,700); n.pruef('Seite '+t); L.append(n.shot('o-'+t))
    soll(n.da('.card.chk')==0,'kein Tagescheck'); print(n.F,n.ev("()=>window.__fehler"),'ok',ok); print(bogen(L,f'einr2_{W}{"d" if dark else "l"}',6,W,H,.5)); n.zu()
