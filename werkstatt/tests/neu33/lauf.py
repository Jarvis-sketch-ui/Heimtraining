# Lauf, Karte, Einwilligung, Einrichtung: Korrekturen für Version 33.  HT_PLUS=... python3 lauf.py  (unter 90 Sekunden)
import sys, os, json, math, subprocess
H = os.path.dirname(os.path.abspath(__file__)); T = os.path.join(H, '..'); sys.path[:0] = [T, os.path.join(T, 'sim'), os.path.join(T, 'nativ')]
import basis; from basis import *
WEB = basis.URL; import basis2; from basis2 import Handy, A as NATIV
schlecht = 0
def soll(x, t, i=''):
    global schlecht; print(('ok     ' if x else 'FEHLER ') + t, i if not x else ''); schlecht += not x
GPS = """(()=>{let cb=null;window.__gps=L=>{for(const p of L)cb&&cb({timestamp:p[0],coords:{latitude:p[1],longitude:p[2],accuracy:p[3],altitude:p[4],speed:p[5]}})};Object.defineProperty(navigator,'geolocation',{value:{watchPosition(a){cb=a;return 1},clearWatch(){cb=null},getCurrentPosition(){}},configurable:true});
window.__sag=[];window.__stopp=0;Object.defineProperty(window,'speechSynthesis',{value:{cancel(){__stopp++},getVoices:()=>[],speak(u){__sag.push(u.text)}},configurable:true});window.SpeechSynthesisUtterance=function(t){this.text=t};
if(localStorage.getItem('__lahm')){const a=firebase.auth,f=()=>{const o=a(),alt=o.onAuthStateChanged;o.onAuthStateChanged=cb=>setTimeout(()=>alt(cb),7000);return o};f.EmailAuthProvider=a.EmailAuthProvider;firebase.auth=f}})()"""
class Lauf:
    def __init__(s, n): s.n, s.i, s.x, s.t = n, 0, 0, n.ev("Date.now()")
    def go(s, sek, v=3, w=200):
        F = []
        for _ in range(sek): s.i += 1; s.x += v; F.append([s.t + s.i * 1000, 48.7758 + s.x / 110574, 9.18, 5, 300, v])
        s.n.ev("L=>__gps(L)", F); s.n.pg.wait_for_timeout(w)
def start(n, ziel=''):
    n.k('[data-a=close]', 250, False); n.k('[data-a=runLive]', 350)
    if ziel: n.k(f'[data-a=lfZiel][data-v={ziel}]', 100)
    n.k('[data-a=lfStart]', 3300); return Lauf(n)
KEYS = "()=>Object.keys(localStorage).filter(k=>k.includes(':lauf')).length"
D0 = json.load(open('demo.json')); demo = {'test_users/u1/docs/cfg': D0['cfg'], **{'test_users/u1/docs/m-' + k: {'u': v['u'], 'e': v['e'], 'del': v['del']} for k, v in D0['m'].items()}}

r = subprocess.run(['node', '../lauf/test.mjs'], capture_output=True, text=True); soll(r.returncode == 0 and 'FEHLER' not in r.stdout and 'automatischen Pause' in r.stdout, 'Lauf-Motor: Lücken, Pause, Uhr', r.stdout[-600:] + r.stderr[-300:])

with sync_playwright() as p:
    # --- Aufzeichnen auf der Website
    basis.URL = WEB; n = Nutzer(p, 'a', '2026-12-24', store=demo); n.ctx.route('https://tiles.openfreemap.org/**', lambda r: r.abort()); n.ctx.add_init_script(GPS); n.ev("()=>{localStorage.setItem('__fbadmin','1');localStorage.setItem('heimtraining-seen','999')}"); n.heute('2026-12-24', '18:00')
    l = start(n, 'k3'); n.ev("__stopp=0"); l.go(1010); n.pg.wait_for_timeout(150); s = n.ev("__sag"); i = [k for k, x in enumerate(s) if '3 Kilometer' in x] or [99]
    soll(i[0] < len(s) - 1 and 'Ziel geschafft' in s[-1] and n.ev("__stopp") == 0, 'Ansagen reihen sich ein', (s, n.ev("__stopp")))
    n.ev("()=>dispatchEvent(new Event('pagehide'))"); soll(n.ev(KEYS) == 1, 'Lauf gesichert')
    n.heute('2026-12-28', '07:30'); n.ev("()=>localStorage.setItem('__lahm','1')"); n.pg.reload(); n.pg.wait_for_timeout(2600); soll(not n.da('[data-a=rettWeiter]') and n.ev(KEYS) == 1, 'vor der Anmeldung: wartet, nichts gelöscht')
    n.pg.wait_for_selector('[data-a=rettWeiter]', timeout=20000); soll(True, 'nach 4 Tagen und langsamer Anmeldung angeboten'); n.ev("()=>localStorage.removeItem('__lahm')")
    n.ev("()=>document.getElementById('sheetwrap').click()"); n.pg.wait_for_timeout(350); soll(n.da('[data-a=rettWeiter]') == 1, 'Tippen daneben schließt die Frage nicht')
    n.k('#sheet [data-a=close]', 400); n.k('[data-a=runLive]', 350); n.k('[data-a=lfZu]', 500); soll(n.ev(KEYS) == 1, 'Laufen öffnen und schließen löscht nichts')
    l = start(n); l.go(300); n.ev("()=>dispatchEvent(new Event('pagehide'))"); soll(n.ev(KEYS) == 2, 'neuer Lauf überschreibt den alten nicht')
    n.k('[data-a=lfPause]', 150); n.k('[data-a=lfEnde]', 400); n.k('[data-a=lfSpeich]', 700); soll(n.ev(KEYS) == 1, 'nach dem Speichern liegt nur noch der alte da')
    n.heute('2026-12-29', '07:30'); n.pg.wait_for_selector('[data-a=rettWeg]', timeout=9000); n.k('[data-a=rettWeg]', 200); soll(n.ev(KEYS) == 1, 'Löschen fragt nach'); n.k('[data-a=rettWeg]', 300); soll(n.ev(KEYS) == 0, 'zweimal getippt: weg')
    # --- Karte: Meldung bleibt stehen, Erlaubnis lässt sich zurücknehmen
    n.pg.wait_for_timeout(300); n.tab('today', 300); n.k('#unlock [data-a=unlockOk]', 300, False); n.k('#gear button', 700); n.k('[data-a=tab][data-t=more]', 600); n.ev('()=>__auf()'); soll(n.da('[data-a=karteAn]') == 1, 'Einstellungen: Karte aus'); n.k('[data-a=karteAn]', 300); n.pg.wait_for_timeout(200); soll(n.da('[data-a=karteAus]') == 1, 'eingeschaltet')
    soll(n.ev("()=>JSON.parse(localStorage.getItem('heimtraining-v1:u1')).cfg.set.karte") == 1, 'gespeichert'); n.k('[data-a=karteAus]', 400); soll(n.da('[data-a=karteAn]') == 1 and n.ev("()=>JSON.parse(localStorage.getItem('heimtraining-v1:u1')).cfg.set.karte") == 0, 'Karte wieder ausgeschaltet'); n.pruef('Einstellungen'); soll(not n.F, 'Website ohne Fehler', n.F); n.zu()

    # --- Plan-Baukasten und Skills, mit Zugriff auf innere Funktionen
    b = p.chromium.launch(); g = b.new_page(); m = "if (document.visibilityState === 'visible') setTimeout(chk, 600); });\n}\n})();"; q = open('art.html', encoding='utf-8').read(); assert q.count(m) == 1
    g.route('**/int.html', lambda r: r.fulfill(body=q.replace(m, m[:-5] + 'window.__t={planBau,planMin,LIB,calSets,cache,get S(){return S},neu(){C=null}};\n})();'), content_type='text/html')); g.goto('http://localhost:8767/int.html'); g.wait_for_timeout(700)
    r = g.evaluate("""()=>{const t=__t,o={n:0,lang:[],kurz:[],leer:[],kaputt:[]};for(const days of [[2],[0,3],[0,1],[0,2,4],[0,1,3,4],[0,1,2,3,4],[0,1,2,3,4,5,6]])for(const dur of [15,30,45])for(const goal of ['all','kraft','ausdauer'])for(const eq of [[],['stuhl'],['stange'],['rucksack'],['band'],['hantel'],['stuhl','stange','rucksack','band','hantel','handtuch']])for(const stufe of [1,2,3,4,5])for(const age of [13,16,30,60])for(const mix of [0,1]){
      const k={days,dur,goal,eq,stufe,age,mix},r=t.planBau(k);o.n++;for(const d of days){const L=r.days[d]||[],m=L.length?t.planMin(L):0;if(L.length<3)o.leer.push(k);if(m>Math.ceil(dur*1.12))o.lang.push([m,k]);if(dur<45&&m<dur*.75)o.kurz.push([m,k]);if(new Set(L.map(x=>x.name)).size<L.length||L.some(x=>!(x.sets>0)||!(x.target>0)))o.kaputt.push(k)}}
      for(const k of ['lang','kurz','leer','kaputt'])o[k]=[o[k].length,o[k][0]];const S=t.S,alt=S.cfg.prof;S.cfg.prof={age:16};o.jung=[2,3,4].map(n=>t.calSets(n,'2000-01-01'));S.cfg.prof={age:30};o.alt=[2,3,4].map(n=>t.calSets(n,'2000-01-01'));S.cfg.prof=alt;return o}""")
    for k, t in [('lang', 'Pläne höchstens gut 10 % länger als gewählt'), ('kurz', '15 und 30 Minuten nicht viel zu kurz'), ('leer', 'keine leeren Tage'), ('kaputt', 'keine doppelten Übungen')]: soll(r[k][0] == 0, f"{t} ({r['n']} Pläne)", r[k])
    soll(r['jung'] == [2, 2, 2] and r['alt'] == [2, 2, 3], 'Skills: unter 18 mit 2 Sätzen, sonst wie bisher', (r['jung'], r['alt'])); b.close()

    # --- Einwilligung und Einrichtung als Gast in der Android-App
    u = Handy(p, 'b', '2026-12-24', store={}, onb=False); z = lambda: (u.ev("()=>__nat.sende('App','backButton',{})"), u.pg.wait_for_timeout(250))
    u.ev("()=>{localStorage.removeItem('__fbuser');localStorage.setItem('ht-onb','1');localStorage.setItem('heimtraining-seen','999');localStorage.setItem('heimtraining-v1:guest','1');localStorage.setItem('heimtraining-v1',JSON.stringify({cfg:{set:{tour:1}},m:{}}))}"); u.heute('2026-12-24', '16:30'); u.pg.wait_for_selector('#zust', timeout=8000)
    u.k('#zust [data-k=priv]', 700); h1 = u.text('#zust h1'); u.k('#zust .recht [data-a=recht]', 700); h2 = u.text('#zust h1'); soll(h1 and h2 and h1 != h2 and u.ev("()=>document.getElementById('sheetwrap').hidden"), 'Verweis öffnet den Text in der Einwilligung', (h1, h2))
    z(); u.pg.wait_for_timeout(300); soll(u.text('#zust h1') == h1, 'Zurück-Taste: vorheriger Text', u.text('#zust h1')); z(); soll(u.da('#zust [data-a=zuOk]') == 1 and not u.nat().get('mini'), 'Zurück-Taste: wieder in der Einwilligung')
    u.k('#zust [data-a=zuNein]', 600); soll(not u.da('#zust') and u.da('#auth') == 1, 'Gast kommt zur Anmeldung zurück'); u.k('[data-a=fbGuest]', 1900); soll(u.da('#zust [data-a=zuOk]') == 1, 'ohne Konto weiter: Einwilligung kommt wieder')
    u.k('[data-a=zuTog][data-k=a]', 80); u.k('[data-a=zuTog][data-k=b]', 80); u.k('[data-a=zuOk]', 1700); soll(u.da('#einr') == 1, 'Einrichtung beginnt')
    for k, v in [('age', '16'), ('h', '175'), ('kg', '65,5')]: u.pg.fill('#ein-' + k, v)
    u.k('[data-a=einNext]', 300); u.k('.eskip', 700); c = u.ev("()=>JSON.parse(localStorage.getItem('heimtraining-v1')).cfg"); soll(c['prof'].get('age') == 16 and c['prof'].get('h') == 175 and [w['kg'] for w in c['weight']] == [65.5], 'Später: Alter, Größe und Gewicht bleiben', (c.get('prof'), c.get('weight')))
    # Android: ein neuer Lauf darf die Datei des alten nicht löschen
    u.k('[data-a=tourEnd]', 300, False); u.ev("()=>{__nat.datei={start:Date.now()-864e5,auto:true,ziel:'',P:[]}}"); u.k('[data-a=close]', 300, False); u.k('[data-a=runLive]', 500); u.k('[data-a=lfZu]', 400); soll(u.nat().get('datei') is not None, 'Android: Laufen öffnen und schließen behält den alten Lauf'); F = [x for x in u.F if '404' not in str(x)]; soll(not F, 'Android ohne Fehler', F); u.zu()
print('Fehler:', schlecht); sys.exit(1 if schlecht else 0)
