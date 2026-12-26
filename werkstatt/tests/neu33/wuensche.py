# v33, Wünsche vom 25.12.: „Krähe“ heißt Frogstand, Skill-Übungen stehen im Wochenplan statt des pausierten Plans, Suppen zählen als Trinken
import os,sys; T=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); sys.path[:0]=[T,os.path.join(T,'sim')]
from basis import *
HEUTE='2026-12-25'; schlecht=0   # ein Freitag
def ok(was,gut,mehr=''):
    global schlecht
    if gut: print('ok    ',was)
    else: schlecht+=1; print('FEHLER',was,str(mehr)[:420])
def it(i,x,s=3,t=10): return {'id':i,'x':x,'sets':s,'target':t}
EX=[{'id':'pu','name':'Liegestütze','type':'reps','goal':0},{'id':'kb','name':'Kniebeugen','type':'reps','goal':0},{'id':'su','name':'Sit-ups','type':'reps','goal':0},{'id':'bu','name':'Burpees','type':'reps','goal':0},
    {'id':'c_kr','name':'Krähe','type':'time','goal':0,'mu':{'schultern':1},'arch':True,'cal':1},{'id':'c_krz','name':'Krähe, Zehen am Boden','type':'time','goal':0,'mu':{'schultern':1},'arch':True,'cal':1},{'id':'eig','name':'Krähe','type':'time','goal':0}]
PLAN={'0':[it('p0','pu')],'1':[it('p1','kb')],'2':[it('p2','pu')],'3':[],'4':[it('p4','pu'),it('q4','bu')],'5':[],'6':[]}
SUPPE={'id':'f1','t':1,'m':1,'n':'Tomatensuppe','g':300,'k':50,'p':1.2,'c':7,'f':2,'s':'lib','b':'','w':0}
def cfg(mode='solo',von='2026-12-23',tage=(0,2,4)):
    return {'u':5,'ex':json.loads(json.dumps(EX)),'plan':json.loads(json.dumps(PLAN)),'b2':1,'prof':{'age':20,'h':180,'sex':'m','hs':[]},'weight':[{'d':'2026-12-01','kg':75}],'set':{'theme':'dark','accent':'blue','rest':60,'start':1700000000000},
            'cal':{'from':von,'goals':['kr','zug'],'days':list(tage),'dur':30,'mode':mode,'bar':1,'lv':{'kr':[['2026-12-01',1]],'zug':[['2026-12-01',0]]},'pain':{},'fertig':{},'up':[],'off':0},'food':{HEUTE:[dict(SUPPE)]}}
def start(p,c,**k):
    n=Nutzer(p,'w',HEUTE,store={'test_users/u1/docs/cfg':c,'test_users/u1/docs/m-2026-12':{'u':1,'e':[{'id':'e1','t':1000,'d':'2026-12-23','x':'c_kr','v':12,'p':'cal-kr'},{'id':'e2','t':1001,'d':'2026-12-22','x':'kb','v':10,'p':'p1'}],'del':[]}},**k); n.heute(HEUTE); n.pg.wait_for_timeout(500); return n
def daten(n): n.pg.wait_for_timeout(300); return n.ev("()=>JSON.parse(localStorage.getItem(Object.keys(localStorage).find(k=>/heimtraining.*v1/.test(k)&&(localStorage.getItem(k)||'').includes('\"cfg\"'))))")['cfg']
def tag(n,i): n.k(f'#page [data-a=planDay][data-d="{i}"]',350); return n.text('#page')
def bis(n,sel): t=n.text('#page'); return t
BILD=os.environ.get('BILD')
with sync_playwright() as p:
    n=start(p,cfg()); st=lambda: json.dumps(n.store()['test_users/u1/docs/cfg'],sort_keys=True)
    def neustart(): n.pg.reload(); n.pg.wait_for_timeout(3500); return st()
    a=neustart(); b=neustart(); ok('Umbenennung wird einmal gespeichert, danach ist Ruhe','Krähe, Zehen' not in a and a==b,(a[:300],b[:300]))   # der erste Start schreibt einmal den heutigen Stand fest
    n.tab('plan'); t=tag(n,4); o=t.split('ÜBUNGSBIBLIOTHEK')[0].split('Übungsbibliothek')[0]
    ok('Freitag: Skill-Übungen stehen im Wochenplan','Skill-Training' in o and 'Frogstand' in o,o)
    ok('Freitag: der normale Plan ist weg','Liegestütze' not in o and 'Burpees' not in o,o); ok('Freitag: Hinweis, dass er gespeichert bleibt','Er bleibt gespeichert' in o)
    ok('Freitag: kein Knopf, der in den versteckten Plan schreibt',not n.da('#page [data-a=pAdd]') and not n.da('#page [data-a=pCopy]') and not n.da('#page [data-a=pInc]'))
    ok('alte Karte oben ist weg','gehört dem Skill-Plan' not in t)
    ok('jede Skill-Übung hat einen Namen, auch wenn der Eintrag in der Liste fehlt','Gelöschte Übung' not in o and 'Klimmz' in o,o)
    if BILD: n.ev("()=>[...document.querySelectorAll('#page h2')].find(h=>h.textContent==='Freitag').scrollIntoView({block:'start'})"); n.pg.wait_for_timeout(400); n.pg.screenshot(path=BILD+'-frei.png')
    L=n.ev("()=>[...document.querySelectorAll('#page [data-a=calEx]')].map(b=>b.querySelector('b').textContent+' '+b.querySelector('.num').textContent)")
    n.k('#page [data-a=calEx]',350); ok('Antippen zeigt die Anleitung','So geht es' in n.text('#sheet'),n.text('#sheet')[:200]); n.k('#sheet [data-a=close]',350)
    n.k('#page [data-a=tab][data-t=cal]',400); s=n.text('#page'); ok('Knopf führt zum Skill-Plan','Nächstes Training' in s or 'NÄCHSTES TRAINING' in s,s[:200]); ok('Skills: Frogstand, nirgends Krähe','Frogstand' in s and 'Krähe' not in s)
    M=n.ev("()=>[...document.querySelectorAll('#page .list [data-a=calEx]')].map(b=>b.querySelector('b').textContent+' '+b.querySelector('.num').textContent)"); ok('gleiche Übungen wie unter Skills',L and L==M[:len(L)],(L,M))
    n.k('#page [data-a=tab][data-t=plan]',400); a=tag(n,0); ok('Montag (nächste Woche): auch Skill-Tag, obwohl der Plan erst am Mittwoch begann','Skill-Training' in a and 'Liegestütze' not in a.split('Übungsbibliothek')[0])
    a=tag(n,1).split('Übungsbibliothek')[0]; ok('Dienstag: normaler Plan wie immer','Kniebeugen' in a and 'Skill-Training' not in a and n.da('#page [data-a=pAdd]') and n.da('#page [data-a=pAuf]'),a[:200]); n.k('#page [data-a=pAuf]',300); ok('… Zeile antippen: Sätze und Wiederholungen lassen sich ändern',n.da('#page [data-a=pInc]')==4 and n.da('#page [data-a=pDel]')==1)
    a=tag(n,3).split('Übungsbibliothek')[0]; ok('Donnerstag: Ruhetag','Ruhetag' in a); ok('Punkte an den Tagen mit Training',n.ev("()=>[...document.querySelectorAll('#page [data-a=planDay]')].map(b=>b.querySelector('u')?1:0).join('')")=='1110100')
    # Bibliothek: Hinweis, wenn der gewählte Tag pausiert
    n.ev("()=>{const b=document.createElement('button');b.dataset.a='sugAdd';b.dataset.n='Klimmzüge';document.querySelector('#page').append(b);b.click();b.remove()}"); n.pg.wait_for_timeout(350)
    n.k('#sheet [data-a=copyT][data-d="1"]',250); x=n.text('#sheet'); n.k('#sheet [data-a=copyT][data-d="4"]',250); y=n.text('#sheet'); ok('Übung hinzufügen: Hinweis nur bei pausierten Tagen','pausiert' not in x and 'Am Freitag pausiert' in y,(x[-160:],y[-160:])); n.k('#sheet [data-a=close]',350)
    n.tab('today'); h=n.text('#page'); ok('Heute: gleiche Übungen, kein normaler Plan',all(z.rsplit(' ',1)[0].split('\u00a0')[0].rsplit(' ',1)[0] in h for z in L) and 'Burpees' not in h,h[:500])
    n.tab('coach'); n.k('[data-a=ctab][data-k=heute]',400); (n.da('#page [data-a=pTog][data-k=stg]') and n.k('#page [data-a=pTog][data-k=stg]',300)); c=n.text('#page'); ok('Coach steigert nur, was wirklich dran ist','Kniebeugen' in c and 'Burpees' not in c,c[:500])
    d=daten(n); ok('Plan ist vollständig gespeichert',[len(d['plan'][str(i)] if isinstance(d['plan'],dict) else d['plan'][i]) for i in range(7)]==[1,1,1,0,2,0,0],d['plan'])
    N={x['id']:x['name'] for x in d['ex']}; ok('gespeicherte Skill-Übungen heißen jetzt Frogstand, die eigene Übung bleibt',N['c_kr']=='Frogstand' and N['c_krz']=='Frogstand, Zehen am Boden' and N['eig']=='Krähe',N)
    # Suppen
    n.tab('food'); f=n.text('#page'); ok('schon eingetragene Suppe zählt','300 ml' in f and 'zählt 270 ml' in f and 'aus Tomatensuppe' in f,f[:700])
    n.k('#page [data-a=fAdd]',300); n.pg.fill('#fq','1 Dose Tomatensuppe'); n.pg.wait_for_timeout(350); n.k('#sheet [data-a=fGib]',350); n.k('#sheet [data-a=close]',350) if n.da('#sheet [data-a=close]') else None
    f=n.text('#page'); ok('1 Dose Suppe: 400 ml, zählt 360 ml','400 ml' in f and 'zählt 360 ml' in f,f[:900])
    n.k('#page [data-a=trinkAuf]',400); g=n.text('#sheet'); ok('Suppen stehen bei den Getränken','suppe' in g.lower(),g[:300]); n.k('#sheet [data-a=close]',350)
    ok('keine Fehler in der Seite',not n.F,n.F[:3]); n.pruef('Essen'); n.tab('plan'); tag(n,4); n.pruef('Plan'); ok('nichts abgeschnitten',not n.F,n.F[:3]); n.zu()
    # Läuft weiter: beides
    n=start(p,cfg('plus')); n.tab('plan'); o=tag(n,4).split('Übungsbibliothek')[0]; ok('„Läuft weiter“: normaler Plan und Skill-Training','Liegestütze' in o and 'Burpees' in o and 'Skill-Training' in o and 'pausiert' not in o and n.da('#page [data-a=pAdd]'),o)
    if BILD: n.ev("()=>[...document.querySelectorAll('#page .rec')].pop().scrollIntoView({block:'center'})"); n.pg.wait_for_timeout(400); n.pg.screenshot(path=BILD+'-plus.png')
    # Beenden: alles wieder da
    n.zu(); n=start(p,cfg()); n.tab('plan'); n.k('#page [data-a=tab][data-t=cal]',400); n.k('#page [data-a=calOffAsk]',350); n.k('#sheet .btn.danger, #sheet [data-a=calOff]',500); n.pg.wait_for_timeout(400)
    if n.da('#page [data-a=tab][data-t=plan]'): n.k('#page [data-a=tab][data-t=plan]',400)
    o=tag(n,4).split('Übungsbibliothek')[0]; ok('Skill-Plan beendet: normaler Plan ist zurück','Liegestütze' in o and 'Burpees' in o and 'Skill-Training' not in o,o[:400]); ok('keine Fehler',not n.F,n.F[:3]); n.zu()
    # klein und mit großer Schrift
    n=start(p,cfg(),w=320,h=568); n.tab('plan'); tag(n,4); n.pruef('Plan 320'); ok('320 Pixel: nichts abgeschnitten',not n.F,n.F[:3])
    if BILD: n.ev("()=>[...document.querySelectorAll('#page h2')].find(h=>h.textContent==='Freitag').scrollIntoView({block:'start'})"); n.pg.wait_for_timeout(400); n.pg.screenshot(path=BILD+'-320.png')
    n.zu()
    # Innere Funktionen
    b=p.chromium.launch(); c=b.new_context(bypass_csp=True); g=c.new_page(); E=[]; g.on('pageerror',lambda e:E.append(str(e)))
    html=open('int.html',encoding='utf-8').read(); assert html.count('window.__t = { ')==1; html=html.replace('window.__t = { ','window.__t = { calX, calKey, istSuppe, mengeG, planItems, belastet: typeof belastet === "function" ? belastet : 0, ')
    c.route('**/int.html',lambda r:r.fulfill(body=html,content_type='text/html; charset=utf-8')); g.goto('http://localhost:8767/int.html'); g.wait_for_function("window.__t&&__t.S"); g.wait_for_timeout(500)
    JA=['Gemüsesuppe','Hühnersuppe','Asia-Nudelsuppe','Pfannkuchensuppe','Fleischbrühe','Suppe','Kürbissüppchen','Bouillon','Tomato Soup','Ramen','Minestrone','Gulaschsuppe','Suppe mit Nudeln','Tom Kha Gai','Erdbeerkaltschale']
    NEIN=['Suppengrün','Suppenhuhn','Suppennudeln','Brühwürfel','Gemüsebrühe Pulver','Suppenpulver','Brühwurst','Linseneintopf','Suppengewürz']
    r=g.evaluate("L=>L.map(n=>__t.isDrink({n,k:45,p:2,c:6,f:1})?1:0)",JA); ok('Suppen erkannt',all(r),dict(zip(JA,r))); r=g.evaluate("L=>L.map(n=>__t.isDrink({n,k:45,p:2,c:6,f:1})?1:0)",NEIN); ok('Zutaten und Pulver nicht',not any(r),dict(zip(NEIN,r)))
    ok('trockene Nudelsuppe nicht, gescannte Suppe schon',g.evaluate("()=>[__t.isDrink({n:'Nudelsuppe Huhn',k:440,p:9,c:62,f:17}),__t.isDrink({n:'Tomatensuppe',k:45,p:1,c:7,f:1,tr:0})].join()")=='false,true')
    ok('Mengen: 1 Dose Suppe 400, 1 Dose Cola 330',g.evaluate("()=>[__t.mengeG({n:'Tomatensuppe',k:50,p:1,c:7,f:2},'Dose','',0),__t.mengeG({n:'Cola',k:42,p:0,c:10.6,f:0},'Dose','',0)].join()")=='400,330')
    ok('Bier und Sahne unverändert',g.evaluate("()=>[__t.isDrink({n:'Kaffeesahne',k:200}),__t.isDrink({n:'Kakaopulver',k:350}),__t.isDrink({n:'Apfelschorle',k:25}),__t.isDrink({n:'Wasser',k:0})].join()")=='false,false,true,true')
    ok('eigene Übung „krähe“ gehört weiter zum Skill',g.evaluate("()=>{const S=__t.S;S.cfg.ex=S.cfg.ex.filter(x=>!/^c_kr/.test(x.id)).concat([{id:'e9',name:'krähe',type:'time',goal:0}]);return [__t.calX('kr'),__t.calKey({id:'e9',name:'krähe'}),__t.calKey({id:'x',name:'Frogstand'})].join()}")=='e9,kr,kr')
    ok('Handgelenk schonen trifft Frogstand',g.evaluate("()=>__t.belastet('h',{name:'Frogstand'})")==True or g.evaluate("()=>typeof __t.belastet")!='function',g.evaluate("()=>__t.belastet&&__t.belastet('h',{name:'Frogstand'})"))
    k=g.evaluate("()=>{const S=__t.S,t=__t.today();S.cfg.plan={0:[{id:'a',x:S.cfg.ex[0].id,sets:3,target:10}],1:[{id:'b',x:S.cfg.ex[0].id,sets:4,target:12}],2:[],3:[],4:[],5:[],6:[]};S.cfg.cal={from:__t.addDays(t,-20),goals:['zug'],days:[0,2,4],dur:30,mode:'solo',bar:1,lv:{zug:[[__t.addDays(t,-20),0]]},pain:{},fertig:{},up:[],off:0};S.cfg.u=Date.now();__t.neu();return __t.aiContext()}")
    z=[l for l in k.split('\n') if l.startswith(('Mo:','Di:','Do:'))]; ok('Coach-Chat weiß, was wirklich dran ist',len(z)==3 and 'normaler Plan pausiert' in z[0] and 'pausiert' not in z[1] and '4x12' in z[1] and z[2]=='Do: Ruhetag',z)
    ok('keine Fehler innen',not E,E[:3]); b.close()
print('alles in Ordnung' if not schlecht else f'{schlecht} Fehler'); sys.exit(1 if schlecht else 0)
