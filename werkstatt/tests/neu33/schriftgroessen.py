"""Jede Stelle der App in jeder Schriftgröße: nichts überlappt, nichts ragt aus Knopf, Karte oder Kreis.
Aufruf: python3 schriftgroessen.py [breite:schrift …], ohne Angabe alle. Ergänzt die Maße aus liste19.py um Kreise, Diagramme und Knöpfe."""
import sys, os, re; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import liste19 as L
from liste19 import *
KREIS = r"""()=>{const o=[],R=__OBEN__,da=e=>e.getClientRects().length&&e.checkVisibility({opacityProperty:true,visibilityProperty:true})&&!e.closest('[inert]'),kurz=t=>t.trim().replace(/\s+/g,' ').slice(0,30);
const texte=E=>{const w=document.createTreeWalker(E,4),A=[];while(w.nextNode()){const k=w.currentNode,e=k.parentElement;if(!k.data.trim()||!da(e)||e.closest('script,style,select,.sr,.odo'))continue;const g=document.createRange();g.selectNodeContents(k);for(let r of g.getClientRects()){let o=r.top,u=r.bottom;for(let q=e;q&&q!==document.body;q=q.parentElement)if(/auto|scroll/.test(getComputedStyle(q).overflowY)){const b=q.getBoundingClientRect();o=Math.max(o,b.top);u=Math.min(u,b.bottom)}if(r.width>1&&r.height>1&&u-o>r.height*.6)A.push([r,kurz(k.data),e])}}return A};
// Kreise: die Ecken der Buchstaben (ohne den Luftraum der Zeile) bleiben im Loch des Rings
for(const q of R.querySelectorAll('.kr,.dring,.mring .dring,.w-ring .dring')){if(!da(q))continue;const v=q.querySelector('svg'),c=v&&v.querySelector('circle');if(!c)continue;const b=v.getBoundingClientRect(),vb=v.viewBox.baseVal,f=b.width/vb.width,sw=parseFloat(getComputedStyle(c).strokeWidth)||0,cx=b.left+(c.cx.baseVal.value-vb.x)*f,cy=b.top+(c.cy.baseVal.value-vb.y)*f,ri=(c.r.baseVal.value-sw/2)*f;
for(const [r,t] of texte(q)){if(q.matches('.kr')&&r.top>b.bottom)continue;const h=r.height*.26;for(const [x,y] of [[r.left,r.top+h],[r.right,r.top+h],[r.left,r.bottom-h],[r.right,r.bottom-h]])if(Math.hypot(x-cx,y-cy)>ri+1){o.push('ragt in den Ring: '+t+' um '+Math.round(Math.hypot(x-cx,y-cy)-ri));break}}}
// Diagramme: Beschriftungen berühren sich nicht und bleiben im Bild
for(const v of R.querySelectorAll('svg')){if(!da(v)||!v.querySelector('text'))continue;const b=v.getBoundingClientRect(),A=[...v.querySelectorAll('text')].filter(t=>da(t)&&t.textContent.trim()).map(t=>[t.getBoundingClientRect(),kurz(t.textContent)]);A.forEach(([r,t],i)=>{if(r.left<b.left-3||r.right>b.right+3)o.push('Diagramm: ragt hinaus: '+t);for(let j=i+1;j<A.length;j++){const s=A[j][0],x=Math.min(r.right,s.right)-Math.max(r.left,s.left),y=Math.min(r.bottom,s.bottom)-Math.max(r.top,s.top);if(x>1&&y>Math.min(r.height,s.height)*.3)o.push('Diagramm: überlappt: '+t+' / '+A[j][1])}})}
// Knöpfe und Karten: Text bleibt darin, fremde Knöpfe liegen nicht auf Text
const weg=(q,y)=>{for(let p=q.parentElement;p&&p!==document.body;p=p.parentElement)if(/auto|scroll|hidden/.test(getComputedStyle(p).overflowY)){const b=p.getBoundingClientRect();if(y<b.top||y>b.bottom)return 1}return 0}; /* unter die Kopfzeile gescrollt: nicht zu sehen */
const roll=e=>{for(let p=e;p&&p!==document.body;p=p.parentElement){const c=getComputedStyle(p);if(/auto|scroll/.test(c.overflowX)&&p.scrollWidth>p.clientWidth+1)return 1}return 0},A=texte(R).filter(a=>!a[2].closest('svg')),B=[...R.querySelectorAll('button,.btn,input,textarea,.st,.card')].filter(da);
for(const [r,t,e] of A){const k=e.closest('button,.btn,.st,.card');if(k&&!roll(e)){const b=k.getBoundingClientRect(),l=r.height*.2;if(r.left<b.left-1.5||r.right>b.right+1.5||r.top+l<b.top-1.5||r.bottom-l>b.bottom+1.5)o.push('ragt aus '+(k.dataset.a||k.className||k.tagName)+': '+t)}
for(const q of B){if(q.matches('.card')||q.contains(e)||e.contains(q)||getComputedStyle(q).position==='fixed'||roll(e))continue;const b=q.getBoundingClientRect(),x=Math.min(r.right,b.right)-Math.max(r.left,b.left),y=Math.min(r.bottom,b.bottom)-Math.max(r.top,b.top);if(x>3&&y>r.height*.3){if(getComputedStyle(q.offsetParent||q).position==='sticky'||q.closest('.wbar,.efuss,[style*=sticky]'))continue;const m=document.elementFromPoint(Math.max(r.left,b.left)+x/2,Math.max(r.top,b.top)+y/2);if(m&&(q.contains(m)||e.contains(m)&&!weg(q,Math.max(r.top,b.top)+y/2)))o.push('Knopf „'+kurz(q.innerText||q.value||q.getAttribute('aria-label')||'')+'“ liegt auf: '+t)}}}
return [...new Set(o)].slice(0,12)}""".replace('__OBEN__', OBEN)
L.MASS = '()=>[...new Set([...(' + L.MASS + ')(),...(' + KREIS + ')()])]'
def offen(p, w, s):
    # volle Testdaten, jeder zugeklappte Abschnitt aufgeklappt, alle Reiter von Fortschritt, Coach, Essen und Plan
    D0 = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'sim', 'demo.json') if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'sim', 'demo.json')) else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'demo.json')))
    c = D0['cfg']; c.setdefault('set', {}).update({'st_' + k: 1 for k in re.findall(r"\b(?:falt|dk)\('(\w+)'", open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'index.html'), encoding='utf-8').read())})
    c['ok'] = {'v': 9, 't': 1}; st = {**PRO, 'test_users/u1/docs/cfg': c, 'test_users/u1/docs/hk': D0.get('hk'), 'test_config/app': {'u': 1, 'pay': False}}; st.update({'test_users/u1/docs/m-' + k: {'u': v['u'], 'e': v['e'], 'del': v['del']} for k, v in D0['m'].items()})
    u = U(p, st, tag='2026-12-24', w=w, h=700 if w < 350 else 844, **({'schrift': s} if s != 1 else {})); u.pg.wait_for_timeout(700); F = {}
    for t in SEITEN:
        seite(u, t); n = 0
        for i in range(25):
            z = u.ev("()=>{const b=[...document.querySelectorAll('#page [aria-expanded=false]:not(#gear *)')].find(b=>!window.__ausg?.has(b.dataset.k+b.dataset.id+b.textContent));if(!b)return 0;(window.__ausg=window.__ausg||new Set()).add(b.dataset.k+b.dataset.id+b.textContent);b.click();return 1}")
            if not z: break
            n += 1; u.pg.wait_for_timeout(60)
        u.pg.wait_for_timeout(1000); r = u.ev(L.MASS); u.pg.set_viewport_size({'width': w, 'height': 4200}); u.pg.wait_for_timeout(250); L.BILD and u.pg.screenshot(path=f'sim/offen-{t.replace("/", "_")}-{w}-{s:g}.png'); u.pg.set_viewport_size({'width': w, 'height': 700 if w < 350 else 844}); r and F.update({f'{t} ({n} auf)': r[:6]})
    [ok('Aufgeklappt, ' + k, False, v) for k, v in F.items()]; ok('alle Abschnitte aufgeklappt, nichts überlappt', not F); u.fehler(); u.zu()
ALLE = ['390:1', '390:1.2', '390:1.4', '390:1.7', '390:2', '320:1', '320:1.3', '430:1.15']
if __name__ == '__main__':
    with sync_playwright() as p:
        for x in sys.argv[1:] or ALLE:
            nur = x.endswith('+'); w, s = x.rstrip('+').split(':'); s = float(s); L.PUNKT[0] = f'{w}×{s:g}'; t = time.time()
            nur or formate(p, [(int(w), 700 if int(w) < 350 else 844)], **({'schrift': s} if s != 1 else {})); offen(p, int(w), s); print(f'    {time.time() - t:.0f} s', flush=True)
    print('alles in Ordnung' if not L.schlecht else f'{len(L.schlecht)} FEHLER'); sys.exit(1 if L.schlecht else 0)
