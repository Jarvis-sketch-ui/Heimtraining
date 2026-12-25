"""Prüft das Tagesvideo: python3 werkstatt/video/test.py (unter einer Minute). Baut dabei ein kurzes Probevideo.
Mit --alles klickt es zusätzlich jedes Thema in der App durch (etwa 5 bis 10 Minuten), sinnvoll nach Änderungen an index.html.
In Teilen: --teil 1/3, --teil 2/3 und --teil 3/3 klicken je ein Drittel der Themen durch, ohne Probevideo. Höchstens zwei gleichzeitig starten."""
import datetime, json, os, re, shutil, sys, time
HIER = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HIER); import heute
F = 0; t0 = time.time(); TEIL = tuple(map(int, sys.argv[sys.argv.index('--teil') + 1].split('/'))) if '--teil' in sys.argv else None
if TEIL and not 1 <= TEIL[0] <= TEIL[1]: raise SystemExit('So geht es: --teil 1/3')
def ok(b, was, mehr=''):
    global F; F += not b; print(('ok ' if b else 'FEHLER ') + was + ('' if b or not mehr else ': ' + str(mehr)[:300]), flush=True)
T, E = heute.themen(), heute.lade('einstellungen.json'); idx = open(os.path.join(heute.WURZEL, 'index.html'), encoding='utf-8').read(); ids = [t.get('id') for t in T]
def alle(was, f): M = [f"{t.get('id')} {x}" for t in T for x in [f(t)] if x]; ok(not M, was, '; '.join(M))
ok(len(T) >= 30, f'mindestens 30 Themen ({len(T)})'); ok(len(set(ids)) == len(ids), 'keine doppelten Kennungen', ids)
ok(all(re.fullmatch(r'[a-z0-9-]{2,30}', i or '') for i in ids), 'Kennungen einfach geschrieben'); ok({t['format'] for t in T} == {'app', 'uebung', 'tipp', 'verlauf'}, 'alle vier Formate dabei')
alle('Pflichtfelder', lambda t: ','.join(k for k in ('id', 'format', 'farbe', 'name', 'szenen', 'text', 'youtube', 'tags') if not t.get(k)))
alle('erste Szene ist der Einstieg', lambda t: t['szenen'][0].get('art') != 'einstieg' and 'falsch')
alle('Untertitel kurz genug', lambda t: next((s['titel'] for s in t['szenen'] if not 3 <= len(s['titel'].replace('*', '')) <= 70 or len(s.get('unter', '')) > 60), ''))
alle('jede Szene zeigt etwas', lambda t: next((s['titel'] for s in t['szenen'] if not ('app' in s or s.get('figur') or s.get('reihe') or s.get('zeigt'))), ''))
alle('Sternchen gehen auf', lambda t: next((s['titel'] for s in t['szenen'] if s['titel'].count('*') % 2), ''))
alle('Dauer passt (15 bis 35 Sekunden)', lambda t: (lambda d: '' if 13.5 <= d <= 29 else f'{d:.1f}')(sum(s['dauer'] for s in t['szenen'])))
alle('YouTube-Titel unter 100 Zeichen', lambda t: len(t['youtube']) >= 100 and len(t['youtube'])); alle('Text unter 1500 Zeichen', lambda t: len(t['text']) > 1500 and len(t['text']))
alle('Tipps haben eine Quelle', lambda t: t['format'] == 'tipp' and not (t.get('quellen') and any(s.get('quelle') for s in t['szenen'])) and 'ohne')
alle('Quellen vollständig', lambda t: next((q.get('name') or '?' for q in t.get('quellen', []) if not (q.get('name') and q.get('aussage') and str(q.get('url')).startswith('https://') and re.fullmatch(r'\d{4}-\d\d-\d\d', q.get('gelesen', '')))), ''))
alle('Quelle im Bild auch in der Liste', lambda t: any(s.get('quelle') for s in t['szenen']) and not t.get('quellen') and 'fehlt')
alle('Verläufe als Beispiel gekennzeichnet', lambda t: next((s['titel'] for s in t['szenen'] if (s.get('reihe') or s.get('zeigt') == 'kurve') and not s.get('beispiel')), ''))
alle('Name der App nur in einstellungen.json', lambda t: E['app_name'] in re.sub(r'#\w+', '', json.dumps(t, ensure_ascii=False)) and 'steht im Thema')
alle('keine heiklen Worte', lambda t: (re.search(r'abnehm|heilt|garantiert|fett verbrenn|no pain|vorher.nachher|kalorien sparen', json.dumps(t, ensure_ascii=False), re.I) or [''])[0])
FIG = set(re.findall(r"(\w+): \['", idx[idx.find('FIGP = {'):idx.find('function figur(')])); alle('Figuren gibt es in der App', lambda t: next((s['figur'] for s in t['szenen'] if s.get('figur') and s['figur'] not in FIG), ''))
ok(all(E.get(k) for k in ('app_name', 'adresse', 'adresse_kurz', 'store_kurz', 'hinweis_store', 'werbehinweis', 'symbol')) and os.path.exists(os.path.join(heute.WURZEL, E['symbol'])), 'einstellungen.json vollständig')
ok(heute.naechstes(T, []) is T[0] and heute.naechstes(T, [{'id': T[0]['id']}]) is T[1] and heute.naechstes(T, [{'id': i} for i in ids[1:] + ids[:1]]) is T[1], 'nächstes Thema stimmt')
o = os.path.join(heute.AUS, f'test-{TEIL[0]}' if TEIL else 'test'); shutil.rmtree(o, True); tag = datetime.date.today()
if not TEIL:
  try:
    heute.baue(dict(T[0], szenen=[dict(s, dauer=1.6) for s in T[0]['szenen']]), E, o, tag, probe=True); w, M = heute.pruefe(o, kurz=True); ok(not M, 'Probevideo: ' + w, ', '.join(M))
    x = open(os.path.join(o, 'texte.md'), encoding='utf-8').read(); ok(all(k in x for k in ('## TikTok', '## Instagram', '## YouTube', E['werbehinweis'], E['app_name'])), 'texte.md vollständig'); ok(os.path.getsize(os.path.join(o, 'titelbild.png')) > 1e5, 'Titelbild da')
  except (SystemExit, Exception) as e: ok(False, 'Probevideo gebaut', repr(e))
shutil.rmtree(o, True)
if '--alles' in sys.argv or TEIL:
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        for t in (T[TEIL[0] - 1::TEIL[1]] if TEIL else T):
            if not any('app' in s or s.get('figur') or s.get('reihe') for s in t['szenen']): continue
            b = p.chromium.launch(); fehl = ''
            try:
                a = heute.aufnahme.App(b, heute.apptag(tag))
                for s in t['szenen']:
                    if s.get('figur'): a.figur(s['figur'])
                    if s.get('reihe') and len(a.reihe(s['reihe'], 34)) < 5: fehl = 'zu wenige Werte'
                    if 'app' in s: a.szene(s['app'], os.path.join(o, 'x'), s['dauer'] + .34, nur=[])
                fehl = fehl or '; '.join(a.fehler[:2]); a.zu()
            except (SystemExit, Exception) as e: fehl = str(e)
            b.close(); ok(not fehl, 'App-Schritte ' + t['id'], fehl)
    shutil.rmtree(o, True)
print(f'{F} Fehler, {time.time() - t0:.0f} Sekunden'); sys.exit(1 if F else 0)
