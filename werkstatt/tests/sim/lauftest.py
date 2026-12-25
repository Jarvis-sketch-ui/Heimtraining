from basis import *
import math,random,sys
W,H,dark,karte=390,844,(sys.argv[1] if len(sys.argv)>1 else 'd')=='d',len(sys.argv)>2 and sys.argv[2]=='karte'
FAKE="""(()=>{let cb=null,id=0,t=Date.now();window.__gps=(L)=>{for(const p of L)cb&&cb({timestamp:p[0],coords:{latitude:p[1],longitude:p[2],accuracy:p[3],altitude:p[4],speed:p[5]}})};Object.defineProperty(navigator,'geolocation',{value:{watchPosition(a){cb=a;return ++id},clearWatch(){cb=null},getCurrentPosition(){}},configurable:true});window.__gesagt=[];const S={cancel(){},getVoices:()=>[],speak(u){__gesagt.push(u.text)}};Object.defineProperty(window,'speechSynthesis',{value:S,configurable:true});window.SpeechSynthesisUtterance=function(t){this.text=t}})()"""
G=48.7758; C=math.cos(math.radians(G)); R=random.Random(3)
def pos(m):
    # Runde durch den Rosensteinpark: Ellipse 1,9 km
    a=m/1900*2*math.pi; return G+.0125+ (300*math.sin(a)+60*math.sin(3*a))/110574, 9.1980+(330*math.cos(a)+40*math.cos(2*a))/(111320*C)
D0=json.load(open('demo.json')); st={'test_users/u1/docs/cfg':D0['cfg']}; st.update({'test_users/u1/docs/m-'+k:{'u':v['u'],'e':v['e'],'del':v['del']} for k,v in D0['m'].items()})
with sync_playwright() as p:
    n=Nutzer(p,'Lauf','2026-12-24',w=W,h=H,dark=dark,scale=2,store=st); n.ctx.add_init_script(FAKE); karten(n.ctx); n.ev("()=>{localStorage.setItem('__fbadmin','1');localStorage.setItem('heimtraining-seen','32')}"); n.heute('2026-12-24','15:00'); n.k('[data-a=close]',300,False); L=[]
    n.k('[data-a=runLive]',500); L.append(n.shot('l0')); T=n.ev("Date.now()"); fix=lambda i,m,v=3.1: [T+i*1000,*[x+R.gauss(0,1.2)/110574 for x in pos(m)],R.choice([5,6,8]),290+12*math.sin(m/500),v]
    n.ev("L=>__gps(L)",[fix(0,0),fix(1,0)]); n.pg.wait_for_timeout(700)
    if karte: n.k('[data-a=karteAn]',9000); L.append(n.shot('l0k')); print('Karte geladen:',n.ev("()=>!!document.querySelector('#lf-map.da canvas')"),n.text('#lf-kf'))
    n.k('[data-a=lfZiel][data-v=k3]',200); L.append(n.shot('l1')); n.k('[data-a=lfStart]',400); L.append(n.shot('l2')); n.pg.wait_for_timeout(3300); T=n.ev("Date.now()"); i=0; m=0
    def lauf(sek,v=3.1):
        global i,m; F=[]
        for _ in range(sek): i+=1; m+=v+(R.gauss(0,.15) if v else 0); F.append(fix(i,m,v))
        n.ev("L=>__gps(L)",F); n.pg.wait_for_timeout(700)
    lauf(200); L.append(n.shot('l3')); lauf(500); n.pruef('beim Laufen'); L.append(n.shot('l4')); print('gesagt:',n.ev("__gesagt")); print('echt',round(m),'App',n.text('#lf-km'),n.text('#lf-t'),n.text('#lf-p'),n.text('#lf-d'))
    n.k('[data-a=lfTasche]',500); L.append(n.shot('l5')); n.ev("()=>{const b=document.querySelector('[data-halt]');b.dispatchEvent(new PointerEvent('pointerdown',{bubbles:true}))}"); n.pg.wait_for_timeout(1500); print('entsperrt:',n.da('#ltasche')==0)
    lauf(25,0); L.append(n.shot('l6')); print('steht:',n.text('#lf-h')); lauf(120,3.4); n.k('[data-a=lfPause]',400); L.append(n.shot('l7'))
    # Absturz mitten im Lauf
    n.ev("()=>dispatchEvent(new Event('pagehide'))"); n.pg.reload(); n.pg.wait_for_timeout(4200); L.append(n.shot('l8')); print('gerettet:',n.text('#sheet')[:160].replace('\n',' ')); n.k('[data-a=rettWeiter]',600); n.k('[data-a=lfWeiter]',300); lauf(180,3.3); n.pg.wait_for_timeout(500); km=n.text('#lf-km'); n.k('[data-a=lfPause]',200); n.k('[data-a=lfEnde]',1200); n.pruef('Ergebnis'); L.append(n.shot('l9')); print('Ergebnis:',n.text('#lauf')[:300].replace('\n',' | '))
    n.k('[data-a=lfSpeich]',1500); n.pg.wait_for_timeout(7000 if karte else 1500); n.k('#unlock [data-a=unlockOk]',500,False); n.pruef('Detail'); L.append(n.shot('l10')); s=n.store(); r=[x for x in s['test_users/u1/docs/cfg']['runs'] if x.get('rt')]; print('gespeichert:',r, 'Strecke in der Cloud:',[ (k,len(v['p'])) for k,v in s.items() if '/routes/' in k]); print('Rest im Speicher weg:',n.ev("()=>!Object.keys(localStorage).some(k=>k.includes(':lauf'))"),'echt',round(m))
    n.k('#sheet [data-a=close]',500); n.tab('stats',900); n.ev("()=>{const e=[...document.querySelectorAll('h2')].find(h=>/Joggen/.test(h.innerText));e&&e.scrollIntoView({block:'start'})}"); n.pruef('Statistik'); L.append(n.shot('l11'))
    n.k('[data-a=laufAn]',900); n.k('[data-a=runEdit]',500); n.k('[data-a=runDel]',900); s=n.store(); print('gelöscht, Strecke weg:',not [k for k in s if '/routes/' in k]); print(n.F); print(bogen(L,'lauf_'+('d' if dark else 'l')+('k' if karte else ''),7,W,H,.62)); n.zu()
