# Prüfstand für den Kamera-Coach: Die 3D-Person macht jeden Skill richtig und falsch vor.
# python3 punkte.py <ziel.json> [übungen …]      wahre 17 Körperpunkte aus mehreren Richtungen
# python3 punkte.py echt <ziel.json> [übungen …] dazu Bilder malen und die echte Körpererkennung (ki/koerper.onnx) darauf laufen lassen
import sys, os, json, base64, io, threading, http.server, functools
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'mensch')); import schau
from playwright.sync_api import sync_playwright
SEITEN = [90, 72, 108, -90, 65]
JS = r"""
const PKT = ['', '', '', '', '', 'oberarm1L', 'oberarm1R', 'unterarm1L', 'unterarm1R', 'handL', 'handR', 'bein1L', 'bein1R', 'wade1L', 'wade1R', 'fussL', 'fussR'], KOPF = [[0, .07, .115], [.032, .10, .095], [-.032, .10, .095], [.075, .075, .02], [-.075, .075, .02]];
window.reihe = async (k, falsch, art, drehs, hz, bild) => {
  const { c, b } = await buehne(art), U = BEWEGUNG[k], f = falsch ? U.falsch : null; if (falsch && !f) return null; const A = FIGUR.ablauf(b.S, U, f), V = FIGUR.V, ix = b.S.ix, n = Math.max(2, Math.round(A.dauer * hz)), R = [];
  const alle = []; for (let i = 0; i <= n; i++) { const e = FIGUR.loese(b.S, A.bei(A.dauer * i / n)); alle.push([e, PKT.map((q, j) => q ? e.P[ix[q]] : V.add(e.P[ix.kopf], V.qv(e.R[ix.kopf], KOPF[j])))]); }
  const ganz = alle.flatMap(x => x[1]), mi = [0, 1, 2].map(j => (Math.min(...ganz.map(p => p[j])) + Math.max(...ganz.map(p => p[j]))) / 2), gr = Math.max(...[0, 1, 2].map(j => Math.max(...ganz.map(p => p[j])) - Math.min(...ganz.map(p => p[j])))) + .5;
  for (const dr of drehs) { const a = dr * Math.PI / 180, ne = 3 * Math.PI / 180, r = [Math.cos(a), 0, -Math.sin(a)], v = [Math.sin(a) * Math.cos(ne), Math.sin(ne), Math.cos(a) * Math.cos(ne)], u = V.kreuz(v, r), fov = 40, d = gr / 2 / Math.tan(fov * Math.PI / 360) * 1.25, aug = V.add(mi, V.mal(v, d)), T = Math.tan(fov * Math.PI / 360); const F = [], B = [];
    if (bild) { c.width = c.height = 480; b.kleid({ hell: 1, akzent: '#4d8dff' }); b.geraete(U.ger || []); b.muskel([]); }
    alle.forEach(([e, P], i) => { F.push(P.map(p => { const q = V.add(p, V.mal(aug, -1)), t = -V.dot(q, v); return [+(.5 + V.dot(q, r) / t / T / 2).toFixed(4), +(.5 - V.dot(q, u) / t / T / 2).toFixed(4)]; }));
      if (bild && i % bild === 0) { b.knochen(e); b.male({ von: aug, nach: mi, fov, matte: U.matte, r: 2.4 }, 480, 480); const m = document.createElement('canvas'); m.width = m.height = 480; const x = m.getContext('2d'), h = x.createLinearGradient(0, 0, 0, 480); h.addColorStop(0, '#cfc8bd'); h.addColorStop(.62, '#b9b2a6'); h.addColorStop(.63, '#8d7a63'); h.addColorStop(1, '#a08b71'); x.fillStyle = h; x.fillRect(0, 0, 480, 480); x.drawImage(c, 0, 0); B.push([i, m.toDataURL('image/jpeg', .9)]); } });
    R.push({ dreh: dr, F, B }); }
  return { k, falsch: !!falsch, text: f ? f.text : '', art, dauer: A.dauer, hz: n / A.dauer, T: A.T.map(t => [t.k, +t.b.toFixed(2), +t.c.toFixed(2)]), R };
};"""
def seite(p):
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(schau.Still, directory=schau.WEB)); threading.Thread(target=srv.serve_forever, daemon=True).start()
    b = p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']); g = b.new_page(); g.on('pageerror', lambda e: print('FEHLER Seite', e)); g.goto(f'http://127.0.0.1:{srv.server_address[1]}/werkstatt/mensch/buehne.html'); g.wait_for_function('window.bereit'); g.add_script_tag(content=JS); return g
def netz():
    import numpy as np, onnxruntime as o; from PIL import Image
    s = o.InferenceSession(os.path.join(schau.WEB, 'ki', 'koerper.onnx'), providers=['CPUExecutionProvider'])
    def lauf(im, box):
        x, y, w = box; q = im.transform((192, 192), Image.Transform.AFFINE, (w / 192, 0, x, 0, w / 192, y), Image.Resampling.BILINEAR); r = s.run(None, {'input': np.asarray(q, dtype=np.int32)[None]})[0].reshape(17, 3); return [[float(x + a[1] * w), float(y + a[0] * w), float(a[2])] for a in r]
    return lauf
if __name__ == '__main__':
    a = sys.argv[1:]; echt = a[0] == 'echt'; a = a[1:] if echt else a; ziel, ks = a[0], a[1:]; aus = []
    with sync_playwright() as p:
        g = seite(p); ks = ks or g.evaluate('Object.keys(BEWEGUNG)')
        for k in ks:
            for f in (0, 1):
                for art in os.environ.get('ART', 'mw'):
                    r = g.evaluate('([k, f, a, d, hz, b]) => reihe(k, f, a, d, hz, b)', [k, f, art, [90, 70] if echt else SEITEN, 10, int(os.environ.get('JEDES', 6)) if echt else 0])
                    if r: aus.append(r)
    if echt:
        from PIL import Image; lauf = netz()
        for r in aus:
            for s in r['R']:
                E = []; box = {d: None for d in (0, 180)}
                for i, u in s.pop('B'):
                    im = Image.open(io.BytesIO(base64.b64decode(u.split(',')[1]))).convert('RGB'); z = [i]
                    for d in (0, 180): # aufrecht und auf den Kopf gedreht, mit mitwanderndem Ausschnitt wie in der App
                        q = im.rotate(180) if d else im; b = box[d] or (0, 0, 480); P = lauf(q, b); G = [x for x in P if x[2] > .25]
                        if len(G) >= 7: X = [x[0] for x in G]; Y = [x[1] for x in G]; w = min(528, max(120, max(max(X) - min(X), max(Y) - min(Y)) * 1.45 + 19)); n = ((min(X) + max(X) - w) / 2, (min(Y) + max(Y) - w) / 2, w); box[d] = tuple(v * .4 + m * .6 for v, m in zip(b, n)) if box[d] else n
                        else: box[d] = None
                        z.append([[round((480 - x[0] if d else x[0]) / 480, 4), round((480 - x[1] if d else x[1]) / 480, 4), round(x[2], 2)] for x in P])
                    E.append(z)
                s['E'] = E
    json.dump(aus, open(ziel, 'w')); print(len(aus), 'Reihen')
