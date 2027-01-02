# Gemeinsame Hilfen für den 30-Tage-Test: Seite mit verschobener Uhr, Nachbau der Cloud, Prüfungen nach jedem Schritt
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); from geb import geb
import sys,os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
import pfad; from pfad import sync_playwright
pfad.AUTO=False
import json,re,datetime as D,os,time
URL='http://localhost:8765/test/'
UHR="""(()=>{window.__R=Date;const o=+(localStorage.getItem('__off')||0);if(!o)return;const R=Date;class N extends R{constructor(...a){if(a.length)super(...a);else super(R.now()+o)}static now(){return R.now()+o}}N.UTC=R.UTC;N.parse=R.parse;window.Date=N;})();"""
SCHLECHT=re.compile(r'\b(undefined|NaN|(?<!bis )null|Infinity|\[object|function ?\()\b|\[object')
class Nutzer:
    def __init__(s,p,name,start,w=390,h=844,dark=True,touch=True,store=None,ua=None,scale=1,onb=False,extra=None,csp=True,locale='de-DE',tz='Europe/Berlin'):
        s.b=p.chromium.launch(args=["--use-angle=swiftshader","--enable-unsafe-swiftshader","--proxy-server=direct://","--use-fake-device-for-media-stream","--use-fake-ui-for-media-stream"]); s.name=name; s.start=start
        kw=dict(viewport={"width":w,"height":h},device_scale_factor=scale,color_scheme='dark' if dark else 'light',service_workers='block',locale=locale,timezone_id=tz,has_touch=touch,bypass_csp=not csp); 
        if ua: kw['user_agent']=ua
        kw.update(extra or {}); s.ctx=s.b.new_context(**kw); s.ctx.route("**/fb/firebase-*",lambda r:r.abort()); s.ctx.add_init_script(UHR); s.ctx.add_init_script(path='./fbmock.js'); s.ctx.add_init_script(path='./auf.js'); s.ctx.add_init_script("window.__fehler=[];addEventListener('error',e=>__fehler.push(String(e.message)));addEventListener('unhandledrejection',e=>__fehler.push('Promise: '+(e.reason&&(e.reason.message||e.reason.code)||e.reason)))")
        s.pg=s.ctx.new_page(); s.F=[]; s.pg.on('console',lambda m:s.F.append(('konsole',m.text[:200])) if m.type=='error' and 'net::ERR' not in m.text and 'gstatic' not in m.text and 'WebGL' not in m.text else None); s.pg.on('dialog',lambda d:(s.F.append(('dialog',d.message)),d.dismiss()))
        [v.setdefault('ok',{'v':9,'t':1}) for k,v in (store or {}).items() if k.endswith('/cfg') and v]
        s.pg.goto(URL+'v.txt'); s.pg.evaluate("([st,o,onb])=>{localStorage.clear();if(onb){localStorage.setItem('ht-onb','1');localStorage.setItem('heimtraining-seen','999')}localStorage.setItem('__fbuser',JSON.stringify({uid:'u1',email:'a@b.de'}));localStorage.setItem('__fbstore',JSON.stringify(st));localStorage.setItem('__off',o)}",[store or {},0,not onb]); s.tag=None
    def heute(s,tag,uhr='16:30'):
        ziel=D.datetime.fromisoformat(f'{tag}T{uhr}:00').timestamp(); s.pg.goto(URL+'v.txt') if s.pg.url!=URL+'v.txt' else None; s.pg.evaluate("z=>localStorage.setItem('__off',Math.round(z*1000-(window.__R||Date).now()))",ziel); s.tag=tag; s.pg.goto(URL); s.pg.wait_for_timeout(900)
    def ev(s,js,*a): return s.pg.evaluate(js,*a)
    def k(s,sel,w=250,muss=True):
        r=s.ev("s=>{const e=[...document.querySelectorAll(s)].find(x=>x.offsetParent!==null||x.getClientRects().length);if(!e)return 0;e.click();return 1}",sel)
        if not r and muss and s.ev("()=>!!(window.__auf&&__auf())"): s.pg.wait_for_timeout(120); return s.k(sel,w,muss) # Bereich war eingeklappt
        if not r and muss: s.F.append((s.tag,'fehlt: '+sel))
        s.pg.wait_for_timeout(w); return r
    def da(s,sel): return s.ev("s=>[...document.querySelectorAll(s)].filter(x=>x.getClientRects().length).length",sel)
    def warte(s,sel,ms=9000,muss=True,weg=False):
        # wartet, bis die Stelle wirklich zu sehen ist (weg=True: bis sie verschwunden ist). Feste Zeiten passen nicht: Der Plan zum Beispiel wird mal schneller, mal langsamer gebaut
        t=time.time()+ms/1000
        while time.time()<t:
            if bool(s.da(sel))!=weg: return True
            s.pg.wait_for_timeout(60)
        if muss: s.F.append((s.tag,('geht nicht weg: ' if weg else 'kommt nicht: ')+sel))
        return False
    def auf(s,k,w=350):
        # klappt einen Abschnitt auf, falls er noch zu ist (Plan: ueb, plane; Fortschritt: woche, ziele, rang, rek, musk, mess, schlaf, lauf, gew, kal). mehr = „Mehr anzeigen“ auf der Startseite
        if s.da(f'[data-a=faltTog][data-k={k}][aria-expanded=false],[data-a=pTog][data-k={k}][aria-expanded=false]'): s.k(f'[data-a=faltTog][data-k={k}],[data-a=pTog][data-k={k}]',w); return 1
        return 0
    def tab(s,t,w=350): s.k(f'#nav [data-t={t}]',w)
    def text(s,sel='body'): return s.ev("s=>{const e=document.querySelector(s);return e?e.innerText:''}",sel)
    def store(s): return json.loads(s.ev("localStorage.getItem('__fbstore')"))
    def shot(s,n,**kw): s.pg.wait_for_timeout(350); f=f'sim/{n}.png'; s.pg.screenshot(path=f,**kw); return f
    def pruef(s,wo):
        r=s.ev("""()=>{const o={};const t=[...document.querySelectorAll('#page,#sheet,#wo,#auth,#toast')].filter(e=>e.getClientRects().length&&!e.hidden).map(e=>e.innerText).join('\\n');o.t=t;
          const W=innerWidth;o.breit=document.documentElement.scrollWidth>W+1?document.documentElement.scrollWidth:0;const pg=document.querySelector('#page');o.breit2=pg&&pg.scrollWidth>pg.clientWidth+1?pg.scrollWidth+'/'+pg.clientWidth:0;
          o.raus=[...document.querySelectorAll('#page *,#sheet *')].filter(e=>{if(!e.getClientRects().length)return 0;const r=e.getBoundingClientRect();if(!(r.right>W+1.5||r.left<-1.5)||r.width<4)return 0;for(let p=e.parentElement;p;p=p.parentElement){const c=getComputedStyle(p);if(/auto|scroll|hidden|clip/.test(c.overflowX))return 0}return 1}).slice(0,3).map(e=>e.className+':'+(e.innerText||'').slice(0,30));
          o.f=window.__fehler.splice(0);return o}""")
        m=SCHLECHT.search(r['t']); 
        if m: i=m.start(); s.F.append((s.tag,wo,'Text: …'+r['t'][max(0,i-50):i+40].replace('\n','|')))
        for f in r['f']: s.F.append((s.tag,wo,'JS: '+f[:200]))
        if r['breit'] or r['breit2'] or r['raus']: s.F.append((s.tag,wo,'zu breit',r['breit'],r['breit2'],r['raus']))
        return r['t']
    def zu(s): s.b.close()
def einrichten(n,alter,cm='',kg='',sex='',pu=10,goal='all',fok='ganz',tage=(0,2,4),dur=30,geraete=(),ber=('coach',),fertig=True,schritt=None):
    # Einrichtung (seit Version 36): Ziel, Schwerpunkt, Geburtsdatum, Liegestütze, Geräte, Tage, dann der Plan. schritt(name) wird vor jedem Weiter gerufen, zum Beispiel für ein Bild.
    # Größe, Gewicht, Geschlecht und die Bereiche fragt sie nicht mehr. Sie werden danach eingetragen, so wie man es in den Einstellungen tut
    S=schritt or (lambda x:0); W=lambda i: n.warte(f'#einr .ebar[aria-valuenow="{i}"]'); an=lambda q: n.ev("q=>document.querySelector('#einr '+q).getAttribute('aria-pressed')=='true'",q)
    n.warte('#einr [data-a=einSet][data-k=goal]'); S('goal'); n.k(f'#einr [data-a=einSet][data-k=goal][data-v={goal}]',120); W(2); n.pg.wait_for_timeout(300); n.k(f'#einr [data-a=einSet][data-k=fok][data-v={fok}]',120); W(3); n.pg.wait_for_timeout(300)
    geb(n.pg,alter); S('du'); n.k('#einr [data-a=einNext]',100); W(4); n.pg.wait_for_timeout(300); S('pu'); n.k(f'#einr [data-a=einSet][data-k=pu][data-v="{pu}"]',100); W(5); n.pg.wait_for_timeout(300)
    for g in geraete: n.k(f'#einr [data-a=einGer][data-k={g}]',80)
    S('geraete'); n.k('#einr [data-a=einNext]',100); W(6); n.pg.wait_for_timeout(300)
    for d in range(7):
        if an(f'[data-a=einTag][data-d="{d}"]')!=(d in tage): n.k(f'#einr [data-a=einTag][data-d="{d}"]',80)
    n.k(f'#einr [data-a=einSet][data-k=dur][data-v="{dur}"]',100); S('tage'); n.k('#einr [data-a=einNext]',100); n.warte('#einr [data-a=einOk]',20000); n.pg.wait_for_timeout(300)
    S('plan')
    if fertig: n.k('#einr [data-a=einOk]',300); n.k('#einr [data-a=aboNein]',300,False); n.warte('#einr',weg=True); nachtrag(n,cm,kg,sex,ber)
def nachtrag(n,cm='',kg='',sex='',ber=('coach',)):
    n.pg.wait_for_timeout(1500) # erst den Stand vom Server abwarten
    # über die Einstellungen: Bereiche und die Angaben, die die Einrichtung nicht mehr fragt
    tu=lambda a,**d: n.ev("([a,d])=>{const b=document.createElement('button');b.dataset.a=a;Object.assign(b.dataset,d);document.querySelector('#page').append(b);b.click();b.remove()}",[a,d]); alt=n.store()['test_users/u1/docs/cfg']['set']
    for k in ('coach','food','run','fr'):
        if bool(alt.get('aus_'+k))==(k in ber): tu('berTog',k=k); n.pg.wait_for_timeout(80)
    if cm or kg or sex:
        tu('profile'); n.warte('#sheet #sh-h')
        for k,v in (('h',cm),('kg',kg)):
            if v: n.pg.fill('#sh-'+k,str(v))
        n.k(f'#sheet [data-a=shSet][data-k=sex][data-v="{sex}"]',150); n.k('#sheet [data-a=profileSave]',500); n.k('#sheet [data-a=close]',300,False)
def tage(start,n): d=D.date.fromisoformat(start); return [(d+D.timedelta(i)).isoformat() for i in range(n)]
from PIL import Image
def bogen(L,name,sp=5,w=390,h=844,f=.6):
    W,H=int(w*f),int(h*f); z=(len(L)+sp-1)//sp; B=Image.new('RGB',(sp*(W+8),z*(H+8)),(70,20,30))
    for i,x in enumerate(L): B.paste(Image.open(x).convert('RGB').resize((W,H)),((i%sp)*(W+8),(i//sp)*(H+8)))
    B.save(f'sim/{name}.jpg',quality=85); return f'sim/{name}.jpg'

import subprocess,hashlib
def karten(ctx):
    # Kartendaten über den Umweg der Arbeitsumgebung holen und zwischenspeichern
    os.makedirs('/tmp/kacheln',exist_ok=True)
    def h(r):
        u=r.request.url; f='/tmp/kacheln/'+hashlib.md5(u.encode()).hexdigest()
        if not os.path.exists(f): subprocess.run(['curl','-s','-m','20','-o',f,'-D',f+'.h',u])
        try: b=open(f,'rb').read(); k=open(f+'.h').read().lower(); ct=[l.split(':',1)[1].strip() for l in k.split('\n') if l.startswith('content-type')][-1:]; enc=[l for l in k.split('\n') if l.startswith('content-encoding')]
        except Exception: return r.abort()
        r.fulfill(status=200,body=b,headers={'content-type':ct[0] if ct else 'application/octet-stream','access-control-allow-origin':'*',**({'content-encoding':'gzip'} if enc and 'gzip' in enc[-1] and b[:2]==b'\x1f\x8b' else {})})
    ctx.route('https://tiles.openfreemap.org/**',h)
