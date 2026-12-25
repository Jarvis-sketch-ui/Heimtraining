# Zweiter Teil zu daten.py: das Update der echten Nutzer (Version 30 -> neu), zwei Tabs, voller Speicher und Zufall über alle Felder.
#   python3 neu33/daten2.py [Name ...]      HT_N=2000 rechnet mehr Zufallsgeschichten, HT_SEED ändert den Start
import sys,os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from geraete import *
import time,datetime as D
f=0; T0=time.time(); HEUTE=D.date.today().isoformat()
def ok(n,b,mehr=''):
    global f
    print(('ok     ' if b else 'FEHLER ')+n+('' if b else '  '+str(mehr)[:900]),flush=True); f+=not b
ids=lambda c:sorted(r['id'] for r in (c or {}).get('runs',[]))
LEER={'u':1000,'ok':{'v':1,'t':1},'b2':1}
LAUF="(id)=>{__t.S.cfg.runs.push({id,d:__t.today(),km:5,s:1500,t:Date.now(),g:1});__t.touchCfg();__t.addEntry(__t.today(),'pu',id.length)}"
SAETZE="()=>Object.values(__t.S.m).reduce((a,m)=>a+m.e.length,0)"
def neu(b,W,n,**k): g=Geraet(b,W,n,**k); g.los() if k.get('uid')=='' else (g.bereit(),g.ruhe()); return g
UMSTIEG=r"""()=>{const T=__t,kl=o=>JSON.parse(JSON.stringify(o)),now=Date.now(),out={},id=(tage,s)=>(now-tage*864e5).toString(36)+s;
const P=(o)=>Object.assign({0:[],1:[],2:[],3:[],4:[],5:[],6:[]},o),it=(i)=>({id:i,x:'pu',sets:3,target:9});
const alt=[it(id(200,'aaaaa')),it(id(200,'bbbbb'))],neu=[it(id(20,'ccccc')),it(id(20,'ddddd'))];
const V=o=>{const c=T.normCfg(o);for(const k of['weg','ok','ki'])delete c[k];return kl(c)};
// Gerät mit neuer Fassung, frisch vom v30-Stand
const G=c=>{const n=T.normCfg(kl(c));return{cfg:n,b:Object.assign(T.merkB(T.flach(n,n)),{neu:1,u0:n.u||0})}};
let serv;const hol=g=>{const r=T.cfgMerge(g.cfg,kl(serv),g.b);g.b=T.merkB(T.flach(serv,serv),serv.u);if(r.ch)g.cfg=r.cfg;else{g.cfg.u=Math.max(g.cfg.u||0,r.cfg.u);g.cfg.weg=r.cfg.weg}return r.push};
const sync=g=>{if(!hol(g))return;const r=T.cfgMerge(g.cfg,kl(serv),g.b);if(r.push)serv=kl(r.cfg);g.cfg=T.normCfg(kl(r.cfg));g.b=T.merkB(T.flach(serv,serv),serv.u);hol(g)};
const pl=c=>[0,1,2,3,4,5,6].flatMap(d=>c.plan[d].map(x=>x.id.slice(8))).join(' ');
const C0=V({u:now-30*864e5,plan:P({0:alt})}),I=V({u:now-864e5,plan:P({1:neu}),prof:{age:20,h:181,sex:'m',hs:[['2026-10-01',181]]},cal:{from:T.today(),goals:['hs'],days:[0,3]},goal:{d:3,km:10}});
serv=C0;let a=G(C0),i=G(I);sync(a);sync(i);const r1=pl(i.cfg);sync(a);out['iPad neu, dann iPhone, dann iPad wieder']=[r1,pl(a.cfg),pl(serv)];
const PCs=V(Object.assign(kl(C0),{u:now-36e5,runs:[{id:'pc',d:T.today(),km:3,s:900}]}));
serv=PCs;i=G(I);sync(i);out['PC hat zuletzt geschrieben, alter Plan']=[pl(i.cfg),'Größe '+i.cfg.prof.h,'Lernplan '+!!i.cfg.cal,'Ziel '+i.cfg.goal.d,'Läufe '+i.cfg.runs.length];
serv=C0;i=G(I);sync(i);const w=kl(PCs);w.u=now;serv=w;sync(i);out['iPhone neu, V30 schreibt veralteten Stand']=[pl(i.cfg),'Größe '+i.cfg.prof.h,'Lernplan '+!!i.cfg.cal,'Ziel '+i.cfg.goal.d,'Läufe '+i.cfg.runs.length];

const E=(n,g)=>out[n]=[pl(g.cfg),'Größe '+g.cfg.prof.h,'Lernplan '+!!g.cfg.cal,'Ziel '+g.cfg.goal.d,'Läufe '+g.cfg.runs.length,'aktiv '+g.cfg.activePlan.slice(8)];
// iPad öffnet die neue Fassung ohne Netz und ändert dort den alten Plan
serv=kl(I);let p=G(C0);p.cfg.plan[2].push(it(id(0,'eigen')));p.cfg.u=now;sync(p);E('iPad ohne Netz geöffnet und eine Übung in den alten Plan getan',p);
// neuer zweiter Plan am iPhone, aktiv
const I2=V({u:now-864e5,plans:[{id:'p1',name:'Normal',plan:P({0:alt})},{id:id(10,'zweit'),name:'Neu',plan:P({3:neu})}],activePlan:id(10,'zweit'),plan:P({3:neu})});serv=PCs;i=G(I2);sync(i);E('iPhone hat einen neuen zweiten Plan, PC schrieb zuletzt',i);
// V30 ersetzt den Plan mit Wissen des neuen Stands
serv=C0;i=G(I);sync(i);const v=V(serv);v.u=now;v.plan=P({5:[it(id(0,'vneu1')),it(id(0,'vneu2'))]});serv=v;sync(i);E('V30 ersetzt den Plan ganz',i);
// V30 fügt nur hinzu
serv=C0;i=G(I);sync(i);const v2=V(serv);v2.u=now;v2.plan[1].push(it(id(0,'vplus')));serv=v2;sync(i);E('V30 fügt eine Übung an',i);
serv=kl(I2);i=G(I2);sync(i);const v3=kl(PCs);v3.u=now;serv=v3;sync(i);E('V30 kennt den aktiven Plan noch gar nicht',i);
// Lernplan am iPhone beendet nach dem Öffnen
serv=kl(I);i=G(I);i.cfg.cal=null;i.cfg.u=now;sync(i);E('Lernplan nach dem Update beendet',i);
return out}"""
SOLL=json.loads("""{"iPad neu, dann iPhone, dann iPad wieder": ["ccccc ddddd", "ccccc ddddd", "ccccc ddddd"], "PC hat zuletzt geschrieben, alter Plan": ["ccccc ddddd", "Größe 181", "Lernplan true", "Ziel 3", "Läufe 1"], "iPhone neu, V30 schreibt veralteten Stand": ["ccccc ddddd", "Größe 181", "Lernplan true", "Ziel 3", "Läufe 1"], "iPad ohne Netz geöffnet und eine Übung in den alten Plan getan": ["ccccc ddddd eigen", "Größe 181", "Lernplan true", "Ziel 3", "Läufe 0", "aktiv "], "iPhone hat einen neuen zweiten Plan, PC schrieb zuletzt": ["ccccc ddddd", "Größe 0", "Lernplan false", "Ziel 0", "Läufe 1", "aktiv zweit"], "V30 ersetzt den Plan ganz": ["vneu1 vneu2", "Größe 181", "Lernplan true", "Ziel 3", "Läufe 0", "aktiv "], "V30 fügt eine Übung an": ["ccccc ddddd vplus", "Größe 181", "Lernplan true", "Ziel 3", "Läufe 0", "aktiv "], "V30 kennt den aktiven Plan noch gar nicht": ["ccccc ddddd", "Größe 0", "Lernplan false", "Ziel 0", "Läufe 1", "aktiv zweit"], "Lernplan nach dem Update beendet": ["ccccc ddddd", "Größe 181", "Lernplan false", "Ziel 3", "Läufe 0", "aktiv "]}""")
def t_umstieg(b,W):
    A=neu(b,W,'A',uid=''); r=A.ev(UMSTIEG)
    for k in SOLL: ok('Update: '+k,r.get(k)==SOLL[k],(r.get(k),'soll',SOLL[k]))
    r=A.ev("""()=>{const T=__t,kl=o=>JSON.parse(JSON.stringify(o)),c=T.normCfg({u:1000}),b=T.merkB(T.flach(c,c),1000),x=kl(c),y=kl(c);x.set.tage={p:{neu:'n:pu:5'},t:{'2026-12':{'20':'neu'}}};x.u=2000;y.set.tage={p:{alt:'a:pu:3'},t:{'2026-12':{'20':'alt'}}};y.u=3000;const t=T.cfgMerge(y,x,b).cfg.set.tage.t['2026-12']['20'];
      T.S.cfg.myFood=[{n:'Mein Brot',k:1}];T.S.cfg.fr=[{uid:'f1',name:'F'}];T.S.cfg.supp=[{id:'eig',name:'Eigenes'}];const z=T.cfgEin({u:5,ex:[],plan:{}});return[t,z.myFood.length+z.fr.length+z.supp.length]}""")
    ok('Vergangener Tag: Ein Gerät mit altem Plan schreibt ihn nicht um',r[0]=='neu',r); ok('Sicherung laden: eigene Lebensmittel, Supplemente und Freunde bleiben',r[1]==3,r); A.zu()
ZURUECK="""()=>{const T=__t,kl=o=>JSON.parse(JSON.stringify(o)),t=T.today(),L=(id,d)=>({id,d,km:5,s:900,t:1,g:1}),C=(u,runs,weg)=>Object.assign(T.normCfg({u,runs}),{weg:weg||[]}),B=c=>T.merkB(T.flach(c,c),c.u);
// Gerät hat Stand 5000 mit seinem Lauf geschrieben, Version 30 hat ihn mit Stand 3000 blind überschrieben, ein drittes Gerät hat daraus 3001 gemacht
const g=C(5000,[L('a',t),L('meiner',t)]),r=T.cfgMerge(g,C(3001,[L('a',t),L('v30',t)]),B(g)),gleich=T.cfgMerge(g,C(3001,[L('a',t),L('meiner',t)]),B(g));
// Uhr zwei Jahre nach, in der Wolke stehen schon 1200 Vermerke
const jetzt=Date.now(),W=Array.from({length:1200},(_,i)=>'food/'+t+'/x'+i+' '+T.addDays(t,-9).replace(/-/g,'')),s=C(jetzt,[L('a',t),L('b',t)],W),l=C(jetzt,[L('a',t)],W),D0=Date;window.Date=class extends D0{constructor(...a){if(a.length)super(...a);else super(jetzt-63e9)}static now(){return jetzt-63e9}};let q;try{q=T.cfgMerge(l,s,B(s))}finally{window.Date=D0}
return{ids:r.cfg.runs.map(x=>x.id).sort().join(' '),u:r.cfg.u,push:r.push,gleich:[gleich.push,gleich.cfg.u],weg:q.cfg.weg.some(z=>z.startsWith('runs/b '))}}"""
def t_zurueck(b,W):
    A=neu(b,W,'A',uid=''); r=A.ev(ZURUECK); ok('Version 30 hat die Uhrzeit in der Wolke zurückgedreht: Der nächste Stand ist wieder für alle neuer',r['ids']=='a meiner v30' and r['push'] and r['u']==5001 and r['gleich']==[True,5001],r); ok('Uhr zwei Jahre nach: Der Löschvermerk bleibt trotzdem',r['weg'],r); A.zu()
    # Derselbe Fall mit der echten App: Handy schreibt, geht zu, Version 30 überschreibt blind mit älterer Uhrzeit, der Rechner flickt. Beim Öffnen muss das Handy das merken, ohne dass jemand tippt.
    W.leer(); W.lege('u1','cfg',dict(LEER,runs=[{'id':'alt','d':HEUTE,'km':3,'s':900}])); P=neu(b,W,'P'); H=neu(b,W,'H'); P.weg(); H.ev(LAUF,'handy'); H.ruhe(); H.weg(); u=W.lies('u1','cfg')['u']
    v=dict(LEER,u=u-900000,runs=[{'id':'alt','d':HEUTE,'km':3,'s':900},{'id':'v30','d':HEUTE,'km':4,'s':900}]); W.lege('u1','cfg',v); P.bereit(); P.ruhe(); P.weg(); x=W.lies('u1','cfg'); H.bereit(); H.pg.wait_for_timeout(1800); H.ruhe()
    ok('... mit der App: Das Handy holt es nach, sobald es aufgeht',x['u']<u and 'weg' in x and ids(W.lies('u1','cfg'))==['alt','handy','v30']==ids(H.cfg()),(x['u']-u,ids(W.lies('u1','cfg')),ids(H.cfg()))); H.zu(); P.zu()
def t_wasser(b,W):
    # Der eigene Stand kommt vom Server zurück, bevor das Schreiben bestätigt ist, und genau dann wird noch einmal getippt
    W.lege('u1','cfg',dict(LEER,water={HEUTE:250})); A=neu(b,W,'A'); DAZU="()=>{const t=__t.today();__t.S.cfg.water[t]=(__t.S.cfg.water[t]||0)+250;__t.touchCfg()}"
    A.ev("dazu=>{const o=__db.runTransaction.bind(__db);__db.runTransaction=async f=>{const r=await o(f);if(!window.__zwei){window.__zwei=1;eval('('+dazu+')')()}await new Promise(q=>setTimeout(q,700));return r}}",DAZU); A.ev(DAZU); A.pg.wait_for_timeout(2600); A.ruhe()
    ok('Zweimal schnell Wasser eingetragen: zählt genau zweimal',A.cfg()['water'][HEUTE]==750==W.lies('u1','cfg')['water'][HEUTE],A.cfg()['water']); A.zu()
def t_voll(b,W):
    W.lege('u1','cfg',LEER); A=neu(b,W,'A'); A.ev(LAUF,'v1'); A.pg.wait_for_timeout(400); g=lambda:A.ev("()=>JSON.parse(localStorage.getItem(__t.LS())).cfg.runs.map(r=>r.id)")
    A.ev("""()=>{const L=__t.LS();localStorage.setItem(L+':pre','x'.repeat(3e5));localStorage.setItem(L+':snap','y'.repeat(3e5));const o=Storage.prototype.setItem;window.__grenze=2e5;Storage.prototype.setItem=function(k,v){let n=0;for(const q of Object.keys(this))if(q!==k)n+=this[q].length;if(n+String(v).length>__grenze)throw new DOMException('voll','QuotaExceededError');return o.call(this,k,v)}}""")
    A.ev(LAUF,'v2'); A.pg.wait_for_timeout(500); ok('Speicher voll: Die Rückfall-Kopien machen Platz, der neue Stand ist gesichert',g()==['v1','v2'],g())
    A.ev("()=>{__grenze=100}"); A.ev(LAUF,'v3'); A.pg.wait_for_timeout(500); m=A.ev("()=>document.querySelector('#toast').innerText"); A.ruhe(); ok('... geht gar nichts mehr: Der alte Stand bleibt ganz, es gibt eine Meldung, das Konto hat alles',g()==['v1','v2'] and 'voll' in m and ids(W.lies('u1','cfg'))==['v1','v2','v3'],(g(),m,ids(W.lies('u1','cfg')))); A.zu()
GRENZE="""{const o=Storage.prototype.setItem;Storage.prototype.setItem=function(k,v){const g=+(this.getItem('__grenze')||0);if(g){let n=0;for(const q of Object.keys(this))if(q!==k)n+=q.length+this[q].length;if(n+k.length+String(v).length>g)throw new DOMException('voll','QuotaExceededError')}return o.call(this,k,v)}}"""
VIEL="""([n,je])=>{const T=__t,S=T.S;for(let i=0;i<n;i++){const d=T.addDays(T.today(),-i),k=d.slice(0,7),M=S.m[k]=S.m[k]||{u:1,e:[],del:[]};for(let j=0;j<je;j++)M.e.push({id:'s'+i+'x'+j+'abcdefgh',d,x:'pu',v:12,t:Date.now()-i*864e5+j,p:'mxmkc2sxabc'})}for(const k in S.m)T.touchM(k)}"""
def t_platz(b,W):
    # Safari auf dem iPhone: 5 MB, zwei Byte je Zeichen, also etwa 2,6 Millionen Zeichen. Hier kleiner, damit es schnell geht.
    G=Geraet(b,W,'Gast',uid=''); G.ctx.add_init_script(GRENZE); G.los(); G.ev(VIEL,[300,5]); G.pg.wait_for_timeout(500); G.weg(); n=G.ev("()=>localStorage['heimtraining-v1'].length"); G.ev("n=>{localStorage.setItem('heimtraining-v1:snap',JSON.stringify([{d:'2020-01-01',n:1,data:'x'.repeat(n*2)}]));localStorage.setItem('__grenze',String(n*4.4|0));localStorage.setItem('__u','u5');localStorage.removeItem('heimtraining-v1:guest')}",n)
    G.bereit(); G.ruhe(); m=sum(len(d['e']) for k,(d,v) in W.d.items() if '/u5/' in k and '/m-' in k); ok('Konto angelegt, der Speicher ist fast voll: Alles aus der Zeit ohne Konto kommt mit',m==1500==G.ev(SAETZE),(n,m,G.ev(SAETZE)))
    G.weg(); [G.ev("()=>{for(const k of Object.keys(localStorage))if(/^heimtraining/.test(k)&&k!=='heimtraining-v1')localStorage.removeItem(k)}"),G.ev("n=>{localStorage.setItem('__grenze',String(n*1.4|0));localStorage.setItem('__u','u6')}",n)]; G.bereit(); G.ruhe(); m=sum(len(d['e']) for k,(d,v) in W.d.items() if '/u6/' in k and '/m-' in k); ok('... auch wenn gar keine zweite Kopie hineinpasst',m==1500,(m,G.ev(SAETZE))); G.zu()
    # Mit Konto passt der Stand selbst nicht mehr hinein, mitten im Training und dann ohne Netz
    W.lege('u1','cfg',LEER); A=Geraet(b,W,'A'); A.ctx.add_init_script(GRENZE); A.bereit(); A.ruhe(); A.ev(VIEL,[400,5]); A.ruhe(); A.pg.wait_for_timeout(400); A.ev("()=>localStorage.setItem('__grenze',String(localStorage[__t.LS()].length))"); SATZ="v=>__t.addEntry(__t.today(),'pu',v)"
    A.ev(SATZ,77); A.pg.wait_for_timeout(300); A.netz(False); A.ev(SATZ,78); A.ev(LAUF,'weg1'); A.pg.wait_for_timeout(500); t=A.ev("()=>document.querySelector('#toast').innerText"); A.weg(); A.los(); H="()=>Object.values(__t.S.m).flatMap(m=>m.e).map(e=>e.v).filter(v=>v>70).sort().join(' ')"
    ok('Speicher voll mitten im Training, dann ohne Netz geschlossen: Die neuen Sätze sind noch da',A.ev(H)=='77 78' and ids(A.cfg())==['weg1'] and 'voll' not in t,(A.ev(H),ids(A.cfg()),t,A.ev(SAETZE)))
    x=A.ev("()=>{__t.A.export();__t.A.wipeAsk();return document.querySelector('#toast').innerText+'|'+document.querySelector('#sheet').innerText}"); ok('... ohne die alten Monate gibt es keine halbe Sicherung',A.ev(SAETZE)<2003 and 'Ältere Monate' in x and 'gelöscht' not in x,x)
    A.netz(True); A.ruhe(); A.bis("()=>Object.values(__t.S.m).reduce((a,m)=>a+m.e.length,0)>=2003"); A.ruhe(); m=sum(len(d['e']) for k,(d,v) in W.d.items() if '/u1/' in k and '/m-' in k); ok('... wieder im Netz sind alle Monate zurück, im Konto fehlt nichts',m==A.ev(SAETZE)==2003,(m,A.ev(SAETZE))); F=A.ev('__fehler'); ok('... ohne Fehler im Programm',not F,F); A.zu()
def t_grenze(b,W):
    W.lege('u1','cfg',LEER); A=neu(b,W,'A'); B=neu(b,W,'B'); B.weg(); FUELL="n=>{const c=__t.S.cfg,t=__t.today();c.food={};for(let i=0;i<100;i++)c.food[__t.addDays(t,-i)]=Array.from({length:n},(_,j)=>({id:'f'+i+'x'+j+'abcdefg',t:j,m:j%4,n:'Vollkornbrot mit Käse und Gurke',g:95,k:215,p:7,c:39,f:1.5,s:'lib'}));__t.touchCfg()}"
    A.ev(FUELL,80); g=A.ruhe(); n=len(json.dumps(W.lies('u1','cfg'),ensure_ascii=False,separators=(',',':')).encode()); A.ev(FUELL,95); A.ev(LAUF,'gross1'); A.bis("()=>document.querySelector('#synchinw')"); t=A.ev("()=>(document.querySelector('#synchinw')||{}).innerText||''"); A.weg(); A.bereit(); c=A.cfg()
    ok(f'Knapp unter 1 MiB ({n//1024} KiB) geht es noch, darüber sagt die App, was los ist',g and n>900000 and 'Platz dort ist voll' in t,(g,n,t)); ok('... nichts verloren: auf dem Gerät ist alles da, im Konto bleibt der letzte gute Stand, Sätze gehen weiter ins Konto',ids(c)==['gross1'] and sum(map(len,c['food'].values()))==9500 and not ids(W.lies('u1','cfg')) and W.lies('u1','m-'+HEUTE[:7]) is not None,(ids(c),sum(map(len,c['food'].values()))))
    A.ev(FUELL,20); A.pg.wait_for_timeout(1500); A.ev("()=>__t.A.syncNeu()"); g=A.ruhe(); B.bereit(); B.ruhe(); ok('... wieder kleiner: Alles kommt von selbst an',g and ids(W.lies('u1','cfg'))==['gross1']==ids(B.cfg()),(g,ids(B.cfg()))); A.zu(); B.zu()
def t_tabs(b,W):
    def zwei(G): p=G.ctx.new_page(); p.goto(SITE); p.wait_for_function("()=>window.__t&&window.__db"); return p
    G=neu(b,W,'Gast',uid=''); t=zwei(G); G.pg.wait_for_timeout(600); G.ev(LAUF,'eins'); G.pg.wait_for_timeout(500); t.evaluate(LAUF,'zwei2'); t.wait_for_timeout(500); G.ev(LAUF,'drei33'); G.pg.wait_for_timeout(500); t.close(); G.weg(); G.los(); ok('Zwei Tabs ohne Konto: Einträge aus beiden bleiben',ids(G.cfg())==['drei33','eins','zwei2'] and G.ev(SAETZE)==3,(ids(G.cfg()),G.ev(SAETZE))); G.zu()
    W.lege('u1','cfg',dict(LEER,runs=[{'id':'alt','d':HEUTE,'km':3,'s':900}])); A=neu(b,W,'A'); t=zwei(A); t.wait_for_function("()=>__t.sync()==='ok'"); t.wait_for_timeout(1500); A.netz(False); A.ev(LAUF,'eins'); A.pg.wait_for_timeout(400); t.evaluate(LAUF,'zwei2'); t.evaluate("()=>{__t.S.cfg.runs=__t.S.cfg.runs.filter(r=>r.id!=='alt');__t.touchCfg()}"); t.wait_for_timeout(700)
    A.weg(); t.goto('about:blank'); t.close(); A.netz(True); A.bereit(); A.ruhe(); ok('Zwei Tabs mit Konto ohne Netz, beide zu: alles da, Gelöschtes weg',ids(A.cfg())==['eins','zwei2']==ids(W.lies('u1','cfg')) and A.ev(SAETZE)==2,(ids(A.cfg()),ids(W.lies('u1','cfg')),A.ev(SAETZE)))
    t=zwei(A); t.wait_for_timeout(800); A.ev(LAUF,'x1'); t.evaluate(LAUF,'x22'); A.ruhe(); t.wait_for_timeout(2000); n=W.n; t.wait_for_timeout(1500); ok('... und online schreiben sie nicht im Kreis',ids(A.cfg())==['eins','x1','x22','zwei2']==ids(t.evaluate('()=>__t.S.cfg')) and W.n==n and not A.ev('__fehler'),(ids(A.cfg()),W.n-n,A.ev('__fehler'))); t.close(); A.zu()
ALLES=r"""([N,start,schritte])=>{const T=__t,kl=o=>JSON.parse(JSON.stringify(o)),t0=T.today(),aus=[],tg=n=>T.addDays(t0,-n),jetzt=Date.now();
for(let nr=start;nr<start+N;nr++){let z=nr*7919+17;const R=n=>{z=(z*1103515245+12345)%2147483648;return Math.floor(z/65536)%n},W=L=>L[R(L.length)];let uhr=jetzt-1e9,n=0;const art=nr%6; /* 0 = drei neue Geräte, 1 = drei Geräte kommen mit eigenem Stand aus Version 30, 2 = Uhren gehen etwas falsch, 3 = eines bleibt Version 30, 4 = eine Uhr geht einen Tag vor, eine zwei Jahre nach, 5 = beides */
const V=art===3||art===5?2:-1,U=art===2?[0,9e8,-9e8]:art>3?[[0,864e5,-63e9],[864e5,-63e9,0],[-63e9,0,864e5]][(nr/6|0)%3]:[0,0,0],D0=window.Date,als=(i,f)=>{const q=uhr+U[i];window.Date=class extends D0{constructor(...a){if(a.length)super(...a);else super(q)}static now(){return q}};try{return f()}finally{window.Date=D0}};
/* Version 30: nimmt den neueren Stand ganz, schreibt blind und kennt weder Löschvermerke noch Strecken */
const v30=c=>{c=T.normCfg(kl(c));for(const k of['weg','ok','ki'])delete c[k];c.runs.forEach(r=>{delete r.rt;delete r.hm;delete r.sp});return c};
let vs=0;const unklar={},id=()=>(uhr+vs+(++n)).toString(36)+'q'+n.toString(36),neu=c=>({cfg:c,b:null}),leer=()=>({0:[],1:[],2:[],3:[],4:[],5:[],6:[]});let serv=null;const soll=new Set(),weg=new Set(),planWeg=new Set(),prot=[];
const pl=c=>{if(!c.plans.length){c.plans=[{id:'p1',name:'Normal',plan:c.plan}];c.activePlan='p1'}const a=c.plans.find(p=>p.id===c.activePlan)||c.plans[0];a.plan=c.plan;return a},akt=c=>c.plans.length?(c.plans.find(p=>p.id===c.activePlan)||c.plans[0]).id:'p1';
const LISTE={run:c=>{const k=id();c.runs.push({id:k,d:tg(R(300)),km:5,s:900,t:n,g:1,sp:[300]});return'runs/'+k},food:c=>{const k=id(),d=tg(R(90));(c.food[d]=c.food[d]||[]).push({id:k,t:n,n:'x',g:1});return'food/'+d+'/'+k},supp:c=>{const k=id();c.supp.push({id:k,name:k});return'supp/'+k},ex:c=>{const k=id();c.ex.push({id:k,name:k,type:'reps',goal:0});return'ex/'+k},
item:c=>{const k=id(),d=R(7);c.plan[d].push({id:k,x:'pu',sets:3,target:R(30)});return'pl/'+akt(c)+'/'+d+'/'+k},gew:c=>{const d=tg(100+(++n));c.weight.push({d,kg:60+R(9)});return'weight/'+d},test:c=>{const d=tg(100+(++n));c.tests.push({d,x:'pu',v:n});return'tests/'+d+'|pu'},umzug:c=>{const d=tg(-20+(++n));c.moves.push({from:d,to:T.addDays(d,1),a:1});if(R(2))c.moves=c.moves.concat();return'moves/'+d},
adj:c=>{const d=tg(++n);c.adj[d]={m:10,e:1,no:[]};return'adj/'+d},tag:c=>{const d=tg(1+(++n));const f=c.set.tage=c.set.tage||{p:{},t:{}},h='h'+R(9);f.p[h]='x:pu:'+h;(f.t[d.slice(0,7)]=f.t[d.slice(0,7)]||{})[d.slice(8)]=h;return'tag/'+d},essen:c=>{const k='brot'+(++n);if(c.myFood.length<150)c.myFood.push({n:k,k:1});else return'';return'myFood/n'+k},mass:c=>{const d=tg(++n);c.meas[d]={waist:80};return'meas/'+d+'/waist'},
chk:c=>{const d=tg(R(90)),q='k'+(++n);(c.chk[d]=c.chk[d]||{})[q]=1;return'chk/'+d+'/'+q},slog:c=>{const d=tg(R(90)),q='s'+(++n);(c.suppLog[d]=c.suppLog[d]||{})[q]={c:1};return'suppLog/'+d+'/'+q},fr:c=>{const k=id();c.fr.push({uid:k,name:k});return'fr/'+k},seen:c=>{const k='b'+(++n);c.seenB.push(k);return'seenB/'+k},ch:c=>{const k='c'+(++n);(c.ch['2026-12']=c.ch['2026-12']||[]).push(k);return'ch/2026-12/'+k},
plan:c=>{pl(c);const k=id(),p={id:k,name:k,plan:leer()};c.plans.push(p);c.activePlan=k;c.plan=p.plan;return'plans/'+k}};
const WERT=[c=>{pl(c);const p=W(c.plans);c.activePlan=p.id;c.plan=p.plan},c=>{c.set[W(['theme','rest','accent'])]=++n},c=>{c.prof={age:20+R(9),h:150+R(50),sex:'m',hs:c.prof.hs}},c=>{c.goal={d:R(5),km:R(30),hit:'',since:''}},c=>{c.prog=R(3)?{id:id(),k:'a',x:'pu',start:t0,mon:t0,days:[0,2],m:1,g:2}:null},c=>{c.cal=R(4)?{from:t0,goals:['hs'],days:[0,3],dur:30,mode:'solo',bar:1,lv:{hs:[[tg(R(20)),1]]},pain:{},fertig:{},up:[],off:0}:null},c=>{c.water[tg(R(9))]=250*(1+R(9))},c=>{c.eq=['stuhl','band','stange'].filter(()=>R(2))},c=>{for(let d=0;d<7;d++)if(c.plan[d].length>1)c.plan[d].reverse()},c=>{c.nut={goal:'z'+R(4)}},c=>{c.moves.reverse()}];
const hol=g=>als(G.indexOf(g),()=>hol0(g)),hol0=g=>{if(!serv)return;const s=kl(serv);if(G.indexOf(g)===V){if(!g.sch&&(s.u||0)>(g.cfg.u||0))g.cfg=v30(s);return}if(g.b&&!g.b.neu&&Array.isArray(s.weg)&&s.u<g.b.u){g.sch=1;return}const r=T.cfgMerge(g.cfg,s,g.b);g.b=T.merkB(T.flach(s,s),s.u);if(r.ch)g.cfg=r.cfg;else{g.cfg.u=Math.max(g.cfg.u||0,r.cfg.u);g.cfg.weg=r.cfg.weg}g.an=1;g.sch=g.sch||r.push};
const send=g=>als(G.indexOf(g),()=>send0(g)),send0=g=>{if(G.indexOf(g)===V){serv=kl(v30(g.cfg));g.sch=0;return}if(!g.an&&serv)return;const bruch=serv&&los&&R(5)===0?1+R(2):0;if(bruch===1)return;if(bruch){const r=T.cfgMerge(g.cfg,kl(serv),g.b);if(r.push){serv=kl(r.cfg);const l=T.flach(g.cfg,g.cfg);for(const p of l.m.keys())if(!(p in g.b.h))unklar[p]=G.indexOf(g);T.vorm(g.b,l)}prot.push('abbruch');return}/* Schreiben abgebrochen: gar nicht angekommen, oder angekommen und die Antwort fehlt */if(!serv){serv=kl(T.normCfg(g.cfg));g.b=T.merkB(T.flach(serv,serv),serv.u);g.an=1;g.sch=0;return}const r=T.cfgMerge(g.cfg,kl(serv),g.b);if(r.push){serv=kl(r.cfg);g.n=(g.n||0)+1}g.cfg=T.normCfg(kl(r.cfg));g.b=T.merkB(T.flach(serv,serv),serv.u);g.sch=0};
let los=0;const tu=(g,i)=>als(i,()=>{vs=U[i];if(i===V&&!g.sch)hol0(g);const c=g.cfg;uhr+=1e3+R(1e5);const v=i===V?R(6):R(10);let k='';if(v<6){const q=W(Object.keys(LISTE));k=LISTE[q](c);if(k)soll.add(k)}else if(v<8){const f=[...T.flach(c,c).m.keys()].filter(p=>soll.has(p)&&!p.startsWith('seenB')&&!p.startsWith('ch/')&&!p.startsWith('tag/')&&!(p.startsWith('plans/')&&c.plans.length<2));if(f.length){const p=W(f),m=T.flach(c,c).m;if(p.startsWith('plans/')){const q=p.slice(6);planWeg.add(q);pl(c);c.plans=c.plans.filter(x=>x.id!==q);if(c.activePlan===q){c.activePlan=c.plans[0].id;c.plan=c.plans[0].plan}}else{m.delete(p);const u=c.u,w=c.weg;g.cfg=T.normCfg(T.falte(m));g.cfg.weg=w}soll.delete(p);if(!(p in unklar)||unklar[p]===i)weg.add(p);/* Gerät 1 weiß nicht, ob sein Eintrag ankam, Gerät 2 löscht ihn: dann darf er zurückkommen */k='-'+p}}else{const q=R(WERT.length);WERT[q](c);k='w'+q}g.cfg.u=uhr+U[i];g.sch=1;prot.push(i+':'+k)});
const G=[0,1,2].map(()=>neu(T.normCfg({})));
if(art===1){for(let i=0;i<8;i++)tu(G[0],0);const u=G[0].cfg.u;serv=kl(G[0].cfg);['weg','ok','ki'].forEach(k=>delete serv[k]);G[1].cfg=T.normCfg(kl(serv));G[2].cfg=T.normCfg(kl(serv));const s0=new Set(soll);weg.clear();G.forEach((g,i)=>{for(let q=0;q<8;q++){uhr+=1e4;const k=LISTE[W(Object.keys(LISTE).filter(x=>x!=='item'&&x!=='plan'))](g.cfg);if(k)soll.add(k)}if(R(3))g.cfg.u=uhr;if(i&&R(2))g.cfg.u=u});for(const p of [...soll])if(/^pl(ans)?\//.test(p))soll.delete(p)}
G.forEach(g=>{g.b=Object.assign(T.merkB(T.flach(g.cfg,g.cfg)),{neu:1,u0:art===1?g.cfg.u:0});if(art===1){g.cfg=T.normCfg(kl(g.cfg))}});if(art===1)G.forEach(hol);
los=1;for(let s=0;s<schritte;s++){const i=R(3),g=G[i],a=R(5);if(a===0)hol(g);else if(a===1){if(g.sch){if(R(2))hol(g);send(g)}}else tu(g,i)}
los=0;for(let q=0;q<3;q++)for(const g of G){hol(g);if(g.sch)send(g)}G.forEach(hol);G.forEach(hol);const f=[],M=G.filter((g,i)=>i!==V).map(g=>T.flach(g.cfg,g.cfg).m);const ms=T.flach(serv,serv).m;
for(const m of M){for(const[k,v]of m)if(ms.get(k)!==v){f.push('ungleich '+k+' '+String(v).slice(0,80)+' <> '+String(ms.get(k)).slice(0,80));break}for(const k of ms.keys())if(!m.has(k)){f.push('hier fehlt '+k);break}const x=[...soll].filter(k=>!m.has(k)&&!(k.startsWith('pl/')&&(V>=0||planWeg.has(k.split('/')[1]))));/* mit Version 30 kommt ein ganz ersetzter Plan von einer Seite, und Gelöschtes kann sie zurückbringen: siehe TECHNIK.md */if(x.length)f.push('verloren '+x.slice(0,3));const y=V>=0?[]:[...weg].filter(k=>m.has(k));if(y.length)f.push('wieder da '+y.slice(0,3))}
G.forEach((g,i)=>als(i,()=>{if(i===V){const m=T.flach(g.cfg,g.cfg).m,x=[...soll].filter(k=>!m.has(k)&&!k.startsWith('tag/')&&!k.startsWith('pl/'));if(x.length)f.push('fehlt auf Version 30 '+x.slice(0,3));return}if(T.cfgMerge(g.cfg,kl(serv),g.b).push)f.push('keine Ruhe')}));if(f.length)aus.push([nr,'art '+art,[...new Set(f)].slice(0,4),prot.slice(-9).join(' ')])}return [aus.length,aus.slice(0,6)]}"""
def t_alles(b,W):
    n=int(os.environ.get('HT_N') or 300); A=neu(b,W,'A',uid=''); r=A.ev(ALLES,[n,int(os.environ.get('HT_SEED') or 1)*1000,70]); ok(f'{n} Zufallsgeschichten über alle Felder (drei Geräte, auch mit Stand aus Version 30, einer laufenden Version 30, falschen Uhren und abgebrochenem Schreiben)',not r[0],r); A.zu()
with sync_playwright() as p:
    b=p.chromium.launch(args=["--use-angle=swiftshader","--enable-unsafe-swiftshader","--proxy-server=direct://","--disable-features=LocalNetworkAccessChecks,BlockInsecurePrivateNetworkRequests","--disable-web-security"]); W=Wolke()
    for n in sys.argv[1:] or [k[2:] for k in list(globals()) if k.startswith('t_')]:
        W.leer()
        try: globals()['t_'+n](b,W)
        except Exception as e: ok(n+' läuft durch',False,repr(e))
    b.close()
print('Dauer',round(time.time()-T0),'s'); sys.exit(1 if f else 0)
