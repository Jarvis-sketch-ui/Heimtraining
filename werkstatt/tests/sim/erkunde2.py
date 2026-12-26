from basis import *
B="()=>{const r=[...document.querySelectorAll('#sheet,#wo')].filter(e=>!e.hidden&&e.getClientRects().length).pop()||document.querySelector('#page');return [...r.querySelectorAll('[data-a],input,select,textarea')].filter(e=>e.getClientRects().length).map(e=>(e.dataset.a||e.tagName+'#'+e.id+'.'+(e.dataset.f||''))+Object.entries(e.dataset).filter(([k])=>!['a','f','glasTaste','glasZu'].includes(k)).map(([k,v])=>' '+k+'='+v).join('')+' „'+(e.innerText||e.value||e.placeholder||'').replace(/\\n/g,' ').slice(0,22)+'“')}"
with sync_playwright() as p:
    n=Nutzer(p,'Neu','2026-12-24',onb=False); n.ev("()=>localStorage.setItem('heimtraining-seen','999')"); n.heute('2026-12-24')
    def zeig(t,m=26): print('##',t); print('   '+' ; '.join(n.ev(B)[:m]))
    n.tab('plan'); zeig('Plan leer'); 
    for a in ('sample','planGen','planAsk'): print(a, n.da(f'[data-a={a}]'))
    n.tab('today'); n.k('[data-a=sample]',700); zeig('nach sample',30); n.k('[data-a=planGen]',600,muss=False); zeig('planGen')
    n.k('[data-a=close]',muss=False); n.k('[data-a=pAdd]',500,muss=False); zeig('pAdd'); n.k('[data-a=close]',muss=False)
    n.tab('today'); zeig('Heute',60); n.k('[data-a=woStart]',800,muss=False); zeig('Workout'); n.k('[data-a=woExit]',400,muss=False); zeig('nach woExit')
    n.tab('coach'); n.k('[data-a=ctab][data-k=training]',500); zeig('Coach Training'); n.k('[data-a=progPick]',600,muss=False); zeig('Programm'); n.k('[data-a=close]',muss=False)
    n.k('[data-a=profile]',500,muss=False); n.k('[data-a=ctab][data-k=koerper]',500); n.k('[data-a=pTog][data-k=prof]',400,muss=False); zeig('Körper',30); n.k('[data-a=profile]',500,muss=False); zeig('Profil'); print(n.F); n.zu()
