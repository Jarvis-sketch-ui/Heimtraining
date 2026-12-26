"""Fenster von unten: jederzeit mit dem Finger greifbar, auch mitten im Auf- und Zugehen."""
import os, sys
T = os.path.dirname(os.path.abspath(__file__)); os.chdir(T); sys.path[:0] = [T, T + '/sim']
from basis import *
ok = []
def p(n, b, x=''): ok.append(b); print('OK ' if b else 'FEHLER', n, x)
D0 = json.load(open('demo.json')); ST = {'test_users/u1/docs/cfg': D0['cfg'], 'test_users/u1/docs/hk': D0.get('hk')}; ST.update({'test_users/u1/docs/m-' + k: {'u': v['u'], 'e': v['e'], 'del': v['del']} for k, v in D0['m'].items()})
with sync_playwright() as pw:
    n = Nutzer(pw, 'Fenster', '2026-12-24', store=ST, w=390, h=844); n.ev("()=>localStorage.setItem('heimtraining-seen','99')"); n.heute('2026-12-24', '17:00'); pg = n.pg
    c = pg.context.new_cdp_session(pg)
    def f(art, x=0, y=0): c.send('Input.dispatchTouchEvent', {'type': art, 'touchPoints': [] if art == 'touchEnd' else [{'x': x, 'y': y, 'id': 1}]})
    def wisch(x, a, b, schritte=8, ms=12, los=True):
        f('touchStart', x, a)
        for i in range(1, schritte + 1): f('touchMove', x, a + (b - a) * i / schritte); pg.wait_for_timeout(ms)
        if los: f('touchEnd')
    lage = lambda: n.ev("()=>{const w=document.querySelector('#sheetwrap'),r=document.querySelector('#sheet').getBoundingClientRect();return {weg:w.hidden,top:Math.round(r.top),klasse:document.body.classList.contains('sheet-open')}}")
    auf = lambda ms: (n.ev("()=>document.querySelector('#view .uebi').click()"), pg.wait_for_timeout(ms))
    n.tab('today'); auf(1800); ruhe = lage()['top']; p('Fenster steht', not lage()['weg'] and ruhe < 500, lage())
    wisch(195, ruhe + 14, ruhe + 330); pg.wait_for_timeout(700); p('Wegwischen schließt', lage()['weg'] and not lage()['klasse'], lage())
    auf(900); wisch(195, ruhe + 14, ruhe + 60, 8, 40); pg.wait_for_timeout(900); p('Kurzes Ziehen federt zurück', not lage()['weg'] and abs(lage()['top'] - ruhe) < 3, lage())
    wisch(195, ruhe + 14, ruhe + 200, 8, 20, False); m = lage(); p('Folgt dem Finger', abs(m['top'] - ruhe - 186) < 12, m); f('touchMove', 195, ruhe + 20); pg.wait_for_timeout(120); f('touchEnd'); pg.wait_for_timeout(700); p('Zurückgeschoben bleibt offen', not lage()['weg'], lage())
    n.ev("()=>document.querySelector('#sheetwrap').click()"); pg.wait_for_timeout(700); p('Tipp daneben schließt', lage()['weg'])
    n.ev("()=>document.querySelector('#view .uebi').click()"); pg.wait_for_timeout(90); m = lage()['top']; y = min(820, m + 20); wisch(195, y, min(842, y + 200), 5, 8); pg.wait_for_timeout(700); p('Im Aufgehen weggewischt', lage()['weg'], (m, lage()))
    auf(900); m = n.ev("""()=>new Promise(r=>{const w=document.querySelector('#sheetwrap'),s=document.querySelector('#sheet');w.click();setTimeout(()=>{const y=s.getBoundingClientRect().top;
      const t=(a,q)=>{const o=new Touch({identifier:7,target:s,clientX:190,clientY:q});s.dispatchEvent(new TouchEvent(a,{bubbles:true,cancelable:true,touches:a==='touchend'?[]:[o],changedTouches:[o]}))};
      t('touchstart',y+20);let i=0;const h=setInterval(()=>{t('touchmove',y+20-(++i)*25);if(i>7){clearInterval(h);t('touchend',0);r(Math.round(y))}},14)},70)})"""); pg.wait_for_timeout(800); p('Im Zugehen gefangen, wieder offen', m > ruhe + 20 and not lage()['weg'] and lage()['klasse'] and abs(lage()['top'] - ruhe) < 3, (m, lage()))
    n.ev("()=>document.querySelector('#sheetwrap').click()"); pg.wait_for_timeout(700)
    # Liste im Fenster scrollt normal
    n.ev("()=>document.querySelector('#ringsCard').click()"); pg.wait_for_timeout(900)
    z = lambda: n.ev("()=>{const z=document.querySelector('#zoom');return {an:z.classList.contains('on'),top:Math.round(z.getBoundingClientRect().top),offen:document.body.classList.contains('zoom-open')}}")
    r = z(); p('Detailkarte offen', r['an'], r); wisch(195, r['top'] + 14, r['top'] + 60, 8, 40); pg.wait_for_timeout(800); p('Detailkarte federt zurück', z()['an'] and abs(z()['top'] - r['top']) < 3, z())
    wisch(195, r['top'] + 14, r['top'] + 420); pg.wait_for_timeout(800); p('Detailkarte weggewischt', not z()['an'] and not z()['offen'], z())
    n.ev("()=>document.querySelector('#ringsCard').click()"); pg.wait_for_timeout(120); wisch(195, 400, 780, 6, 8); pg.wait_for_timeout(900); p('Detailkarte im Aufgehen weggewischt', not z()['an'], z())
    n.ev("()=>document.querySelector('#ringsCard').click()"); pg.wait_for_timeout(900); n.ev("()=>document.querySelector('.zx').click()"); pg.wait_for_timeout(700); p('Detailkarte mit Kreuz zu', not z()['an'], z())
    p('keine Fehler', not n.F, n.F); n.zu()
sys.exit(0 if all(ok) else 1)
