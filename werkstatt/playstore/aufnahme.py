"""Nimmt die Bildschirme der Android-App für den Play Store auf, mit erfundenen Beispieldaten.

    python3 werkstatt/playstore/aufnahme.py daten           Beispieldaten erzeugen (einmal)
    python3 werkstatt/playstore/aufnahme.py roh coach essen  diese Bildschirme aufnehmen, ohne Namen alle

Vorher: python3 android-app/bauen.py test und bash werkstatt/tests/srv.sh. Ergebnis in werkstatt/aus/playstore/ (git ignoriert den Ordner)."""
import sys, os, json, math
from zoneinfo import ZoneInfo
ORT = os.path.dirname(os.path.abspath(__file__)); WERK = os.path.dirname(ORT); AUS = WERK + '/aus/playstore/'; os.makedirs(AUS, exist_ok=True)
sys.path[:0] = [WERK + '/tests', WERK + '/tests/nativ', WERK + '/tests/sim']
from basis2 import *
STRECKE = json.load(open(ORT + '/strecke.json')); DATEN = AUS + 'daten.json'; CFG = 'test_users/u1/docs/cfg'; M = 'test_users/u1/docs/m-2027-01'
# Fester Zufall, damit die Beispieldaten jedes Mal gleich sind
ZUFALL = "(()=>{let a=SAAT;Math.random=()=>{a|=0;a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}})();"
# In der Android-App zeigt das Handy Roboto
SCHRIFT = "addEventListener('DOMContentLoaded',()=>{const s=document.createElement('style');s.textContent=':root{--font:Roboto,sans-serif!important;--round:Roboto,sans-serif!important;--safe-area-inset-top:34px;--safe-area-inset-bottom:20px}#toast{display:none!important}';document.head.append(s)})"
# Läuft die Strecke mit 1 Punkt pro Sekunde ab, jeder Kilometer etwas anders schnell
LAUF = """([P,v,n])=>{const N=__nat,d=N.dienst;if(!d)return 0;const R=6371000,g=Math.PI/180,abst=(a,b)=>Math.hypot((b[0]-a[0])*g*R,(b[1]-a[1])*g*R*Math.cos(a[0]*g));const T=[.955,1,1.035,.97,.985,1.045,.99,1.06,1.02,1];let k=1,weg=0,t=d.start,a=P[0].slice();
  while(k<P.length&&d.P.length<n){const km=weg/1000,i=Math.min(T.length-2,km|0);let s=v*(T[i]+(T[i+1]-T[i])*Math.min(1,km-i))*(1+.02*Math.sin(d.P.length/70)),l;const jetzt=s;weg+=s;while(k<P.length&&(l=abst(a,P[k]))<=s){s-=l;a=P[k].slice();k++}if(k<P.length){l=abst(a,P[k]);a=[a[0]+(P[k][0]-a[0])*s/l,a[1]+(P[k][1]-a[1])*s/l]}t+=1000;d.P.push([t,a[0]+(Math.random()-.5)*8e-6,a[1]+(Math.random()-.5)*1.2e-5,5,34+3*Math.sin(d.P.length/200),jetzt+(Math.random()-.5)*.3])}N.sende('Lauf','neu',{n:d.P.length});return [d.P.length,k,P.length]}"""

def handy(p, tag, uhr, store, saat=7, w=412, h=892, scale=2.625, dark=True):
    u = Handy(p, 'store', tag, store=store, dark=dark, w=w, h=h, scale=scale); u.ctx.add_init_script(ZUFALL.replace('SAAT', str(saat))); u.ctx.add_init_script(SCHRIFT); u.ctx.route('**/favicon.ico', lambda r: r.abort())
    u.heute(tag, uhr); u.ev("()=>localStorage.setItem('heimtraining-seen','999')"); u.pg.wait_for_timeout(2600); return u

def daten(p):
    u = handy(p, '2027-01-21', '10:00', {CFG: {'u': 1, 'ok': {'v': 1, 't': 1}}}, saat=int(os.environ.get('SAAT') or 7), scale=1)
    u.k('#einr .eskip', 900, muss=False); u.k('[data-a=einEnd]', 900, muss=False); u.k('#tour .tkarte.mitte .btn:not(.primary)', 500, muss=False)
    u.ev("()=>{const b=document.createElement('button');b.dataset.a='demoDo';document.body.append(b);b.click();b.remove()}")
    for _ in range(40):
        u.pg.wait_for_timeout(500); st = u.store()
        if st[CFG].get('supp') and any(k.endswith('/hk') for k in st) and M in st: break
    u.zu(); c = st[CFG]
    # dabei seit Herbst, sonst zählen die Wochen davor nur als „extra“
    c['set']['start'] = 1793000000000
    for m in c['set'].get('tage', {}).get('t', {}).values(): m.update({k: v[1:] for k, v in m.items() if isinstance(v, str) and v[:1] == '-'})
    # keine fremden Marken in den Bildern
    for s, n in zip(c['supp'], ('Eiweißpulver', 'Kreatin', 'Magnesium')): s['name'] = n
    e = st[M]['e']; T = lambda d, h, m: int(D.datetime.fromisoformat(f'{d}T{h:02d}:{m:02d}:00').replace(tzinfo=ZoneInfo('Europe/Berlin')).timestamp() * 1000)
    fehlt = lambda d: not any(x['d'] == d for x in e)
    def wie(neu, alt): e.extend(dict(x, id=f's{len(e) + i}', d=neu, t=T(neu, 17, 5) + i * 150000) for i, x in enumerate([x for x in e if x['d'] == alt]))
    for neu, alt in (('2027-01-18', '2027-01-11'), ('2027-01-19', '2027-01-12'), ('2027-01-20', '2027-01-06'), ('2027-01-21', '2027-01-14')):
        if fehlt(neu): wie(neu, alt); print('ergänzt', neu, 'wie', alt, sum(x['d'] == neu for x in e))
    # Freitag: mitten im Training
    pl = {x['x']: x for x in c['plan']['4']}; z = T('2027-01-22', 16, 48)
    for x, v, f in (('pu', 21, 2), ('pu', 19, 2), ('pu', 18, 3), ('kb', 24, 2), ('kb', 22, 2)): e.append({'id': f'h{len(e)}', 'd': '2027-01-22', 'x': x, 'v': v, 't': z, 'p': pl[x]['id'], 'f': f}); z += 135000
    st[M]['u'] += 5; c['chk']['2027-01-22'] = {'e': 4, 'm': 1, 'st': 1, 'n': 5}
    hk = st['test_users/u1/docs/hk']; hk['d']['2027-01-22'] = {'sl': 8.3, 'sb': -75, 'sw': 437, 'wa': 14, 're': 112, 'ti': 71, 'ke': 315, 'hv': 73.8, 'rp': 53, 'at': 14.4, 'te': 35.6, 'sa': 97}
    c['food']['2027-01-22'] = [{'id': f'f{i}', 't': 0, 'm': m, 'n': n, 'g': g, 'k': k, 'p': pr, 'c': ch, 'f': fe, 's': 'lib'} for i, (m, n, g, k, pr, ch, fe) in enumerate([(0, 'Haferflocken', 70, 370, 13.5, 59, 7), (0, 'Milch 1,5 %', 250, 47, 3.4, 4.8, 1.5), (0, 'Banane', 120, 95, 1.1, 22, .3), (1, 'Kartoffeln gekocht', 280, 70, 2, 15, .1), (1, 'Quark, 20 % Fett', 200, 108, 12, 3.4, 5), (3, 'Apfel', 150, 52, .3, 12, .2)])]
    c['water']['2027-01-22'] = 1500; json.dump(st, open(DATEN, 'w')); print('Tage im Januar', sorted({x['d'] for x in e})[-9:])
    # Lauf vom Mittwoch wirklich aufzeichnen, damit Strecke und Kilometerzeiten echt gerechnet sind
    u = handy(p, '2027-01-20', '17:20', st, scale=1); u.ev("()=>{__nat.ort=true;__nat.sende('Geraet','wunsch',{w:'laufen'})}"); u.pg.wait_for_timeout(900); u.k('[data-a=lfOrt]', 700, muss=False); u.ev("P=>__nat.sende('Lauf','punkt',{p:[Date.now(),P[0],P[1],5,34,0]})", STRECKE[0]); u.pg.wait_for_timeout(700)
    u.k('[data-a=lfStart]', 3800); print('Punkte', u.ev(LAUF, [STRECKE, 2.95, 4000])); u.pg.wait_for_timeout(900); print('km', u.text('#lf-km'), u.text('#lf-t'))
    u.ev("()=>{const n=__nat.dienst.P;const o=n[n.length-1][0]-Date.now()+1500;localStorage.setItem('__plus',o)}"); u.k('[data-a=lfPause]', 500); u.k('[data-a=lfEnde]', 1300); u.k('[data-a=lfSpeich]', 1800); st = u.store()
    print('Lauf gespeichert', [r for r in st[CFG]['runs'] if r.get('rt') or r.get('sp')], [k for k in st if 'routes' in k], u.F[:3]); json.dump(st, open(DATEN, 'w')); u.zu()

ROH = {
    'heute': lambda u: u.tab('today', 1200),
    'training': lambda u: (u.tab('today', 700), u.k('[data-a=woStart]', 1500)),
    'coach': lambda u: u.tab('coach', 1600),
    'koerper': lambda u: (u.tab('coach', 700), u.ev("()=>{const b=[...document.querySelectorAll('#page .seg button')].find(b=>b.innerText.trim()=='Körper');b&&b.click()}"), u.pg.wait_for_timeout(1500)),
    'skills': lambda u: (u.tab('plan', 700), u.ev("()=>{const b=[...document.querySelectorAll('#page .seg button')].find(b=>b.innerText.trim()=='Skills');b&&b.click()}"), u.pg.wait_for_timeout(1500)),
    'plan': lambda u: u.tab('plan', 1500),
    'essen': lambda u: u.tab('food', 1500),
    'fortschritt': lambda u: u.tab('stats', 1800),
}
def roh(p, namen):
    st = json.load(open(DATEN))
    for n in namen:
        u = handy(p, '2027-01-22', '17:10', st); karten(u.ctx)
        if n == 'lauf':
            u.tab('stats', 900); r = [x for x in st[CFG]['runs'] if x.get('rt') or x.get('sp')][-1]; u.ev("i=>{const b=document.createElement('button');b.dataset.a='laufAn';b.dataset.id=i;document.querySelector('#page').append(b);b.click();b.remove()}", r['id']); u.pg.wait_for_timeout(1500); u.k('[data-a=karteAn]', 500, muss=False); u.pg.wait_for_timeout(6000)
        else: ROH[n](u)
        u.pg.screenshot(path=AUS + f'roh_{n}.png'); print(n, u.F[:3], u.ev("()=>document.fonts.check('16px Roboto')")); u.zu()

if __name__ == '__main__':
    with sync_playwright() as p:
        daten(p) if sys.argv[1] == 'daten' else roh(p, sys.argv[2:] or [*ROH, 'lauf'])
