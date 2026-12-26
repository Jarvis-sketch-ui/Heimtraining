"""Die Person, die vormacht: läuft sie überall, räumt sie auf, und was passiert ohne 3D-Grafik, ohne Netz und bei „weniger Bewegung“?
HT_PLUS=300 python3 figur.py [bild.png]   (mit Bild: Übersicht aller Standbilder)"""
import sys,os,json,re,base64,io; T=os.path.dirname(os.path.abspath(__file__)); os.chdir(T); sys.path[:0]=[T,T+'/sim']
from basis import *
from PIL import Image
OK=[0,0]
def p_(n,b,x=''): OK[0 if b else 1]+=1; print('OK  ' if b else 'FEHL',n,x if not b else '')
TIPP="d=>{const b=document.createElement('button');Object.assign(b.dataset,d);b.style.cssText='position:fixed;opacity:0';document.body.append(b);b.click();b.remove()}"
ZAEHL="(()=>{const g=HTMLCanvasElement.prototype.getContext;window.__gl=[];HTMLCanvasElement.prototype.getContext=function(a,...r){const c=g.call(this,a,...r);if(c&&/webgl/.test(a)&&!window.__gl.includes(c))window.__gl.push(c);return c}})()"
OHNE="(()=>{const g=HTMLCanvasElement.prototype.getContext;HTMLCanvasElement.prototype.getContext=function(a,...r){return /webgl/.test(a)?null:g.call(this,a,...r)}})()"
D0=json.load(open('demo.json')); st={'test_users/u1/docs/cfg':D0['cfg']}; st.update({'test_users/u1/docs/m-'+k:{'u':v['u'],'e':v['e'],'del':v['del']} for k,v in D0['m'].items()}); st['test_users/u1/docs/hk']=D0.get('hk')
def neu(p,name,vor=None,ruhig=False):
    n=Nutzer(p,name,'2026-12-24',w=390,h=844,dark=True,store=json.loads(json.dumps(st)))
    if vor: n.pg.add_init_script(vor)
    if ruhig: n.pg.emulate_media(reduced_motion='reduce',color_scheme='dark')
    n.ev("()=>localStorage.setItem('heimtraining-seen','99')"); n.pg.reload(); n.heute('2026-12-24','17:00'); n.pg.wait_for_timeout(500); return n
auf=lambda n,k,w=3500:(n.ev(TIPP,{'a':'calEx','k':k}),n.pg.wait_for_timeout(w))
with sync_playwright() as p:
    n=neu(p,'Figur',ZAEHL); auf(n,'lieg'); L=lambda:n.ev("()=>{const e=document.querySelector('.fig3');return e?e.className:''}")
    p_('Person läuft',L()=='fig3 da',L())
    fehlt=n.ev("()=>{const h=[...document.scripts].map(s=>s.textContent).join('');const a=h.indexOf('const CX = {'),t=h.slice(a,h.indexOf('\\n};',a));return [...t.matchAll(/^\\s{2}(\\w+):\\s*\\[/gm)].map(m=>m[1]).filter(k=>!BEWEGUNG[k])}"); p_('Jede Übung hat eine Bewegung',not fehlt,fehlt)
    n.pg.click('.fig3 [data-v=true]'); n.pg.wait_for_timeout(400); p_('Fehler wird erklärt',len(n.pg.inner_text('.fgt'))>8)
    n.pg.click('.fig3 [data-v=false]'); n.pg.wait_for_timeout(200); p_('Richtig ohne Fehlertext',n.pg.inner_text('.fgt')=='')
    n.pg.click('.fig3 [data-f=p]'); p_('Anhalten',n.pg.get_attribute('.fig3 [data-f=p]','aria-label')=='Abspielen'); n.pg.click('.fig3 [data-f=p]')
    n.pg.click('.fig3 [data-f=l]'); p_('Halbes Tempo',n.pg.get_attribute('.fig3 [data-f=l]','aria-pressed')=='true'); n.pg.click('.fig3 [data-f=d]')
    for k in ('klimm','kr','hs','dips','lsit','kb','plank','burp','mu','pike','aus','pist'): n.ev(TIPP,{'a':'calEx','k':k}); n.pg.wait_for_timeout(250)
    n.pg.wait_for_timeout(1500); offen=n.ev("()=>window.__gl.filter(c=>!c.isContextLost()).length"); p_('12 Übungen schnell hintereinander: alte Bühnen sind zu',offen<=4,offen); p_('danach läuft genau eine',n.ev("()=>document.querySelectorAll('.fig3 canvas').length")==1)
    n.ev(TIPP,{'a':'close'}); n.pg.wait_for_timeout(5500); p_('Fenster zu: keine Person mehr',n.ev("()=>document.querySelectorAll('.fig3').length")==0); z=n.ev("()=>window.__gl.filter(c=>!c.isContextLost()).length"); p_('Fenster zu: Grafik freigegeben',z<offen or z<=2,(offen,z))
    if len(sys.argv)>1:
        B=n.ev("async()=>{const r={};for(const k of Object.keys(BEWEGUNG))r[k]=await FIGUR.bild(BEWEGUNG[k],{koerper:'m',farben:{akzent:'#8b7bff',hell:false},w:240,h:240});return r}"); M=Image.new('RGB',(12*150,-(-len(B)//12)*150),(20,20,24))
        for i,(k,b) in enumerate(B.items()): q=Image.open(io.BytesIO(base64.b64decode(b.split(',')[1]))).convert('RGBA').resize((146,146)); M.paste(q,(i%12*150,i//12*150),q)
        M.save(sys.argv[1]); print(list(B))
    p_('keine Meldungen',not n.F,n.F); n.zu()
    n=neu(p,'Ohne3D',OHNE); auf(n,'lieg',2500); p_('Ohne 3D-Grafik: gezeichnete Figur',n.ev("()=>!document.querySelector('.fig3')&&!!document.querySelector('#sheet svg.figur, #sheet .figur')")); p_('Ohne 3D-Grafik: keine Meldungen',not n.F,n.F); n.zu()
    n=neu(p,'Ruhig',None,True); auf(n,'lieg'); p_('Weniger Bewegung: steht still',n.pg.get_attribute('.fig3 [data-f=p]','aria-label')=='Abspielen'); a=n.pg.locator('.fgb').screenshot(); n.pg.wait_for_timeout(700); p_('Weniger Bewegung: Bild ruhig',a==n.pg.locator('.fgb').screenshot()); n.pg.click('.fig3 [data-f=p]'); p_('Weniger Bewegung: abspielen geht',n.pg.get_attribute('.fig3 [data-f=p]','aria-label')=='Anhalten'); n.zu()
print('Fertig:',OK[0],'gut,',OK[1],'schlecht'); sys.exit(1 if OK[1] else 0)
