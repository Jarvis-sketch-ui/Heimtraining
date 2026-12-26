#!/usr/bin/env python3
"""Malt die neun Hintergründe aus gruende.js mit H und VS aus index.html und misst den Kontrast.

  python3 schau.py                 Kontaktbogen, Einzelbilder, Vorschaubilder und Messung
  python3 schau.py bild nacht glut nur diese malen (kein neuer Bogen)
  python3 schau.py messen          nur messen
  python3 schau.py zusammen        prüft, ob alle neun auch in ein gemeinsames Programm passen
  python3 schau.py ruhe            wie viel sich in einer Sekunde bewegt
  python3 schau.py zeit            Rechenzeit im Vergleich zu den bisherigen Hintergründen
  --webkit                         Safari-Unterbau statt Chrome
"""
import base64, io, json, re, sys, time
from pathlib import Path
from playwright.sync_api import sync_playwright

HIER = Path(__file__).resolve().parent
INDEX = HIER.parents[1] / 'index.html'
AUS = Path('/tmp/claude-0/s/541766261758/scratchpad/grund')
NAMEN = {'nacht': 'Nacht', 'tiefsee': 'Tiefsee', 'nordlicht': 'Nordlicht', 'sterne': 'Sterne', 'glut': 'Glut',
         'duenen': 'Dünen', 'nebel': 'Nebel', 'linien': 'Höhenlinien', 'schwarz': 'Schwarz'}

# Hauptteil für die neuen Hintergründe. NAME wird durch die Funktion ersetzt.
# Dunkel höchstens Helligkeit 0,078, das sind immer mehr als 7:1 zu #f4f4f7. Das Rauschen von genau einer
# Farbstufe löst Streifen auf und lässt reine Flächen (Schwarz) völlig ruhig.
HAUPT = '''
void main(){
 vec3 c=max(NAME(vec2(p.x,p.y+uOben)),0.);
 c=uDark>.5?grenze(c,.078,0.):min(c,1.);
 if(uDim>0.)c=uDark>.5?c*(1.-.94*uDim):grenze(c*(1.-.24*uDim),1.,.69);
 c+=(gZ(gl_FragCoord.xy+.5)-.5)/255.;
 if(uSchwarz>.5)c=vec3(.004,.004,.008);
 o=vec4(c,1);}'''


def teile():
    s = INDEX.read_text(encoding='utf-8')
    i = s.index('const WELLE = (() => {')
    s = s[i:i + 60000]
    vs = re.search(r'const VS = `(.*?)`', s, re.S).group(1)
    h = re.search(r', H = `(.*?)`', s, re.S).group(1)
    alt = re.search(r'const F_BG = H \+ `(.*?)`;', s, re.S).group(1)
    alles = INDEX.read_text(encoding='utf-8')
    farben = {n: json.loads(re.sub(r'(\w+):', r'"\1":', re.search(r'const %s = (\{.*?\});' % n, alles).group(1)).replace("'", '"')) for n in ('WFARB', 'WRUHIG')}
    return vs, h, alt, farben


JS = r'''
window.Z = (() => {
  const cv = document.createElement('canvas'), gl = cv.getContext('webgl2', { alpha: false, antialias: false, preserveDrawingBuffer: true });
  const UNI = '\nuniform float uT,uOben,uW,uVh,uDim;uniform vec3 uC[4];\n', PR = {};
  const bau = fs => { const p = gl.createProgram(); for (const [t, s] of [[gl.VERTEX_SHADER, VS], [gl.FRAGMENT_SHADER, fs]]) { const h = gl.createShader(t); gl.shaderSource(h, s); gl.compileShader(h); if (!gl.getShaderParameter(h, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(h)); gl.attachShader(p, h); }
    gl.linkProgram(p); if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(p)); const u = {}; for (let i = 0, n = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); i < n; i++) { const a = gl.getActiveUniform(p, i); u[a.name.replace('[0]', '')] = gl.getUniformLocation(p, a.name); } return { p, u }; };
  const altHaupt = ALT.slice(ALT.indexOf('void main(){')).replace(/vec3 c=uLook==4[^;]*;/, 'vec3 c=NAME(q);').replace('uLook==0?.15:.20', '.20');
  // art: neu = empfohlener Hauptteil, alt = Nachbehandlung wie heute, uLook = bisheriger Hintergrund mit dieser Nummer
  const prog = (name, art) => PR[name + art] = PR[name + art] || bau(art === 'uLook' ? H + ALT : H + UNI + GRUENDE_H + GRUENDE[name] + (art === 'alt' ? altHaupt : HAUPT).replace('NAME', name));
  gl.bindVertexArray(gl.createVertexArray());
  const rgb = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16) / 255);
  function mal(name, o) { const w = o.w || 390, vh = o.vh || 844, k = o.k || 1.5, von = o.von || 0, hoch = o.hoch || vh, a = Math.round(w * k), b = Math.round(hoch * k); if (cv.width !== a || cv.height !== b) { cv.width = a; cv.height = b; } gl.viewport(0, 0, a, b);
    const { p, u } = prog(name, o.art || 'neu'); gl.useProgram(p); gl.uniform4f(u.uQ, 0, von, w, von + hoch); gl.uniform2f(u.uRes, w, hoch); gl.uniform2f(u.uBd, von, hoch); gl.uniform1f(u.uDark, o.dunkel ? 1 : 0); gl.uniform1f(u.uSchwarz, 0); gl.uniform1f(u.uT, o.t == null ? 20 : o.t); gl.uniform1f(u.uOben, 0); gl.uniform1f(u.uW, w); gl.uniform1f(u.uVh, vh); gl.uniform1f(u.uDim, o.dim || 0); if (u.uLook) gl.uniform1i(u.uLook, o.look); gl.uniform3fv(u.uC, o.f.map(rgb).flat()); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); }
  const LIN = Float64Array.from({ length: 256 }, (_, i) => { const c = i / 255; return c <= .04045 ? c / 12.92 : ((c + .055) / 1.055) ** 2.4; });
  const L = (r, g, b) => .2126 * LIN[r] + .7152 * LIN[g] + .0722 * LIN[b];
  function mess(name, o) { mal(name, o); const n = cv.width * cv.height, d = new Uint8Array(n * 4); gl.readPixels(0, 0, cv.width, cv.height, gl.RGBA, gl.UNSIGNED_BYTE, d); let mn = 9, mx = -1, s = 0, wo = 0; for (let i = 0; i < n; i++) { const l = L(d[i * 4], d[i * 4 + 1], d[i * 4 + 2]); s += l; if (l < mn) mn = l; if (l > mx) { mx = l; wo = i; } }
    const t = o.dunkel ? L(244, 244, 247) : L(17, 17, 22), t2 = o.dunkel ? L(163, 163, 176) : L(92, 92, 104), v = t => o.dunkel ? (t + .05) / (mx + .05) : (mn + .05) / (t + .05); return { mn, mx, mittel: s / n, k: v(t), k2: v(t2), farbe: [...d.slice(wo * 4, wo * 4 + 3)] }; }
  function zeit(name, o, n = 6) { mal(name, o); const px = new Uint8Array(4), z = []; gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); for (let i = 0; i < n; i++) { const a = performance.now(); mal(name, { ...o, t: 20 + i }); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); z.push(performance.now() - a); } return Math.min(...z); }
  return { bau, bild: (name, o) => { mal(name, o); return cv.toDataURL('image/png'); }, mess, zeit, fehler: () => gl.getError(), art: () => { const e = gl.getExtension('WEBGL_debug_renderer_info'); return e ? gl.getParameter(e.UNMASKED_RENDERER_WEBGL) : gl.getParameter(gl.RENDERER); } };
})();
'''

CSS = '''*{box-sizing:border-box;margin:0}body{font-family:-apple-system,"Inter","SF Pro Display",system-ui,sans-serif;background:#2a2a2e;padding:24px;width:2584px}
.b{display:grid;grid-template-columns:repeat(6,390px);gap:44px 36px}.f{color:#ddd;font-size:22px;margin:0 0 10px}
.h{position:relative;width:390px;height:844px;border-radius:44px;overflow:hidden;background-size:100% 100%}
.h h1{position:absolute;left:20px;top:78px;font-size:34px;font-weight:700;letter-spacing:-.6px}.h small{position:absolute;left:20px;top:58px;font-size:15px}
.k{position:absolute;left:16px;right:16px;border-radius:22px;padding:18px}.k b{font-size:17px;display:block}.k span{font-size:30px;font-weight:700;display:block;margin-top:10px}.k em{font-style:normal;font-size:14px;opacity:.6}
.l{position:absolute;left:16px;right:16px;bottom:26px;height:62px;border-radius:31px;display:flex;align-items:center;justify-content:space-around;font-size:11px;font-weight:600;backdrop-filter:blur(14px) saturate(1.5)}
.d{color:#f4f4f7}.d .k{background:#121215;box-shadow:inset 0 0 0 1px #ffffff0d}.d small{color:#9a9aa6}.d .l{background:#ffffff14;box-shadow:inset 0 0 0 1px #ffffff24,inset 0 1px 0 #ffffff30}
.w{color:#111116}.w .k{background:#fff;box-shadow:0 1px 3px #0000000d}.w small{color:#5c5c68}.w .l{background:#ffffff8c;box-shadow:inset 0 0 0 1px #fff,0 6px 24px #0000001a}
.v{display:flex;gap:18px;margin-top:40px}.v div{text-align:center;color:#ddd;font-size:14px}.v i{display:block;width:66px;height:88px;border-radius:22px;background-size:cover;margin-bottom:6px;filter:var(--heb,none)}'''


def handy(bild, dunkel):
    k = ''.join(f'<div class="k" style="top:{t}px;height:{h}px"><b>{a}</b><span>{z}</span><em>{e}</em></div>' for t, h, a, z, e in
                ((142, 168, 'Training', '42 min', '4 von 6 Übungen'), (322, 150, 'Schlaf', '7 h 26', 'Ziel 8 h'), (484, 176, 'Essen', '1840 kcal', 'noch 460')))
    return (f'<div class="h {"d" if dunkel else "w"}" style="background-image:url({bild})"><small>Samstag, 26. Dezember</small><h1>Heute</h1>{k}'
            '<div class="l"><span>Heute</span><span>Plan</span><span>Essen</span><span>Coach</span><span>Mehr</span></div></div>')


def main():
    arg = [a for a in sys.argv[1:] if not a.startswith('--')]
    wk = '--webkit' in sys.argv
    was = arg[0] if arg else 'alles'
    AUS.mkdir(parents=True, exist_ok=True)
    vs, h, alt, farben = teile()
    ruhig = farben['WRUHIG']
    namen = [n for n in NAMEN if was != 'bild' or not arg[1:] or n in arg[1:]]
    t0 = time.time()
    with sync_playwright() as p:
        br = p.webkit.launch() if wk else p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        try:
            s = br.new_page(viewport={'width': 2584, 'height': 900})
            s.set_content('<!doctype html><meta charset=utf-8><style>%s</style><body>' % CSS)
            s.add_script_tag(content='const VS=%s,H=%s,ALT=%s,HAUPT=%s;' % tuple(json.dumps(x) for x in (vs, h, alt, HAUPT)))
            s.add_script_tag(path=str(HIER / 'gruende.js'))
            s.add_script_tag(content=JS)
            print('Grafik:', s.evaluate('Z.art()'))
            fehlt = s.evaluate('n => n.filter(x => !GRUENDE[x]).concat(Object.keys(GRUENDE).filter(x => !n.includes(x)))', list(NAMEN))
            assert not fehlt, fehlt
            if was in ('alles', 'bild'):
                bogen, klein = [], []
                for n in namen:
                    for dunkel in (True, False):
                        o = {'dunkel': dunkel, 'f': ruhig['today']}
                        b = s.evaluate('([n, o]) => Z.bild(n, o)', [n, o])
                        (AUS / f'roh_{n}_{"dunkel" if dunkel else "hell"}.png').write_bytes(base64.b64decode(b.split(',')[1]))
                        v = s.evaluate('([n, o]) => Z.bild(n, o)', [n, dict(o, w=390, vh=520, k=132 / 390)])
                        bogen.append(f'<div><p class="f">{NAMEN[n]}, {"dunkel" if dunkel else "hell"}</p>{handy(b, dunkel)}</div>')
                        klein.append(f'<div><i style="background-image:url({v})"></i>{NAMEN[n]}</div>')
                s.evaluate('h => { document.body.innerHTML = h }', f'<div class="b">{"".join(bogen)}</div><div class="v">{"".join(klein[0::2])}</div><div class="v">{"".join(klein[1::2])}</div><div class="v" style="--heb:brightness(1.9)">{"".join(klein[0::2])}</div>')
                s.wait_for_timeout(300)
                if was == 'alles':
                    s.screenshot(path=str(AUS / 'bogen.png'), full_page=True)
                    s.locator('.v').nth(0).screenshot(path=str(AUS / 'klein_dunkel.png'))
                    s.locator('.v').nth(1).screenshot(path=str(AUS / 'klein_hell.png'))
                    print('Bogen:', AUS / 'bogen.png')
                for i, el in enumerate(s.locator('.h').all()):
                    el.screenshot(path=str(AUS / f'handy_{namen[i // 2]}_{"hell" if i % 2 else "dunkel"}.png'))
            if was in ('alles', 'messen'):
                # alle Bereiche, beide Farbtafeln, mehrere Zeitpunkte, Bildausschnitt samt Rand für die Glasleisten (70 oben und unten)
                r = s.evaluate('''([namen, T]) => { const aus = {}; for (const n of namen) for (const dunkel of [true, false]) for (const [art, dim] of [['neu', 0], ['alt', 0], ['neu', 1]]) { let m = null, z = 0;
                    for (const tafel in T) for (const b in T[tafel]) for (const t of [20, 3100]) { const e = Z.mess(n, { dunkel, f: T[tafel][b], t, art, dim, k: 1, von: -70, hoch: 984 }); z++; if (!m || e.k < m.k) m = { ...e, tafel, b, t }; }
                    aus[n + (dunkel ? ' dunkel' : ' hell') + (art === 'alt' ? ' alte Nachbehandlung' : dim ? ' voll abgedunkelt' : '')] = { ...m, z }; } return aus; }''', [namen, farben])
                schlecht = 0
                for k, e in r.items():
                    ok = e['k'] >= 7
                    schlecht += not ok
                    print(f"{'ok  ' if ok else 'ZU SCHWACH'} {k:42s} schwächster Kontrast {e['k']:5.2f}:1, graue Nebenschrift {e['k2']:5.2f}:1  Helligkeit {e['mn']:.4f} bis {e['mx']:.4f}  hellste Farbe {e['farbe']}  ({e['z']} Bilder)")
                print('Schwächster Wert:', round(min(e['k'] for e in r.values()), 2), '| unter 7:', schlecht)
            if was == 'zeit':
                z = s.evaluate('''([namen, f]) => { const o = { dunkel: true, f, vh: 844, k: 1 }, a = {}; for (const [n, l] of [['ruhig', 4], ['Farblicht', 0], ['Laufbahn', 2], ['Puls', 3]]) a['bisher ' + n] = Z.zeit('x', { ...o, art: 'uLook', look: l }); for (const n of namen) a[n] = Z.zeit(n, o); return a; }''', [namen, ruhig['today']])
                for k, v in z.items():
                    print(f'{k:20s} {v:7.1f} ms')
            if was == 'zusammen':
                # alle neun in einem einzigen Programm neben den bisherigen Funktionen: keine doppelten Namen
                print(s.evaluate('''() => { const a = Z.bau(H + ALT.replace('void main(){', () => GRUENDE_H + Object.values(GRUENDE).join('\\n') + 'void main(){').replace('uLook==4?', Object.keys(GRUENDE).map((n, i) => `uLook==${10 + i}?${n}(q):`).join('') + 'uLook==4?')); return 'ein gemeinsames Programm übersetzt, Uniforms: ' + Object.keys(a.u).join(' '); }'''))
            if was == 'ruhe':
                # Wie stark ändert sich ein Bildpunkt in einer Sekunde (uT läuft 0,55 je Sekunde)? Angabe in Farbstufen von 255
                import numpy as np
                from PIL import Image
                hol = lambda n, d, t: np.asarray(Image.open(io.BytesIO(base64.b64decode(s.evaluate('([n, o]) => Z.bild(n, o)', [n, {'dunkel': d, 'f': ruhig['today'], 'k': 1, 't': t}]).split(',')[1]))).convert('RGB')).astype(int)
                for n in namen:
                    print(f'{n:10s}', *(f"{'dunkel' if d else 'hell'}: im Mittel {np.abs(a - b).mean():.3f}, höchstens {np.abs(a - b).max()}  " for d in (True, False) for a, b in [(hol(n, d, 20), hol(n, d, 20.55))]))
            print('WebGL-Fehler:', s.evaluate('Z.fehler()'))
        finally:
            br.close()
    print('Dauer', round(time.time() - t0, 1), 's')


main()
