# v35: Frage nach dem Satz (wie viele wären noch gegangen), alte Einträge, Coach beachtet Anfang und Ende des Trainings
import os
_q=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'training.py'),encoding='utf-8').read().split('with sync_playwright() as p:')[0]
exec(compile(_q,'training.py','exec')) # nur die Helfer, nicht die Tests
BILD=os.environ.get('BILD','')
def foto(n,name):
    if BILD: n.pg.wait_for_timeout(700); n.pg.screenshot(path=f'{BILD}/{name}.png')
def eintraege(n): return [e for m in daten(n)['m'].values() for e in m['e']]
def lauf(p):
    n=start(p,cfg(plan(p3=[it('a','pu',3,10),it('b','pl',2,30)],p0=[],**{})),[{'d':'2026-12-21','x':'pu','v':10,'p':'a','f':1},{'d':'2026-12-21','x':'pu','v':9,'p':'a','f':3}])
    n.k('[data-a=woStart]',900); ok(len(n.ev("()=>[...document.querySelectorAll('.skala button')].map(b=>b.innerText.trim())"))==5,'Fünf Punkte nach dem Satz'); foto(n,'r1')
    kl=n.ev("()=>[...document.querySelectorAll('.skala button')].map(b=>{const r=b.getBoundingClientRect();return Math.min(r.width,r.height)})"); ok(min(kl)>=44,'Punkte groß genug zum Tippen',kl)
    n.k('.skala [data-v="0"]',700); e=eintraege(n)[-1]; ok((e.get('r'),e.get('f'))==(0,3),'0 wird gespeichert und bleibt für ältere Versionen lesbar',e); ok('zwei weniger' in n.text('.rat'),'Rat früh im Training: weniger',n.text('.rat')); foto(n,'r2')
    n.k('[data-a=woGo]',500); n.k('.skala [data-v="4"]',700); e=eintraege(n)[-1]; ok((e['r'],e['f'])==(4,1),'4+ wird gespeichert',e); ok('2 dazu' in n.text('.rat'),'Rat: mehr',n.text('.rat'))
    n.k('[data-a=woGo]',500); n.k('.skala [data-v="2"]',500); n.k('[data-a=woGo]',500); n.k('[data-a=woTimer]',4600); n.k('[data-a=woEarly]',700); foto(n,'r3')
    ok(n.da('[data-a=woRate][data-v=""]'),'Haltezeit: ohne Angabe weiter geht'); n.k('[data-a=woRate][data-v=""]',500); e=eintraege(n)[-1]; ok('r' not in e and 'f' not in e,'Ohne Angabe bleibt leer',e)
    ok(not n.err if hasattr(n,'err') else True,'keine Fehler im Training'); n.pg.context.close()
def aendern(p):
    n=start(p,cfg(plan(p3=[it('a','pu',3,10)])),[{'d':HEUTE,'x':'pu','v':10,'p':'a','f':1},{'d':HEUTE,'x':'pu','v':9,'p':'a','f':3}])
    # ändern: alter Eintrag ohne neue Zahl behält seinen Wert
    knopf(n,'edit',id='e1'); n.pg.wait_for_timeout(500); foto(n,'r4'); n.k('[data-a=logSave]',500); e=[x for x in eintraege(n) if x['id']=='e1'][0]; ok(e.get('f')==3 and 'r' not in e,'Alter Eintrag bleibt, wie er war',e)
    knopf(n,'edit',id='e1'); n.pg.wait_for_timeout(500); n.k('[data-a=shEff][data-v="3"]',400); foto(n,'r5'); n.k('[data-a=logSave]',500); e=[x for x in eintraege(n) if x['id']=='e1'][0]; ok((e.get('r'),e.get('f'))==(3,2),'Neue Angabe wird übernommen',e)
    foto(n,'r6'); n.pg.context.close()
def coach(p):
    # gleiche Übung, gleiche Angabe: einmal am Anfang, einmal am Ende des Trainings
    P=plan(p0=[it('a','pu',3,10),it('b','kb',3,10),it('c','su',3,10)])
    br=p.chromium.launch(); g=br.new_page(); g.clock.set_fixed_time('2026-12-24T10:00:00'); g.goto('http://localhost:8767/int.html'); g.wait_for_function('window.__t&&__t.S&&__t.S.cfg'); ev=g.evaluate
    def tag(d,reihe,r): return [{'d':d,'x':x,'v':10,'p':q,'f':[3,3,2,2,1][r if x=='pu' else 2],'r':r if x=='pu' else 2,'t':1000+k} for k,(x,q) in enumerate(s for s in reihe for _ in range(3))]
    vorn=[('pu','a'),('kb','b'),('su','c')]; hint=[('kb','b'),('su','c'),('pu','a')]
    for r,name in ((0,'nichts mehr übrig'),(3,'noch 3')):
        S={}
        for wo,reihe in (('Anfang',vorn),('Ende',hint)):
            E=tag('2026-12-14',reihe,r)+tag('2026-12-21',reihe,r); g=ev("([P,E,X])=>{const t=__t;t.S={cfg:t.normCfg({plan:P,ex:X,set:{theme:'dark'}}),m:{'2026-12':{u:1,del:[],e:E.map((e,i)=>({id:'e'+i,...e}))}},hk:t.normHk()};t.neu();const g=t.coachGroups().find(g=>g.x==='pu'),a=t.analyze(g);return [a.state,a.text,t.capOf('pu')]}",[P,E,EX]); S[wo]=g; print('   ',name,wo,g)
        if r==0: ok(S['Anfang'][0]=='almost' and S['Ende'][0]=='ready','Schwer am Anfang: warten. Schwer am Ende: normal, darf steigern',S)
        ok(S['Ende'][2]>S['Anfang'][2],'Müde geschafft zählt als stärker',(S['Anfang'][2],S['Ende'][2]))
if __name__=='__main__':
    with sync_playwright() as p:
        for t in sys.argv[1:] or ['lauf','aendern','coach']: globals()[t](p)
    print('Fehler:',schlecht)
