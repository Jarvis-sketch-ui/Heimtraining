# Abstürze: Meldung ohne persönliche Angaben, Ersatzseite, Schalter, Anzeige in der Master-App. Dazu: ohne Anmeldung ist nichts Privates zu sehen
import os,sys; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[os.path.join(H,'..'),os.path.join(H,'..','sim')]
import json; from basis import *
TEIL=sys.argv[1] if len(sys.argv)>1 else 'app master'; BILD=sys.argv[2] if len(sys.argv)>2 else ''; SCHL=0
def ok(n,x,i=''):
    global SCHL; SCHL+=not x; print(('ok     ' if x else 'FEHLER ')+n,'' if x else str(i)[:600],flush=True)
D0=json.load(open('demo.json')); st={'test_users/u1/docs/cfg':D0['cfg']}
KAPUTT="""function vFood() { if (!window.__heil) throw new TypeError("Cannot read properties of undefined (reading 'kcal') bei \\"Annas Geheimrezept\\" a.b@beispiel.de 123456");"""
MELD=lambda n:[v for k,v in n.store().items() if k.startswith('test_meldungen/')]
with sync_playwright() as p:
    if 'app' in TEIL:
        n=Nutzer(p,'ab','2026-12-25',store=st,csp=False); W=n.pg.wait_for_timeout
        def um(r):
            a=r.fetch(); t=a.text(); assert t.count('function vFood() {')==1; r.fulfill(response=a,body=t.replace('function vFood() {',KAPUTT))
        n.ctx.route(lambda u:u.split('?')[0].endswith('/test/') or u.split('?')[0].endswith('index.html'),um); n.ev("()=>{localStorage.setItem('__konten',JSON.stringify([{uid:'u1',email:'a@b.de',pw:'geheim1!',ok:true}]));localStorage.setItem('__ich','u1')}"); n.heute('2026-12-25'); W(3200); ok('ohne Fehler keine Meldung',not MELD(n),MELD(n))
        n.tab('food'); W(600); ok('Ersatzseite statt leerer Seite','Das hat nicht geklappt' in n.text('#page') and n.da('[data-a=neuLaden]'),n.text('#page')[:200]); BILD and n.pg.screenshot(path=BILD+'/ersatz.png')
        n.tab('coach'); ok('Rest der App geht weiter','Das hat nicht geklappt' not in n.text('#page')); n.tab('food'); W(3500); M=MELD(n); ok('eine Meldung, nicht zwei',len(M)==1,M); m=M[0] if M else {}
        ok('nur erlaubte Angaben',set(m)=={'art','grund','wo','seite','geraet','at','ver'} and m['art']=='absturz',m); t=json.dumps(m,ensure_ascii=False); ok('nichts Persönliches darin',not any(x in t for x in ('Anna','beispiel','123456','u1','a@b')),t); ok('Fehler und Stelle sind zu erkennen','reading kcal' in t and 'vFood' in m.get('wo',''),t); ok('Seite der App steht dabei','food' in m.get('seite',''),m)
        f=n.ev("()=>{setTimeout(()=>{throw new Error('von einer Erweiterung')},0);Promise.reject(Object.assign(new Error('Failed to fetch'),{stack:'x@http://localhost/test/index.html:1:2'}));Promise.reject({code:'permission-denied',message:'nein',stack:'x@http://localhost/test/index.html:1:2'})}"); W(2500); ok('fremde Fehler und Netzprobleme zählen nicht',len(MELD(n))==1,MELD(n))
        n.ev("()=>void Promise.reject(Object.assign(new Error('zweiter Fehler'),{stack:'Error\\n at tu (http://localhost/test/index.html:12:34)'}))"); W(2500); ok('vergessenes Versprechen wird gemeldet',len(MELD(n))==2 and any('tu ' in x['wo'] and '12:34' in x['wo'] for x in MELD(n)),MELD(n))
        n.k('#gear button',500); n.ev("()=>[...document.querySelectorAll('#qm button')].find(b=>/Einstellungen/.test(b.innerText)).click()"); W(700); ok('Schalter in den Einstellungen, an',n.ev("()=>document.querySelector('[data-a=abstTog]').getAttribute('aria-pressed')")=='true'); n.ev("()=>document.querySelector('[data-a=abstTog]').scrollIntoView({block:'center'})"); W(300); BILD and n.pg.screenshot(path=BILD+'/schalter.png')
        n.k('[data-a=abstTog]',300); n.ev("()=>void Promise.reject(Object.assign(new Error('dritter'),{stack:'Error\\n at tu (http://localhost/test/index.html:12:39)'}))"); W(2500); ok('ausgeschaltet: nichts geht raus',len(MELD(n))==2,MELD(n)); n.k('[data-a=abstTog]',300)
        n.ev("()=>{Object.defineProperty(navigator,'onLine',{value:false,configurable:true});void Promise.reject(Object.assign(new Error('ohne Netz'),{stack:'Error\\n at tu (http://localhost/test/index.html:12:50)'}))}"); W(2500); ok('ohne Netz wartet die Meldung',len(MELD(n))==2); n.pg.reload(); W(5500); ok('und kommt beim nächsten Start',len(MELD(n))==3,MELD(n))
        n.ev("()=>sessionStorage.setItem('ht-lebt','stats')"); n.ev("()=>{window.__x=1;removeEventListener('pagehide',()=>0)}"); S=n.store(); n.pg.add_init_script("if(!sessionStorage.getItem('einmal')){sessionStorage.setItem('einmal','1');sessionStorage.setItem('ht-lebt','stats')}"); n.pg.reload(); W(7000); ok('mitten in der Benutzung beendet: wird gemeldet',any('Abbruch auf stats' in x['grund'] for x in MELD(n)),[x['grund'] for x in MELD(n)]); k=len(MELD(n)); n.pg.reload(); W(5500); ok('normales Neuladen zählt nicht',len(MELD(n))==k,[x['grund'] for x in MELD(n)])
        n.k('#gear button',500); n.ev("()=>[...document.querySelectorAll('#qm button')].find(b=>/Einstellungen/.test(b.innerText)).click()"); W(600); n.k('[data-a=logout]',1200); t=n.text('body'); ok('abgemeldet: Anmelden, keine Werte',n.da('#auth input[type=password]') and 'a@b.de' not in t,t[:300])
        for z in ('today','plan','food','coach','stats'):
            r=n.ev("t=>{const e=document.elementFromPoint(innerWidth/2,innerHeight/2);return !!e.closest('#auth')}",z); ok(f'abgemeldet: {z} liegt hinter der Anmeldung',r)
        n.zu()
    if 'master' in TEIL:
        m={'art':'absturz','grund':'TypeError Cannot read properties of undefined (reading kcal)','wo':'vFood index:1:2 < render index:3:4','seite':'food, tab','geraet':'App iPhone iOS 18.5','at':1,'ver':36}
        # Master-App
        b=p.chromium.launch(args=['--proxy-server=direct://']); E=[]
        for w,name in ((390,'hoch'),(320,'schmal')):
            ctx=b.new_context(viewport={'width':w,'height':844},service_workers='block'); ctx.route('**/fb/firebase-*',lambda r:r.abort()); ctx.add_init_script(path='fbmock.js'); pg=ctx.new_page(); pg.on('pageerror',lambda e:E.append(str(e))); pg.on('dialog',lambda d:d.accept()); AD=URL.split('/test')[0]+'/admin/index.html'
            pg.goto(AD); W2=pg.wait_for_timeout; W2(600); t=pg.inner_text('body'); ok(f'{name}: Master-App ohne Anmeldung zeigt nur die Anmeldung','Nur für den Betreiber' in t and 'Umsatz' not in t and 'Abstürze' not in t,t[:200])
            M={f'test_meldungen/m{i}':dict(m,at=1798185600000+i*36e5,ver=36) for i in range(3)}; M['test_meldungen/x1']=dict(m,grund='TypeError anderer',wo='f index:1:2',at=1798185600000); M['test_meldungen/alt']=dict(m,grund='sehr alt',at=1); M['test_meldungen/k1']={'art':'ki','grund':'falsch','frage':'F','antwort':'A','at':1798185600000,'ver':36}
            pg.evaluate("st=>{localStorage.clear();const o={__fbstore:JSON.stringify(st),__fbuser:JSON.stringify({uid:'adm',email:'x@y.de'}),__fbadmin:'1','ht-admin-env':'t'};for(const k in o)localStorage.setItem(k,o[k])}",dict(M,**{'test_config/app':{'test':True}})); pg.reload(); W2(1500); pg.evaluate("(v=>{const b=document.createElement('button');b.dataset.a='tab';b.dataset.v=v;document.querySelector('#app').append(b);b.click();b.remove()})('meld')"); W2(200); t=pg.inner_text('body')
            ok(f'{name}: gleiche Fehler stehen zusammen','Abstürze und Fehler (4)' in t and '3-mal' in t and 'reading kcal' in t,t[:900]); ok(f'{name}: andere Meldungen getrennt','Meldungen (1)' in t,t[:900]); L=json.loads(pg.evaluate("localStorage.getItem('__fbstore')")); ok(f'{name}: nach 90 Tagen gelöscht','test_meldungen/alt' not in L)
            ok(f'{name}: nichts ragt über den Rand',pg.evaluate("document.documentElement.scrollWidth-innerWidth")<=0); BILD and (pg.evaluate("[...document.querySelectorAll('h2')].find(h=>/Abst/.test(h.innerText)).scrollIntoView()"),pg.screenshot(path=f'{BILD}/master-{w}.png'))
            pg.click('[data-a=abstWeg][data-i="0"]'); W2(900); L=json.loads(pg.evaluate("localStorage.getItem('__fbstore')")); ok(f'{name}: erledigt löscht nur diesen Fehler',sorted(k for k in L if 'meldungen' in k)==['test_meldungen/k1','test_meldungen/x1'],sorted(L)); ctx.close()
        ok('keine Fehler im Code der Master-App',not E,E); b.close()
print('Abstürze:',SCHL,'Fehler'); sys.exit(1 if SCHL else 0)
