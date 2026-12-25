# Android-App: Mitteilungen, Standort-Hinweis, Lauf nach Neustart, Health Connect. Vorher: python3 android-app/bauen.py test
import os,sys; T=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); sys.path[:0]=[os.path.join(T,'nativ'),T,os.path.join(T,'sim')]
from basis2 import *
schlecht=0
def soll(b,t,x=''):
    global schlecht
    print('ok' if b else 'FEHLER',t,'' if b else x); schlecht+=not b
W=os.path.join(T,'..','..','android-app','www')
if not os.path.exists(os.path.join(W,'index.html')): sys.exit('FEHLER erst: python3 android-app/bauen.py test')
D0=json.load(open('demo.json')); cfg=D0['cfg']; cfg['uhr']=None; t=int(D.datetime(2026,12,23,17,0).timestamp()*1000)-3600_000
cfg['runs']=[{'id':'lauf1','d':'2026-12-23','km':5,'s':1800,'t':t,'g':1}]; cfg['weight']=[{'d':'2026-12-01','kg':68},{'d':'2026-12-21','kg':69}]
st={'test_users/u1/docs/cfg':cfg}; st.update({'test_users/u1/docs/m-'+k:{'u':v['u'],'e':v['e'],'del':v['del']} for k,v in D0['m'].items()})
SIM="""(n)=>{const N=__nat,d=N.dienst;if(!d)return 0;N.k=N.k||0;N.t=N.t||d.start;for(let i=0;i<n;i++){N.t+=1000;N.k+=3.03;d.P.push([N.t,48.7758+N.k/110574,9.18,6,250,3.03]);}N.sende('Lauf','neu',{n:d.P.length});return d.P.length}"""
with sync_playwright() as p:
    u=Handy(p,'a','2026-12-24',store=st); u.heute('2026-12-24','16:30'); u.ev("()=>{localStorage.setItem('heimtraining-seen','999')}"); u.pg.wait_for_timeout(1200); u.k('#sheet [data-a=close]',300,False)
    kn=lambda a,w=500,**d:(u.ev("([a,d])=>{const b=document.createElement('button');b.dataset.a=a;Object.assign(b.dataset,d);document.querySelector('#page').append(b);b.click();b.remove()}",[a,d]),u.pg.wait_for_timeout(w))
    log=lambda n:u.nat()['log'].count(n); schr=lambda:u.nat()['schr']; leer=lambda:u.ev("()=>{__nat.schr=[]}"); wieder=lambda w=3600:(u.ev("()=>document.dispatchEvent(new Event('visibilitychange'))"),u.pg.wait_for_timeout(w))
    ein=lambda art:{e['id']:e for x in schr() for e in x['eintraege'] if e['art']==art}; weg=lambda:[i for x in schr() for i in x['weg']]
    da=lambda f,n=90:any(f() or u.pg.wait_for_timeout(100) for _ in range(n)) # der Eintrag geht 2,5 Sekunden nach der letzten Änderung raus, auch der Abgleich zählt als Änderung
    # Mitteilungen
    kn('melAuf'); u.k('[data-a=melOk]',900); m=u.nat()['mel']; soll(len(m)>3 and all(x.get('isExactNotification') is False for x in m),'Mitteilungen ohne genauen Wecker',m[:1]); kn('melAus',300)
    # Health Connect
    u.ev("()=>{__nat.hcd={d:{'2026-12-24':{sl:7.5,rp:55,st:8432},'2026-12-23':{sl:7.1,rp:54,st:9100}},w:{},kg:[{d:'2026-12-22',kg:69.4}]};__nat.nurTeil=2}")
    kn('uhrAuf'); x=u.text('#page'); soll('Strecke' in x and 'Energie' not in x,'Text vor dem Verbinden'); u.k('[data-a=hcVerb]',900); l=u.nat()['lies']; jetzt=u.ev('()=>Date.now()'); soll(l['tage']==30 and abs(jetzt-30*864e5-l['ab'])<6e4,'liest höchstens 30 Tage vor der Erlaubnis',l)
    u.k('[data-a=hcW]',900); soll('nur einen Teil' in u.text('#page'),'Hinweis bei halber Erlaubnis'); a=ein('kg'); soll('kg2026-12-22' not in a,'gelesenes Gewicht wird nicht zurückgeschrieben',a); soll('kg2026-12-21' in a,'eigenes Gewicht wird eingetragen',a); r1=ein('lauf').get('lauf1'); soll(r1 and r1['km']==5 and r1['t']==t,'Lauf wird eingetragen',r1)
    leer(); u.ev("()=>{__nat.hc.schreiben=4}"); wieder(); soll('lauf1' in ein('lauf') and 'nur einen Teil' not in u.text('#page'),'nach voller Erlaubnis wird alles nachgetragen',schr())
    leer(); kn('runEdit',id='lauf1'); u.pg.fill('#sh-km','7'); u.pg.fill('#sh-min','42'); u.k('[data-a=runSave]',300); da(lambda:'lauf1' in ein('lauf')); r2=ein('lauf').get('lauf1'); soll(r2 and r2['km']==7 and r2['v']>r1['v'],'korrigierter Lauf kommt mit höherer Nummer an',r2)
    leer(); kn('weight',400); kn('weightDel',300,d='2026-12-21'); da(weg); soll(weg()==['kg2026-12-21'],'gelöschtes Gewicht wird entfernt',schr()); u.k('#sheet [data-a=close]',300,False)
    u.tab('coach'); u.k('[data-a=ctab][data-k=koerper]',600); x=u.text('#schritte'); soll('8.432' in x and 'gestern 9.100' in x,'Schritte im Coach',x); u.pruef('Coach')
    # Standort-Hinweis
    b0=log('Lauf.bereit'); kn('runLive',800); x=u.text('#lauf'); soll('Dein Standort beim Laufen' in x and 'auch wenn der Bildschirm aus ist' in x and log('Lauf.bereit')==b0 and not u.da('[data-a=lfStart]'),'Hinweis kommt vor der Frage von Android',x)
    u.pg.mouse.click(195,150); u.pg.wait_for_timeout(200); soll(u.da('[data-a=lfOrt]')==1 and log('Lauf.bereit')==b0,'Danebentippen zählt nicht'); u.k('#lauf .lfeld [data-a=lfZu]',500); soll(not u.da('#lauf'),'„Nicht jetzt“ schließt'); kn('runLive',500); soll(u.da('[data-a=lfOrt]')==1,'Hinweis kommt wieder'); u.k('[data-a=lfOrt]',500); soll(log('Lauf.bereit')==b0+1 and u.da('[data-a=lfStart]')==1,'„Einverstanden“ fragt Android')
    # Ziel nach Neustart, Dienst weg
    u.k('[data-a=lfZiel][data-v=k5]',150); u.k('[data-a=lfStart]',4200); u.ev(SIM,300); u.pg.wait_for_timeout(900); u.ev("()=>__nat.halt()"); u.pg.reload(); u.pg.wait_for_timeout(1800); soll(u.da('#lauf')==1 and u.da('.ebar.lz')==1,'Zielbalken nach Neustart')
    u.ev("()=>{__nat.dienst=null}"); wieder(2600); soll(u.ev("()=>!!__nat.dienst&&__nat.dienst.P.length")==300,'Aufzeichnung geht nach Abbruch weiter')
    # unterbrochener Lauf: Laufseite öffnen und schließen löscht ihn nicht
    u.ev("()=>{__nat.dienst=null;__nat.halt()}"); u.pg.reload(); u.pg.wait_for_timeout(4500); soll(u.da('[data-a=rettEnde]')==1,'unterbrochener Lauf wird angeboten'); kn('close'); kn('runLive',600); u.k('[data-a=lfZu]',600); soll(u.ev('()=>!!__nat.datei'),'Lauf-Seite schließen löscht den alten Lauf nicht')
    u.k('[data-a=rettWeg]',400,False)
    # Abmelden: nichts wird aus Health Connect gelöscht. Ein zweites Konto schreibt nicht ungefragt.
    leer(); kn('logout',800); wieder(); soll(schr()==[],'Abmelden löscht nichts in Health Connect',schr())
    for x in u.F: soll(False,'Seite',x)
    u.zu()
sys.exit(1 if schlecht else 0)
