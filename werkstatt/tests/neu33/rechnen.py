"""Serie, Verlauf, Berechnungen, Rückblick: vergangene Tage bleiben fest, krank = Pause, Mitternacht, Verschieben, Wochenzahlen.
Läuft gegen int.html (vorher bauen.py und int.py). Die Uhr wird im Browser verstellt."""
import json, os, re, sys, datetime as D
from zoneinfo import ZoneInfo
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import pfad; from pfad import sync_playwright
B = 'http://localhost:8767/'; fehler = 0
def ok(n, g, x=''):
    global fehler
    print(('ok     ' if g else 'FEHLER ') + n + ('' if g else '  -> ' + str(x)[:400])); fehler += 0 if g else 1
UHR = """(()=>{window.__R=window.__R||Date;const R=window.__R;window.__o=+(localStorage.getItem('__off')||0);class N extends R{constructor(...a){if(a.length)super(...a);else super(R.now()+window.__o)}static now(){return R.now()+window.__o}}N.UTC=R.UTC;N.parse=R.parse;window.Date=N;})();"""
MEHR = 'dayStatus, plannedOn, effItems, streaks, badgeStats, xpInfo, weekStats, tageFest, cfgMerge, merkB, flach, calSichern, langePause, chartSvg, trainiert, recCtx, woQueue, '
JS = """window.H={leer(cfg){const t=__t;t.S={cfg:t.normCfg(Object.assign({set:{theme:'dark',rest:60}},cfg||{})),m:{},hk:t.normHk()};t.neu()},
 satz(d,x,v,p,f,h){const k=d.slice(0,7),S=__t.S;S.m[k]=S.m[k]||{u:0,e:[],del:[]};S.m[k].e.push({id:__t.newId(),d,x,v,t:__t.parse(d).getTime()+(h||17)*36e5+(S.m[k].e.length%50)*18e4,...(p?{p}:{}),...(f?{f}:{})})},
 zeig(t){__t.ui.tab=t||'today';__t.ui.pOpen.mehr=__t.ui.pOpen.smehr=1;for(const k of FALT)__t.S.cfg.set['st_'+k]=1;__t.S.cfg.u=Date.now()+Math.floor(Math.random()*1e6);__t.neu();__t.render();return document.querySelector('#view').innerText},
 tip(a,o){const e=document.createElement('button');e.dataset.a=a;Object.assign(e.dataset,o||{});document.querySelector('#view').append(e);e.click()},
 basis(n,ohne,cfg){H.leer(Object.assign({plan:{0:[{id:'a',x:'pu',sets:3,target:22}],4:[{id:'b',x:'pu',sets:3,target:22}]}},cfg||{}));for(let i=n;i>=(ohne||0);i--){const d=__t.addDays(__t.today(),-i),w=__t.wd(d);if(w==0||w==4)for(let k=0;k<3;k++)H.satz(d,'pu',22,w?'b':'a',2)}},
 stand(n){const t=__t,b=t.badgeStats(),s=t.streaks(),T={};for(let i=1;i<=(n||80);i++){const d=t.addDays(t.today(),-i);T[d]=t.dayStatus(d)+(t.plannedOn(d)>0?'+':'')}return JSON.stringify({cur:s.cur,max:s.max,voll:b.full,woche:b.pweek,p:t.xpInfo().p,T})},
 tage(){return __t.S.cfg.set.tage}};"""
JS = JS.replace('FALT', json.dumps(re.findall(r"\b(?:falt|dk)\('(\w+)'", open('int.html', encoding='utf-8').read()))) # alle Abschnitte im Fortschritt sind aufgeklappt
with sync_playwright() as p:
    b = p.chromium.launch(args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader"])
    c = b.new_context(viewport={"width": 390, "height": 844}, timezone_id='Europe/Berlin', locale='de-DE', color_scheme='dark', bypass_csp=True); c.add_init_script(UHR)
    pg = c.new_page(); E = []; pg.on('pageerror', lambda e: E.append(str(e)[:300]))
    html = open('int.html', encoding='utf-8').read(); assert html.count('window.__t = { ') == 1; html = html.replace('window.__t = { ', 'window.__t = { ' + MEHR)
    c.route('**/int.html', lambda r: r.fulfill(body=html, content_type='text/html; charset=utf-8'))
    ev = pg.evaluate
    def uhr(tag, zeit='16:30'):
        z = D.datetime.fromisoformat(f'{tag}T{zeit}:00').replace(tzinfo=ZoneInfo('Europe/Berlin')).timestamp() * 1000
        ev("z=>{const o=Math.round(z-window.__R.now());localStorage.setItem('__off',o);window.__o=o}", z)
    def lad(): pg.goto(B + 'int.html'); pg.wait_for_function("window.__t&&__t.S"); pg.wait_for_timeout(700); ev(JS)
    def speichern(): ev("__t.persist()"); pg.wait_for_timeout(300)
    pg.goto(B + 'prev.html'); uhr('2026-12-25'); ev("localStorage.setItem('ht-onb','1');localStorage.setItem('heimtraining-seen','999')"); lad()

    # ---- 1 Kern: Planänderungen lassen die Vergangenheit stehen
    ev("H.basis(70)"); roh = ev("H.stand()"); ev("H.zeig()"); v = ev("H.stand()")
    ok('erster Start schreibt genau den Stand fest, den man vorher sah', roh == v, (roh, v)); ok('Vergangenheit ist festgeschrieben', ev("Object.keys(H.tage().t).length") >= 3)
    ev("H.tip('coachApply',{k:'pu|3|22'})"); ok('Coach-Vorschlag übernommen (Plan wirklich anders)', ev("__t.S.cfg.plan[0][0].sets") == 4, ev("__t.S.cfg.plan[0]"))
    ok('nach Coach-Vorschlag: Tage, Serie, Abzeichen, Punkte gleich', ev("H.stand()") == v); ok('heute schon geschafft bleibt geschafft', ev("__t.dayStatus(__t.today())") == 'done')
    ev("()=>{__t.ui.planDay=2;H.tip('pickEx',{x:'su'})}"); ok('Mittwoch neu im Plan: alles gleich', ev("__t.S.cfg.plan[2].length") == 1 and ev("H.stand()") == v)
    ok('Coach meldet nicht „fällt oft aus“', not ev("__t.insights().some(i=>/fällt oft aus/.test(i.title))"))
    ev("()=>{__t.S.cfg.plans=[{id:'p1',name:'A',plan:__t.S.cfg.plan},{id:'p2',name:'B',plan:{1:[{id:'z',x:'pl',sets:2,target:30}]}}];__t.S.cfg.activePlan='p1';H.tip('planSwitch',{id:'p2'})}")
    ok('Planwechsel: alles gleich', ev("__t.S.cfg.activePlan") == 'p2' and ev("H.stand()") == v)
    ev("()=>{__t.openSheet({kind:'progStart',k:'pu',v:20,days:[0,2,4]});__t.A.progGo()}"); ok('Programm gestartet: alles gleich', bool(ev("!!__t.S.cfg.prog")) and {k: x for k, x in json.loads(ev("H.stand()")).items() if k != 'p'} == {k: x for k, x in json.loads(v).items() if k != 'p'} and json.loads(ev("H.stand()"))['p'] >= json.loads(v)['p']); v = ev("H.stand()")
    ev("()=>{__t.S.cfg=__t.normCfg(JSON.parse(JSON.stringify(__t.S.cfg)));H.zeig()}"); ok('übersteht Speichern und Laden', ev("H.stand()") == v)
    speichern(); uhr('2027-01-15'); lad(); w = ev("()=>{H.zeig();const o=JSON.parse(H.stand(110)).T;return Object.keys(o).filter(d=>d<'2026-12-25').map(d=>d+o[d]).join()}")
    ok('drei Wochen später: alte Tage unverändert', set(w.split(',')) >= {d + s for d, s in json.loads(v)['T'].items()}); ok('Rekord bleibt', ev("__t.streaks().max") >= json.loads(v)['max'])
    # Programm über Wochen, dann beenden
    uhr('2026-12-25'); ev("""()=>{H.leer({});const t=__t,m=t.addDays(t.today(),-39);__t.S.cfg.prog={id:'pp',k:'pu',x:'pu',start:m,mon:m,days:[0,2,4],m:20,g:40};for(let i=39;i>0;i--){const d=t.addDays(t.today(),-i);t.neu();for(const it of t.effItems(d))for(let k=0;k<it.sets;k++)H.satz(d,'pu',it.target,it.id,2)}H.zeig()}"""); v = ev("H.stand(45)")
    ev("()=>{__t.openSheet({kind:'confirm'});__t.A.progEndDo()}"); ok('Programm beendet: alte Einheiten bleiben geschafft', ev("H.stand(45)") == v and json.loads(v)['voll'] >= 15, v[:200])
    # Größe im Jahr
    ev("""()=>{const t=__t;H.leer({plan:Object.fromEntries([0,1,3,4].map(d=>[d,['pu','su','pl','kb','rt'].map((x,i)=>({id:t.newId(),x,sets:3,target:10}))]))});H.satz(t.addDays(t.today(),-365),'pu',10);const m=t.addDays(t.today(),-365-t.wd(t.addDays(t.today(),-365)));
      for(let i=0;i<7;i++){t.S.cfg.prog={id:'mfg3k2ab9'+i,k:'pu',x:'pu',start:t.addDays(m,56*i),mon:t.addDays(m,56*i),days:[0,2,4],m:20,g:40};t.neu();const o=window.__o;window.__o=o-(365-Math.min(365,56*(i+1)))*864e5;t.neu();t.tageFest();window.__o=o}t.neu();t.tageFest()}""")
    gr = ev("JSON.stringify(H.tage()).length"); ok(f'ein Jahr mit Plan und Programmen unter 10 KB ({gr} Zeichen)', 2000 < gr < 10240, gr)
    # Vereinen
    TG="""(q)=>{const {cfgMerge:M,merkB:B,flach:F}=__t,mk=(u,t,p,mv)=>({u,weg:[],moves:mv||[],set:{tage:{t,p}}}),b=mk(1,{'2026-12':{'01':'x','02':'x'}},{x:'a:pu:3'}),L=mk(5,{'2026-12':{'01':'x','02':0}},{x:'a:pu:3'},[{from:'2026-12-22',to:'2026-12-23',a:1},{from:'2026-12-21',to:'2026-12-22',a:1}]),R=mk(9,{'2026-11':{'30':'y'},'2026-12':{'01':'x','02':'x','03':'y'}},{x:'a:pu:3',y:'b:pu:2'});const c=(q?M(R,L,B(F(b,b),1)):M(L,R,B(F(b,b),1))).cfg;return JSON.stringify([c.set.tage,c.moves.map(m=>m.from)])}"""
    soll='[{"p":{"x":"a:pu:3","y":"b:pu:2"},"t":{"2026-12":{"01":"x","02":0,"03":"y"},"2026-11":{"30":"y"}}},["2026-12-22","2026-12-21"]]'; g=[json.loads(ev(TG,q)) for q in (0,1)]
    ok('Abgleich: jeder festgeschriebene Tag zählt einzeln, Umzüge behalten ihre Reihenfolge', g == [json.loads(soll)]*2, g)

    # ---- 2 alte Vermerke
    ev("()=>{H.basis(70);const S=__t.S;S.m['2026-11'].e.filter(e=>e.d==='2026-11-16').forEach(e=>e.d='2026-11-17');S.cfg.moves=[{from:'2026-11-16',to:'2026-11-17'}];H.zeig()}"); v = ev("H.stand()")
    ev("H.tip('moveDo',{f:'2026-12-28',to:'2026-12-29'})"); ok('neues Verschieben lässt alte Umzüge in Ruhe', ev("H.stand()") == v)
    ev("()=>{H.basis(70);const S=__t.S;S.m['2026-12'].e=S.m['2026-12'].e.filter(e=>e.d!=='2026-12-18');S.cfg.adj={'2026-12-18':{m:0,e:0,no:['brust']}};H.zeig()}"); m0 = ev("__t.streaks().max"); speichern(); uhr('2026-12-27', '10:00'); lad(); ev("H.zeig()")
    ok('angepasster Tag bleibt nach 9 Tagen in Ordnung', ev("__t.dayStatus('2026-12-18')") == 'rest' and ev("__t.streaks().cur") == m0, (ev("__t.streaks()"), m0))

    # ---- 3 krank
    uhr('2026-12-25'); ev("()=>{H.basis(70,1);H.zeig();}"); s0 = ev("__t.streaks().cur"); x = ev("()=>{__t.S.cfg.chk={'2026-12-25':{k:1,e:1}};return H.zeig()}"); ok('krank: kein Startknopf, kurzer Hinweis', 'Training starten' not in x and 'Heute ist Pause' in x, x[:300])
    uhr('2026-12-26', '10:00'); x = ev("()=>{__t.ui.pOpen.mehr=true;return H.zeig()}"); ok('Tag nach krank: Serie steht, keine Aufforderung', ev("__t.streaks().cur") == s0 > 10 and 'Heute nachholen' not in x, ev("__t.streaks()"))
    ev("()=>{__t.S.cfg.chk={};__t.neu()}"); ok('krank bleibt vermerkt, auch wenn der Tagescheck später aufgeräumt wird', ev("__t.streaks().cur") == s0)
    uhr('2026-12-26', '10:00'); ev("()=>{H.basis(70,2)}"); x = ev("H.zeig()"); ok('ohne krank: Aufforderung wie bisher', 'Heute nachholen' in x)
    ev("H.tip('moveDo',{f:'2026-12-25',to:'2026-12-26'})"); ok('nachholen: gestern zählt nicht mehr als ausgelassen', ev("__t.dayStatus('2026-12-25')") == 'rest' and ev("__t.effItems('2026-12-26').length") == 1)
    ev("H.tip('moveUndo',{f:'2026-12-25'})"); ok('rückgängig: wieder ausgelassen', ev("__t.dayStatus('2026-12-25')") == 'miss')

    # ---- 4 über Mitternacht
    uhr('2026-12-24', '23:55'); ev("()=>{H.leer({plan:{3:[{id:'a',x:'pu',sets:4,target:10}],4:[{id:'b',x:'pu',sets:3,target:10}]}});H.zeig();__t.A.woStart();__t.A.woDone({v:2});__t.A.woGo();__t.A.woDone({v:2})}"); uhr('2026-12-25', '00:05')
    ev("()=>{__t.A.woGo();__t.A.woDone({v:2});__t.A.woGo();__t.A.woDone({v:2});__t.A.woClose()}")
    ok('Training über Mitternacht gehört ganz zum Starttag', ev("__t.S.m['2026-12'].e.map(e=>e.d).join()") == ','.join(['2026-12-24'] * 4) and ev("__t.dayStatus('2026-12-24')") == 'done' and ev("__t.dayStatus('2026-12-25')") == 'plan', ev("__t.S.m"))

    # ---- 5 Verschieben
    uhr('2026-12-22'); ev("()=>{H.leer({plan:{0:[{id:'a',x:'pu',sets:3,target:10}]}});H.zeig();H.tip('moveDo',{f:'2026-12-21',to:'2026-12-22'});H.tip('moveDo',{f:'2026-12-22',to:'2026-12-23'})}")
    ok('zweimal verschieben: Montag landet am Mittwoch', ev("[__t.effItems('2026-12-22').length,__t.effItems('2026-12-23').map(i=>i.id).join()]") == [0, 'a']); uhr('2026-12-23'); x = ev("()=>{__t.ui.pOpen.mehr=true;return H.zeig()}"); ok('Karte nennt den echten Tag', 'Heute auch dabei: Montag' in x, x[-600:])
    uhr('2026-12-25'); ev("()=>{H.leer({});__t.S.cfg.prog={id:'pp',k:'pu',x:'pu',start:'2026-12-21',mon:'2026-12-21',days:[0,2,4],m:20,g:40};H.zeig();H.tip('moveDo',{f:'2026-12-25',to:'2026-12-26'})}")
    ok('Programm-Einheit verschoben', ev("[__t.effItems('2026-12-25').length,__t.effItems('2026-12-26').filter(i=>i.prog).length]") == [0, 1]); x = ev("H.zeig()"); ok('Heute zeigt die verschobene Einheit nicht mehr an', 'Training starten' not in x and 'Heute 4' not in x)
    ev("H.tip('moveDo',{f:'2026-12-26',to:'2026-12-25'})"); ok('zurückholen geht', ev("[__t.effItems('2026-12-25').length,__t.effItems('2026-12-26').length]") == [1, 0], ev("__t.S.cfg.moves"))
    ev("()=>{H.leer({cal:{from:'2026-12-21',goals:['kr'],days:[0,2,4],dur:30,mode:'solo',bar:0,lv:{},pain:{},fertig:{},up:[],off:0}});__t.S.cfg.cal=__t.normCfg(__t.S.cfg).cal;if(!__t.S.cfg.cal.goals.length)throw 'Skill fehlt';__t.calSichern(__t.S.cfg.cal.goals);H.zeig()}"); n = ev("__t.effItems('2026-12-25').length"); ev("H.tip('moveDo',{f:'2026-12-25',to:'2026-12-26'})")
    ok('Skill-Tag verschoben', n > 0 and ev("[__t.effItems('2026-12-25').length,__t.effItems('2026-12-26').length]") == [0, n], n); ev("H.zeig('cal')")

    # ---- 6 nachgetragen
    uhr('2026-12-25'); ev("()=>{H.basis(30,1);const S=__t.S;S.m['2026-12'].e=S.m['2026-12'].e.filter(e=>e.d!=='2026-12-21');H.zeig();for(let i=0;i<3;i++){__t.openSheet({kind:'log',free:true,x:'pu',d:'2026-12-21',v:20});__t.A.logSave()}}"); ok('nachgetragene Sätze füllen den alten Tag', ev("__t.dayStatus('2026-12-21')") == 'done', ev("__t.dayStatus('2026-12-21')"))

    # ---- 7 Woche: Heute und Rückblick gleich
    def woche(): h = ev("H.zeig()"); s = ev("()=>{__t.ui.wk=0;return H.zeig('stats')}"); i = s.find('WOCHENRÜCKBLICK') if 'WOCHENRÜCKBLICK' in s else s.find('Wochenrückblick'); return re.sub(r'\s+', ' ', h), re.sub(r'\s+', ' ', s[i:i + 700]), ev("()=>{const t=__t;return t.weekStats(t.addDays(t.today(),-t.wd(t.today())))}"), ev("__t.coAntwort('woche')")
    ev("()=>{H.leer({plan:{0:[{id:'a',x:'pu',sets:3,target:10}],2:[{id:'b',x:'pu',sets:3,target:10}],4:[{id:'c',x:'pu',sets:3,target:10}]}});H.satz('2026-12-01','pu',9);H.satz('2026-12-22','pu',10);H.satz('2026-12-24','pu',10);H.satz('2026-12-25','pu',10,'c')}"); h, s, w, k = woche()
    ok('Woche A: 0 von 3 Trainings, 2 extra an beiden Stellen', '0 von 3 Trainings, 2 extra' in h and '0 von 3 geplanten Trainings geschafft. Dazu 2 extra.' in s and '0 von 3 geplanten' in k and w['planned'] == 3, (s, k)); ok('„neu“ nur bei wirklich neuen Übungen', ' neu' not in s, s)
    ev("()=>{H.leer({set:{rest:60,start:new Date(2026,11,24,12).getTime()},plan:{0:[{id:'a',x:'pu',sets:1,target:10}],2:[{id:'b',x:'pu',sets:1,target:10}],4:[{id:'c',x:'pu',sets:1,target:10}]}});H.satz('2026-12-25','pu',10,'c')}"); h, s, w, k = woche()
    ok('Woche B: erst ab der Einrichtung, 1 von 1', '1 von 1 Training' in h and 'Alle geplanten Trainings geschafft' in s and 'auslassen' not in s, (h[:300], s)); st = ev("H.zeig('stats')") + ev("H.zeig()"); f = re.findall(r'(?<!/ )\b1[ \xa0](?:Tage|Sätze|Trainings)\b', st); ok('Einzahl: 1 Tag, 1 Satz', not f and re.search(r'\b1\s*Tag\b', st) and '1 Satz' in st, f)

    # ---- 8 lange Pause
    ev("()=>{H.basis(130,60,{prof:{age:30}});H.zeig('coach')}"); r = ev("()=>{const r=__t.readiness();return [r.score,r.lvl,r.weak.k,__t.insights()[0].title,__t.insights().some(i=>/bereit für mehr/i.test(i.title)),__t.tagesZiel(r)]}")
    ok('nach 60 Tagen Pause: locker, Hinweis oben, keine Steigerung', r[0] <= 59 and r[1] <= 1 and 'Nach der Pause' in r[3] and not r[4] and r[5]['s'] < r[5]['sets'], r); ev("()=>{for(const d of ['2026-12-21','2026-12-23'])for(let k=0;k<3;k++)H.satz(d,'pu',18,'a',2);H.zeig('coach')}"); ok('nach zwei Trainings wieder normal', ev("__t.langePause()") is None)
    # ---- 9 Erholung und Ruhetag
    ev("()=>{H.leer({plan:{}});for(let i=126;i>0;i--){const d=__t.addDays(__t.today(),-i);if([0,1,3,4].includes(__t.wd(d)))for(const x of ['pu','su','kb'])for(let k=0;k<3;k++)H.satz(d,x,k==2?18:20,'',3)}H.zeig()}"); ok('Ruhetag auch vor mehr als 48 Tagen richtig', ev("()=>{const s=__t.trainiert(),t=__t;let f=0;for(let i=2;i<120;i++){const d=t.addDays(t.today(),-i);if(s.has(d)!==[0,1,3,4].includes(t.wd(d)))f++}return f}") == 0)
    def cal(alt): ev("alt=>{H.leer({plan:{}});for(const x of ['pu','su','kb','rt','aa'])if(alt)H.satz('2026-08-01',x,20,'',3);for(let i=34;i>0;i--){const d=__t.addDays(__t.today(),-i);if([0,1,3,4].includes(__t.wd(d)))for(const x of ['pu','su','kb','rt','aa'])for(let k=0;k<3;k++)H.satz(d,x,20,'',3)}__t.neu()}", alt); return ev("__t.recCtx().cal")
    a, z = cal(1), cal(0); ok('neue Übungen: kein erfundener Zuschlag auf die Erholung', a['fp'] <= 1 and z['fp'] <= 1, (a, z))
    ev("()=>{H.leer({plan:{0:[{id:'a',x:'pu',sets:3,target:12}],3:[{id:'b',x:'pu',sets:3,target:12}]}});for(let i=55;i>0;i--){const d=__t.addDays(__t.today(),-i),w=__t.wd(d);if((w==0||w==3)&&!['2026-12-10','2026-12-17'].includes(d))for(let k=0;k<3;k++)H.satz(d,'pu',12,w?'b':'a',2)}H.zeig()}"); u = ev("__t.uebungsCheck('pu').U.map(u=>u[1]+(u[3]||''))"); ok('zwei Tage im Plan, zwei ausgefallen: kein Rat zu einem „zweiten Tag“', 'Einige Ausfälle' in u and not any('coTag' in x for x in u), u)
    # ---- 10 Diagramm
    ev("()=>{H.leer({plan:{}});for(let k=0;k<6;k++)H.satz('2026-12-25','pu',[12,14,13,12,13,14][k]);for(let k=0;k<3;k++)H.satz('2026-12-25','pl',65);__t.ui.statEx='pu';__t.ui.metric='max'}"); ev("H.zeig('stats')"); s = ev("(()=>{const l=[...document.querySelectorAll('.label')].find(e=>/bester Satz/.test(e.textContent)).parentNode;return (l.querySelector('.odo')||{getAttribute(){return l.textContent}}).getAttribute('aria-label')})()"); ok('„Bester Satz“ zeigt den besten Satz', s == '14', s); AX = "()=>[...document.querySelectorAll('svg.chart[aria-label^=Verlauf] text')].slice(0,3).map(t=>t.textContent)"
    ev("()=>{H.satz('2026-12-25','pu',22);H.zeig('stats')}"); ok('Achse mit Komma', ev(AX) == ['0', '12,5', '25'], ev(AX)); ev("()=>{__t.ui.statEx='pl';__t.ui.metric='sum';H.zeig('stats')}"); ok('Achse in Minuten und Sekunden', ev(AX) == ['0:00', '1:40', '3:20'], ev(AX))
    ok('keine Fehler im Browser', not E, E); b.close()
sys.exit(1 if fehler else 0)
