# Schmuggelversuch: Schadcode in jedes Textfeld und jede Zahl, dann alle Seiten öffnen. Es darf nichts davon laufen.
from pfad import sync_playwright
import json,sys
ok=lambda n,x,i='':print(('ok   ' if x else 'FEHLER ')+n,str(i)[:300])
D=json.load(open('demo.json')); P='"><img src=q onerror=window.__x=1>\' onfocus=window.__x=2 autofocus x=\''
def text(o,k=None):
    if isinstance(o,str): return o if k in ('d','dt','start','mon','x','id','t0','since') and len(o)<14 else o[:20]+P
    if isinstance(o,list): return [text(x,k) for x in o]
    if isinstance(o,dict): return {a:text(b,a) for a,b in o.items()}
    return o
def zahl(o,k=None):
    if isinstance(o,(int,float)) and not isinstance(o,bool): return str(o)+P
    if isinstance(o,list): return [zahl(x,k) for x in o]
    if isinstance(o,dict): return {a:zahl(b,a) for a,b in o.items()}
    return o
TABS=['today','plan','food','coach','stats','cal','recs','supp','friends','more','abo','settings','lib','skills','run','meas']
with sync_playwright() as p:
    b=p.chromium.launch(args=["--use-angle=swiftshader","--enable-unsafe-swiftshader","--proxy-server=direct://"])
    for name,fn in (('Text',text),('Zahl',zahl),('beides',lambda o:zahl(text(o)))):
        for weg in ('Sicherung','direkt'):
            pg=b.new_page(viewport={"width":390,"height":844}); E=[]; pg.on('pageerror',lambda e:E.append(str(e)[:160])); pg.route('**/*',lambda r: r.abort() if r.request.url.endswith('/q') else r.continue_())
            pg.goto("http://localhost:8767/int.html"); pg.wait_for_timeout(1200); cfg=fn(D['cfg']); m={k:{'u':1,'e':fn(v['e']),'del':[]} for k,v in D['m'].items()}
            if weg=='Sicherung': pg.evaluate("p=>__t.restoreData(p)",{'app':'heimtraining','cfg':cfg,'m':m,'hk':fn(D.get('hk') or {})})
            else: pg.evaluate("([c,m])=>{const s=__t.S;s.cfg=__t.normCfg(c);for(const k in m)s.m[k]=m[k];__t.neu();try{__t.render()}catch(e){window.__e=String(e)}}",[cfg,m])
            T=[]
            for t in TABS:
                pg.evaluate("t=>{try{__t.ui.tab=t;__t.render()}catch(e){(window.__es=window.__es||[]).push(t+': '+e)}}",t); pg.wait_for_timeout(60)
                n=pg.evaluate("document.querySelectorAll('img[src=q],[onerror],[onfocus]').length"); 
                if n: T.append((t,n,pg.evaluate("[...document.querySelectorAll('img[src=q],[onerror],[onfocus]')].slice(0,3).map(e=>e.parentElement.className+'|'+e.parentElement.outerHTML.slice(0,140))")))
            for t in ('heute','koerper','analyse','training','fragen'):
                pg.evaluate("t=>{try{__t.ui.tab='coach';__t.ui.ct=t;for(const k of ['hwr','mehr','coq','weck'])__t.ui.pOpen[k]=true;__t.render()}catch(e){(window.__es=window.__es||[]).push(t+': '+e)}}",t); pg.wait_for_timeout(60); n=pg.evaluate("document.querySelectorAll('img[src=q],[onerror],[onfocus]').length")
                if n: T.append(('coach-'+t,n))
            x=pg.evaluate("window.__x"); (ok if weg=='Sicherung' else (lambda n,x,i='':print('info '+n,str(i)[:1500])))(f'{name} über {weg}: läuft={x}',not x and not T,T); es=pg.evaluate("window.__es||[]"); print('     Abstürze:',es[:4],E[:3]); pg.close()
    # fremde Leute in der Rangliste
    pg=b.new_page(); pg.goto("http://localhost:8767/int.html"); pg.wait_for_timeout(1200); B={k:P for k in ('name','code','wk','pts','sets','days','lwk','lpts','lvl','rank','ri','streak','u')}
    r=pg.evaluate("p=>{const f=__t.frRein(p);__t.S.cfg.fr=[{uid:'u2',name:p.name},{uid:'u3',name:'Tom'}];__t.S.cfg.soc={on:1,name:'Ich',code:'ABCDEF'};__t.FR.pubs={u2:f,u3:__t.frRein({name:'Tom',streak:4,pts:3})};const d=document.createElement('div');d.innerHTML=__t.boardRows('streak','Tage')+__t.podium(__t.board('streak'),'streak','T');document.body.appendChild(d);return [f,d.querySelectorAll('img').length,d.innerText.slice(0,200)]}",B); pg.wait_for_timeout(300)
    ok('Freunde sauber',r[1]==0 and not pg.evaluate("window.__x"),r); b.close()
