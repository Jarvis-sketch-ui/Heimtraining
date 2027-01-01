"""iPhone-App ohne iPhone: ein nachgemachtes HTNativ schreibt mit, was die Seite von Apples Leiste, Menü und Health will.  HT_PLUS=300 python3 apple.py [bild.png]"""
import sys,os,json,re; T=os.path.dirname(os.path.abspath(__file__)); os.chdir(T); sys.path[:0]=[T,T+'/sim']
from basis import *
OK=[0,0]
def p_(n,b,x=''): OK[0 if b else 1]+=1; print('ok  ' if b else 'FEHLER',n,x if not b else '')
NATIV="""(()=>{const R=window.__AP={zeig:[],menue:[],start:[],abo:[]},ja=v=>async()=>v,leer=()=>new Proxy({},{get:(t,k)=>k==='then'?undefined:async()=>undefined});
window.HTNativ={art:'ios',lauf:Object.assign(leer(),{}),meldung:new Proxy({},{get:(t,k)=>async()=>false}),leiste:{zeig:o=>{R.zeig.push(o)},menue:o=>{R.menue.push(o)},hoehe:ja({unten:83,oben:50}),tipp(f){R.tipp=f},wahl(f){R.wahl=f}},start:b=>{R.start.push(b===true)},verbinde(a){R.app=a},symbol:async k=>{R.symbol=k},
hc:{stand:ja({da:true,laden:false,lesen:0,schreiben:0}),erlauben:ja({lesen:8,schreiben:0}),oeffnen:ja(),lesen:ja({d:{},w:{},kg:[]}),schreiben:ja()},abo:{produkte:ja([]),kaeufe:ja([]),verwalten(){R.abo.push('verwalten')}},sag(){},widget:async o=>{R.widget=o},speichern:ja(),version:ja('1.0 (1)')};
window.HTNativ.lauf=new Proxy({},{get:(t,k)=>k==='then'?undefined:k==='stand'?ja({laeuft:false}):k==='rest'?ja(null):async()=>undefined});document.documentElement&&document.documentElement.style.setProperty('--leiste-unten','83px')})()"""
D0=json.load(open('demo.json')); st={'test_users/u1/docs/cfg':D0['cfg']}; st.update({'test_users/u1/docs/m-'+k:{'u':v['u'],'e':v['e'],'del':v['del']} for k,v in D0['m'].items()}); st['test_users/u1/docs/hk']=D0.get('hk')
with sync_playwright() as p:
    n=Nutzer(p,'iPhone','2026-12-24',w=393,h=852,dark=True,store=st); n.ctx.route('**/test/figur/**',lambda r: r.fulfill(path=os.path.join(T,'../../figur',r.request.url.split('/figur/')[1].split('?')[0]))); n.pg.add_init_script(NATIV); n.ev("()=>localStorage.setItem('heimtraining-seen','99')"); n.pg.reload(); n.heute('2026-12-24','17:00'); n.pg.wait_for_timeout(5000)
    z=lambda:n.ev("()=>__AP.zeig[__AP.zeig.length-1]"); m=lambda:n.ev("()=>__AP.menue[__AP.menue.length-1]"); l=z()
    p_('Leiste mit 5 Bereichen',l and [t['k'] for t in l['tabs']]==['today','plan','food','coach','stats'],l); p_('jeder Bereich hat Name und Zeichen',all(t['n'] and t['s'] for t in l['tabs']),l['tabs']); p_('Leiste ist da',l['weg'] is False,l); p_('dunkel und Farbe',l['dunkel'] is True and l['akzent'].startswith('#'),l)
    p_('eigene Leiste weg, Zahnrad gehört zur Seite',n.ev("()=>getComputedStyle(document.querySelector('#nav')).display==='none'&&document.querySelector('#gear').getBoundingClientRect().height===48&&!!document.querySelector('#gear').closest('#page')")); p_('Startbild abgemeldet',n.ev("()=>__AP.start.includes(false)"),n.ev("()=>__AP.start"))
    p_('kein zweites Zahnrad von Apple',m()['punkte']==[],m()); n.k('#gear button',900); q=n.pg.inner_text('#qm'); p_('Schnellmenü hat Hell, Dunkel, Abo, Einstellungen',all(w in q for w in ('Hell','Dunkel','Abo','Einstellungen')) and n.ev("()=>document.querySelector('#qm').getBoundingClientRect().height>200"),q); n.pg.keyboard.press('Escape'); n.pg.wait_for_timeout(700)
    n.pg.wait_for_timeout(2600); w=n.ev("()=>__AP.widget"); p_('Widget: Tag, Woche mit 8 Tagen, Essen',w and w['tag']=='2026-12-24' and len(w['woche'])==8 and w['woche'][0]['s']==w['geplant'] and w['essen'] and w['essen']['kz']>1000 and w['essen']['wz']>1000 and any(x['u'] for x in w['woche']),w)
    n.ev("()=>__AP.tipp('food')"); n.pg.wait_for_timeout(900); p_('Tipp auf Essen',z()['an']=='food' and 'Essen' in n.pg.inner_text('#view h1'),z()['an'])
    n.ev("()=>__AP.wahl('th-light')"); n.pg.wait_for_timeout(900); p_('Hell gewählt',z()['dunkel'] is False and n.ev("()=>document.documentElement.dataset.mode")=='light',z())
    n.ev("()=>__AP.tipp('today')"); n.pg.wait_for_timeout(600); n.k('[data-a=calEx],[data-a=guide],[data-a=water]',500,muss=False)
    n.ev("()=>{const b=document.createElement('button');Object.assign(b.dataset,{a:'calEx',k:'lieg'});document.body.append(b);b.click();b.remove()}"); n.pg.wait_for_timeout(700); p_('Fenster offen: Leiste weg',z()['weg'] is True,z())
    n.ev("()=>{const b=document.createElement('button');b.dataset.a='close';document.body.append(b);b.click();b.remove()}"); n.pg.wait_for_timeout(1200); p_('Fenster zu: wieder da',z()['weg'] is False,z())
    n.ev("()=>__AP.wahl('more')"); n.pg.wait_for_timeout(900); p_('Einstellungen gehen auf','Einstellungen' in n.pg.inner_text('#view h1') or 'Mehr' in n.pg.inner_text('#view h1'),n.pg.inner_text('#view h1'))
    for w in (30,400,1500): # Fenster auf, daneben tippen, dann gleich „Alle Einstellungen“
        n.ev("()=>__AP.tipp('today')"); n.pg.wait_for_timeout(700); n.k('[data-a=adjOpen]',900); n.pg.mouse.click(196,60); n.pg.wait_for_timeout(w); n.ev("()=>__AP.wahl('more')"); n.pg.wait_for_timeout(1500); p_(f'Einstellungen {w} ms nach dem Schließen eines Fensters','Einstellungen' in n.pg.inner_text('#view h1') and z()['weg'] is False,(n.pg.inner_text('#view h1'),z()['weg']))
    p_('Leiste nimmt im Hellen die dunklere Akzentfarbe',z()['akzent'].lower()==n.ev("()=>getComputedStyle(document.documentElement).getPropertyValue('--acc').trim().toLowerCase()"),z()['akzent'])
    txt=n.pg.inner_text('#view'); p_('kein Google- oder Android-Wort in den Einstellungen',not re.search(r'Android|Google Play|Health Connect|Play Store',txt),re.findall(r'.*(?:Android|Google Play|Health Connect|Play Store).*',txt))
    for a in ('uhrAuf','aboOpen'):
        n.ev("a=>{const b=document.createElement('button');b.dataset.a=a;document.body.append(b);b.click();b.remove()}",a); n.pg.wait_for_timeout(1000); txt=n.pg.inner_text('#view'); p_(a+': keine Google-Wörter',not re.search(r'Android|Google|Health Connect|Play Store|Samsung',txt.replace('Google Firebase','')),re.findall(r'.*(?:Android|Google|Health Connect|Play Store|Samsung).*',txt)); p_(a+': Seite gefüllt',len(txt)>120,txt)
        if len(sys.argv)>1: n.pg.screenshot(path=sys.argv[1].replace('.png','-'+a+'.png'))
    p_('kein Querscrollen',n.ev("()=>document.documentElement.scrollWidth<=innerWidth")); p_('keine Meldungen',not n.F,n.F); n.zu()
print('Fertig:',OK[0],'gut,',OK[1],'schlecht'); sys.exit(1 if OK[1] else 0)
