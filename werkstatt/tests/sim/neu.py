from basis import *
with sync_playwright() as p:
    n=Nutzer(p,'Neu','2026-12-24',onb=True,scale=2); n.ev("()=>localStorage.removeItem('__fbuser')"); n.heute('2026-12-24'); L=[]
    n.pg.wait_for_timeout(1200); L.append(n.shot('n0')); print('AUTH:',n.text('#auth')[:500].replace('\n',' | '))
    n.k('[data-a=fbMode][data-m=signup]'); L.append(n.shot('n1')); print('SIGNUP:',n.text('#auth')[:600].replace('\n',' | '))
    n.k('[data-a=fbMode][data-m=login]',muss=False); n.k('[data-a=fbGuest]'); n.pg.wait_for_timeout(900)
    for i in range(12):
        t=n.pruef(f'Onboarding {i}'); s=n.text('#onb') or ''; L.append(n.shot(f'n2{i:02d}')); 
        print(i,'|',(s or t)[:260].replace('\n',' | ')); btn=n.ev("()=>[...document.querySelectorAll('#onb [data-a],#onb input')].filter(e=>e.getClientRects().length).map(e=>(e.dataset.a||e.tagName)+' '+(e.dataset.k||'')+(e.dataset.v||'')+' „'+(e.innerText||e.placeholder||'').slice(0,20)+'“')"); print('   ',btn[:14])
        if not btn: break
        n.ev("()=>{const b=[...document.querySelectorAll('#onb [data-a]')].filter(e=>e.getClientRects().length&&!/Überspringen|Zurück/.test(e.innerText)).pop();b&&b.click()}"); n.pg.wait_for_timeout(700)
    print(n.F); print(bogen(L,'neu',6)); n.zu()
