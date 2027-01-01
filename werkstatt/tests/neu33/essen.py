# Version 33, Bereich Essen: Kamera geht immer aus, Ziele, Ergänzungen, Mengen-Suche, richtiger Tag, Kamera-Hinweis in Android
import os,sys; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[os.path.join(H,'..'),os.path.join(H,'..','sim'),os.path.join(H,'..','nativ')]
import copy; from basis import *; from basis2 import Handy; import basis
ZEIT=time.time(); SCHL=0
def ok(n,x,i=''):
    global SCHL; SCHL+=not x; print(('ok     ' if x else 'FEHLER ')+n,'' if x else str(i)[:400],flush=True)
D0=json.load(open('demo.json')); c=D0['cfg']; c['food']={}; c['water']={}; c['supp']=[]; c['suppLog']={}; c['prof']={'age':30,'h':175,'sex':'m'}; c['weight']=[{'d':'2026-12-20','kg':75}]
def st(**k): x=copy.deepcopy(c); x.update(k); return {'test_users/u1/docs/cfg':x,'test_subs/u1':{'tier':'pro','until':9e12,'test':True,'uid':'u1'}}
ZX=open('../../android-app/www/zxing/index.min.js',encoding='utf-8').read() if os.path.exists('../../android-app/www/zxing/index.min.js') else ''
STUB="""(()=>{if(!navigator.mediaDevices)return;const o=navigator.mediaDevices.getUserMedia.bind(navigator.mediaDevices);window.__str=[];window.__warte=0;window.__ruf=0;navigator.mediaDevices.getUserMedia=async c=>{__ruf++;const s=await o(c);if(__warte)await new Promise(r=>setTimeout(r,__warte));__str.push(s);return s}})();
window.__an=()=>__str.filter(s=>s.getTracks().some(t=>t.readyState==='live')).length;window.__vib=0;navigator.vibrate=()=>{__vib++;return true};"""
BD="window.__code='';window.BarcodeDetector=class{async detect(){return window.__code?[{rawValue:window.__code}]:[]}};"
CORS={'access-control-allow-origin':'*'}
with sync_playwright() as p:
    # --- Rechnen und Suchen in der Testseite
    b=p.chromium.launch(args=["--proxy-server=direct://"]); ZEIT=time.time(); pg=b.new_page(); E=[]; pg.on('pageerror',lambda e:E.append(str(e))); pg.goto('http://localhost:8767/int.html'); pg.evaluate("localStorage.clear();localStorage.setItem('ht-onb','1');localStorage.setItem('heimtraining-seen','999')"); pg.reload(); pg.wait_for_timeout(1500); ev=pg.evaluate
    M="q=>{const o=__t.fSearch(q)[0];if(!o)return ['',0];const P=__t.portionen(o,o.w),s=P.find(p=>p.std)||P[0];return [o.n,s.g]}"
    for q,n,g in [('10 Gummibärchen','Gummibärchen',25),('10 Mandeln','Mandeln',12),('1 EL Honig','Honig',20),('2 TL Zucker','Zucker',10),('1 kg Kartoffeln','Kartoffeln gekocht',1000),('2 Liter Wasser','Wasser',2000),('1,5 l Cola','Cola',1500),('1 Dose Cola','Cola',330),('2 Tassen Kaffee','Kaffee schwarz',400),('1 Flasche Wasser','Wasser',500),('2 Gläser Wasser','Wasser',500),('2 Scheiben Brot','Mischbrot',100),('eine Handvoll Mandeln','Mandeln',30),('1/2 Avocado','Avocado',80),('eine halbe Gurke','Gurke',200),('fünf Eier','Ei gekocht',300),('200 g Reis','Reis gekocht',200),('1 Stück Pizza','Pizza Margherita',45),('halbe Pizza','Pizza Margherita',175),('10 Brokkoli','Brokkoli',150),('Tee','Tee ungesüßt',250),('Kakao','Kakao (Milch)',250),('2 Eier','Ei gekocht',120)]:
        r=ev(M,q); ok(f'Suche „{q}“ = {g}',r==[n,g],r)
    V="q=>{const v=__t.fViele(q);return v&&[v.L.map(x=>x.o.n),v.weg]}"
    r=ev(V,'2 Eier,1 Banane'); ok('„2 Eier,1 Banane“ ohne Leerzeichen',r==[['Ei gekocht','Banane'],[]],r)
    r=ev(V,'2 Eier, Xyzabc'); ok('Teil einer Liste nicht gefunden',r==[['Ei gekocht'],['Xyzabc']],r); r=ev(V,'1,5 l Cola'); ok('Komma in der Zahl trennt nicht',r is None,r)
    r=ev("()=>['Kaffeesahne','Kaffeeweißer','Knoblauchwasser','Cola','Kaffee schwarz'].map(n=>__t.isDrink({n,ml:1}))"); ok('Getränke erkannt',r==[False,False,False,True,True],r)
    G="([a,h,kg,sex,ziel])=>{const c=__t.S.cfg;c.prof={age:a,h,sex};c.weight=[{d:__t.today(),kg}];c.nut={goal:ziel||'abnehmen'};__t.neu();const g=__t.nutGoals(__t.addDays(__t.today(),-400));return [g.kcal,g.mode,g.minor]}"
    ab,halt=ev(G,[30,185,140,'m']),ev(G,[30,185,140,'m','halten']); ok('Abnehmen: höchstens 500 kcal weniger',halt[0]-ab[0]==500 and ab[1]=='abnehmen',(ab,halt))
    ab=ev(G,[75,150,45,'w']); ok('Abnehmen: nie unter dem Grundumsatz',ab[1]=='abnehmen' and ab[0]>=850,ab)
    for t,a in [('Untergewicht',[25,175,48,'w']),('Untergewicht alt',[75,150,40,'w']),('ohne Alter',[0,175,75,'m']),('16 Jahre',[16,175,75,'m']),('ohne Größe',[30,0,75,'m'])]:
        x,y=ev(G,a),ev(G,a+['halten']); ok('kein Abnehm-Ziel: '+t,x==y and x[1]=='halten' and ev("()=>__t.S.cfg.nut.goal")=='halten',(x,y))
    x=ev(G,[0,175,75,'m']); ok('ohne Alter wie unter 18, gespeichertes Ziel bleibt',x==ev(G,[17,175,75,'m']) and ev("()=>__t.S.cfg.nut.goal")=='abnehmen',x)
    r=ev("()=>{const t=__t.today(),g=__t.addDays(t,-1),u=__t.ui,o={n:'Probe',k:1,p:0,c:0,f:0};u.tab='food';u.fd=g;u.fdT=g;__t.fPush(o,10,0);const a=__t.fDay(t).some(x=>x.n==='Probe');u.fdT=t;__t.fPush(o,10,0);return [a,__t.fDay(g).some(x=>x.n==='Probe')]}"); ok('gewählter Tag gilt nur bis Mitternacht',r==[True,True],r)
    ok('keine JS-Fehler in der Testseite',not E,E); b.close()
    # --- Website: Scanner, Zählen, Tag, Ergänzungen
    supp=[{'id':'w1','k':'whey','name':'Whey','dose':30,'u':'g','freq':'daily','times':1,'n':3,'p':.8,'kc':4,'on':1},{'id':'k1','k':'kreatin','name':'Krea','dose':3,'u':'g','freq':'week','times':1,'n':3,'on':1}]
    log={'2026-12-24':{'w1':{'c':1,'t':0}},'2026-12-21':{'k1':{'c':1,'t':0}},'2026-12-23':{'k1':{'c':1,'t':0}},'2026-12-25':{'k1':{'c':1,'t':0}}}
    n=Nutzer(p,'e','2026-12-25',store=st(supp=supp,suppLog=log,myFood=[{'n':'Testbier','br':'','k':43,'p':.5,'c':3,'f':0,'pg':0,'pl':'','pk':500,'ml':1,'tr':0,'b':'4012345678901'}]),csp=False); n.ctx.add_init_script(STUB); mode={'zx':0,'off':'aus'}; anfr=[]
    n.ctx.route('**/zxing/index.min.js',lambda r:r.fulfill(status=200,body=ZX,headers={**CORS,'content-type':'text/javascript'}) if mode['zx'] else r.abort())
    def off(r):
        anfr.append(r.request.url)
        if mode['off']=='aus': return r.abort()
        r.fulfill(status=200,headers={**CORS,'content-type':'application/json'},body=json.dumps({'status':1,'product':mode['off']}))
    n.ctx.route('**/world.openfoodfacts.org/**',off); w=n.pg.wait_for_timeout
    def bis(js,ms=6000):
        t=time.time()
        while time.time()-t<ms/1000 and not n.ev('()=>!!('+js+')'): w(60)
    da=lambda x: "document.querySelector('"+x+"')"
    def scan(): n.k('#page [data-a=fAdd]',300); n.k('[data-a=scanOpen]',10)
    zu=lambda: n.k('#sheet [data-a=close]',300)
    cfg=lambda: json.loads(n.ev("Object.values(localStorage).find(x=>x.startsWith('{')&&x.includes('\"suppLog\"')&&!x.includes('test_users'))"))['cfg']
    n.heute('2026-12-25','12:00'); w(900); n.tab('food')
    if n.ev("()=>!('BarcodeDetector' in window)") and ZX:
        scan(); bis("document.querySelector('#scan-st').textContent.includes('Internet')",3000); t=n.text('#scan-st'); ok('Scanner nicht geladen: Hinweis aufs Internet','Internet' in t,t); zu(); mode['zx']=1; scan(); bis('__str.length'); w(150); t=n.text('#scan-st'); ok('zweiter Versuch mit Netz startet','Rahmen' in t and n.ev('()=>__an()')==1,t); zu(); ok('Scanner zu: Kamera aus',n.ev('()=>__an()')==0)
        n.ev('()=>{__warte=800}'); scan(); bis('__ruf>1',3000); zu(); bis('__str.length>1'); w(100); ok('ZXing: vor dem Start geschlossen, Kamera aus',n.ev('()=>__an()===0&&__str.length>1'),n.ev('()=>[__an(),__str.length]'))
    n.ctx.add_init_script(BD); n.pg.reload(); w(1200); n.tab('food'); n.ev('()=>{__warte=800}'); scan(); bis('__ruf',3000); zu(); scan(); bis('__str.length>1'); w(200); ok('Barcode: zu und wieder auf, nur eine Kamera an',n.ev('()=>__an()')==1,n.ev('()=>__an()'))
    anfr.clear(); n.ev("()=>{__warte=0;__code='https://www.marke.de/p/40012345?c=99'}"); w(800); ok('QR-Code wird ignoriert',not anfr and n.da('#scan-st'),anfr)
    n.ev("()=>{__code='4000000000006'}"); w(2500); t=n.text('#scan-st'); ok('ohne Netz: eine Anfrage, ein Vibrieren, Meldung bleibt',len(anfr)==1 and n.ev('()=>__vib')==1 and 'Keine Verbindung' in t,(len(anfr),n.ev('()=>__vib'),t))
    zu(); ok('danach Kamera aus',n.ev('()=>__an()')==0)
    mode['off']={'product_name':'Bauernbrot','nutriments':{}}; scan(); bis(da('#sheet [data-a=fOwnSave]')); t=n.text('#sheet'); ok('Produkt ohne Nährwerte: selbst eintragen','fehlen die Nährwerte' in t and n.ev("()=>document.querySelector('#sheet [data-f=n]').value")=='Bauernbrot',t); zu()
    mode['off']={'product_name':'Red Bull','quantity':'250 ml','product_quantity':250,'serving_quantity':250,'categories_tags':['en:beverages'],'nutriments':{'energy-kcal_100g':45,'carbohydrates_100g':11}}
    n.ev("()=>{const f=window.fetch;window.__f=f;window.fetch=async(...a)=>{if(String(a[0]).includes('openfoodfacts'))await new Promise(r=>setTimeout(r,900));return f(...a)}}"); anfr.clear(); scan(); bis("(document.querySelector('#scan-st')||{textContent:''}).textContent.includes('Gefunden')"); zu(); n.tab('today'); w(1200); ok('Fenster zu während der Suche: nichts springt auf',not n.da('#sheet'),n.text('#sheet')[:80]); n.ev('()=>{window.fetch=__f}')
    n.tab('food'); scan(); bis(da('#sheet [data-a=fSave]')); n.k('#sheet [data-a=fSave]',400); n.ev("()=>{__code=''}"); t=n.text('#page'); ok('Red Bull in ml','250 ml' in t and '220 ml von 3.100' in ' '.join(t.split()),t[:300])
    n.k('#page [data-a=fEdit]',300); n.pg.fill('#fg','200'); n.k('[data-a=fSave]',400); t=n.text('#page'); ok('Menge geändert: zählt weiter als Trinken','200 ml' in t and '180 ml von 3.100' in ' '.join(t.split()),t[:300])
    for _ in range(2):
        n.k('#page [data-a=fAdd]',300); n.pg.fill('#fq','200 ml Testbier'); w(250); n.k('#sheet [data-a=fGib]',300); zu()
    b=[x['w'] for x in cfg()['food']['2026-12-25'] if x['n']=='Testbier']; ok('Bier zählt auch beim zweiten Mal nicht',b==[0,0],b)
    n.k('[data-a=fDay][data-v="-1"]',300); n.tab('today'); ok('Heute zeigt kein Essen mehr',not n.da('#page [data-a=fAdd]') and not n.da('#page [data-a=water]')); n.tab('food'); n.k('#page [data-a=fAdd]',300)
    n.pg.fill('#fq','Banane'); w(250); n.k('#sheet [data-a=fGib]',300); zu(); F=cfg()['food']; ok('nach dem Vortag zählt wieder heute',any(x['n']=='Banane' for x in F['2026-12-25']) and not F.get('2026-12-24'),{k:[x['n'] for x in v] for k,v in F.items()})
    n.tab('food'); n.ev('()=>__auf()'); w(300); t=n.text('#page'); ok('3× pro Woche: 3 von 3 gezählt','4 von 10 Einnahmen' in t,re.findall(r'\d+ von \d+ Einn\w+',t))
    n.k('#page [data-a=tab][data-t=supp]',400); n.k('[data-a=suppEdit][data-id=w1]',300); n.k('[data-a=suppDel]',300); n.k('.back',300); n.k('[data-a=fDay][data-v="-1"]',300); t=n.text('#page'); ok('Whey gelöscht: gestern bleiben 24 g Eiweiß','24 / 75 g' in t,t[:300]); n.k('[data-a=fDay][data-v="1"]',300)
    n.k('#page [data-a=tab][data-t=supp]',400)
    def neu(k,dose,mal=1):
        n.k('[data-a=suppNew]',250); n.k(f'[data-a=suppPick][data-k={k}]',250); n.pg.fill('#sheet [data-f=dose]',str(dose)); a=n.da('#supp-viel'); n.k('[data-a=suppSave]',480)
        for _ in range(0 if a or dose<0 else 25):   # auf einem vollen Rechner dauert das Zugehen länger
            if not n.da('#sheet [data-a=suppSave]'): break
            n.pg.wait_for_timeout(100)
        auf=n.da('#sheet [data-a=suppSave]')
        if auf and dose>0: n.k('[data-a=suppSave]',300)
        elif auf: zu()
        return bool(a),bool(auf)
    r=[neu('koffein',2000),neu('vitd',50000),neu('zink',200),neu('mag',400)]; n.pg.wait_for_timeout(600); ok('hohe Mengen: Hinweis, zweites Tippen speichert',r==[(True,True)]*4 and len(cfg()['supp'])==5,(r,len(cfg()['supp'])))
    r=[neu('koffein',100),neu('vitd',1000)]; ok('übliche Mengen: kein Hinweis',r==[(False,False)]*2,r); r=neu('mag',-5); ok('unter 0 wird abgelehnt',r==(False,True) and len(cfg()['supp'])==7,r)
    # Zählen: Kamera wechseln, während sie startet
    n.tab('today'); n.ev("()=>{__str.length=0;__warte=600;const b=document.createElement('button');b.dataset.a='logFree';document.body.append(b);b.click();b.remove()}"); w(400); n.k('#sheet [data-a=kamLog]',100); n.k('[data-a=kamDreh]',50); n.k('[data-a=kamDreh]',50); bis('__str.length>2'); w(150); a=n.ev('()=>[__str.length,__an()]'); n.k('#kam [data-a=kamZu]',500); ok('Zählen: Kamera gewechselt, nur eine an, danach alle aus',a==[3,1] and n.ev('()=>__an()')==0,(a,n.ev('()=>__an()')))
    f=n.ev('()=>window.__fehler'); ok('keine JS-Fehler auf der Website',not f and not [x for x in n.F if 'fehlt' in str(x)],(f,n.F[:4])); n.zu()
    # --- Android: Hinweis einmal vor der Kamera
    n=Handy(p,'a','2026-12-25',store=st(prof={'age':0,'h':175,'sex':'m'},nut={'goal':'abnehmen'})); n.ctx.add_init_script(STUB+BD); w=n.pg.wait_for_timeout; n.heute('2026-12-25','12:00'); w(1500); n.tab('food')
    t=n.text('#page'); ok('ohne Alter: Knopf im Essen','Alter eintragen' in t.replace('\xa0',' ') and 'ohne Abnehm-Ziel' in t,t[:300]); n.k('[data-a=nutGoal]',300); t=n.text('#sheet'); ok('ohne Alter: erst fragen, kein Abnehmen','Wie alt' in t and not n.da('[data-a=nutSet][data-v=abnehmen]'),t); zu()
    scan(); w(500); t=n.text('#sheet'); ok('Android: Hinweis vor der Kamera','Barcodes zu lesen' in t and n.ev('()=>__ruf')==0,t)
    n.k('[data-a=kamNein]',300); t=n.text('#sheet'); ok('Nicht jetzt: Nummer eintippen geht, Kamera bleibt aus','Kamera ist aus' in t and n.ev('()=>__ruf')==0,t); zu()
    n.k('#page [data-a=fAdd]',300); n.k('[data-a=photoOpen]',300); ok('Hinweis auch beim Foto',n.da('[data-a=kamJa]')); n.k('[data-a=kamJa]',300); ok('danach kommt das Foto-Fenster',n.da('[data-a=phPick]')); zu()
    scan(); w(1000); ok('danach ohne Hinweis',n.ev('()=>__ruf')==1 and not n.da('[data-a=kamJa]')); zu(); ok('Android: Kamera aus',n.ev('()=>__an()')==0); f=n.ev('()=>window.__fehler'); ok('keine JS-Fehler in Android',not f,f); n.zu()
print('Dauer',round(time.time()-ZEIT),'s, Fehler:',SCHL); sys.exit(1 if SCHL else 0)
