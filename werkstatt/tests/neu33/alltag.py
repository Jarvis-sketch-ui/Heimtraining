# v33, Gegenprüfung Alltag: Skill-Plan ändern, während ein Skill-Training verschoben ist, Ruhetag ohne normalen Plan, der ausgeblendete Plan bleibt, Suppen-Namen
import os,sys; T=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); sys.path[:0]=[T,os.path.join(T,'sim')]
from basis import *
schlecht=0
def ok(was,gut,mehr=''):
    global schlecht
    if gut: print('ok    ',was)
    else: schlecht+=1; print('FEHLER',was,str(mehr)[:420])
def it(i,x,s=2,t=10): return {'id':i,'x':x,'sets':s,'target':t}
PLAN={'0':[it('p0','bu')],'1':[it('p1','su')],'2':[it('p2','bu')],'3':[it('p3','su')],'4':[it('p4','bu')],'5':[],'6':[]}; MO='2026-11-02'
def start(p,plan=PLAN,**k):
    c={'u':5,'ex':[{'id':'bu','name':'Burpees','type':'reps','goal':0},{'id':'su','name':'Sit-ups','type':'reps','goal':0}],'plan':plan,'b2':1,'prof':{'age':20,'h':180,'sex':'m','hs':[]},'weight':[{'d':MO,'kg':75}],'set':{'theme':'dark','accent':'blue','rest':0,'start':int(D.datetime.fromisoformat(MO+'T00:00').timestamp()*1000)},
       'cal':{'from':MO,'goals':['kr'],'days':[0,2,4],'dur':30,'mode':'solo','bar':1,'lv':{'kr':[[MO,1]]},'pain':{},'fertig':{},'up':[],'off':0}}
    return Nutzer(p,'a',MO,store={'test_users/u1/docs/cfg':c},**k)
namen=lambda n: n.ev("()=>[...document.querySelectorAll('#page .uebl .uebn b')].map(e=>e.innerText)")
with sync_playwright() as p:
    n=start(p); n.heute('2026-11-09'); n.pg.wait_for_timeout(500); n.k('#page [data-a=moveDo]',400)
    n.heute('2026-11-10'); n.pg.wait_for_timeout(500); v=namen(n); ok('Montags Skill-Training steht am Dienstag dabei',v[:1]==['Sit-ups'] and len(v)>2 and 'Burpees' not in v,v)
    n.tab('plan'); n.k('#page [data-a=tab][data-t=cal]',400); n.k('[data-a=calStart]',400); n.k('[data-a=csNext]',300); n.k('[data-a=csSet][data-k=dur][data-v="45"]',200); n.k('[data-a=csNext]',300); n.k('[data-a=csNein]',300); n.k('[data-a=csNext]',600)
    n.tab('today'); w=namen(n); ok('Skill-Plan geändert: das verschobene Skill-Training bleibt eins, der pausierte Montag taucht nicht auf',set(v)<=set(w) and 'Burpees' not in w,(v,w))
    n.tab('plan'); n.k('#page [data-a=planDay][data-d="2"]',300); n.auf('ueb'); n.k('#page [data-a=exNew]',400); n.pg.fill('#sheet input','Testübung'); n.k('#sheet [data-a=exSave]',400); n.pg.wait_for_timeout(1500)
    P=n.store()['test_users/u1/docs/cfg']['plan']; ok('neue Übung an einem pausierten Tag ändert den ausgeblendeten Plan nicht',[[q['x'] for q in P[str(i)]] for i in range(7)]==[['bu'],['su'],['bu'],['su'],['bu'],[],[]],P); ok('keine Fehler',not n.F,n.F[:3])
    n.ev("()=>{const b=document.createElement('button');b.dataset.a='tab';b.dataset.t='more';document.querySelector('#page').append(b);b.click();b.remove()}"); n.pg.wait_for_timeout(500)
    with n.pg.expect_download() as dl: n.k('[data-a=bkFile]',300)
    q=json.load(open(dl.value.path(),encoding='utf-8')); ok('Sicherung als Datei enthält auch den ausgeblendeten Plan',q.get('app')=='heimtraining' and q['cfg']['plan']['0'][0]['x']=='bu' and q['cfg']['cal']['mode']=='solo',list(q)); n.zu()
    n=start(p,{str(i):[] for i in range(7)}); n.heute('2026-11-03'); n.pg.wait_for_timeout(500); t=n.text('#page'); ok('nur Skills, kein normaler Plan: Ruhetag sagt, wann es weitergeht','Heute ist Ruhetag' in t and 'Nächstes Training: morgen' in t,t[:600]); n.pruef('Ruhetag'); ok('keine Fehler, nichts abgeschnitten',not n.F,n.F[:3]); n.zu()
    # 320 Pixel und Schrift 150 %: Name und Vorgabe liegen nicht übereinander
    n=start(p,w=320,h=640,csp=False); gr=lambda m: m[1]+'%gpx'%(float(m[2])*1.5)
    def h(r): x=r.fetch(); r.fulfill(response=x,body=re.sub(r'(font:\s*[^;"}]*?)([0-9.]+)px',gr,re.sub(r'(font-size:\s*(?:calc\()?)([0-9.]+)px',gr,x.text())))
    n.ctx.route(re.compile(r'/test/$'),h); n.heute('2026-11-06'); n.pg.wait_for_timeout(500); n.tab('plan'); n.k('#page [data-a=planDay][data-d="4"]',400)
    r=n.ev("()=>[...document.querySelectorAll('#page [data-a=calEx]')].map(b=>{const g=document.createRange();g.selectNodeContents(b.querySelector('b'));return [b.innerText.replace(/\\n/g,' '),b.querySelector('.num').getBoundingClientRect().left-Math.max(...[...g.getClientRects()].map(x=>x.right))]})"); ok('große Schrift auf 320 Pixel: Name und Vorgabe überlappen nicht',len(r)>2 and all(x[1]>=0 for x in r),r); n.zu()
    b=p.chromium.launch(); g=b.new_page(); g.goto('http://localhost:8767/int.html'); g.wait_for_function('window.__t&&__t.S')
    f=lambda L: dict(g.evaluate("L=>L.map(n=>[n,__t.isDrink({n,k:50,p:2,c:7,f:2})])",L))
    r=f(['Kartoffelsuppe mit Speckwürfeln','Suppe Nudel Huhn','Tomatencremesuppe','Suppen','Bouillon']); ok('Suppen, auch mit Würfeln darin',all(r.values()),r)
    r=f(['Suppen Gemüse','Suppen-Grün','Gemüse für Suppen','Bouillon-Kartoffeln','Brühe Würfel','Suppenwürfel','Bohneneintopf','Bratensoße','Chili con Carne']); ok('Zutaten, Eintopf und Soße nicht',not any(r.values()),r)
    r=g.evaluate("()=>{const S=__t.S,t=__t.today();S.cfg.food={};S.cfg.water={[t]:250};__t.fPush({n:'Kartoffelsuppe Dose',k:55,p:2,c:7,f:2,src:'off',b:'4001',ml:0,tr:0},400,1);__t.fPush({n:'Tomatensuppe',k:50,p:1.2,c:7,f:2},300,1,'photo');return [__t.wDay(t),__t.fDay(t).map(__t.trItem).join()]}"); ok('Barcode, Foto und + 250 ml: jede Suppe zählt einmal',r==[250+360+270,'360,270'],r); b.close()
    n=start(p); n.tab('food') if n.pg.url.endswith('/test/') else (n.heute('2026-11-03'),n.tab('food')); n.k('#page [data-a=fAdd]',400); n.pg.fill('#fq','1 Teller Tomatensuppe'); n.pg.wait_for_timeout(500); n.k('#sheet [data-a=fGib]',500); n.ev("()=>{const b=[...document.querySelectorAll('#sheet button,#sheetwrap button')].find(x=>x.innerText.trim()==='Fertig');b&&b.click()}"); n.pg.wait_for_timeout(600)
    n.k('#page [data-a=gZeig]',500); t=n.text('#page'); ok('Suppe ist ein Gericht mit Zutaten und zählt als Trinken','Gemüsebrühe' in t and '270 ml' in ' '.join(t.split()),t[:700]); n.zu()
    # Suche: kurze Wörter nicht falsch raten, Tippfehler gehen weiter
    b=p.chromium.launch(); g=b.new_page(); g.goto('http://localhost:8767/int.html'); g.wait_for_function('window.__t&&__t.S')
    r=g.evaluate("()=>['Bier','Bananne','Brto','Nudln'].map(q=>(__t.fSearch(q)[0]||{}).n||'')"); ok('„Bier“ schlägt keine Eier vor, Tippfehler gehen',not re.search('Ei',r[0]) and 'Banane' in r[1] and 'udel' in r[3],r)
    # Coach-Plan schlägt keine Tage vor, an denen der normale Plan pausiert
    n=start(p); n.heute('2026-11-03'); n.pg.wait_for_timeout(400); AUF="a=>{const b=document.createElement('button');Object.assign(b.dataset,a);document.querySelector('#page').append(b);b.click();b.remove()}"
    n.ev(AUF,{'a':'planAsk'}); n.pg.wait_for_timeout(500); r=n.ev("()=>[...document.querySelectorAll('#sheet [data-a=copyT][aria-pressed=true]')].map(b=>b.innerText)"); ok('Coach-Plan: freie Tage statt der Skill-Tage',r==['Di','Do','Sa'],r); n.k('#sheet [data-a=close]',400)
    # Jahresabo: die Ersparnis ist aus den Preisen gerechnet
    n.ev(AUF,{'a':'tab','t':'abo'}); n.pg.wait_for_timeout(600); r=n.ev("()=>{const b=document.querySelector('[data-a=aboYr][data-v=\"1\"]');return b?b.innerText:document.querySelector('#page').innerText.slice(0,200)}"); ok('Abo-Seite: zum Start alles kostenlos, kein Preis','Zum Start ist alles kostenlos' in r and '€' not in r,r); ok('keine Fehler bei den letzten Schritten',not n.F,n.F[:3])
print('alles in Ordnung' if not schlecht else f'{schlecht} Fehler'); sys.exit(1 if schlecht else 0)
