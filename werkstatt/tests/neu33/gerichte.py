# Essen als Gerichte: bekannte Gerichte, aus einer Liste, selbst gebaut, gemerkt, geändert, zusammengefasst
import os,sys; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[os.path.join(H,'..'),os.path.join(H,'..','sim')]
import copy; from basis import *
BILD=sys.argv[1] if len(sys.argv)>1 else ''; SCHL=0
def ok(n,x,i=''):
    global SCHL; SCHL+=not x; print(('ok     ' if x else 'FEHLER ')+n,'' if x else str(i)[:500],flush=True)
D0=json.load(open('demo.json')); c=D0['cfg']; c['food']={}; c['water']={}; c['supp']=[]; c['suppLog']={}; c['prof']={'age':30,'h':175,'sex':'m'}; c['weight']=[{'d':'2026-12-20','kg':75}]
def st(**k): x=copy.deepcopy(c); x.update(k); return {'test_users/u1/docs/cfg':x,'test_subs/u1':{'tier':'pro','until':9e12,'test':True,'uid':'u1'}}
ALT=lambda i,n,g,k,m=1: {'id':i,'t':1,'m':m,'n':n,'g':g,'k':k,'p':2,'c':20,'f':1,'s':'lib','b':'','w':0}
with sync_playwright() as p:
    b=p.chromium.launch(args=["--proxy-server=direct://"]); pg=b.new_page(); E=[]; pg.on('pageerror',lambda e:E.append(str(e))); pg.goto('http://localhost:8767/int.html'); pg.evaluate("localStorage.clear();localStorage.setItem('ht-onb','1');localStorage.setItem('heimtraining-seen','999')"); pg.reload(); pg.wait_for_timeout(1200); ev=pg.evaluate
    r=ev("()=>{const F=[];for(const [n,q] of __t.GER){const Z=__t.zutL(q.o);if(Z.length<2)F.push(n+' zu wenig');for(const x of Z)if(!__t.DRIN.has(x.n))F.push(n+': '+x.n+' ohne Angabe');const s=Z.reduce((a,x)=>a+x.k*x.g/100,0),g=Z.reduce((a,x)=>a+x.g,0);if(Math.abs(s-q.o.k*g/100)>2)F.push(n+' Summe')}return [__t.GER.size,F]}"); ok('Gerichte: Zutaten bekannt, Summen stimmen',r[0]>120 and not r[1],r)
    for q,n in [('Gulasch','Gulasch'),('gulasch mit nudeln','Gulasch mit Nudeln'),('Lasagne','Lasagne'),('Kartoffeln mit Quark','Kartoffeln mit Quark'),('Reis','Reis gekocht'),('Nudeln','Nudeln gekocht')]:
        r=ev("q=>__t.fSearch(q)[0].n",q); ok(f'Suche „{q}“ findet {n}',r==n,r)
    r=ev("()=>{const v=__t.fViele('Hähnchen mit Reis');return v&&v.L.map(x=>x.o.n)}"); ok('„Hähnchen mit Reis“ bekommt keinen Brokkoli dazu',r==['Hähnchenbrust gebraten','Reis gekocht'],r)
    r=ev("()=>__t.portionen(__t.FOODS.find(f=>f.n==='Kartoffeln mit Quark')).find(x=>x.std).g"); ok('Kartoffeln mit Quark: ganzer Teller',r==455,r)
    r=ev("q=>__t.gerBund(__t.fViele(q).L).map(x=>x.o.n)",'60 g Müsli, 200 ml Milch'); ok('Milch gehört ins Müsli',r==['Müsli mit Milch 1,5 %'],r)
    N="L=>__t.gerName(L.map(([n,g])=>({o:__t.FOODS.find(f=>f.n===n),g})))"
    for L,n in [([['Hähnchenbrust gebraten',150],['Reis gekocht',180],['Brokkoli',120]],'Hähnchen mit Reis und Brokkoli'),([['Gulasch',250],['Nudeln gekocht',180]],'Gulasch mit Nudeln'),([['Lachsfilet gebraten',125],['Reis gekocht',180],['Gurke',100]],'Lachsfilet mit Reis und Gurke'),([['Kartoffelbrei',200],['Frikadelle',80]],'Frikadelle mit Kartoffelbrei')]:
        r=ev(N,L); ok('Name: '+n,r==n,r)
    r=ev("()=>{const u=__t.ui,t=__t.today();u.tab='today';const o=__t.FOODS.find(f=>f.n==='Haferflocken mit Milch und Banane');__t.fPush(o,215,0);const it=__t.fDay(t).slice(-1)[0];return [it.w,it.z.length,Math.round(it.z.reduce((a,x)=>a+x[1],0)),Math.round(it.k*it.g/100)]}"); ok('halbe Portion: Zutaten halbiert, Milch zählt nicht als Getränk',r[0]==0 and r[1]==3 and abs(r[2]-215)<=1 and abs(r[3]-225)<=3,r)
    r=ev("()=>{const u=__t.ui,t=__t.today();u.tab='today';const o=__t.FOODS.find(f=>f.n==='Gemüsesuppe');__t.fPush(o,300,0);return __t.fDay(t).slice(-1)[0].w}"); ok('Suppe zählt weiter zum Trinken',r>=250,r)
    r=ev("()=>{const c=__t.normCfg({food:{'2026-01-01':[{id:'a',n:'X',g:5,z:'kaputt'}]},myFood:[{n:'Y',z:[null,['A',0],['B',5,1]]}]});return [__t.zutL(c.food['2026-01-01'][0]).length,__t.zutL(c.myFood[0]).length]}"); ok('kaputte Zutatenlisten stören nicht',r==[0,1],r)
    ok('keine JS-Fehler',not E,E); b.close()
    # --- In der App, zwei Geräte am selben Konto
    for w,h,dark in [(390,844,True),(320,640,False)]:
        n=Nutzer(p,f'g{w}','2026-12-25',w=w,h=h,dark=dark,store=st(food={'2026-12-25':[ALT('a1','Reis gekocht',180,130),ALT('a2','Gurke',100,15)]}),csp=False); W=n.pg.wait_for_timeout; n.heute('2026-12-25','12:00'); W(700); n.tab('food'); eng=lambda: n.ev("()=>{const s=document.querySelector('#sheet')||document.querySelector('#page');return s.scrollWidth-s.clientWidth}")
        def bild(x):
            if BILD: n.pg.screenshot(path=f'{BILD}/{x}-{w}.png')
        food=lambda: n.ev("()=>{const s=Object.values(localStorage).find(x=>x.startsWith('{')&&x.includes('\"suppLog\"')&&!x.includes('test_users'));const c=JSON.parse(s).cfg;return [c.food['2026-12-25']||[],c.myFood]}")
        n.k('[data-a=gBund]',400); ok(f'{w}: Zusammenfassen schlägt Namen vor',n.ev("()=>document.querySelector('#g-n').value")=='Reis mit Gurke',n.ev("()=>document.querySelector('#g-n').value")); n.k('[data-a=gSave]',700); F=food()[0]; ok(f'{w}: aus zwei Einträgen wird ein Gericht',len(F)==1 and len(F[0]['z'])==2 and round(F[0]['k']*F[0]['g']/100)==249,F)
        n.k('.mahl:nth-child(3) [data-a=fAdd]',400); n.pg.fill('#fq','Gulasch'); W(400); bild('suche'); ok(f'{w}: Suche passt in die Breite',eng()<=0,eng()); n.k('#fq-list [data-a=fPick]',500); bild('gericht'); ok(f'{w}: Fenster passt in die Breite',eng()<=0,eng()); t=n.text('#sheet'); ok(f'{w}: Zutaten zu sehen','Rindfleisch' in t and 'Zwiebel' in t,t)
        n.k('#sheet .gzz:nth-child(1) button',300); n.k('#sheet [data-a=gWen][data-d="1"]',300); bild('zutat'); ok(f'{w}: Menge ändern',n.ev("()=>+document.querySelector('[data-zg]').value")==130,n.ev("()=>document.querySelector('[data-zg]').value")); ok(f'{w}: offene Zutat passt',eng()<=0,eng())
        n.pg.fill('#g-q','100 g Nudeln'); W(300); n.k('#g-treff [data-a=gDazu]',300); ok(f'{w}: Zutat dazu',n.ev("()=>document.querySelectorAll('.gzz').length")==6); n.pg.fill('#g-n','Omas Gulasch'); n.k('[data-a=gMerk]',300); n.k('[data-a=gSave]',700); F,M=food(); ok(f'{w}: eingetragen und gemerkt',[x['n'] for x in F]==['Reis mit Gurke','Omas Gulasch'] and len(F[1]['z'])==6 and any(x['n']=='Omas Gulasch' and x.get('z') for x in M),(F,M)); bild('tag')
        ok(f'{w}: Gericht ist aufgeklappt',n.da('.ger.auf .gz')); n.k('.ger.auf > button',300); ok(f'{w}: und klappt zu',not n.da('.ger.auf'))
        n.k('.mahl:nth-child(4) [data-a=fAdd]',400); t=n.text('#sheet'); ok(f'{w}: Meine Gerichte stehen oben','Meine Gerichte' in t,t[:200]); bild('meine'); n.k('#fq-list .fplus',500); F=food()[0]; ok(f'{w}: mit einem Tipp wieder drin',len(F)==3 and F[2]['n']=='Omas Gulasch' and abs(F[2]['g']-F[1]['g'])<1,F); n.k('[data-a=fUndo]',300); ok(f'{w}: Rückgängig',len(food()[0])==2)
        n.pg.fill('#fq','150 g Hähnchen, 200 g Reis, 1 Cola'); W(400); bild('liste'); n.k('[data-a=fAlle]',500); F=food()[0]; ok(f'{w}: Liste wird Gericht, Cola bleibt daneben',[x['n'] for x in F[2:]]==['Hähnchenbrust mit Reis','Cola'],F[2:]); n.k('#sheet [data-a=close]',500)
        n.k('.ger > button',300); n.k('.ger.auf [data-a=fEdit]',500); n.k('[data-a=fDel]',600); ok(f'{w}: löschen',len(food()[0])==3,food()[0]); W(600)
        ok(f'{w}: im Konto gespeichert',any(x['n']=='Omas Gulasch' for x in food()[1])); n.pg.reload(); W(1500); n.tab('food'); ok(f'{w}: nach Neustart noch da','Omas Gulasch' in n.text('#page'),n.text('#page')[:400]); ok(f'{w}: keine Meldungen',not n.F,n.F); n.zu()
print('Gerichte:',SCHL,'Fehler'); sys.exit(1 if SCHL else 0)
