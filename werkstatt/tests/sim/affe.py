# Zufalls-Test: klickt alles an, tippt Unsinn ein und prüft nach jedem Schritt
from basis import *
import random,sys,collections
seeds=[int(x) for x in sys.argv[1].split(',')]; N=int(sys.argv[2]); leer=len(sys.argv)>3 and sys.argv[3]=='leer'
D0=json.load(open('demo.json')); st={}
if not leer: st={'test_users/u1/docs/cfg':D0['cfg']}; st.update({'test_users/u1/docs/m-'+k:{'u':v['u'],'e':v['e'],'del':v['del']} for k,v in D0['m'].items()}); st['test_users/u1/docs/hk']=D0.get('hk')
NEIN={'delAccDo','logout','fbGuest','fbLogin','aiSend','inviteShare','frShare','shareImg','uhrDatei','bkLoad','phPick','reload','updNow'}
WERT=['0','1','12','-5','99999','1e9','','abc','12,5','7.25','😀🏋️','Lä"ng<b>er Text ','2026-12-24','1:30','25:99','00:00']
JS="""(nein)=>{const lay=[['#auth',1],['#onb',1],['#unlock',1],['#wo',1],['#sheet',1]].map(([s])=>document.querySelector(s)).filter(e=>e&&!e.hidden&&e.getClientRects().length&&getComputedStyle(e).visibility!='hidden'&&+getComputedStyle(e).opacity>.2);
 const roots=lay.length?[lay[lay.length-1]]:[document.querySelector('#page'),document.querySelector('#nav'),document.querySelector('#zahn')||document.querySelector('[data-t=more]')&&document.querySelector('[data-t=more]').parentElement];
 const L=[];for(const r of roots)if(r)for(const e of r.matches&&r.matches('[data-a]')?[r]:r.querySelectorAll('[data-a],input,select,textarea'))if(e.getClientRects().length&&!nein.includes(e.dataset.a)&&!e.disabled)L.push(e);window.__L=L;return L.map(e=>[e.dataset.a||e.tagName.toLowerCase(),e.type||'',Object.entries(e.dataset).filter(([k])=>k!='a').map(([k,v])=>k+'='+v).join(','),(e.innerText||'').slice(0,20)])}"""
G=collections.Counter(); BESUCHT=collections.Counter()
with sync_playwright() as p:
    for sd in seeds:
        R=random.Random(sd); n=Nutzer(p,f'Affe{sd}','2026-12-24',store=st,w=R.choice([320,360,390,412]),h=R.choice([568,740,844,915]),dark=R.random()<.6); 
        if sd%2: n.ev("()=>localStorage.setItem('__fbadmin','1')")
        n.heute('2026-12-24',R.choice(['07:10','12:00','18:30','23:50'])); weg=[]; n.ev("()=>localStorage.setItem('heimtraining-seen','999')")
        for i in range(N):
            try: L=n.ev(JS,list(NEIN))
            except Exception as e: n.F.append(('Schritt',i,'Seite weg',str(e)[:120])); break
            if not L: n.k('#nav [data-t=today]',muss=False); n.ev("()=>{const s=document.querySelector('[data-a=close]');s&&s.click()}"); continue
            g=[1/(1+BESUCHT[(x[0],x[2][:24])]) for x in L]; j=R.choices(range(len(L)),g)[0]; a=L[j]; BESUCHT[(a[0],a[2][:24])]+=1; weg.append(a[0]+('('+a[2][:30]+')' if a[2] else ''))
            if a[0] in('input','select','textarea'):
                v=R.choice(WERT); n.ev("([j,v,q])=>{const e=__L[j];if(!e)return;if(e.type=='checkbox'||e.type=='radio'){e.click();return}if(e.tagName=='SELECT'){e.selectedIndex=Math.floor(q*e.options.length)}else{try{e.value=v}catch(x){}}e.dispatchEvent(new Event('input',{bubbles:true}));e.dispatchEvent(new Event('change',{bubbles:true}))}",[j,v,R.random()]); weg[-1]+='='+v
            else: n.ev("j=>{const e=__L[j];if(e)e.click?e.click():e.dispatchEvent(new MouseEvent('click',{bubbles:true,cancelable:true}))}",j)
            n.pg.wait_for_timeout(R.choice([60,60,120,350])); vor=len(n.F); 
            try: n.pruef('…'+' > '.join(weg[-4:]))
            except Exception as e: n.F.append(('Schritt',i,'prüfen ging nicht',str(e)[:100],weg[-3:])); break
            if len(n.F)>vor:
                for f in n.F[vor:]: G[str(f[2:])[:150]]+=1
        for f in n.F: print(sd,f)
        # nach dem Chaos: lädt die App noch?
        n.heute('2026-12-25'); t=n.pruef('nach Neuladen'); print(sd,'Ende: Startseite' , 'ok' if 'Heute' in t or 'Freitag' in t or '25. Dezember' in t else 'KAPUTT: '+t[:100]); n.zu()
print('--- Zusammenfassung'); [print(c,k) for k,c in G.most_common(40)]; print('verschiedene Knöpfe:',len({k[0] for k in BESUCHT}))
json.dump([list(k)+[v] for k,v in BESUCHT.items()],open(f'/tmp/besucht_{sys.argv[1]}.json','w'))
