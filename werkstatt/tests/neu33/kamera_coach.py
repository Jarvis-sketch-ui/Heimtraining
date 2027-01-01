# Kamera-Coach im echten Browser: die 3D-Person turnt vor der Kamera (Film), die echte Körpererkennung läuft mit.
# Film bauen: (cd ../coach && python3 film.py fl.mjpeg fl:1 fl:0), dann HT_PLUS=300 python3 neu33/kamera_coach.py <film> <übung> <hell|dunkel> [bilder]. Ohne Angaben: Front Lever, der Film wird gebaut
import sys, os, subprocess, tempfile
if len(sys.argv) == 1:
    f = os.path.join(tempfile.mkdtemp(), 'fl.mjpeg'); subprocess.run([sys.executable, 'film.py', f, 'fl:1', 'fl:0'], cwd='../coach', check=True, stdout=subprocess.DEVNULL); sys.argv += [f, 'fl', 'dunkel']
FILM, UEB, ART = sys.argv[1:4]; BILD = sys.argv[4] if len(sys.argv) > 4 else ''; sys.argv = sys.argv[:1]
from gbasis import *
STIMME = "(()=>{window.__sag=[];Object.defineProperty(window,'speechSynthesis',{value:{speak(u){__sag.push(u.text);console.log('SAGT '+u.text)},cancel(){},getVoices:()=>[],speaking:false,pending:false}})})()"
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-fake-device-for-media-stream', '--use-fake-ui-for-media-stream', f'--use-file-for-fake-video-capture={FILM}'])
    c = b.new_context(viewport={'width': 393, 'height': 852}, device_scale_factor=2, permissions=['camera'], color_scheme='dark' if ART == 'dunkel' else 'light', service_workers='block'); c.route('**/fb/firebase-*', lambda r: r.abort()); c.add_init_script(path='./fbmock.js'); c.add_init_script(STIMME)
    g = c.new_page(); F = []; g.on('pageerror', lambda e: F.append(str(e))); g.on('console', lambda m: F.append(m.text) if m.type == 'error' and 'net::' not in m.text else None)
    g.goto(URL.replace('/test/', '/') + 'v.txt'); g.evaluate("o=>{for(const k in o)localStorage.setItem(k,o[k])}", {'ht-onb': '1', 'heimtraining-seen': '999', '__konten': json.dumps([dict(PW, ok=True)]), '__ich': 'p1', '__fbadmin': '1', '__fbstore': json.dumps({'test_users/p1/docs/cfg': C0})}); g.goto(URL); g.wait_for_timeout(2500)
    def tu(a, **d): g.evaluate("([a,d])=>{const b=document.createElement('button');b.dataset.a=a;Object.assign(b.dataset,d);document.body.append(b);b.click();b.remove()}", [a, d])
    foto = lambda n: BILD and g.screenshot(path=f'{BILD}/coach-{n}.png')
    tu('calEx', k=UEB); g.wait_for_timeout(1200); foto('blatt'); t = g.inner_text('#sheet'); ok('Knopf auf der Übungsseite', 'Mit Kamera-Coach üben' in t, t[:300])
    g.evaluate("()=>document.querySelector('#sheet [data-a=kamSkill]').click()"); g.wait_for_timeout(700); ok('Kamera offen', g.query_selector('#kam') is not None, g.inner_text('#sheet')[:300] if g.query_selector('#sheet') else '')
    warn = gut = 0
    for i in range(300):
        g.wait_for_timeout(200); k = g.evaluate("()=>{const e=document.querySelector('#kam .khin');return e?[e.className,e.textContent,document.querySelector('#kam .kzahl b').textContent]:null}")
        if not k: break
        if 'warn' in k[0] and not warn: warn = 1; g.wait_for_timeout(120); foto('falsch')
        if k[1] == 'Halten' and warn and g.evaluate("()=>__sag.some(t=>/Sekunden/.test(t))") and k[2] not in ('0:00', '0:01', '0') and not gut: gut = 1; foto('richtig')
        n = g.evaluate("()=>__sag.filter(t=>/Sekunden|^\\d+/.test(t)).length")
        if n >= 2 and warn: break
    print('gesagt:', g.evaluate('()=>__sag')); ok('Fehler angesagt', warn, k); ok('Stimme hat gesprochen', len(g.evaluate('()=>__sag')) > 2)
    g.evaluate("()=>document.querySelector('#kam [data-a=kamFertig]').click()"); g.wait_for_timeout(700); foto('ende'); t = g.inner_text('#kam'); ok('Auswertung', 'sauber' in t and '%' in t, t); print(t.replace('\n', ' '))
    ok('nichts läuft über', g.evaluate("()=>{const e=document.querySelector('.kende');return e.scrollWidth<=e.clientWidth+1}")); g.evaluate("()=>document.querySelector('#kam [data-a=kamNimm]').click()"); g.wait_for_timeout(900); foto('danach'); t = g.inner_text('#sheet'); ok('Ergebnis steht auf der Übungsseite', 'Letztes Mal' in t, t[:300]); g.wait_for_timeout(1500)
    k = json.loads(g.evaluate("()=>localStorage.getItem('__fbstore')"))['test_users/p1/docs/cfg'] if g.evaluate("()=>!!localStorage.getItem('__fbstore')") else {}; ok('gespeichert', ('kc_' + UEB) in json.dumps(k), list(k)[:9]); ok('keine Meldungen', not F, F); b.close()
ende()
