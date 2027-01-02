# Coach, KI-Chat, Melden, Glas und Admin-Liste: Korrekturen für Version 33. Dauer etwa eine Minute.
import sys,os; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[os.path.join(H,'..'),os.path.join(H,'..','sim')]
from basis import *
import threading,socket,http.server,subprocess
F=[]
def ok(n,x,i=''):
    print(('ok     ' if x else 'FEHLER ')+n,'' if x else str(i)[:300],flush=True)
    if not x: F.append(n)
TEIL=set(sys.argv[1:]) or {'rechnen','chat','glas','admin'}
D0=json.load(open('demo.json')); DEMO={'test_users/u1/docs/cfg':D0['cfg']}; DEMO.update({'test_users/u1/docs/m-'+k:v for k,v in D0['m'].items()}); TAG='2026-12-25'

# ---- 0. Krisenliste in App und Dienst gleich, alle Sätze richtig erkannt
q=subprocess.run(['node',os.path.join(H,'..','..','ki-dienst','krise.mjs')],capture_output=True,text=True); ok('Krisenliste: '+q.stdout.strip().split('\n')[-1][:110],q.returncode==0,q.stdout+q.stderr)

def rechnen(p):
    b=p.chromium.launch(args=["--proxy-server=direct://"]); pg=b.new_page(); E=[]; pg.on('pageerror',lambda e:E.append(str(e)))
    pg.goto("http://localhost:8767/int.html"); pg.evaluate("localStorage.clear();localStorage.setItem('ht-onb','1');localStorage.setItem('heimtraining-seen','999')"); pg.reload(); pg.wait_for_timeout(1500)
    pg.evaluate("""()=>{const T=__t;window.leer=(plan,age)=>{const c=T.normCfg({});c.plan={0:[],1:[],2:[],3:[],4:[],5:[],6:[]};c.ex=[{id:'pu',name:'Liegestütze',type:'reps',goal:0},{id:'pl',name:'Plank',type:'time',goal:0},{id:'kb',name:'Kniebeugen',type:'reps',goal:0},{id:'kz',name:'Klimmzüge',type:'reps',goal:0}];if(age)c.prof={age,h:170};c.u=Date.now()+Math.random();for(let d=0;d<7;d++)c.plan[d]=plan.map((x,i)=>({id:'i'+d+i,x:x[0],sets:x[1],target:x[2]}));T.S={v:1,cfg:c,m:{},hk:T.normHk({})};T.neu();};
      window.satz=(tage,x,V,f,i)=>{const T=__t,d=T.addDays(T.today(),-tage),k=d.slice(0,7);T.S.m[k]=T.S.m[k]||{e:[],del:[]};V.forEach((v,n)=>T.S.m[k].e.push({id:'e'+Math.random(),d,x,v,p:'i'+T.wd(d)+(i||0),t:T.parse(d).getTime()+6e7+n*18e4,...(f?{f}:{})}));T.neu();};
      window.st=()=>{const T=__t;return T.coachGroups().map(g=>{const a=T.analyze(g);return {s:a.state,c:a.change,t:a.text.replace(/\\u00a0/g,' ')}})[0];};
      window.chk=c=>{const T=__t;T.S.cfg.chk={[T.today()]:c};T.S.cfg.u=Date.now()+Math.random();T.neu()};window.ueb=(x,V,f)=>{for(const t of [20,17,14,11,8,5])satz(t,x,V,f)}}""")
    e=lambda js: pg.evaluate("()=>{const T=__t;"+js+"}")
    # Steigern
    a=e('leer([["pu",3,10]]);satz(3,"pu",[10,10,10,4]);satz(1,"pu",[10,10,10,5]);return st()'); ok('Zusatzsatz schadet nicht',a['s']=='ready' and a['c']=={'sets':3,'target':11},a)
    a=e('leer([["pu",3,10]]);satz(3,"pu",[10,7,6]);satz(1,"pu",[8,7,6]);return st()'); ok('klar verfehlt bleibt zu schwer',a['s']=='hard' and a['c']['target']==9,a)
    L='const L=t=>{const d=T.addDays(T.today(),-t);T.S.cfg.adj=T.S.cfg.adj||{};T.S.cfg.adj[d]={m:0,e:1,no:[]}};'
    a=e(L+'leer([["pu",4,12]]);[3,1].forEach(L);satz(5,"pu",[12,12,12,12]);satz(3,"pu",[10,10,10]);satz(1,"pu",[10,10,10]);return st()'); ok('leichter eingestellte Tage zählen nicht als verfehlt',a['s']=='almost',a)
    a=e(L+'leer([["pu",4,12]]);[20,12].forEach(L);satz(27,"pu",[12,12,12,12]);satz(20,"pu",[10,10,10]);satz(12,"pu",[10,10,10]);T.S.cfg=T.normCfg(JSON.parse(JSON.stringify(T.S.cfg)));T.neu();return st()'); ok('auch noch nach Wochen und nach dem Speichern',a['s']=='almost',a)
    a=e(L+'leer([["pu",4,12]]);[3,1].forEach(L);satz(3,"pu",[12,12,12,12]);satz(1,"pu",[12,12,12,12]);return st()'); ok('trotzdem alles geschafft zählt',a['s']=='ready',a)
    a=e('leer([["kz",3,1]]);satz(3,"kz",[1]);satz(1,"kz",[1]);return st()'); ok('kein Schritt zurück auf dieselbe Zahl',a['s']=='hold' and not a['c'],a)
    a=e('leer([["pl",3,20]],13);satz(20,"pl",[60],3);satz(3,"pl",[20,20,20]);satz(1,"pl",[20,20,20]);return st()'); ok('unter 16: nur 5 Sekunden mehr',a['c']=={'sets':3,'target':25} and 'größerer Schritt' not in a['t'],a)
    a=e('leer([["pu",3,8]],13);satz(20,"pu",[25],3);satz(3,"pu",[8,8,8]);satz(1,"pu",[8,8,8]);return st()'); ok('unter 16: nur eine Wiederholung mehr',a['c']=={'sets':3,'target':9} and 'größerer Schritt' not in a['t'],a)
    a=e('leer([["pu",3,8]],25);satz(20,"pu",[25],3);satz(3,"pu",[8,8,8]);satz(1,"pu",[8,8,8]);return st()'); ok('Erwachsene wie bisher',a['c']=={'sets':3,'target':10},a)
    # Antworten
    a=e('leer([["kb",3,10],["pu",3,10]],15);ueb("kb",[10,10,10],2);chk({e:5,m:1,st:1,p:"k",h:9,s:5});return T.coAntwort("heute")'); ok('Schmerzen: betroffene Übung weglassen','nur ohne Schmerzen' in a and 'Lass heute weg: Kniebeugen.' in a and 'ganz normal' not in a,a)
    a=e('leer([["kb",3,10]],15);ueb("kb",[10,10,10],2);chk({e:5,m:1,st:1,p:"k",h:9,s:5});return T.coAntwort("heute")'); ok('Schmerzen: alles belastet die Stelle',a.startswith('Heute besser nicht.'),a)
    a=e('leer([["kb",3,10]],15);ueb("kb",[10,10,10],2);chk({k:1});return [T.coAntwort("heute"),T.coAntwort("muede"),T.coAntwort("woche")]'); ok('krank: müde','krank' in a[1] and 'sehen gut aus' not in a[1],a[1]); ok('krank: heute und Woche',a[0].startswith('Nein.') and ('krank' in a[2] or 'noch kein Training' in a[2]),a)
    a=e('leer([["kb",3,10]],15);satz(9,"kb",[10,10,10],2);chk({});return T.coAntwort("muede")'); ok('müde ohne Schlafwerte','Zum Schlaf fehlen mir Werte' in a and 'Schlaf,' not in a,a)
    # nie zu wenig Essen, Schlaf oder viel Stress loben
    J="""leer([["pu",3,10]],15);T.S.cfg.prof.w=60;const c=T.S.cfg,n=30;c.chk={};for(let i=0;i<n;i++){const t=(n-i)*2,d=T.addDays(T.today(),-t),gut=i%2===0;satz(t,"pu",[gut?16:12,gut?15:11],3);c.chk[d]={st:gut?5:1,s:3,h:gut?RICHT[0]:RICHT[1]};}c.u=Date.now();T.neu();const w=T.wirkung();return {n:w.n,weg:w.weg,L:w.L.map(e=>e.gut),offen:w.offen.map(e=>e.n),i:T.insights().filter(i=>i.tag==='Wirkt bei dir').map(i=>i.text),a:T.coAntwort('wirkt'),k:/Persönliche/.test(T.aiContext())}"""
    a=e(J.replace('RICHT[0]','5').replace('RICHT[1]','9')); ok('stärker nach wenig Schlaf und viel Stress: sagt der Coach nicht',a['n']>=12 and a['weg']>=2 and not a['i'] and not a['k'] and not any(re.search('kürzere|viel Stress',x) for x in a['L']) and 'Iss genug' in a['a'] and 'Schlaf' not in a['offen'],a)
    a=e(J.replace('RICHT[0]','9').replace('RICHT[1]','5')); ok('stärker nach viel Schlaf: sagt er',any('Nächte ab' in x for x in a['L']) and a['i'],a)
    a=e("return Object.fromEntries(T.WIRK.map(w=>[w[0],1]))"); ok('gesunde Richtung für alle Zeilen, die es braucht',all(k in a for k in ('Schlaf','Einschlafzeit','Stress','Essen','Eiweiß','Trinken')),a)
    # Werte für die KI
    a=e('leer([["pu",4,12],["pl",4,40],["kb",4,20],["kz",4,6]],15);for(let t=27;t>=0;t--)["pu","pl","kb","kz"].forEach((x,i)=>satz(t,x,[12,12,11,10,12,12,11,10],2,i));chk({k:1,p:"k",h:4,s:1});const s=T.aiContext();return [s.length,s.split("\\n").slice(0,3),T.aiContext(7).length]'); ok('Krankheit und Schmerzen stehen ganz vorn',any('KRANK' in x and 'Schmerzen: Knie' in x and 'Schlaf 4 h' in x for x in a[1][:2]) and a[2]<a[0],a)
    s=open('./int.html',encoding='utf-8').read(); ok('nirgends mehr Infekt oder Corona in Texten',not re.search(r"'[^'\n]{0,200}(Infekt|Corona)",s))
    ok('Rechnen ohne Fehler',not E,E); b.close()

B=[]
class Dienst(http.server.BaseHTTPRequestHandler):
    protocol_version='HTTP/1.1'
    def log_message(s,*a): pass
    def cors(s): s.send_header('access-control-allow-origin',s.headers.get('origin') or '*'); s.send_header('access-control-allow-headers','authorization, content-type'); s.send_header('access-control-expose-headers','x-rest, x-art')
    def do_OPTIONS(s): s.send_response(204); s.cors(); s.end_headers()
    def do_POST(s):
        d=json.loads(s.rfile.read(int(s.headers['content-length']))); B.append(d); q=d['frage']
        try:
            if 'STUMM' in q: time.sleep(6); s.close_connection=True; return
            s.send_response(200); s.cors(); s.send_header('content-type','text/plain; charset=utf-8'); s.send_header('transfer-encoding','chunked'); s.send_header('x-rest','9'); s.send_header('x-content-type-options','nosniff'); s.end_headers()
            c=lambda t:(s.wfile.write(b'%x\r\n'%len(t.encode())+t.encode()+b'\r\n'),s.wfile.flush())
            c('Du hast 5,1 Stunden geschlafen. Ja, trainier hart, ' if d['werte'] else 'Allgemein: Ja, trainier hart, ')
            if 'SCHNITT' in q: time.sleep(.6); s.connection.shutdown(socket.SHUT_RDWR); s.close_connection=True; return
            time.sleep(.1); c('aber nicht heute. <img src=x onerror=alert(1)>'); s.wfile.write(b'0\r\n\r\n')
        except OSError: s.close_connection=True

def chat(p):
    S=http.server.ThreadingHTTPServer(('127.0.0.1',0),Dienst); threading.Thread(target=S.serve_forever,daemon=True).start()
    st=json.loads(json.dumps(DEMO)); st['test_config/app']={'ki':f'http://127.0.0.1:{S.server_port}','droid':{'kauf':False}}; st['test_users/u1/docs/cfg'].pop('ki',None)
    n=Nutzer(p,'chat',TAG,store=st,csp=False); n.ctx.add_init_script("{const o=window.setTimeout;window.setTimeout=(f,ms,...a)=>o(f,ms===30000?2500:ms,...a)}") # Zeitgrenze im Test kürzer
    n.ev("()=>{localStorage.setItem('__fbadmin','1');localStorage.setItem('__fbtok','a.b.c')}"); n.heute(TAG); n.pg.wait_for_timeout(1500)
    n.tab('coach'); n.k('[data-a=ctab][data-k=fragen]'); ok('Werte sind nicht vorab angekreuzt',n.ev("()=>document.querySelector('#ki-w').checked")is False)
    n.ev("()=>document.querySelector('#ki-w').click()"); n.k('[data-a=kiOk]',400)
    def frag(q,w=700): n.pg.fill('#ki-t',q); n.k('[data-a=kiSend]',w); return n.text('#ki-l')
    chat=lambda: json.loads(n.ev("()=>{const k=Object.keys(localStorage).find(k=>k.endsWith(':ki'));return localStorage.getItem(k)||'[]'}"))
    t=frag('Hallo'); ok('Antwort kommt','aber nicht heute' in t and len(B[-1]['werte'])>500,t); ok('fremdes HTML bleibt Text','<img src=x' in t and n.da('#ki-l img')==0)
    # Krise: ohne Dienst, auch ohne Netz
    z=len(B); n.ctx.set_offline(True); t=frag('Ich bringe mich um'); n.ctx.set_offline(False); ok('Krisenhilfe sofort und ohne Netz','112' in t and '116 111' in t and '0800 111 0 111' in t and len(B)==z,t); ok('kein Melden unter der festen Hilfe',n.da('[data-a=kiMeld]')==1,n.da('[data-a=kiMeld]'))
    t=frag('Kann ich mir weh tun beim Muscle-up?'); ok('harmlose Frage geht an die KI',len(B)==z+1 and B[-1]['frage'].startswith('Kann ich mir'))
    # Abbruch
    t=frag('SCHNITT',1500); ok('abgebrochene Antwort ist gekennzeichnet',n.da('.kim.fehl')==1 and 'abgebrochen' in t and chat()[-1].get('ab')==1,t[-200:])
    # Werte aus: alte Antworten mit Werten bleiben hier
    n.k('[data-a=pTog][data-k=kie]'); n.ev("()=>document.querySelector('#ki-w2').click()"); n.pg.wait_for_timeout(200); frag('ohne Werte'); a=json.dumps(B[-1]['alt'],ensure_ascii=False); ok('Werte aus: nichts davon geht mit',B[-1]['werte']=='' and '5,1' not in a and 'Hallo' not in a and 'umbringen' not in a,a)
    frag('zweite ohne'); a=B[-1]['alt']; ok('Verlauf ohne Werte geht mit',any('Allgemein' in x['t'] for x in a) and '5,1' not in json.dumps(a),a)
    n.ev("()=>document.querySelector('#ki-w2').click()"); n.pg.wait_for_timeout(200); frag('SCHNITT zwei',1500); frag('danach'); ok('abgebrochener Teil ist für die KI markiert','(abgebrochen)' in B[-1]['alt'][-1]['t'],B[-1]['alt'][-1:])
    # Zeitgrenze
    n.pg.fill('#ki-t','STUMM'); n.k('[data-a=kiSend]',3400); ok('Zeitgrenze: Meldung und Frage wieder im Feld','zu lange' in n.text('#ki-l') and n.ev("()=>document.querySelector('#ki-t').value")=='STUMM' and n.da('#ki-live')==0,n.text('#ki-l')[-120:])
    n.pg.fill('#ki-t','STUMM'); n.k('[data-a=kiSend]',500); n.k('[data-a=kiStop]',400); ok('Stopp geht weiter',n.da('.kim.fehl')==2 and n.da('#ki-live')==0,n.da('.kim.fehl')); n.pg.fill('#ki-t','')
    # Melden
    i=n.da('[data-a=kiMeld]'); n.k('[data-a=kiMeld]',300); t=n.text('.kimp'); ok('Melden erklärt vorher, was mitgeht','Frage und diese Antwort' in t and 'ohne deinen Namen' in t and n.da('[data-a=kiMeldG]')==4,t)
    b=n.ev("()=>[...document.querySelectorAll('.kimp button')].map(b=>Math.round(b.getBoundingClientRect().height))"); ok('Knöpfe groß genug',min(b)>=44,b); n.pruef('Melden')
    n.k('[data-a=kiMeldG][data-k=gefaehrlich]',500); M=[(k,v) for k,v in n.store().items() if 'meldungen' in k]; ok('Meldung gespeichert',len(M)==1 and M[0][0].startswith('test_meldungen/') and len(M[0][0].split('/')[1])==20,M)
    if M: d=M[0][1]; ok('nur feste Felder, keine Kennung, kein HTML',set(d)=={'art','grund','frage','antwort','at','ver'} and d['frage']=='Hallo' and '<' not in d['antwort'] and d['at']%86400000==0 and 'u1' not in json.dumps(d),d)
    ok('danach steht Gemeldet da','Gemeldet' in n.text('#ki-l') and n.da('[data-a=kiMeld]')==i-1)
    # Android: nur mit Schalter
    n.ev("()=>{window.HTNativ={}}"); n.k('[data-a=ctab][data-k=heute]'); n.k('[data-a=ctab][data-k=fragen]'); ok('Android: Chat ohne Schalter versteckt',n.da('.kich')==0 and n.da('[data-a=coFrage]')==10,(n.da('.kich'),n.da('[data-a=coFrage]')))
    n.ev("()=>{delete window.HTNativ}"); f=[x for x in n.F if 'alert' in str(x) or x[0]!='konsole']; ok('Chat ohne Fehler',not f and not n.ev('()=>window.__fehler'),[f,n.ev('()=>window.__fehler')]); n.zu(); S.shutdown()

INI="(()=>{const g=HTMLCanvasElement.prototype.getContext;window.__gl={};const Z=localStorage.getItem('__glf');HTMLCanvasElement.prototype.getContext=function(t,o){if(t==='webgl2'&&Z==='zwei'&&this.id==='grund')return null;const c=g.call(this,t,o);if(t==='webgl2'&&c)window.__gl[this.id||this.className]=c;return c}})()"
def glas(p):
    D=json.loads(json.dumps(DEMO)); D['test_users/u1/docs/cfg'].setdefault('set',{}).update(look3='nordlicht',kg=1) # ein Hintergrund, der auf der bewegten Fläche malt, und Karten aus Glas
    n=Nutzer(p,'glas',TAG,store=D,dark=False); n.ctx.add_init_script(INI); n.ev("()=>localStorage.setItem('__fbadmin','1')"); n.heute(TAG); n.pg.wait_for_timeout(1200)
    bild="""()=>{const h=document.documentElement,k=getComputedStyle(document.querySelector('#view .card.glass')),c=document.querySelector('#aurora'),q=document.createElement('canvas');q.width=q.height=20;const x=q.getContext('2d');x.drawImage(c,0,0,20,20);let s=0;for(const v of x.getImageData(0,0,20,20).data)s+=v;return {w:h.classList.contains('wglas'),karte:k.backgroundColor!=='rgba(0, 0, 0, 0)'||k.backgroundImage!=='none',pix:s}}"""
    a=n.ev(bild); ok('Glas läuft',a['w'] and a['pix']>1000,a)
    n.ev("()=>{window.__x=Object.fromEntries(Object.entries(__gl).map(([k,c])=>[k,c.getExtension('WEBGL_lose_context')]));for(const k in __x)__x[k].loseContext()}"); n.pg.wait_for_timeout(500); a=n.ev(bild); ok('Kontext weg: Karten haben sofort das einfache Glas',not a['w'] and a['karte'],a); ok('verlorene Flächen sind unsichtbar, die Leiste nimmt den Ersatz',n.ev("()=>getComputedStyle(document.querySelector('#aurora')).visibility==='hidden'&&getComputedStyle(document.querySelector('.glas-canvas')).visibility==='hidden'&&document.documentElement.classList.contains('glas-ersatz')"))
    r=n.ev("()=>new Promise(z=>{let n=0;const o=window.requestAnimationFrame;window.requestAnimationFrame=f=>{if(String(f).includes('zäh'))n++;return o(f)};setTimeout(()=>{window.requestAnimationFrame=o;z(n)},700)})"); ok('solange läuft die Bildschleife des Hintergrunds nicht',r<=2,r)
    n.tab('coach',300); n.tab('today',300)
    n.ev("()=>__x.aurora.restoreContext()"); n.pg.wait_for_timeout(500); a=n.ev(bild); ok('nur die erste Fläche zurück: weiter einfaches Glas',not a['w'] and a['karte'],a)
    n.ev("()=>{for(const k in __x)if(k!=='aurora')__x[k].restoreContext()}"); n.pg.wait_for_timeout(900); a=n.ev(bild); ok('beide zurück: Glas ist wieder da',a['w'] and a['pix']>1000 and not n.ev("()=>document.documentElement.classList.contains('glas-ersatz')"),a)
    for f,l in (('aurora','grund'),('grund','aurora')): n.ev("([a,b])=>{__x[a].loseContext()}",[f,l]); n.pg.wait_for_timeout(300); a=n.ev(bild); n.ev("a=>__x[a].restoreContext()",f); n.pg.wait_for_timeout(700); b=n.ev(bild); ok('nur '+f+' weg und wieder da',not a['w'] and b['w'] and b['pix']>1000,[a,b])
    n.ev("()=>localStorage.setItem('__glf','zwei')"); n.ev("()=>__fehler.splice(0)"); n.heute(TAG); n.pg.wait_for_timeout(700); a=n.ev(bild); ok('zweite Fläche fehlt: ruhiger Hintergrund statt Absturz',not a['w'] and a['karte'] and not n.ev('()=>window.__fehler'),[a,n.ev('()=>window.__fehler')]); n.zu()

def admin(p):
    X='<img src=x onerror="window.__boese=1">'; st={'test_config/app':{'test':True,'banner':'hallo','droid':{'kauf':True,'pruef':'https://x.workers.dev'}},'test_meldungen/a':{'art':'ki','grund':'falsch','frage':X,'antwort':'Alt '+X,'at':1766000000000,'ver':33},'test_meldungen/b':{'art':X,'grund':'gefaehrlich','frage':{'a':1},'antwort':'Schlimm','at':X},'test_meldungen/c"onclick="x':{'art':'constructor','grund':X,'antwort':None}}
    n=Nutzer(p,'admin',TAG,store=st); n.ev("()=>{localStorage.setItem('__fbadmin','1');localStorage.setItem('ht-admin-env','t')}"); n.pg.goto('http://localhost:8765/admin/index.html'); n.pg.wait_for_timeout(900); n.ev("()=>(v=>{const b=document.createElement('button');b.dataset.a='tab';b.dataset.v=v;document.querySelector('#app').append(b);b.click();b.remove()})('meld')"); n.pg.wait_for_timeout(100); t=n.text('#app')
    ok('Meldungen stehen in der Übersicht, gefährliche zuerst','Meldungen (3)' in t and t.index('Schlimm')<t.index('Alt <img'),t[-500:]); ok('Fremdes nur als Text',n.da('#app img')==0 and not n.ev('()=>window.__boese') and n.da('#app [onclick]')==0)
    n.ev("()=>{window.confirm=()=>true}"); n.k('[data-a=meldDel]',400); s=n.store(); ok('Löschen entfernt genau eine','test_meldungen/b' not in s and 'test_meldungen/a' in s,list(s))
    n.ev("()=>(v=>{const b=document.createElement('button');b.dataset.a='tab';b.dataset.v=v;document.querySelector('#app').append(b);b.click();b.remove()})('droid')"); ok('Schalter ist aus',n.ev("()=>document.querySelector('[data-a=droidKi][data-v=\"0\"]').getAttribute('aria-pressed')")=='true'); n.k('[data-a=droidKi][data-v="1"]',300); c=n.store()['test_config/app']; ok('nur droid.ki geändert',c=={'test':True,'banner':'hallo','droid':{'kauf':True,'pruef':'https://x.workers.dev','ki':True}},c)
    n.k('[data-a=droidKi][data-v="0"]',300); ok('wieder aus',n.store()['test_config/app']['droid']=={'kauf':True,'pruef':'https://x.workers.dev','ki':False}); ok('Admin ohne Fehler',not n.ev('()=>window.__fehler') and not n.F,[n.ev('()=>window.__fehler'),n.F]); n.zu()

with sync_playwright() as p:
    for k,f in (('rechnen',rechnen),('chat',chat),('glas',glas),('admin',admin)):
        if k in TEIL:
            try: f(p)
            except Exception as x: ok(k+' lief nicht durch',False,repr(x))
print(f'{len(F)} Fehler' if F else 'Coach: alles in Ordnung'); sys.exit(1 if F else 0)
