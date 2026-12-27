"""Übungs-Varianten: Liste im Übungs-Fenster, Umrechnung, Tausch im Plan, Vorschlag vom Coach."""
import os, sys, re
T = os.path.dirname(os.path.abspath(__file__)); os.chdir(T); sys.path[:0] = [T, T + '/sim']
from basis import *
ok = []
def p(n, b, x=''): ok.append(bool(b)); print('OK ' if b else 'FEHLER', n, x)
def plan(x, s, t, tage_=(0, 2, 4)): return {str(d): ([{'id': f'p{d}', 'x': x, 'sets': s, 'target': t, 'ch': 1}] if d in tage_ else []) for d in range(7)}
def lauf(pw, art, ex, eintraege, tag='2026-12-25', eq=None, bild=None, sets=3, ziel=12):
    cfg = {'u': 1, 'ex': [ex], 'plan': plan(ex['id'], sets, ziel), 'set': {}, 'ok': {'v': 9, 't': 1}, 'eq': eq or [], 'profile': {'age': 25, 'g': 'm', 'cm': 180}}
    st = {'test_users/u1/docs/cfg': cfg, 'test_users/u1/docs/m-2026-12': {'u': 1, 'e': eintraege, 'del': {}}}
    n = Nutzer(pw, art, '2026-12-01', store=st, scale=2 if bild else 1); n.ev("()=>{localStorage.setItem('heimtraining-seen','99')}"); n.heute(tag, '15:00'); n.pg.wait_for_timeout(500); return n
def satz(x, tag, v, f, i): return {'id': f'{tag}{i}', 'd': tag, 'x': x, 'v': v, 'f': f, 'p': 'p' + str(D.date.fromisoformat(tag).weekday()), 't': int(D.datetime.fromisoformat(tag + 'T12:00').timestamp() * 1000)}
with sync_playwright() as pw:
    L = {'id': 'lieg1', 'name': 'Liegestütze', 'type': 'reps', 'goal': 0}
    E = [satz('lieg1', t, 14, 1, i) for t in ('2026-12-21', '2026-12-23') for i in range(3)]
    n = lauf(pw, 'Druck', L, E, bild=True); n.tab('today'); n.k('#view .uebi', 900)
    t = n.text('#sheet'); p('Liste mit Varianten', all(w in t for w in ('Leichter und schwerer', 'Diamant-Liegestütze', 'Enge Liegestütze', 'Bogen-Liegestütze', 'Liegestütze mit Füßen erhöht')))
    w = n.ev("()=>Object.fromEntries([...document.querySelectorAll('.vari button')].map(b=>[b.dataset.n,b.querySelector('.pct').innerText]))"); print(w)
    z = {k: int(re.sub(r'[^0-9+−]', '', v).replace('−', '-') or 0) for k, v in w.items()}
    p('Prozent: leichter unter 0, schwerer darüber', z['Liegestütze mit erhöhten Händen'] < 0 < z['Enge Liegestütze'] <= z['Diamant-Liegestütze'] <= z['Bogen-Liegestütze'], z)
    c = n.ev("()=>Object.fromEntries([...document.querySelectorAll('.vari button')].map(b=>[b.dataset.n,b.querySelector('.pct').className]))"); p('Grün ist leichter, rot ist schwerer', 'gut' in c['Liegestütze mit erhöhten Händen'] and 'rot' in c['Diamant-Liegestütze'], c)
    n.ev("()=>document.querySelector('.vari').scrollIntoView()"); n.pg.wait_for_timeout(300); n.pg.screenshot(path='sim/vari1.png')
    n.k('.vari [data-n="Diamant-Liegestütze"]', 700); t = n.text('#sheet'); p('Fenster der Variante', 'Statt Liegestütze nehmen' in t and 'Raute' in t); n.ev("()=>document.querySelector('#sheet').scrollTop=9999"); n.pg.wait_for_timeout(300); n.pg.screenshot(path='sim/vari2.png')
    f = n.ev("()=>{const b=document.querySelector('#sheet [data-a=variNimm]'),c=getComputedStyle(b);return [c.color,c.backgroundColor,b.innerText]}"); p('Knopf lesbar', f[0] != f[1], f)
    n.k('[data-a=variNimm]', 900)
    n.pg.wait_for_timeout(2500); c = n.store()['test_users/u1/docs/cfg']; ex = {x['id']: x['name'] for x in c['ex']}; pl = [(ex[i['x']], i['sets'], i['target']) for d in c['plan'].values() for i in d]
    p('Plan getauscht', len(pl) == 3 and all(q[:2] == ('Diamant-Liegestütze', 3) and 4 <= q[2] < 12 for q in pl), pl); p('alte Übung und Einträge bleiben', 'Liegestütze' in ex.values() and len(n.store()['test_users/u1/docs/m-2026-12']['e']) == 6)
    p('Heute zeigt die neue', 'Diamant-Liegestütze' in n.text('#view')); p('keine Fehler', not n.F and not n.ev('()=>__fehler'), n.F); n.zu()
    n = lauf(pw, 'Coach', L, E, bild=True); n.tab('coach', 900); n.ev("()=>{const b=document.querySelector('[data-a=pTog][data-k=stg]');if(b&&b.getAttribute('aria-expanded')=='false')b.click()}"); n.pg.wait_for_timeout(500)
    if not n.da('.stgd'): n.k('[data-a=recT]', 500, muss=False)
    t = n.text('#view'); p('Coach schlägt schwerere Variante vor', n.da('[data-a=variNimm]') and 'nächste Variante' in t, t[-500:] if 'nächste Variante' not in t else ''); n.ev("()=>{const b=document.querySelector('[data-a=variNimm]');if(b)b.scrollIntoView({block:'center'})}"); n.pg.wait_for_timeout(400); n.pg.screenshot(path='sim/vari3.png'); n.k('[data-a=variNimm]', 900); p('Tausch aus dem Coach', 'Enge Liegestütze' in n.text('#view')); p('keine Fehler', not n.F and not n.ev('()=>__fehler'), n.F); n.zu()
    K = {'id': 'k1', 'name': 'Klimmzüge', 'type': 'reps', 'goal': 0}; E = [satz('k1', t, 2, 3, i) for t in ('2026-12-21', '2026-12-23') for i in range(3)]
    n = lauf(pw, 'Zug', K, E, eq=['stange'], ziel=5); n.tab('coach', 900); n.ev("()=>{const b=document.querySelector('[data-a=pTog][data-k=stg]');if(b&&b.getAttribute('aria-expanded')=='false')b.click()}"); n.pg.wait_for_timeout(400)
    if not n.da('.stgd'): n.k('[data-a=recT]', 500, muss=False)
    t = n.text('#view'); p('zu schwer: leichtere Variante', 'leichtere Variante' in t and 'Untergriff' in t, t[-400:] if 'leichtere Variante' not in t else ''); n.zu()
sys.exit(0 if all(ok) else 1)
