"""Schneidet das Video für heute: Hochkant für TikTok, Instagram Reels und YouTube Shorts.

    python3 werkstatt/video/heute.py                 nächstes Thema aus dem Plan
    python3 werkstatt/video/heute.py kniebeuge       dieses Thema
    python3 werkstatt/video/heute.py --liste         was war schon dran, was kommt
    python3 werkstatt/video/heute.py --nochmal wasser   schon gemachtes Thema neu bauen
    python3 werkstatt/video/heute.py wasser --ohne-merken   nur ansehen, nicht als gemacht eintragen

Ergebnis: werkstatt/aus/video/<Datum>-<Thema>/ mit video.mp4, titelbild.png und texte.md. Es wird nichts hochgeladen."""
import argparse, base64, datetime, json, os, shutil, subprocess, sys, time
HIER = os.path.dirname(os.path.abspath(__file__)); WURZEL = os.path.dirname(os.path.dirname(HIER)); sys.path.insert(0, HIER)
import aufnahme, ton
AUS = os.path.join(WURZEL, 'werkstatt', 'aus', 'video'); GEMACHT = os.path.join(HIER, 'gemacht.json'); FPS = 30
MONATE = 'Januar Februar März April Mai Juni Juli August September Oktober November Dezember'.split()

def lade(n): return json.load(open(os.path.join(HIER, n), encoding='utf-8'))
def gemacht(): return json.load(open(GEMACHT, encoding='utf-8')) if os.path.exists(GEMACHT) else []
def themen(): return lade('themen.json')['themen']
def naechstes(T, G):
    """Das erste Thema, das noch nie dran war. Waren alle dran, das am längsten zurückliegende."""
    zuletzt = {g['id']: i for i, g in enumerate(G)}
    return min(T, key=lambda t: (zuletzt.get(t['id'], -1), T.index(t)))
def apptag(d):
    """Die Beispieldaten sehen donnerstags am besten aus: der letzte Donnerstag, ohne Weihnachten und Neujahr."""
    d -= datetime.timedelta((d.weekday() - 3) % 7)
    while (d.month, d.day) >= (12, 23) or (d.month, d.day) <= (1, 2): d -= datetime.timedelta(7)
    return d

def schreibe_texte(th, E, pfad, tag):
    T = E['hashtags']; eig = th.get('tags', []); q = th.get('quellen', [])
    def tags(p, k): return ' '.join(list(dict.fromkeys(eig[:2] + T[p] + eig[2:]))[:k])
    abo = f"Die gezeigte Funktion gehört zu {th['abo']}, das ist ein Abo in der App." if th.get('abo') else ''
    beispiel = 'Alle Zahlen in der App sind Beispieldaten.' if any('app' in s or s.get('beispiel') for s in th['szenen']) else ''
    quelle = '\n'.join('Quelle: ' + x['name'] + (' ' + x['url'] if x.get('url') else '') for x in q)
    haupt = '\n\n'.join(x for x in (th['text'], f"{E['app_name']}: {E['hinweis_store']}", abo, beispiel, quelle, ('Hör auf, wenn etwas wehtut.' if th['format'] == 'uebung' else ''), E['werbehinweis'] + '.') if x)
    yt = '\n\n'.join(x for x in (th['text'], f"{E['app_name']}: {E['hinweis_store']}\n{E['adresse']}", abo, beispiel, quelle, ('Hör auf, wenn etwas wehtut.' if th['format'] == 'uebung' else ''), E['werbehinweis'] + '.') if x)
    aus = f"""# {th['name']} · {tag.day}. {MONATE[tag.month - 1]} {tag.year}

Zum Kopieren. Erst Video und Titelbild ansehen, dann mit Buffer hochladen.

## TikTok

```
{haupt}

{tags('tiktok', 5)}
```

Beim Hochladen: „Offenlegung kommerzieller Inhalte“ einschalten und „Deine Marke“ wählen.

## Instagram

```
{haupt}

{tags('instagram', 8)}
```

Der Link gehört ins Profil, im Text kann man ihn nicht antippen.

## YouTube

Titel:

```
{th['youtube']}
```

Beschreibung:

```
{yt}

{tags('youtube', 5)}
```
"""
    if q: aus += '\n## Quellen\n\n' + '\n'.join(f"- {x['name']}: {x['url'] or 'ohne Link'} (gelesen am {x['gelesen']})" + (f" – {x['aussage']}" if x.get('aussage') else '') for x in q) + '\n'
    open(pfad, 'w', encoding='utf-8').write(aus)

def baue(th, E, ordner, tag, probe=False, bilder=None):
    """Baut ein Video. probe: nur die ersten beiden Szenen und der Schluss, für den Test."""
    from playwright.sync_api import sync_playwright
    t0 = time.time(); os.makedirs(ordner, exist_ok=True); arbeit = os.path.join(ordner, '.arbeit'); shutil.rmtree(arbeit, True); os.makedirs(arbeit)
    bpm, bj = ton.tempo(f"{tag}{th['id']}"); schlag = bj / FPS
    S = [dict(s) for s in th['szenen']] + [{'art': 'schluss', 'titel': th.get('schluss', 'Probier es *heute* aus.'), 'dauer': 3.4}]
    if probe: S = S[:2] + S[-1:]
    for s in S: s['oben'] = ' · '.join(x for x in (E['werbehinweis'], 'Beispieldaten' if 'app' in s or s.get('beispiel') or s.get('reihe') else '', f"Teil von {th['abo']}" if 'app' in s and th.get('abo') else '') if x)
    t = 0.
    for i, s in enumerate(S): s['von'] = t; t = round(t + max(2, round(s['dauer'] / schlag)) * schlag, 4); s['bis'] = t
    S[-1]['bis'] = dauer = round(t + (.6 if not probe else 0), 4); N = round(dauer * FPS)
    with sync_playwright() as p:
        b = p.chromium.launch(args=['--force-color-profile=srgb', '--font-render-hinting=none']); app = None
        try:
            tipps = []
            for i, s in enumerate(S):
                if 'app' in s or s.get('figur') or s.get('reihe'): app = app or aufnahme.App(b, apptag(tag))
                if s.get('figur'): s['svg'] = app.figur(s['figur']); s['zeigt'] = 'figur'
                if s.get('reihe'):
                    w = app.reihe(s['reihe'], 34); letzte = max([x[0] for x in w] or [0]); s['werte'] = [[x[0] + 30 - letzte, x[1]] for x in w if x[0] + 30 - letzte >= 1]; s['zeigt'] = 'kurve'
                    if len(s['werte']) < 5: raise SystemExit(f"Zu wenige Beispielwerte für {s['reihe']}")
                if 'app' in s:
                    ziel = os.path.join(arbeit, f'{i:02d}'); a = app.szene(s['app'], ziel, s['bis'] - s['von'] + .34)
                    rt = [a['rechtecke'].get(k) for k in range(a['n'])]; s['clip'] = {'pfad': '/' + os.path.relpath(ziel, WURZEL), 'n': a['n'], 'tipps': a['tipps'], 'rechtecke': rt}
                    s['lupe'] = s['app'].get('lupe'); tipps += [s['von'] + x[0] for x in a['tipps']]
            if app and app.fehler: print('Fehler in der App:', app.fehler[:3])
            if app: app.zu()
            print(f'App aufgenommen nach {time.time() - t0:.0f} s', flush=True)
            srv = aufnahme.server(WURZEL); pg = b.new_page(viewport={'width': 1080, 'height': 1920}); pg.goto(f'http://127.0.0.1:{srv.server_address[1]}/werkstatt/video/buehne.html')
            D = dict(farbe=th.get('farbe', 'blau'), name=E['app_name'], adresse=E['adresse_kurz'], store=E['store_kurz'], werbung=E['werbehinweis'], symbol='/' + E['symbol'], szenen=[{k: v for k, v in s.items() if k != 'app'} for s in S])
            info = pg.evaluate('d => starte(d)', D); klein = [S[i]['titel'] for i, x in enumerate(info) if x['schrift'] < 56]
            if klein: print('Hinweis: Diese Sätze sind zu lang und deshalb klein:', klein)
            cdp = pg.context.new_cdp_session(pg)
            def bild(t, art='jpeg'):
                pg.evaluate('t => zeige(t)', t)
                return base64.b64decode(cdp.send('Page.captureScreenshot', {'format': art, **({'quality': 95, 'optimizeForSpeed': True} if art == 'jpeg' else {})})['data'])
            open(os.path.join(ordner, 'titelbild.png'), 'wb').write(bild(max(.8, (S[0]['bis'] - S[0]['von']) * .6), 'png'))
            if bilder is not None:                                 # nur einzelne Bilder, zum schnellen Ansehen
                for i, s in enumerate(S):
                    for k, a in enumerate(bilder): open(os.path.join(ordner, f'probe-{i:02d}-{k}.jpg'), 'wb').write(bild(s['von'] + a * (s['bis'] - s['von'])))
                srv.shutdown(); return dauer
            ton.schreibe(os.path.join(arbeit, 'roh.wav'), ton.musik(dauer, [s['von'] for s in S[1:]], tipps, f"{tag}{th['id']}", bpm)); ton.mischen(os.path.join(arbeit, 'roh.wav'), os.path.join(arbeit, 'ton.wav'))
            ziel = os.path.join(arbeit, 'fertig.mp4')
            ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'image2pipe', '-c:v', 'mjpeg', '-framerate', str(FPS), '-i', '-', '-i', os.path.join(arbeit, 'ton.wav'), '-map', '0:v', '-map', '1:a',
                '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-maxrate', '10M', '-bufsize', '16M', '-profile:v', 'high', '-r', str(FPS), '-g', '60',
                '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-t', f'{N / FPS:.4f}', '-movflags', '+faststart', ziel], stdin=subprocess.PIPE)
            for i in range(N): ff.stdin.write(bild(i / FPS))
            ff.stdin.close()
            if ff.wait(): raise SystemExit('ffmpeg hat abgebrochen')
            srv.shutdown()
        finally: b.close()
    os.replace(ziel, os.path.join(ordner, 'video.mp4')); schreibe_texte(th, E, os.path.join(ordner, 'texte.md'), tag); shutil.rmtree(arbeit, True)
    print(f'Fertig in {time.time() - t0:.0f} s'); return dauer

def pruefe(ordner, kurz=False):
    """Misst das fertige Video nach. Gibt (Werte, Liste der Mängel) zurück."""
    v = os.path.join(ordner, 'video.mp4'); j = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', v], capture_output=True, text=True).stdout)
    b = next(s for s in j['streams'] if s['codec_type'] == 'video'); a = next((s for s in j['streams'] if s['codec_type'] == 'audio'), None); d = float(j['format']['duration']); mb = int(j['format']['size']) / 1e6; l = ton.messen(v) if a else {'input_i': '-99', 'input_tp': '0'}; lufs, tp = float(l['input_i']), float(l['input_tp']); M = []
    if (b['width'], b['height']) != (1080, 1920): M.append('Maße')
    if b['r_frame_rate'] != '30/1': M.append('Bildrate')
    if b['codec_name'] != 'h264' or b['pix_fmt'] != 'yuv420p': M.append('Bildformat')
    if not a or a['codec_name'] != 'aac': M.append('Ton fehlt oder ist kein AAC')
    if not (3 if kurz else 15) <= d <= 35: M.append(f'Dauer {d:.1f} s')
    if mb >= 50: M.append('zu groß')
    if abs(lufs + 14) > 1.5: M.append(f'Lautstärke {lufs}')
    if tp > -.5: M.append(f'Spitze {tp}')
    s = subprocess.run(['ffmpeg', '-hide_banner', '-i', v, '-vf', 'blackdetect=d=0.1:pix_th=0.06', '-an', '-f', 'null', '-'], capture_output=True, text=True).stderr
    if 'black_start' in s: M.append('schwarze Bilder')
    return f"{b['width']}×{b['height']}, {b['r_frame_rate'].split('/')[0]} Bilder/s, {b['codec_name']} {b['pix_fmt']}, {a and a['codec_name']}, {d:.1f} s, {mb:.1f} MB, {lufs} LUFS, Spitze {tp} dB", M

def main():
    p = argparse.ArgumentParser(description='Tagesvideo bauen'); p.add_argument('thema', nargs='?'); p.add_argument('--liste', action='store_true'); p.add_argument('--nochmal', metavar='THEMA'); p.add_argument('--ohne-merken', action='store_true')
    p.add_argument('--bilder', action='store_true', help='nur Einzelbilder je Szene, kein Video'); p.add_argument('--datum', help='JJJJ-MM-TT, sonst heute'); a = p.parse_args()
    T, G, E = themen(), gemacht(), lade('einstellungen.json'); da = {g['id']: g['datum'] for g in G}
    if a.liste:
        art = {'app': 'App', 'uebung': 'Übung', 'tipp': 'Tipp', 'verlauf': '30 Tage'}
        print('Schon gemacht:'); [print(f"  {g['datum']}  {g['id']}") for g in G] or print('  noch nichts'); offen = [t for t in T if t['id'] not in da]
        print(f'Kommt noch ({len(offen)}):'); [print(f"  {t['id']:<22}{art[t['format']]:<9}{t['name']}") for t in offen]; return
    w = a.nochmal or a.thema
    if w:
        th = next((t for t in T if t['id'] == w), None) or next((t for t in T if w.lower() in (t['id'] + ' ' + t['name']).lower()), None)
        if not th: raise SystemExit(f'Das Thema „{w}“ gibt es nicht. Alle Themen: --liste')
        if a.thema and th['id'] in da and not a.ohne_merken and not a.bilder: print(f"Hinweis: „{th['name']}“ war schon am {da[th['id']]} dran, wird trotzdem neu gebaut.")
    else: th = naechstes(T, G)
    tag = datetime.date.fromisoformat(a.datum) if a.datum else datetime.date.today(); ordner = os.path.join(AUS, f"{tag}-{th['id']}"); print(f"Thema: {th['name']} ({th['format']})", flush=True)
    if a.bilder: baue(th, E, ordner, tag, bilder=[.12, .6, .93]); print('Einzelbilder in', ordner); return
    baue(th, E, ordner, tag); werte, M = pruefe(ordner); print(werte)
    if M: raise SystemExit('FEHLER, nicht eingetragen: ' + ', '.join(M))
    if not a.ohne_merken: G = [g for g in G if g['id'] != th['id']] + [{'id': th['id'], 'datum': str(tag)}]; open(GEMACHT, 'w', encoding='utf-8').write(json.dumps(G, ensure_ascii=False, indent=1) + '\n')
    print('Liegt in', ordner)
if __name__ == '__main__': main()
