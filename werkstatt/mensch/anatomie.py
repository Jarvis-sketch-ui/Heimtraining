#!/usr/bin/env python3
# Echte Muskeln unter der Haut: legt jeden Punkt der Haut auf den passenden Ort in BodyParts3D und schaut dort nach, welcher Muskel darunter liegt und wie hoch er steht.
# Quelle: BodyParts3D, (c) The Database Center for Life Science, CC Attribution 4.0 International (isa_BP3D_4.0_obj_99.zip und isa_element_parts.txt, nicht im Repo)
import os, collections
import numpy as np, trimesh
# Gruppe in der App -> Köpfe -> Datei, '?' = linke Seite unter diesem Namen
MU = dict(
    schulter=dict(vorn='FJ1468M', mitte='FJ1467M', hinten='FJ1513M'),
    brust=dict(oben='FJ1447M', mitte='FJ1464M', unten='FJ1446M'),
    bizeps=dict(kurz='FJ1512M', lang='FJ1478M', brachialis='?brachialis', korako='?coracobrachialis'),
    trizeps=dict(lang='FJ1479M', aussen='FJ1477M', innen='FJ1480M', anconeus='FJ1485M'),
    unterarm=dict(brachiorad='FJ1487M', ecrb='FJ1489M', ecrl='FJ1490M', ecu='FJ1472M', ecu2='FJ1517M', ed='FJ1492M', fcr='FJ1496M', fds='FJ1475M', fds2='FJ1499M', pl='FJ1502M', fcu='FJ1473M', fcu2='FJ1518M', pt='FJ1474M', pt2='FJ1516M'),
    trapez=dict(oben='FJ1521M', mitte='FJ1554M', unten='FJ1520M'), blatt=dict(infra='FJ1500M', tmin='FJ1508M'), lat=dict(tmaj='FJ1507M'),
    seite=dict(schraeg='FJ1452M', saege='?serratus anterior'),
    quad=dict(rf='FJ1433M', vl='FJ1442M', vm='FJ1443M', vi='FJ1441M'),
    beinhinten=dict(bl='FJ1395M', bk='FJ1444M', st='?semitendinosus', sm='?semimembranosus'),
    po=dict(gross='?gluteus maximus', mittel='?gluteus medius'), huefte=dict(tfl='?tensor fasciae latae'),
    adduktor=dict(gr='FJ1421M', al='?adductor longus', am='?adductor magnus', sart='?sartorius'),
    wade=dict(innen='FJ1397M', aussen='FJ1394M', soleus='?soleus'), schienbein=dict(ta='?tibialis anterior', edl='?extensor digitorum longus', fl='?fibularis longus'),
    hals=dict(scm='?sternocleidomastoid', lev='FJ1532M'), ruecken=dict(il='?iliocostalis lumborum', lt='?longissimus thoracis', it='?iliocostalis thoracis'))
KNOCHEN = dict(humerus='FJ3262', radius='FJ3277', ulna='FJ3286', femur='FJ3259', tibia='FJ3282', schulterblatt='FJ3279', schluessel='FJ3237', becken='FJ3288')
ARMTEILE = {'bizeps', 'trizeps', 'unterarm'}
GRUPPEN = ['nichts', 'brust', 'schulter', 'bizeps', 'trizeps', 'unterarm', 'lat', 'trapez', 'blatt', 'bauch', 'seite', 'ruecken', 'po', 'quad', 'beinhinten', 'adduktor', 'wade', 'schienbein', 'hals', 'huefte']
st = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
ein = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)

class Anatomie:
    def __init__(s, ordner):
        D = collections.defaultdict(list); s.o = ordner
        for z in list(open(os.path.join(ordner, 'elem.txt')))[1:]: c, n, e = z.rstrip('\n').split('\t'); D[n].append(e)
        s.koepfe = [('nichts', 'knochen')]; N = []; K = []; A = []
        for g, t in MU.items():
            for k, x in t.items():
                s.koepfe.append((g, k))
                for f in (D['left ' + x[1:]] if x[0] == '?' else [x]): m = s.lade(f); N.append(m); K.append(np.full(len(m.faces), len(s.koepfe) - 1)); A.append(g)
        for k, f in KNOCHEN.items(): m = s.lade(f); N.append(m); K.append(np.zeros(len(m.faces), int)); A.append(k)
        s.haut = s.lade('FJ2810'); arm = lambda a: a in ARMTEILE or a in ('humerus', 'radius', 'ulna')
        teil = lambda f: (lambda l: (trimesh.util.concatenate([N[i] for i in l]), np.concatenate([K[i] for i in l])))([i for i, a in enumerate(A) if f(a)])
        s.rumpf = teil(lambda a: not arm(a) and a not in ('quad', 'wade', 'schienbein', 'beinhinten', 'adduktor', 'femur', 'tibia')); s.arm = teil(lambda a: arm(a) or a in ('schulter', 'brust', 'lat', 'blatt', 'schulterblatt')); s.bein = teil(lambda a: a in ('quad', 'wade', 'schienbein', 'beinhinten', 'adduktor', 'femur', 'tibia', 'po', 'huefte', 'becken'))
        for k in ('lat', 'bauch'): s.koepfe.append((k, 'blatt' if k == 'lat' else 'gerade'))
        s.nr = {k: i for i, k in enumerate(s.koepfe)}
        # feste Orte in BodyParts3D
        s.P = dict(S=[.166, 1.318, .080], E=[.210, 1.047, .067], H=[.2505, .812, .1145], eq=[1., .05, -.05], hq=[1., 0, .05], Hu=[.062, .812, .085], Kn=[.075, .378, .078], Fu=[.067, .003, .075]); s.P = {k: np.array(v, float) for k, v in s.P.items()}
        ys = np.linspace(.70, 1.50, 41); v = s.haut.vertices; s.tief = []
        for y in ys: q = v[(np.abs(v[:, 1] - y) < .012) & (np.abs(v[:, 0]) < .035)][:, 2]; s.tief.append((q.max(), q.min()))
        s.ys = ys; s.tief = np.array(s.tief)
    def lade(s, f): m = trimesh.load(os.path.join(s.o, 'obj', f + '.obj'), process=False); return trimesh.Trimesh(m.vertices[:, [0, 2, 1]] * [.001, .001, -.001], m.faces[:, ::-1], process=False)

    def lage(s, M, N, w, J, haut):
        """M Punkte der Haut (linke Hälfte), N Normalen, w Gewichte {rumpf, ober, unter, schenkel, wade}, J Gelenke, haut: alle Punkte für die Scheiben -> Ort und Richtung in BodyParts3D"""
        P = s.P; aus = np.zeros_like(M); R = np.zeros_like(N)
        # Rumpf: Höhe über feste Stellen, Breite im Verhältnis der Schultern, Tiefe von Haut zu Haut
        y = np.interp(M[:, 1], [J['hu'][1] - 1, J['hu'][1], J['so'][1], J['ko'][1], J['ko'][1] + 1], [P['Hu'][1] - 1, P['Hu'][1], P['S'][1], 1.475, 2.475]); sx = P['S'][0] / J['so'][0]
        yy = np.interp(s.ys, [P['Hu'][1] - 1, P['Hu'][1], P['S'][1], 1.475, 2.475], [J['hu'][1] - 1, J['hu'][1], J['so'][1], J['ko'][1], J['ko'][1] + 1]); T = []
        for q in yy: z = haut[(np.abs(haut[:, 1] - q) < .014) & (np.abs(haut[:, 0]) < .045)][:, 2]; T.append((z.max(), z.min()) if len(z) else T[-1])
        T = np.array(T); k = np.ones(5) / 5; gl = lambda a: np.convolve(np.pad(a, 2, mode='edge'), k, 'valid'); vo, hi, VO, HI = (gl(x) for x in (T[:, 0], T[:, 1], s.tief[:, 0], s.tief[:, 1])); i = lambda a: np.interp(y, s.ys, a)
        t = (M[:, 2] - i(hi)) / (i(vo) - i(hi)); aus += w['rumpf'][:, None] * np.stack([M[:, 0] * sx, y, i(HI) + t * (i(VO) - i(HI))], 1); R += w['rumpf'][:, None] * N
        def glied(g, a, b, qa, qb, A, B, QA, QB, sc):
            l = b - a; L = B - A; t = (M - a) @ l / (l @ l); u = ein(l); U = ein(L); tt = np.clip(t, 0, 1)[:, None]; q = ein(qa * (1 - tt) + qb * tt); q = ein(q - (q @ u)[:, None] * u); Q = ein(QA * (1 - tt) + QB * tt); Q = ein(Q - (Q @ U)[:, None] * U); r = np.cross(u, q); RR = np.cross(U, Q); o = M - a - t[:, None] * l
            p = A + t[:, None] * L + ((o * q).sum(1)[:, None] * Q + (o * r).sum(1)[:, None] * RR) * sc; n = (N @ u)[:, None] * U + (N * q).sum(1)[:, None] * Q + (N * r).sum(1)[:, None] * RR; aus[:] += w[g][:, None] * p; R[:] += w[g][:, None] * n
        glied('ober', J['so'], J['el'], J['eq'], J['eq'], P['S'], P['E'], P['eq'], P['eq'], .85); glied('unter', J['el'], J['ha'], J['eq'], J['hq'], P['E'], P['H'], P['eq'], P['hq'], .9)
        x = np.array([1., 0, 0]); glied('schenkel', J['hu'], J['kn'], x, x, P['Hu'], P['Kn'], x, x, .85); glied('wade', J['kn'], J['fu'], x, x, P['Kn'], P['Fu'], x, x, .9)
        return aus, ein(R)

    def suche(s, Q, R, w):
        """-> Nummer des Muskelkopfs, Höhe seiner Oberfläche entlang der Richtung, Treffer"""
        a = w['ober'] + w['unter']; b = w['schenkel'] + w['wade']; r = w['rumpf']; n = len(Q); nr = np.zeros(n, int); h = np.full(n, np.nan)
        for (tm, K), m, weit in ((s.rumpf, (r >= a) & (r >= b), .05), (s.arm, (a > r) & (a >= b), .07), (s.bein, (b > r) & (b > a), .08)):
            i = np.where(m)[0]
            if not len(i): continue
            loc, ray, tri = tm.ray.intersects_location(Q[i] + R[i] * weit, -R[i], multiple_hits=False); hh = ((loc - Q[i][ray]) * R[i][ray]).sum(1); ok = hh > -.05; nr[i[ray[ok]]] = K[tri[ok]]; h[i[ray[ok]]] = hh[ok]
        return s.extra(Q, R, w, nr, h)
    def extra(s, Q, R, w, nr, h):
        """breiter Rückenmuskel und gerader Bauchmuskel fehlen in den Daten: hier von Hand, Orte in BodyParts3D"""
        x, y, z = Q.T; g = np.array([k[0] for k in s.koepfe])[nr]; r = w['rumpf']
        # Rücken: unter dem Trapez, von der Wirbelsäule bis zur Seite, oben über die Spitze vom Schulterblatt zur Achsel, unten schräg zum Beckenkamm
        wi = np.degrees(np.arctan2(x, -(z - .09))); oben = np.interp(x, [0, .05, .09, .13, .17], [1.205, 1.200, 1.200, 1.235, 1.285]); unten = np.interp(x, [0, .03, .06, .09, .12, .16], [.985, .985, .985, .990, 1.060, 1.13]); rand = 112 + 10 * st(1.08, 1.22, y)
        L = (r > .35) & (wi < rand) & (y < oben) & (y > unten) & ~np.isin(g, ['trapez', 'schulter', 'brust', 'blatt']) & (R[:, 2] < .45); nr = nr.copy(); h = h.copy(); nr[L] = s.nr[('lat', 'blatt')]
        # Bauch: zwei Bahnen vom Brustkorb zum Schambein
        B = (r > .5) & (x < np.interp(y, [.84, .95, 1.05, 1.15], [.028, .056, .066, .070])) & (x > .004) & (y > .83) & (y < 1.145) & (R[:, 2] > .3) & (g != 'brust'); nr[B] = s.nr[('bauch', 'gerade')]
        s.kante = dict(lat=(oben, unten, rand, wi)); return nr, h
