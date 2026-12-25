from basis2 import *
D0=json.load(open('demo.json')); st0={'test_users/u1/docs/cfg':dict(D0['cfg'],runs=[])}
st0.update({'test_users/u1/docs/m-'+k:{'u':v['u'],'e':v['e'],'del':v['del']} for k,v in D0['m'].items()})
ok=0
def soll(b,t):
    global ok
    if b: ok+=1
    else: print('  !! ',t)
# Punkte wie ein echter Läufer: 3,03 m/s nach Norden und Osten, mit kleinem Rauschen
SIM="""(n)=>{const N=__nat,d=N.dienst;if(!d)return 0;N.k=N.k||0;N.t=N.t||d.start;for(let i=0;i<n;i++){N.t+=1000;if(!N.steh)N.k+=3.03;const a=N.k%800,x=a<400?a:800-a,y=N.k*.4;d.P.push([N.t,48.7758+(y+Math.random()*2)/110574,9.18+(x+Math.random()*2)/(111320*Math.cos(48.7758*Math.PI/180)),6,250,N.steh?0:3.03+(Math.random()-.5)*.2]);}N.sende('Lauf','neu',{n:d.P.length});return d.P.length}"""
with sync_playwright() as p:
    u=Handy(p,'a','2026-12-24',store=st0,dark=len(sys.argv)<2); u.heute('2026-12-24','16:30'); u.ev("()=>localStorage.setItem('heimtraining-seen','32')"); u.pg.wait_for_timeout(700)
    zurueck=lambda: (u.ev("()=>__nat.sende('App','backButton',{})"),u.pg.wait_for_timeout(450))
    u.ev("()=>{__nat.ort='verboten';__nat.sende('Geraet','wunsch',{w:'laufen'})}"); u.pg.wait_for_timeout(700); soll('Dein Standort beim Laufen' in u.text('#lauf'),'Hinweis vor der Standort-Frage'); u.k('[data-a=lfOrt]',500); t=u.text('#lauf'); soll('nicht erlaubt' in t and 'Einstellungen öffnen' in t,'Standort verboten'); a=u.shot('../nativ/l0'); u.ev("()=>{__nat.ort=true}"); u.k('[data-a=lfNoch]',500); t=u.text('#lauf'); soll('Du kannst den Bildschirm ausschalten' in t,'Text App'); soll('Taschenmodus' not in t,'kein Taschenmodus')
    u.ev("()=>__nat.sende('Lauf','punkt',{p:[Date.now(),48.7758,9.18,6,250,0]})"); u.pg.wait_for_timeout(700); soll('GPS sehr gut' in u.text('#lauf'),'GPS'); b=u.shot('../nativ/l1')
    u.k('[data-a=lfZiel][data-v=k3]',100); u.k('[data-a=lfStart]',3600); soll(u.nat()['dienst'] is not None and u.nat()['dienst']['ziel']=='k3','Dienst läuft'); print('gesagt',u.nat()['gesagt'])
    u.ev(SIM,400); u.pg.wait_for_timeout(700); t=u.text('#lauf'); print(t.replace('\n','|')[:150]); km=float(u.text('#lf-km').replace(',','.')); soll(1.15<km<1.26,f'km {km}'); c=u.shot('../nativ/l2')
    # Pause über die Mitteilung
    u.ev("()=>{const d=__nat.dienst;d.pau=true;d.P.push([__nat.t+=500,null,1,0,null,null]);__nat.sende('Lauf','neu',{n:d.P.length})}"); u.pg.wait_for_timeout(500); soll('Pausiert' in u.text('#lauf') and u.da('[data-a=lfWeiter]')==1,'Pause aus Mitteilung'); u.k('[data-a=lfWeiter]',500); soll(u.nat()['dienst']['pau']==False,'Weiter im Dienst'); 
    # Zurück beim Laufen: App in den Hintergrund, Lauf bleibt
    zurueck(); soll(u.nat().get('mini')==1 and u.da('#lauf')==1,'Zurück lässt Lauf laufen')
    # App geschlossen, Dienst läuft weiter
    u.ev("()=>{__nat.t+=1000}"); u.ev(SIM,300); u.ev("()=>__nat.halt()"); u.pg.reload(); u.pg.wait_for_timeout(1800); t=u.text('#lauf') if u.da('#lauf') else ''; km2=float(u.text('#lf-km').replace(',','.') or 0) if t else 0; print('nach Neustart',km2); soll(2.0<km2<2.2,'Anschluss nach Neustart'); 
    u.ev(SIM,100); u.pg.wait_for_timeout(500); km3=float(u.text('#lf-km').replace(',','.')); soll(km3>km2+.25,f'läuft weiter {km3}')
    # Dienst stirbt: Rettung
    u.ev("()=>{__nat.datei=__nat.dienst;__nat.dienst=null;__nat.halt()}"); u.pg.reload(); u.pg.wait_for_timeout(5000); t=u.text('#sheet'); print(t.replace('\n','|')[:200]); soll('Lauf' in t and u.da('[data-a=rettWeiter]')==1,'Rettung angeboten'); d=u.shot('../nativ/l3'); zurueck(); soll(u.da('#sheet')==1,'Rettung bleibt trotz Zurück'); u.k('[data-a=rettWeiter]',700); soll(u.nat()['dienst'] is not None,'Dienst wieder da'); u.ev(SIM,60); u.pg.wait_for_timeout(600); km4=float(u.text('#lf-km').replace(',','.')); soll(km4>km3+.1,f'nach Rettung {km3}->{km4}')
    u.k('[data-a=lfPause]',400); u.k('[data-a=lfEnde]',900); t=u.text('#lauf'); print(t.replace('\n','|')[:260]); soll('Speichern' in t,'Ergebnis'); soll(u.nat()['dienst'] is None and u.nat()['datei'] is not None,'Datei bleibt bis zum Speichern'); e=u.shot('../nativ/l4'); u.k('[data-a=lfSpeich]',1200); soll(u.nat()['datei'] is None,'Datei weg'); f=u.shot('../nativ/l5'); st=u.store(); r=st['test_users/u1/docs/cfg']['runs'] if 'test_users/u1/docs/cfg' in st else None; u.pg.wait_for_timeout(1500); st=u.store(); print('gespeichert',[ {k:v for k,v in x.items() if k!='rt'} for x in st['test_users/u1/docs/cfg']['runs']],[k for k in st if 'routes' in k])
    u.pg.reload(); u.pg.wait_for_timeout(1800); soll(u.da('#sheet')==0 and u.da('#lauf')==0,'danach keine Rettung')
    for x in u.F: print('F',x)
    print('Fehler',u.ev("()=>window.__fehler"),[x for x in u.nat()['log'] if 'fehlt' in x or 'Fehler' in x]); print('ok',ok); print(bogen([a,b,c,d,e,f],'../nativ/b4',6)); u.zu()
