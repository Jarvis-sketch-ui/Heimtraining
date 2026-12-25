from basis import *
B="()=>{const r=[...document.querySelectorAll('#sheet,#wo')].filter(e=>!e.hidden&&e.getClientRects().length).pop()||document.querySelector('#page');return [...r.querySelectorAll('[data-a],input,select,textarea')].filter(e=>e.getClientRects().length).map(e=>(e.dataset.a||e.tagName+'#'+e.id+'.'+(e.dataset.f||''))+Object.entries(e.dataset).filter(([k])=>!['a','f','glasTaste','glasZu'].includes(k)).map(([k,v])=>' '+k+'='+v).join('')+' „'+(e.innerText||e.value||e.placeholder||'').replace(/\\n/g,' ').slice(0,22)+'“')}"
with sync_playwright() as p:
    n=Nutzer(p,'Neu','2026-12-28',onb=False); n.ev("()=>{localStorage.setItem('heimtraining-seen','999');localStorage.setItem('__fbadmin','1')}"); n.heute('2026-12-28')
    def zeig(t,m=30): print('##',t); print('   '+' ; '.join(n.ev(B)[:m]))
    n.k('[data-a=sample]',900); L=[n.shot('w0')]; print('Vorhanden:',{a:n.da(f'[data-a={a}]') for a in ('woStart','rtStart','rtToWorkout','log','calSk','adjOpen','moveDo')}); n.k('[data-a=woStart]',1200); zeig('Workout 1'); L.append(n.shot('w1'))
    for i in range(6):
        for a in ('woDone','woRate','woSkip','restStop'):
            if n.da(f'#wo [data-a={a}]'): n.k(f'#wo [data-a={a}]',500); break
        zeig(f'Schritt {i} ({a})',14); L.append(n.shot(f'w2{i}'))
    n.k('[data-a=woExit]',500,muss=False); zeig('woExit'); L.append(n.shot('w3')); n.k('[data-a=woClose]',500,muss=False); zeig('danach',10); L.append(n.shot('w4'))
    n.heute('2026-12-28','18:00'); n.k('[data-a=runNew]',500); zeig('Lauf eintragen'); L.append(n.shot('w5')); n.k('[data-a=close]'); n.ctx.grant_permissions(['geolocation']); n.ctx.set_geolocation({'latitude':48.77,'longitude':9.18,'accuracy':8}); n.k('[data-a=runLive]',700); zeig('GPS'); L.append(n.shot('w6')); n.k('[data-a=lvStart]',900); zeig('GPS läuft'); L.append(n.shot('w7'))
    print(n.F); print(bogen(L,'wo',7)); n.zu()
