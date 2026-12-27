# Mehrere Geräte an einer Wolke, für daten.py. Die Wolke ist ein kleiner Server in diesem Programm (Nachbau) oder der echte Firestore-Emulator
# mit der echten Bibliothek (HT_EMU=1, startet und beendet ihn selbst, Java 25 nötig, siehe werkstatt/regeln/test.sh). Jedes Gerät ist ein eigener Browser-Bereich mit eigenem Speicher und kann offline gehen.
import sys,os,json,re,threading,subprocess,urllib.request,urllib.error
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
HIER=os.path.dirname(os.path.abspath(__file__)); WURZEL=os.path.abspath(os.path.join(HIER,'..','..')); sys.path.insert(0,HIER)
GIT=os.environ.get('HT_GIT') or WURZEL # für Prüfkopien ohne eigene Geschichte
import pfad; from pfad import sync_playwright
pfad.AUTO=False
EMU='8285' if os.environ.get('HT_EMU') else ''; PROJ='heimtraining-d3218'
SITE='http://localhost:%d/test/'%(8765+pfad.PLUS)
REG=os.environ.get('HT_REGELN') or '' # neu = die richtigen Regeln aus der Vorlage, alt = die Fassung davor, leer = alles erlaubt
def regeln():
    if not REG: return "rules_version='2';service cloud.firestore{match /databases/{d}/documents{match /{x=**}{allow read,write:if true;}}}"
    v='werkstatt/regeln/firestore.rules.vorlage'; t=open(os.path.join(WURZEL,v)).read() if REG=='neu' else subprocess.run(['git','-C',GIT,'show','4ba9199:'+v],capture_output=True,check=True).stdout.decode()
    return t.replace('ADMIN-MAIL-HIER','admin@beispiel.de')
def emulator():
    import glob,tempfile,atexit,time
    jar=sorted(glob.glob(os.path.expanduser('~/.cache/firebase/emulators/cloud-firestore-emulator-*.jar')))[-1]; java=(sorted(glob.glob('/usr/lib/jvm/java-2[5-9]-*/bin/java')) or ['java'])[-1]
    r=os.path.join(tempfile.mkdtemp(),'offen.rules'); open(r,'w').write(regeln())
    e=subprocess.Popen([java,'-jar',jar,'--host','127.0.0.1','--port',EMU,'--rules',r],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); atexit.register(e.terminate)
    for i in range(80):
        try: urllib.request.urlopen(f'http://127.0.0.1:{EMU}/',timeout=2); return
        except OSError: time.sleep(.5)
    sys.exit('FEHLER Der Emulator startet nicht')
if EMU: emulator()
class Wolke:
    """Dokumente mit Zählerstand. bremse = Fehlercode, den jedes Schreiben bekommt (zum Prüfen des Hinweises)."""
    def __init__(s):
        s.d={}; s.v=0; s.tot=set(); s.bremse=''; s.grenze=1048576; s.n=0; lock=threading.Lock(); W=s
        class H(BaseHTTPRequestHandler):
            def log_message(q,*a): pass
            def do_OPTIONS(q): q.antwort({})
            def antwort(q,o):
                b=json.dumps(o).encode(); q.send_response(200); [q.send_header(*k) for k in (('access-control-allow-origin','*'),('access-control-allow-headers','*'),('content-length',str(len(b))))]; q.end_headers(); q.wfile.write(b)
            def do_POST(q):
                o=json.loads(q.rfile.read(int(q.headers['content-length'])))
                with lock: r=W.tu(o)
                try: q.antwort(r)
                except OSError: pass
        s.srv=ThreadingHTTPServer(('127.0.0.1',0),H); s.srv.daemon_threads=True; s.port=s.srv.server_port; threading.Thread(target=s.srv.serve_forever,daemon=True).start()
    def tu(s,o):
        op=o['op']
        if op=='konto': return {'tot':o['uid'] in s.tot}
        if op=='kontoweg': s.tot.add(o['uid']); return {}
        if op=='seit':
            if o['v']==s.v: return {'v':s.v}
            p=o['p']+'/'; return {'v':s.v,'docs':{k[len(p):]:x[0] for k,x in s.d.items() if k.startswith(p) and '/' not in k[len(p):]}}
        if op=='lies': x=s.d.get(o['p']); return {'da':bool(x),'d':x and x[0],'v':x[1] if x else 0}
        if op=='schreib':
            if s.bremse: return {'fehler':s.bremse}
            if any(d is not None and len(json.dumps(d,ensure_ascii=False,separators=(',',':')).encode())>s.grenze for p,d,m in o['w']): return {'fehler':'invalid-argument'} # wie bei Firestore: höchstens 1 MiB je Dokument
            if any((s.d[p][1] if p in s.d else 0)!=v for p,v in o.get('erw',[])): return {'streit':1}
            for p,d,m in o['w']:
                s.v+=1; s.n+=1
                if d is None: s.d.pop(p,None)
                else: s.d[p]=(dict(s.d[p][0],**d) if m and p in s.d else d,s.v)
            return {}
    def leer(s): s.d={}; s.v+=1; s.bremse=''; s.grenze=1048576; s.tot=set(); EMU and urllib.request.urlopen(urllib.request.Request(f'http://127.0.0.1:{EMU}/emulator/v1/projects/{PROJ}/databases/(default)/documents',method='DELETE'))
    def lies(s,u,d,wo='docs'):
        if not EMU: x=s.d.get(f'test_users/{u}/{wo}/{d}'); return x and x[0]
        r=rest('GET',f'/test_users/{u}/{wo}/{d}'); return {k:auf(v) for k,v in r.get('fields',{}).items()} if 'name' in r else None
    def lege(s,u,d,o):
        if not EMU: s.v+=1; s.d[f'test_users/{u}/docs/{d}']=(o,s.v)
        else: r=rest('PATCH',f'/test_users/{u}/docs/{d}',zu(o)['mapValue']); assert 'fehler' not in r,r
    def alle(s,u):
        if not EMU: return [k for k in s.d if k.startswith(f'test_users/{u}/')]
        return [x['name'] for wo in ('docs','routes') for x in rest('GET',f'/test_users/{u}/{wo}').get('documents',[])]
def rest(m,p,b=None):
    r=urllib.request.Request(f'http://127.0.0.1:{EMU}/v1/projects/{PROJ}/databases/(default)/documents{p}',method=m,data=json.dumps(b).encode() if b is not None else None,headers={'content-type':'application/json','authorization':'Bearer owner'})
    try: return json.loads(urllib.request.urlopen(r,timeout=20).read() or b'{}')
    except urllib.error.HTTPError as e: return {'fehler':e.code,'t':e.read().decode()[:200]}
def zu(v):
    if v is None: return {'nullValue':None}
    if isinstance(v,bool): return {'booleanValue':v}
    if isinstance(v,int): return {'integerValue':str(v)}
    if isinstance(v,float): return {'doubleValue':v}
    if isinstance(v,str): return {'stringValue':v}
    if isinstance(v,list): return {'arrayValue':{'values':[zu(x) for x in v]}}
    return {'mapValue':{'fields':{k:zu(x) for k,x in v.items()}}}
def auf(v):
    k,x=next(iter(v.items()))
    return {'nullValue':lambda:None,'integerValue':lambda:int(x),'arrayValue':lambda:[auf(q) for q in x.get('values',[])],'mapValue':lambda:{a:auf(b) for a,b in x.get('fields',{}).items()}}.get(k,lambda:x)()
FIRE=r"""(()=>{const P='http://127.0.0.1:__PORT__',post=async o=>{let r;try{r=await(await fetch(P,{method:'POST',body:JSON.stringify(o)})).json()}catch(e){throw Object.assign(new Error('offline'),{code:'unavailable'})}if(r.fehler)throw Object.assign(new Error(r.fehler),{code:r.fehler});return r};window.__post=post;
const pruef=(v,L)=>{if(v===undefined||(L&&Array.isArray(v)))throw Object.assign(new Error('Nested arrays are not supported'),{code:'invalid-argument'});if(Array.isArray(v))v.forEach(x=>pruef(x,1));else if(v&&typeof v==='object')for(const k in v)pruef(v[k])};
const K={},kopie=o=>JSON.parse(JSON.stringify(o)),warte=ms=>new Promise(r=>setTimeout(r,ms));
/* Eine Sammlung: Stand vom Server und eigene, noch nicht bestätigte set(). Ohne Netz warten set() und gehen später blind raus, wie beim Original. */
function samm(p){if(K[p])return K[p];const s=K[p]={v:-1,docs:{},offen:{},L:[],an:0,cache:true,runde(){for(const l of s.L)l()}};return s}
async function lauf(p){const s=samm(p);if(s.an)return;s.an=1;for(;;){let neu=false;try{const r=await post({op:'seit',p,v:s.v});if(r.docs){s.docs=r.docs;s.v=r.v;neu=true}if(s.cache){s.cache=false;neu=true}}catch(e){if(!s.cache){s.cache=true;neu=true}}if(neu)s.runde();await warte(110)}}
const ds=(p,id,d,pend,cache)=>({id,exists:d!=null,data:()=>d==null?undefined:kopie(d),ref:doc(p+'/'+id),metadata:{hasPendingWrites:!!pend,fromCache:!!cache}});
async function sende(w,erw){return post({op:'schreib',w,erw})}
function doc(path){const i=path.lastIndexOf('/'),p=path.slice(0,i),id=path.slice(i+1);const setz=async(d,m)=>{if(d)pruef(d);d=d&&kopie(d);const s=samm(p);s.offen[id]=(s.offen[id]||[]).concat({d});s.runde();for(;;){try{await sende([[path,d,m]]);break}catch(e){if(e.code!=='unavailable'){s.offen[id].shift();s.runde();throw e}await warte(200)}}s.offen[id].shift();if(d)s.docs[id]=d;else delete s.docs[id];s.v=-1;s.runde()};
return{id,path,async get(){const r=await post({op:'lies',p:path});return Object.assign(ds(p,id,r.d),{v:r.v})},set:(d,o)=>setz(d,o&&o.merge),update:d=>setz(d,1),delete:()=>setz(null),onSnapshot(a,b){const cb=typeof a==='function'?a:b;let an=1;(async()=>{let alt;while(an){try{const r=await post({op:'lies',p:path}),j=JSON.stringify(r);if(j!==alt){alt=j;cb(ds(p,id,r.d))}}catch(e){}await warte(400)}})();return()=>{an=0}},collection:n=>col(path+'/'+n)}}
function col(p,wo){return{doc:id=>doc(p+'/'+id),limit:()=>col(p,wo),where:(f,_,w)=>col(p,d=>d&&d[f]===w),async get(){const r=await post({op:'seit',p,v:-1});return{docs:Object.keys(r.docs||{}).filter(k=>!wo||wo(r.docs[k])).sort().map(k=>ds(p,k,r.docs[k]))}},
onSnapshot(a,b,c){const o=typeof a==='function'?{}:a,cb=typeof a==='function'?a:b,s=samm(p);let alt,altC,an=1;const f=()=>{if(!an)return;const D=Object.assign({},s.docs),pend={};for(const id in s.offen){const q=s.offen[id];if(q.length){pend[id]=1;D[id]=q[q.length-1].d;if(D[id]==null)delete D[id]}}const j=JSON.stringify(D),m=j+JSON.stringify(pend)+s.cache;if(alt===undefined&&s.v<0&&!Object.keys(pend).length)return;if(o.includeMetadataChanges?m===altC:j===alt)return;alt=j;altC=m;cb({metadata:{fromCache:s.cache||s.v<0,hasPendingWrites:Object.keys(pend).length>0},docs:Object.keys(D).sort().map(k=>ds(p,k,D[k],pend[k],s.cache))})};s.L.push(f);lauf(p);setTimeout(f,5);return()=>{an=0;s.L.splice(s.L.indexOf(f),1)}}}}
const db={collection:col,async runTransaction(f){for(let i=0;i<5;i++){const E=[],W=[];const r=await f({async get(ref){const d=await ref.get();E.push([ref.path,d.v]);return d},set(ref,d,o){pruef(d);W.push([ref.path,kopie(d),!!(o&&o.merge)])},delete(ref){W.push([ref.path,null])}});if(!W.length)return r;const a=await sende(W,E);if(!a.streit)return r;await warte(30+Math.random()*60)}throw{code:'aborted'}}};
window.firebase={initializeApp(){},firestore:Object.assign(()=>db,{FieldValue:{increment:n=>n}})};window.__db=db})();"""
AUTH=r"""(()=>{const post=window.__post||(async o=>{const r=await fetch('http://127.0.0.1:__PORT__',{method:'POST',body:JSON.stringify(o)});return r.json()});const cbs=[];const mk=u=>u&&({uid:u,email:u+'@b.de',emailVerified:true,metadata:{creationTime:new Date().toUTCString()},getIdToken:async()=>'tok',reload:async()=>{let r;try{r=await post({op:'konto',uid:u})}catch(e){throw{code:'auth/network-request-failed'}}if(r.tot)throw{code:'auth/user-token-expired'}},reauthenticateWithCredential:async()=>{},delete:async()=>{await post({op:'kontoweg',uid:u});cur=null;localStorage.removeItem('__u');cbs.forEach(f=>f(null))}});
let cur=mk(localStorage.getItem('__u'));const a={languageCode:'de',get currentUser(){return cur},onAuthStateChanged(f){cbs.push(f);setTimeout(()=>f(cur),20)},async signOut(){cur=null;localStorage.removeItem('__u');cbs.forEach(f=>f(null))},async signInWithEmailAndPassword(m){const u=m.split('@')[0];localStorage.setItem('__u',u);cur=mk(u);cbs.forEach(f=>f(cur))}};
const authFn=()=>a;authFn.EmailAuthProvider={credential:()=>({})};Object.defineProperty(firebase,'auth',{value:authFn,configurable:true,writable:true});
if(__EMU__){const F=firebase.firestore;let db=null;Object.defineProperty(firebase,'firestore',{value:Object.assign(()=>{if(!db){db=F();const u=localStorage.getItem('__u');db.useEmulator('127.0.0.1',__EMU__,__REG__&&u?{mockUserToken:{sub:u,user_id:u,email:u+'@b.de',email_verified:true}}:{});window.__db=db}return db},{FieldValue:F.FieldValue}),configurable:true,writable:true})}})()"""
def fassung(k):
    # die Website, wie sie in einem bestimmten Stand war, z. B. cb13f9c = Version 33
    return subprocess.run(['git','-C',GIT,'show',k+':index.html'],capture_output=True,check=True).stdout.decode()
def alt30():
    # die letzte Fassung mit APP_VER = 30, also was auf der echten Website läuft
    r=subprocess.run(['git','-C',GIT,'show','aaa96f0:index.html'],capture_output=True); return r.stdout.decode() if r.returncode==0 else None
T_NEU="hkRein,setEntry,vorm,falte,kan,cfgEin,cfgMerge,flach,merkB,normCfg,defCfg,addDays,rtLege,RTK,bkMitWegen,persistJetzt,"
def seite(html,W,neu,g34=False):
    html=re.sub(r' integrity="[^"]*"','',html); i=html.index('</script>',html.index('firebase-firestore-compat.js'))+9
    js=('' if EMU else FIRE)+AUTH; html=html[:i]+'<script>'+js.replace('__PORT__',str(W.port)).replace('__EMU__',EMU or '0').replace('__REG__','1' if REG else '0')+'</script>'+html[i:]
    m="if (document.visibilityState === 'visible') setTimeout(chk, 600); });\n}\n})();"; assert html.count(m)==1
    return html.replace(m,m[:-5]+"window.__t={"+(T_NEU if neu else '')+('gesLeer,gesListe,gesDrin,ohneG,streaks,dayStatus,tageFest,cache,get sh(){return sh},' if g34 else '')+"checkBadges,get S(){return S},A,ui,touchCfg,touchM,addEntry,persist,markDirty,today,newId,busy,dirty,LS:()=>LS,sync:()=>syncState,FB,restoreData,backup,render};\n})();")
class Geraet:
    def __init__(s,b,W,name,uid='u1',alt=None,neu=None):
        s.name=name; s.W=W; s.alt=alt; s.ctx=b.new_context(viewport={'width':390,'height':844},service_workers='block',locale='de-DE',timezone_id='Europe/Berlin',bypass_csp=True,has_touch=True,reduced_motion='reduce')
        FB=os.path.join(WURZEL,'android-app','www','fb',''); kopf={'access-control-allow-origin':'*'}
        for f in ('app','firestore','auth'): s.ctx.route(f'**/firebase-{f}-compat.js',(lambda f:lambda r:r.fulfill(path=FB+f'firebase-{f}-compat.js',content_type='text/javascript',headers=kopf) if EMU and f!='auth' else r.fulfill(body='',content_type='text/javascript',headers=kopf))(f))
        s.html=seite(alt or open(os.path.join(WURZEL,'test','index.html'),encoding='utf-8').read(),W,not alt if neu is None else neu,not alt); s.ctx.route('**/test/',lambda r:r.fulfill(body=s.html,content_type='text/html'))
        # ohne Glas-Grafik und Endlos-Animationen: Hier zählen nur die Daten, das spart die halbe Zeit
        s.ctx.add_init_script("{const g=HTMLCanvasElement.prototype.getContext;HTMLCanvasElement.prototype.getContext=function(t,...a){return /webgl/.test(t)?null:g.call(this,t,...a)}}")
        s.ctx.add_init_script("window.__fehler=[];addEventListener('error',e=>__fehler.push(String(e.message)));addEventListener('unhandledrejection',e=>__fehler.push('Promise: '+(e.reason&&(e.reason.message||e.reason.code)||e.reason)))")
        s.pg=s.ctx.new_page(); s.F=[]; s.pg.goto(SITE+'v.txt'); s.ev("u=>{localStorage.clear();localStorage.setItem('ht-onb','1');localStorage.setItem('heimtraining-seen','999');if(u)localStorage.setItem('__u',u);else localStorage.setItem('heimtraining-v1:guest','1')}",uid); s.offen=False
    def ev(s,js,*a): return s.pg.evaluate(js,*a)
    def bis(s,js,ms=12000):
        try: s.pg.wait_for_function(js,timeout=ms,polling=50); return True
        except Exception: return False
    def los(s):
        # öffnen, ohne auf die Wolke zu warten (die Seite selbst kommt aus dem Handy-Speicher, wie beim Service Worker)
        s.pg.goto(SITE); s.offen=True; s.bis("()=>window.__t&&window.__db"+("&&__t.FB.user" if s.ev("!!localStorage.getItem('__u')") else '')); return s
    def ja(s,a=True):
        # Zustimmungsfenster ausfüllen und bestätigen, falls es kommt
        if not s.bis("()=>document.querySelector('#zust [data-a=zuOk]')",6000): return False
        s.pg.wait_for_timeout(150); [s.ev("k=>{const b=document.querySelector(`#zust [data-a=zuTog][data-k=${k}]`);if(b)b.click()}",k) for k in (('a','b') if a else ('b',))]; s.pg.wait_for_timeout(120); s.ev("()=>document.querySelector('#zust [data-a=zuOk]').click()"); s.ev("()=>{const b=document.querySelector('#zust [data-a=zuOhneDo]');if(b)b.click()}"); s.ev("()=>{const b=!__t.FB.user&&document.querySelector('#einr:not(.out) [data-a=einEnd]');if(b)b.click()}"); return True # seit 36 steht die Einrichtung sofort da: „Später“
    def bereit(s): s.los(); return s.bis("()=>__t.sync()==='ok'")
    def weg(s):
        if s.offen: s.F+=s.ev('window.__fehler||[]'); s.pg.goto(SITE+'v.txt') if s.an else s.pg.goto('about:blank')
        s.offen=False
    an=True
    def netz(s,an): s.an=an; s.ctx.set_offline(not an)
    def ruhe(s): return s.bis("()=>__t.sync()==='ok'&&!Object.values(__t.busy).some(Boolean)&&!Object.values(__t.dirty).some(Boolean)")
    def cfg(s): return s.ev('()=>JSON.parse(JSON.stringify(__t.S.cfg))')
    def zu(s): s.weg(); s.ctx.close()
