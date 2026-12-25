from basis import *
with sync_playwright() as p:
    n=Nutzer(p,'Neu','2026-12-24',onb=True); n.heute('2026-12-24')
    B="()=>[...document.querySelectorAll('[data-a],input,select,textarea')].filter(e=>e.getClientRects().length).map(e=>(e.dataset.a||e.tagName+'#'+e.id+'.'+(e.dataset.f||''))+Object.entries(e.dataset).filter(([k])=>k!='a'&&k!='f').map(([k,v])=>' '+k+'='+v).join('')+' „'+(e.innerText||e.placeholder||'').replace(/\\n/g,' ').slice(0,26)+'“')"
    print(n.text('body')[:900].replace('\n',' | ')); print('\n'.join(n.ev(B)[:40])); n.shot('a1'); print(n.F)
