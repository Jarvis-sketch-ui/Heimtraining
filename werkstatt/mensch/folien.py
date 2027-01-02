"""Bilder für die Folien beim ersten Start: python3 werkstatt/mensch/folien.py
kamera-dunkel.webp und kamera-hell.webp: zwei Skills in je 10 Bildern (5 x 4, erst L-Sitz, dann Planche) mit den Punkten der Kamera auf dem Körper. skill-dunkel.webp und skill-hell.webp: drei Stufen zum Handstand."""
import os, sys, io, base64, threading, functools, http.server
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import schau
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright
JS = """async ([k, koerper, ts, w, h, hell, rand, dreh, neig]) => {
  const V = FIGUR.V, D = await FIGUR.laden(koerper), c = document.createElement('canvas'), b = FIGUR.Buehne(c, D, { koerper, behalten: true }), U = BEWEGUNG[k], A = FIGUR.ablauf(b.S, U); c.width = w; c.height = h; b.kleid({ hell, akzent: '#9d8df1' }); b.geraete(U.ger || []); b.muskel(U.mu || []);
  const G = ['kopf', 'oberarm1L', 'oberarm1R', 'unterarm1L', 'unterarm1R', 'handL', 'handR', 'bein1L', 'bein1R', 'wade1L', 'wade1R', 'fussL', 'fussR'].filter(x => b.S.ix[x] != null), T = ts.map(t => typeof t === 'string' ? (x => (x.b + x.c) / 2)(A.T.filter(x => x.k === t || t === '*').sort((a, b) => (b.c - b.b) - (a.c - a.b))[0]) : t), E = T.map(t => FIGUR.loese(b.S, A.bei(t))), P = [];
  for (const e of E) for (const x in b.S.ix) { P.push(e.P[b.S.ix[x]]); if (x === 'kopf') P.push(V.add(e.P[b.S.ix[x]], V.qv(e.R[b.S.ix[x]], [0, .2, 0]))); }
  const si = U.sicht || [60, 8], a = (dreh ?? si[0]) * Math.PI / 180, n = (neig ?? si[1]) * Math.PI / 180, r = [Math.cos(a), 0, -Math.sin(a)], v = [Math.sin(a) * Math.cos(n), Math.sin(n), Math.cos(a) * Math.cos(n)], u = V.kreuz(v, r), g = q => { const l = P.map(p => V.dot(p, q)); return [Math.min(...l), Math.max(...l)]; }, X = g(r), Y = g(u), Z = g(v), z = V.add(V.add(V.mal(r, (X[0] + X[1]) / 2), V.mal(u, (Y[0] + Y[1]) / 2)), V.mal(v, (Z[0] + Z[1]) / 2)), f = Math.tan(12 * Math.PI / 180), d = Math.max((Y[1] - Y[0] + rand) / 2 / f, (X[1] - X[0] + rand) / 2 / f / (w / h)) + (Z[1] - Z[0]) * .3, von = V.add(z, V.mal(v, d)), aus = [];
  for (const e of E) { b.knochen(e); b.male({ von, nach: z, fov: 24, matte: U.matte, mu: 1, r: U.weit || 1.7 }, w, h); aus.push({ u: c.toDataURL('image/png'), p: Object.fromEntries(G.map(x => { const q = V.sub(e.P[b.S.ix[x]], von), t = -V.dot(q, v); return [x, [w / 2 + V.dot(q, r) / t / f * h / 2, h / 2 - V.dot(q, u) / t / f * h / 2]]; })) }); }
  return { B: aus, K: Object.keys(b.S.ix), T: A.T.map(x => [x.k, x.b, x.c]) };
}"""
auf = lambda u: Image.open(io.BytesIO(base64.b64decode(u.split(',')[1]))).convert('RGBA')
ZIEL = lambda n: os.path.join(schau.WEB, 'figur', n)
def punkte(im, p, hell, k=2):
    """Linien zwischen den Gelenken, wie die Kamera sie sieht. Vierfach groß gezeichnet, damit die Kanten glatt sind"""
    e = Image.new('RGBA', (im.width * k, im.height * k)); d = ImageDraw.Draw(e); q = {a: (x * k, y * k) for a, (x, y) in p.items()}
    for s in 'RL':
        fern = s == 'R'; K = [q[n + s] for n in ('hand', 'unterarm1', 'oberarm1', 'bein1', 'wade1', 'fuss') if n + s in q]
        if hell: d.line(K, fill=(25, 26, 34, 60 if fern else 130), width=round(im.width / 84 * k), joint='curve') # auf Weiß braucht die Linie einen Rand
        d.line(K, fill=(255, 255, 255, 110 if fern else 245), width=round(im.width / 130 * k), joint='curve')
        for x, y in K: r = im.width / 75 * k; hell and d.ellipse((x - r * 1.22, y - r * 1.22, x + r * 1.22, y + r * 1.22), fill=(25, 26, 34, 60 if fern else 130)); d.ellipse((x - r, y - r, x + r, y + r), fill=(52, 211, 153, 130 if fern else 255), outline=(255, 255, 255, 110 if fern else 255), width=round(im.width / 260 * k))
    im.alpha_composite(e.resize(im.size, Image.LANCZOS)); return im
if __name__ == '__main__':
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(schau.Still, directory=schau.WEB)); threading.Thread(target=srv.serve_forever, daemon=True).start()
    with sync_playwright() as p:
        b = p.chromium.launch(); g = b.new_page(); g.goto(f'http://127.0.0.1:{srv.server_address[1]}/werkstatt/mensch/buehne.html'); g.wait_for_function('window.bereit')
        for art, hell in (('dunkel', False), ('hell', True)):
            W, H = 480, 250; G = Image.new('RGBA', (W * 5, H * 4))
            # [Übung, von, bis, Rand, Blick]: das letzte Bild ist die saubere Haltung, Bild 6 die, bei der die Kamera etwas sagt
            for n, (k, a, z, rand, dreh, neig) in enumerate((('ls', 1.0, 2.75, .34, 84, 7), ('pl', 2.95, 4.7, .2, 78, 8))):
                r = g.evaluate(JS, [k, 'm', [a + (z - a) * i / 9 for i in range(10)], W * 2, H * 2, hell, rand, dreh, neig])
                for i, x in enumerate(r['B']): G.paste(punkte(auf(x['u']), x['p'], hell).resize((W, H), Image.LANCZOS), (i % 5 * W, (i // 5 + n * 2) * H))
            G.save(ZIEL(f'kamera-{art}.webp'), quality=74, method=6); print('kamera', art, os.path.getsize(ZIEL(f'kamera-{art}.webp')) // 1024, 'KB')
            G = Image.new('RGBA', (3 * 300, 480))
            for i, (k, m) in enumerate((('kr', 'm'), ('hsb', 'm'), ('hs', 'm'))): G.paste(auf(g.evaluate(JS, [k, m, ['*'], 600, 960, hell, .2, None, None])['B'][0]['u']).resize((300, 480), Image.LANCZOS), (i * 300, 0))
            G.save(ZIEL(f'skill-{art}.webp'), quality=86, method=6); print(art, os.path.getsize(ZIEL(f'skill-{art}.webp')) // 1024, 'KB')
        b.close()
    srv.shutdown()
