from basis import *
import sys
W,H=[int(x) for x in sys.argv[1].split('x')]; dark=sys.argv[2]=='d'; ok=0; L=[]
def soll(b,t):
    global ok
    if b: ok+=1
    else: print('  !! ',t)
with sync_playwright() as p:
    n=Nutzer(p,'z','2026-12-25',w=W,h=H,dark=dark,onb=False); n.heute('2026-12-25','10:00'); n.ev("()=>localStorage.setItem('heimtraining-seen','32')"); n.pg.wait_for_timeout(2600)
    soll(n.da('#zust')==1,'Einwilligung erscheint'); soll(n.da('#einr')==0,'Einrichtung wartet'); L.append(n.shot('z1')); t=n.text('#zust'); soll('Frankfurt' in t and 'Abmelden' in t,'Text Konto'); soll(n.ev("()=>document.querySelector('[data-a=zuOk]').disabled"),'Weiter gesperrt')
    o=n.ev("()=>{const b=document.querySelector('#zust .ebody');return [b.scrollHeight,b.clientHeight,b.scrollWidth,b.clientWidth]}"); print('Platz',o)
    n.k('[data-a=zuLies][data-k=priv]',900); L.append(n.shot('z2')); t=n.text('#zust'); soll('Wer ist verantwortlich' in t,'Datenschutz lesbar'); soll('Klar Name' not in t,''); n.k('#zust [data-a=zuLies]',300)
    n.k('[data-a=zuTog][data-k=a]',150); n.k('[data-a=zuTog][data-k=b]',150); soll(not n.ev("()=>document.querySelector('[data-a=zuOk]').disabled"),'Weiter frei'); L.append(n.shot('z3')); n.k('[data-a=zuOk]',2200); soll(n.da('#zust')==0,'weg'); soll(n.da('#einr')==1,'jetzt Einrichtung'); L.append(n.shot('z4'))
    st=n.store(); print({k:v.get('ok') for k,v in st.items() if k.endswith('/cfg')}); n.pg.reload(); n.pg.wait_for_timeout(2600); soll(n.da('#zust')==0,'kommt nicht wieder')
    # Einstellungen: Rechtstexte
    n.k('#einr .eskip',900,muss=False); n.k('[data-a=einEnd]',900,muss=False); n.ev("()=>{const b=document.createElement('button');b.dataset.a='info';b.dataset.k='agb';document.querySelector('#page').append(b);b.click()}"); n.pg.wait_for_timeout(900); t=n.text('#sheet'); soll('Faire Nutzung' in t,'AGB im Blatt'); L.append(n.shot('z5')); n.k('#sheet .recht [data-a=recht]',800); L.append(n.shot('z6')); soll('Impressum' in n.text('#sheet'),'Verweis im Blatt')
    print(n.F,n.ev("()=>window.__fehler"),'ok',ok); print(bogen(L,f'zust_{W}_{sys.argv[2]}',6,W,H)); n.zu()
