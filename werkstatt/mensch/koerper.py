#!/usr/bin/env python3
# Baut den Körper für die 3D-Figur (figur/mensch.bin) aus den freien Daten von MakeHuman (CC0 1.0).
# Quellen, alle nicht im Repo, weil zu groß:
#  1. das Paket "anny" 0.6.2 von PyPI, darin anny/data/mpfb2 (Körper, CC0)
#  2. makehuman_system_assets_cc0.zip von files.makehumancommunity.org (Haut, Haare, Augen, Brauen, Wimpern, CC0)
#  3. BodyParts3D 4.0 (echte Muskeln, CC BY 4.0, siehe anatomie.py): Die Quelle muss in der App genannt werden
# Aufruf: python3 koerper.py <Ordner mpfb2> <Ordner makehuman_system_assets> <Ordner BodyParts3D> [Zielordner]   (braucht numpy, scipy, trimesh, embreex, xatlas, pillow)
# Beide Körper (m, w) teilen sich Dreiecke und Gewichte, nur die Orte der Punkte sind verschieden.
# Der Mann trägt eine kurze Sporthose, die Frau dazu ein Sport-Top. Haut unter der Hose kommt gar nicht erst in die Datei.
import json, gzip, sys, os, struct, zlib
import numpy as np
from scipy.spatial import ConvexHull, cKDTree
D = sys.argv[1].rstrip('/') + '/'
HIER = os.path.dirname(os.path.abspath(__file__))
MH = sys.argv[2].rstrip('/') + '/'; BP = sys.argv[3]; ZO = sys.argv[4] if len(sys.argv) > 4 else os.path.join(HIER, '..', '..', 'figur'); ZIEL = os.path.join(ZO, 'mensch.bin')
sys.path.insert(0, HIER); import anatomie

# ---------- Rohdaten ----------
V0, F, G, VT, FT = [], [], [], [], []; g = ''
for z in open(D + '3dobjs/base.obj'):
    if z.startswith('v '): V0.append([float(q) for q in z.split()[1:4]])
    elif z.startswith('g '): g = z[2:].strip()
    elif z.startswith('vt '): VT.append([float(q) for q in z.split()[1:3]])
    elif z.startswith('f '): q_ = [q.split('/') for q in z.split()[1:]]; F.append([int(q[0]) - 1 for q in q_]); FT.append([int(q[1]) - 1 for q in q_]); G.append(g)
VT = np.array(VT); V0 = np.array(V0) * .1; N0 = len(V0)
GR = json.load(open(D + 'mesh_metadata/basemesh_vertex_groups.json'))
def pkt(n): return np.concatenate([np.arange(a, b + 1) for a, b in GR[n]])
RIG = json.load(open(D + 'rigs/standard/rig.default.json')); RIG = RIG.get('bones', RIG)
GEW = json.load(open(D + 'rigs/standard/weights.default.json'))['weights']

def zeilen(name):
    for z in gzip.open(D + 'targets/' + name + '.target.gz', 'rt'):
        q = z.split()
        if len(q) == 4 and q[0][0] != '#': yield int(q[0]), np.array([float(x) for x in q[1:]]) * .1
def ziel(V, name, w):
    if w:
        for i, d in zeilen(name): V[i] += d * w
def menge(name, ab=.0008):
    a = np.zeros(N0, bool)
    for i, d in zeilen(name): a[i] = np.linalg.norm(d) > ab
    return a

def gestalt(ges, muskel, gewicht, groesse, ideal, extra=()):
    """Mischt die Grundformen: junge Erwachsene, sportlich. muskel und gewicht 0 bis 1, .5 = Durchschnitt."""
    V = V0.copy(); alt = 'young'
    def teile(v, a, b, c): return [(b, 1 - (v - .5) * 2), (c, (v - .5) * 2)] if v >= .5 else [(a, 1 - v * 2), (b, v * 2)]
    M = teile(muskel, 'minmuscle', 'averagemuscle', 'maxmuscle'); W = teile(gewicht, 'minweight', 'averageweight', 'maxweight')
    for r in ('african', 'asian', 'caucasian'): ziel(V, f'macrodetails/{r}-{ges}-{alt}', 1 / 3)
    for m, a in M:
        for w, b in W:
            if a * b < 1e-6: continue
            ziel(V, f'macrodetails/universal-{ges}-{alt}-{m}-{w}', a * b)
            h = 'maxheight' if groesse > .5 else 'minheight'
            ziel(V, f'macrodetails/height/{ges}-{alt}-{m}-{w}-{h}', a * b * abs(groesse - .5) * 2)
            ziel(V, f'macrodetails/proportions/{ges}-{alt}-{m}-{w}-idealproportions', a * b * ideal)
    for n, w in extra: ziel(V, n, w)
    return V

# ---------- Skelett: 163 Knochen auf 65 zusammengefasst ----------
KN = ['becken', 'bauch1', 'bauch2', 'brust1', 'brust2', 'brust3', 'hals1', 'hals2', 'kopf']
ELT = [-1, 0, 1, 2, 3, 4, 5, 6, 7]
QUELLE = {'becken': 'spine05', 'bauch1': 'spine05', 'bauch2': 'spine04', 'brust1': 'spine03', 'brust2': 'spine02', 'brust3': 'spine01', 'hals1': 'neck01', 'hals2': 'neck02', 'kopf': 'head'}
ARM = [('schluessel', 'clavicle', 'brust3'), ('schulter', 'shoulder01', 'schluessel'), ('oberarm1', 'upperarm01', 'schulter'), ('oberarm2', 'upperarm02', 'oberarm1'), ('unterarm1', 'lowerarm01', 'oberarm2'), ('unterarm2', 'lowerarm02', 'unterarm1'), ('hand', 'wrist', 'unterarm2')]
FI = ['daumen', 'zeige', 'mittel', 'ring', 'klein']
BEIN = [('bein1', 'upperleg01', 'becken'), ('bein2', 'upperleg02', 'bein1'), ('wade1', 'lowerleg01', 'bein2'), ('wade2', 'lowerleg02', 'wade1'), ('fuss', 'foot', 'wade2'), ('zehen', None, 'fuss')]
for S in 'LR':
    for n, q, e in ARM: KN.append(n + S); QUELLE[n + S] = q + '.' + S; ELT.append(KN.index(e + S) if e != 'brust3' else KN.index(e))
    for i, f in enumerate(FI):
        for k in (1, 2, 3): KN.append(f'{f}{k}{S}'); QUELLE[KN[-1]] = f'finger{i + 1}-{k}.{S}'; ELT.append(KN.index(f'{f}{k - 1}{S}') if k > 1 else KN.index('hand' + S))
    for n, q, e in BEIN: KN.append(n + S); QUELLE[n + S] = q and q + '.' + S; ELT.append(KN.index(e + S) if e != 'becken' else 0)
KN += ['zopf1', 'zopf2']; ELT += [KN.index('kopf'), len(KN) - 2]; QUELLE['zopf1'] = QUELLE['zopf2'] = None
NK = len(KN)
UMKEHR = {q: k for k, q in QUELLE.items() if q and k != 'becken'}
def heim(b):
    """zu welchem meiner Knochen gehört ein Knochen der Vorlage"""
    if b in ('root', 'pelvis.L', 'pelvis.R'): return 'becken'
    if b.startswith('breast'): return 'brust3'
    if b == 'neck03': return 'hals2'
    if b.startswith('toe'): return 'zehen' + b[-1]
    if b.startswith('metacarpal'): return 'hand' + b[-1]
    while b not in UMKEHR: b = RIG[b]['parent']
    return UMKEHR[b]
GW = np.zeros((N0, NK))
for b, l in GEW.items():
    k = KN.index(heim(b))
    for i, x in l: GW[i, k] += x
GW /= np.maximum(GW.sum(1, keepdims=True), 1e-9)
def ort(V, d):
    s = d['strategy']
    if s == 'CUBE': a = GR[d['cube_name']][0]; return V[a[0]:a[1] + 1].mean(0)
    return V[d['vertex_index']] if s == 'VERTEX' else V[d['vertex_indices']].mean(0)
def wuerfel(V, n): a = GR['joint-' + n][0]; return V[a[0]:a[1] + 1].mean(0)
def gelenke(V):
    J = np.array([ort(V, RIG[QUELLE[k]]['head']) if QUELLE[k] else np.zeros(3) if k[:4] == 'zopf' else wuerfel(V, f'{k[-1].lower()}-foot-1') for k in KN])
    J[:, 0] = np.where(np.abs(J[:, 0]) < .004, 0, J[:, 0])
    E = {}
    for S in 'LR':
        s = S.lower(); E['spitze' + S] = wuerfel(V, s + '-finger-3-4'); E['zeh' + S] = wuerfel(V, s + '-toe-2-4')
    E['scheitel'] = wuerfel(V, 'head-2'); return J, E

# ---------- Netze ----------
class Netz:
    def __init__(s, M, W, B, T, mat, c=None): s.M, s.W, s.B, s.T = M, W, B, np.asarray(T, int).reshape(-1, 3); s.mat = np.full(len(s.T), mat, int) if np.isscalar(mat) else np.asarray(mat, int); s.c = np.ones((len(M), 3)) if c is None else c
    def kopie(s): return Netz(s.M.copy(), s.W.copy(), s.B.copy(), s.T.copy(), s.mat.copy(), s.c.copy()).mit(s)
    def putz(s):
        """unbenutzte Punkte weg"""
        u = np.unique(s.T); k = np.full(len(s.M), -1); k[u] = np.arange(len(u)); return Netz(s.M[u], s.W[u], s.B[u], k[s.T], s.mat, s.c[u]).mit(s)
    def mit(s, o, m=slice(None)): # Ort im Hautbild je Ecke mitnehmen
        if getattr(o, 'uv', None) is not None: s.uv = o.uv[m]
        return s
    def wahl(s, m): return Netz(s.M, s.W, s.B, s.T[m], s.mat[m], s.c).mit(s, m).putz()
def normalen(P, T):
    n = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); N = np.zeros_like(P)
    for i in range(3): np.add.at(N, T[:, i], n)
    l = np.linalg.norm(N, axis=1, keepdims=True); l[l == 0] = 1; return N / l
def aus(flaechen, M, W, mat): # Vierecke entlang der kürzeren Diagonale teilen
    T = []
    for f in flaechen:
        if len(f) == 3: T.append(f); continue
        a, b, c, d = f
        T += [[a, b, c], [a, c, d]] if np.linalg.norm(M[a] - M[c]) <= np.linalg.norm(M[b] - M[d]) else [[a, b, d], [b, c, d]]
    return Netz(M, W, GW, np.array(T), mat).putz()
def teile(N, f, eps=1e-5):
    """zerschneidet die Dreiecke entlang f = 0, gibt das neue Netz und f an den Punkten zurück"""
    f = np.where(np.abs(f) < eps, eps, f); M, W, B, C, H = list(N.M), list(N.W), list(N.B), list(N.c), list(f); K = {}; T = []; mat = []
    def neu(a, b):
        k = (min(a, b), max(a, b))
        if k not in K:
            t = H[a] / (H[a] - H[b]); K[k] = len(M)
            for L in (M, W, B, C): L.append(L[a] * (1 - t) + L[b] * t)
            H.append(0.)
        return K[k]
    for t, m in zip(N.T, N.mat):
        s = [H[i] > 0 for i in t]
        if all(s) or not any(s): T.append(list(t)); mat.append(m); continue
        i = [k for k in range(3) if s[k] != s[(k + 1) % 3] and s[k] != s[(k + 2) % 3]][0]; a, b, c = t[i], t[(i + 1) % 3], t[(i + 2) % 3]; p, q = neu(a, b), neu(a, c)
        T += [[a, p, q], [p, b, c], [p, c, q]]; mat += [m] * 3
    return Netz(np.array(M), np.array(W), np.array(B), np.array(T), mat, np.array(C)), np.array(H)
def seite(N, f): # je Dreieck: liegt es auf der Seite f > 0
    return f[N.T].sum(1) > 0
def schneide(N, f):
    """behält nur f <= 0, mit sauberer Schnittkante"""
    N, f = teile(N, f); return N.wahl(~seite(N, f))
def rand(N):
    k = np.sort(np.concatenate([N.T[:, [0, 1]], N.T[:, [1, 2]], N.T[:, [2, 0]]]), 1); u, z = np.unique(k, axis=0, return_counts=True); return u[z == 1]
def nachbarn(N):
    import scipy.sparse as sp
    k = np.concatenate([N.T[:, [0, 1]], N.T[:, [1, 2]], N.T[:, [2, 0]]]); k = np.concatenate([k, k[:, ::-1]]); A = sp.csr_matrix((np.ones(len(k)), (k[:, 0], k[:, 1])), (len(N.M),) * 2); A.data[:] = 1; A = A.multiply(1 / np.maximum(np.asarray(A.sum(1)), 1)).tocsr(); return A
def glatt(N, n, lam=.5, wo=None, saum=True):
    """glättet beide Körper gleich. Der Saum gleitet nur an sich selbst entlang"""
    A = nachbarn(N); R = rand(N); import scipy.sparse as sp
    if len(R):
        k = np.concatenate([R, R[:, ::-1]]); L = sp.csr_matrix((np.ones(len(k)), (k[:, 0], k[:, 1])), A.shape); r = np.unique(R); A = A.tolil()
        for i in r: A[i] = (L[i] / L[i].sum()) if saum else 0
        A = A.tocsr()
        if not saum:
            wo = np.ones(len(N.M)) if wo is None else wo.copy(); wo[r] = 0
    w = (lam if wo is None else lam * wo[:, None])
    for _ in range(n): N.M = N.M + w * (A @ N.M - N.M); N.W = N.W + w * (A @ N.W - N.W)
    return N
NV = []
def weich(N, runden=14):
    """Gewichte an Schulter, Ellbogen, Hüfte, Knie und Rumpf auslaufen lassen: So biegt sich der Körper rund, statt zu knicken. Hände, Füße und Kopf bleiben fest"""
    A = nachbarn(N); fest = [i for i, k in enumerate(KN) if k[:-1] in ('hand', 'fuss', 'zehen') or k[:-2] in FI or k in ('kopf', 'hals2')]; w = (1 - np.clip(N.B[:, fest].sum(1) * 2.5, 0, 1))[:, None] * .6; B = N.B
    for _ in range(runden): B = B + w * (A @ B - B)
    J = gelenke(NV[0])[0] if NV else None
    if J is not None: # Oben auf der Schulter zieht der Arm nur an dem, was außen vom Gelenk liegt. Sonst hebt ein hängender Arm den Nacken zu einer Kante an
        ar = [i for i, k in enumerate(KN) if k[:-1] in ('oberarm1', 'oberarm2')]
        for v, S_ in ((1, 'L'), (-1, 'R')):
            s, e = J[KN.index('oberarm1' + S_)], J[KN.index('unterarm1' + S_)]; u = (e - s) / np.linalg.norm(e - s); p = N.M - s; l = p @ u; h = p[:, 1] - l * u[1]; w_ = stufe(-.075, .055, l); oben = stufe(-.02, .03, h) * (N.M[:, 0] * v > .02); ak = [i for i in ar if KN[i][-1] == S_]; a = B[:, ak].sum(1); weg = np.maximum(a - w_, 0) * oben; B[:, ak] *= (1 - weg / np.maximum(a, 1e-9))[:, None]; B[:, KN.index('schulter' + S_)] += weg
        for _ in range(8): B = B + w * .5 * (A @ B - B)
    # Der Bund sitzt auf dem Becken: Oberhalb der Leiste zieht der Oberschenkel nicht mehr an der Haut
    bn = [i for i, k in enumerate(KN) if k[:-1] in ('bein1', 'bein2')]; t = stufe(.165, .245, N.M[:, 1]) * (np.abs(N.M[:, 0]) < .3); ab = B[:, bn] * t[:, None]; B[:, bn] -= ab; B[:, 0] += ab.sum(1)
    N.B = B / B.sum(1, keepdims=True); return N
def loop(N):
    """einmal fein unterteilen (Loop), Kanten am Rand bleiben am Rand"""
    k = {}; T = N.T; n = len(N.M); gegen = {}
    for t in T:
        for i in range(3): a, b, c = t[i], t[(i + 1) % 3], t[(i + 2) % 3]; gegen.setdefault((min(a, b), max(a, b)), []).append(c)
    E = {e: n + i for i, e in enumerate(gegen)}; R = {}
    for (a, b), c in gegen.items():
        if len(c) == 1: R.setdefault(a, []).append(b); R.setdefault(b, []).append(a)
    A = nachbarn(N); grad = np.diff(A.indptr); beta = np.where(grad == 3, 3 / 16 * 3, 3 / 8); beta = np.minimum(beta, .625)
    def f(X, linear=False):
        Y = np.zeros((n + len(E),) + X.shape[1:]); Y[:n] = X * (1 - beta[:, None]) + (A @ X) * beta[:, None]
        for i, l in R.items(): Y[i] = X[i] * .75 + (X[l[0]] + X[l[1]]) * .125 if len(l) == 2 else X[i]
        for (a, b), i in E.items():
            c = gegen[(a, b)]; Y[i] = (X[a] + X[b]) * .375 + (X[c[0]] + X[c[1]]) * .125 if len(c) == 2 else (X[a] + X[b]) * .5
        return Y
    e = lambda a, b: E[(min(a, b), max(a, b))]; U = []
    for a, b, c in T: p, q, r = e(a, b), e(b, c), e(c, a); U += [[a, p, r], [p, b, q], [r, q, c], [p, q, r]]
    return Netz(f(N.M), f(N.W), f(N.B), U, np.repeat(N.mat, 4), f(N.c))
def raus(N, d, vomM=None, vomW=None): # Abstand nach außen
    d = d[:, None] if np.ndim(d) else d; N.M = N.M + normalen(N.M if vomM is None else vomM, N.T) * d; N.W = N.W + normalen(N.W if vomW is None else vomW, N.T) * d; return N
def dazu(*L):
    M, W, B, T, m, c = [], [], [], [], [], []; o = 0
    for N in L: M.append(N.M); W.append(N.W); B.append(N.B); T.append(N.T + o); m.append(N.mat); c.append(N.c); o += len(N.M)
    return Netz(np.concatenate(M), np.concatenate(W), np.concatenate(B), np.concatenate(T), np.concatenate(m), np.concatenate(c))
def fallen(N, X, arm, y0, y1, wie=.9):
    """Stoff liegt nicht in jeder Mulde an: jede Scheibe des Rumpfs geht ein Stück in Richtung ihrer Hülle"""
    P = getattr(N, X); ru = arm < .35; Q = P[ru]; aus_ = P.copy()
    for i in np.where(ru & (P[:, 1] < y1 + .06))[0]:
        p = P[i]; q = Q[np.abs(Q[:, 1] - p[1]) < .02][:, [0, 2]]
        if len(q) < 12: continue
        h = q[ConvexHull(q).vertices]; mi = np.array([0, (h[:, 1].min() + h[:, 1].max()) / 2]); d = p[[0, 2]] - mi; r = np.linalg.norm(d); d = d / max(r, 1e-9); b = 9
        for k in range(len(h)):
            a, e = h[k] - mi, h[(k + 1) % len(h)] - h[k]; de = d[0] * -e[1] + d[1] * e[0]
            if abs(de) < 1e-12: continue
            tt = (a[0] * -e[1] + a[1] * e[0]) / de; ss = (d[0] * a[1] - d[1] * a[0]) / de
            if tt > 0 and -1e-9 <= ss <= 1 + 1e-9: b = min(b, tt)
        if b < 9: w = wie * (1 - stufe(y1, y1 + .06, p[1])); z = mi + d * (r + max(0, b - r) * w); aus_[i, 0], aus_[i, 2] = z
    setattr(N, X, aus_)
def stufe(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

MAT = ['haut', 'shirt', 'bund', 'hose', 'streif', 'schuh', 'sohle', 'socke', 'haarm', 'haarw', 'auge', 'brauem', 'brauew', 'wimperm', 'wimperw']
m_ = {n: i for i, n in enumerate(MAT)}; m_['augem'] = m_['augew'] = m_['auge']

# ---------- Die Haut bekommt echte Muskelformen ----------
def spiegel(P): Q = P.copy(); Q[:, 0] = np.abs(Q[:, 0]); return Q
def teilgew(B):
    s = lambda l: B[:, [i for i, q in enumerate(KN) if q[:-1] in l or q[:-2] in l]].sum(1)
    w = dict(ober=s(['oberarm1', 'oberarm2']), unter=s(['unterarm1', 'unterarm2', 'hand'] + FI), schenkel=s(['bein1', 'bein2']), wade=s(['wade1', 'wade2', 'fuss', 'zehen'])); w['rumpf'] = np.maximum(1 - sum(w.values()), 0); return w
def orte(V):
    J = gelenke(V)[0]; j = lambda n: J[KN.index(n)]; e = -np.cross(j('unterarm1L') - j('oberarm1L'), j('handL') - j('unterarm1L')); return dict(hu=j('bein1L'), so=j('oberarm1L'), ko=j('kopf'), el=j('unterarm1L'), ha=j('handL'), kn=j('wade1L'), fu=j('fussL'), eq=e / np.linalg.norm(e), hq=j('zeige1L') - j('klein1L'))
def fuelle(h, A, n=400): # Löcher mit dem Mittel der Nachbarn füllen
    leer = np.isnan(h); x = np.where(leer, 0, h); k = (~leer).astype(float)
    for _ in range(n):
        s, g = A @ (x * k), A @ k; neu = leer & (g > 1e-9); x[neu] = (s[neu] / g[neu]); k[neu] = 1
    return x, k > 0
def profil(s, Q, nr, an, w): # an der Hand nachgeformt: breiter Rücken und gerader Bauch, Höhe in Metern
    x, y, z = Q.T; wi = np.degrees(np.arctan2(x, -(z - .09))); st = anatomie.st
    lat = .011 * st(25, 78, wi) * (1 - st(104, 128, wi)) * st(1.00, 1.14, y) * (1 - st(1.215, 1.285, y)) * w['rumpf']
    fuge = np.minimum.reduce([np.abs(y - v) for v in (.965, 1.030, 1.090)]); bauch = (.0062 * st(0, .012, x) * (1 - st(.048, .068, x)) * st(.84, .93, y) * (1 - st(1.13, 1.155, y)) * (.25 + .75 * st(.003, .013, fuge))) * (z > .09) * w['rumpf']
    return lat + bauch
def muskelform(N, X, V, A, staerke, glatt_n=46):
    """hebt und senkt die Haut so, wie die Muskeln darunter liegen"""
    P = getattr(N, X); n = normalen(P, N.T); s = np.where(P[:, 0] < 0, -1, 1); nn = n.copy(); nn[:, 0] *= s; w = teilgew(N.B); Q, R = A.lage(spiegel(P), nn, w, orte(V), P); nr, h = A.suche(Q, R, w); Ad = nachbarn(N)
    d = P - n * 0; h0, da = fuelle(h, Ad, 60); h0 = np.clip(h0, -.03, .05); g = h0.copy()
    for _ in range(3): h0 = h0 + .5 * (Ad @ h0 - h0) # Stufen an den Rändern
    g = h0.copy()
    for _ in range(glatt_n): g = g + .6 * (Ad @ g - g)
    r = h0 - g; an = np.isin([k[0] for k in A.koepfe], ['lat', 'bauch'])[nr]; wl = an.astype(float)
    for _ in range(8): wl = wl + .6 * (Ad @ wl - wl)
    r = r * (1 - wl); r = np.sign(r) * .0085 * np.tanh(np.abs(r) / .0085) # höchstens 8,5 mm
    hand = N.B[:, [i for i, k in enumerate(KN) if k[:-1] in ('hand', 'fuss', 'zehen') or k[:-2] in FI or k in ('kopf',)]].sum(1); ko = orte(V)['ko'][1]; frei = (1 - np.clip(hand * 3, 0, 1)) * (1 - stufe(ko - .075, ko - .03, P[:, 1]) * (np.abs(P[:, 0]) < .12)) * da
    r = (r * 1.15 + profil(A, Q, nr, an, w)) * frei * staerke
    for _ in range(2): r = r + .5 * (Ad @ r - r)
    setattr(N, X, P + n * r[:, None]); return nr

def baue():
    lr = lambda n, w: [(n.replace('#', x), w) for x in 'lr']
    M = gestalt('male', .92, .38, .56, .8, [('mouth/mouth-angles-up', .25), ('torso/torso-muscle-pectoral-incr', .25), ('torso/torso-muscle-dorsi-incr', .30), ('torso/torso-vshape-incr', .25), ('stomach/stomach-tone-incr', .5)] + lr('arms/#-upperarm-shoulder-muscle-incr', .25))
    W = gestalt('female', .80, .42, .62, .8, [('mouth/mouth-angles-up', .35), ('stomach/stomach-tone-incr', .5)])
    # Barfuß fehlt die Sohle, für die alle Haltungen eingestellt sind: dafür ist der Unterschenkel 1,4 cm länger
    for V in (M, W): J0 = gelenke(V)[0]; kn_, fu_ = J0[KN.index('wade1L')][1], J0[KN.index('fussL')][1]; V[:, 1] -= .014 * stufe(kn_ - .04, fu_ + .10, V[:, 1])
    KM, _ = gelenke(M); KW, _ = gelenke(W); j = lambda n, J=KM: J[KN.index(n)]
    def tB(P): # 0 = Hüfte, 1 = Knie
        S, E = j('bein1L'), j('wade1L'); Q = P * [1, 1, 1]; Q[:, 0] = np.abs(Q[:, 0]); return (Q - S) @ (E - S) / ((E - S) @ (E - S))
    ARMK = [KN.index(n + S) for S in 'LR' for n in ('oberarm1', 'oberarm2', 'unterarm1', 'unterarm2', 'hand')] + [i for i, n in enumerate(KN) if n[:-2] in FI]; aB = lambda N: N.B[:, ARMK].sum(1)
    def kragen(P): # > 0 = im Ausschnitt vom Sport-Top, in Metern: runde Öffnung um den Hals, vorn tiefer als hinten
        a = .108 - np.hypot(P[:, 0], (P[:, 2] - .004) * .85); b = (P[:, 1] - .655) + .40 * (P[:, 2] - .01); h = np.clip(.5 + .5 * (b - a) / .03, 0, 1); return a * h + b * (1 - h) - .03 * h * (1 - h)
    BUND, HOSE, UNTEN = .262, .36, .405 # Bund der Hose, Länge der Hosenbeine (0 Hüfte, 1 Knie), untere Kante vom Top
    ganz = aus([f for f, g in zip(F, G) if g == 'helper-tights'], M, W, m_['hose'])
    armloch = lambda P: np.abs(P[:, 0]) - (.152 + .13 * stufe(.605, .52, P[:, 1])) # > 0 = außerhalb der Träger

    # Haut fein unterteilt. Jede Ecke behält ihren Ort im Hautbild der Vorlage
    NV[:] = [M]; fl = [(f, ft) for f, ft, g in zip(F, FT, G) if g == 'body']; grob = aus_uv(fl, M, W); koe_ = weich(loop(grob)); u = grob.uv; a, b, c = u[:, 0], u[:, 1], u[:, 2]; koe_.uv = np.stack([np.stack([a, (a + b) / 2, (c + a) / 2], 1), np.stack([(a + b) / 2, b, (b + c) / 2], 1), np.stack([(c + a) / 2, (b + c) / 2, c], 1), np.stack([(a + b) / 2, (b + c) / 2, (c + a) / 2], 1)], 1).reshape(-1, 3, 2)
    koe_.M0, koe_.W0 = koe_.M.copy(), koe_.W.copy(); AN = anatomie.Anatomie(BP); muskelform(koe_, 'M', M, AN, 1.); muskelform(koe_, 'W', W, AN, .45); nK = dict(M=normalen(koe_.M, koe_.T), W=normalen(koe_.W, koe_.T))
    def anlegen(N, w, ab, mind=.0022): # Träger und Bund liegen auf der Haut auf, und nirgends schaut die Haut durch
        for X in 'MW':
            P, Q = getattr(N, X), getattr(koe_, X); _, i = cKDTree(Q).query(P); n = nK[X][i]; d = ((P - Q[i]) * n).sum(1); P = P - n * (w * (d - ab))[:, None]
            _, i = cKDTree(Q).query(P); n = nK[X][i]; d = ((P - Q[i]) * n).sum(1); setattr(N, X, P + n * np.maximum(mind - d, 0)[:, None])
        return N
    def wiehaut(N): # Stoff bewegt sich genau wie die Haut darunter, sonst schaut sie beim Beugen durch
        d, i = cKDTree(koe_.M).query(N.M, k=6); w = 1 / (d + .002) ** 2; w /= w.sum(1)[:, None]; N.B = (koe_.B[i] * w[:, :, None]).sum(1); return N

    # Sport-Top: nur bei der Frau zu sehen (figur.js lässt beim Mann die Teile „shirt“ und „bund“ weg)
    s = ganz.kopie(); s = schneide(s, np.where(aB(s) > .55, 1., armloch(s.M))); s = schneide(s, UNTEN - s.M[:, 1]); s = schneide(s, kragen(s.M)); s = loop(s)
    s = raus(s, .0035); fallen(s, 'W', aB(s), .30, .50, .75); s = glatt(s, 8, .5, wo=1 - .85 * stufe(.50, .58, s.M[:, 1])); s = raus(s, .0012); s = anlegen(s, stufe(.50, .57, s.M[:, 1]), .005); s.mat[:] = m_['shirt']
    s, f = teile(s, (UNTEN + .022) - s.M[:, 1]); s.mat[seite(s, f)] = m_['bund']; top = wiehaut(s)

    # Kurze Sporthose, am Saum etwas weiter
    s = schneide(ganz.kopie(), ganz.M[:, 1] - BUND); s = schneide(s, np.where(aB(s) > .4, 1., -1.)); s = schneide(s, np.where(bein_(s) > .4, tB(s.M) - HOSE, -1.)); s = loop(s)
    oben = stufe(BUND - .04, BUND - .005, s.M[:, 1]); saum = stufe(.10, HOSE, tB(s.M)); s = raus(s, .0042 * (1 - .7 * oben) + .004 * saum); s = glatt(s, 10, .5, wo=1 - .8 * oben); s = raus(s, .0016 * (1 - .4 * oben)); s = anlegen(s, oben, .003)
    d, i = cKDTree(koe_.M).query(s.M, k=8); g = 1 / (d + .003) ** 2; g /= g.sum(1)[:, None]; ab = ((s.M[:, None] - koe_.M[i]) * nK['M'][i]).sum(2); s.W = ((koe_.W[i] + nK['W'][i] * ab[:, :, None]) * g[:, :, None]).sum(1) # bei der Frau sitzt die Hose an denselben Stellen der Haut
    bleibt = s.M.copy(); s = glatt(s, 14, .5); s.M = bleibt
    _, i = cKDTree(koe_.W).query(s.W); ab = ((s.W - koe_.W[i]) * nK['W'][i]).sum(1); s.W = s.W + nK['W'][i] * np.maximum(.0025 - ab, 0)[:, None]; s.mat[:] = m_['hose']; s, f = teile(s, s.M[:, 1] - (BUND - .028)); s.mat[seite(s, f)] = m_['streif']; hose = wiehaut(s); A_ = nachbarn(hose); wo = (1 - stufe(BUND - .05, BUND - .01, hose.M[:, 1]))[:, None] * .5
    for _ in range(10): hose.B = hose.B + wo * (A_ @ hose.B - hose.B) # im Schritt springen die Gewichte sonst von einem Bein zum anderen
    r_ = np.unique(rand(hose)); r_ = r_[hose.M[r_, 1] > BUND - .03]; f_ = lambda q: np.stack([np.ones(len(q)), q[:, 2], q[:, 2] ** 2, q[:, 0] ** 2], 1); q_ = np.linalg.lstsq(f_(hose.W[r_]), hose.W[r_, 1], rcond=None)[0]; weg_, i_ = cKDTree(hose.W[r_]).query(hose.W); hose.W[:, 1] += ((f_(hose.W[r_]) @ q_ - hose.W[r_, 1])[i_]) * (1 - stufe(.02, .07, weg_)) # der Bund der Frau läuft glatt herum

    # Unter der Hose fehlt die Haut, am Rand liegt sie etwas tiefer. Unter dem Top bleibt sie, bei der Frau etwas tiefer
    k = koe_.kopie(); k.mat[:] = m_['haut']; y = k.M[:, 1]; frei = aB(k) < .5; b1 = bein_(k) > .5; t = np.where(b1, tB(k.M), -1)
    zu = frei & (y < BUND - .06) & (t < HOSE - .09); tief = frei * stufe(BUND - .004, BUND - .03, y) * (1 - stufe(HOSE - .07, HOSE - .015, t))
    unterTop = frei * (y < .73) * stufe(UNTEN + .004, UNTEN + .02, y) * stufe(-.004, -.018, kragen(k.M)) * stufe(-.003, -.016, armloch(k.M)); nM, nW = normalen(k.M, k.T), normalen(k.W, k.T); k.M = k.M - nM * (.006 * tief)[:, None]; k.W = k.W - nW * np.maximum(.006 * tief, .0075 * unterTop)[:, None]
    innen = innenteile(k); k = k.wahl(~(zu[k.T].all(1) | innen)); koe_.unterTop = unterTop; koe_.tief = tief
    # Kopf
    teile_, bilder, zopf = kopf(M, W); L = {}; aus_ = np.array([0, .9, .04]); J2 = []
    P = zopf['P']; z = zopf['teil']; y0, y1 = P[z][:, 1].max() - .035, P[z][:, 1].min(); mi = P[z & (P[:, 1] > y0 - .03)]; w1 = np.array([0, y0, mi[:, 2].mean()]); q = P[z & (np.abs(P[:, 1] - (y0 * .55 + y1 * .45)) < .02)]; w2 = np.array([0, q[:, 1].mean(), q[:, 2].mean()])
    for n, a, P, T, uv, B in teile_:
        if n == 'haarw': s_ = stufe(y0 + .03, y0 - .02, P[:, 1]) * zopf['teil']; u2 = stufe(w2[1] + .05, w2[1] - .05, P[:, 1]); B[:, KN.index('kopf')] = 1 - s_; B[:, KN.index('zopf1')] = s_ * (1 - u2); B[:, KN.index('zopf2')] = s_ * u2
        o = np.tile(aus_, (len(P), 1)); N = Netz(P if a == 'm' else o, P if a == 'w' else o, B, T, m_[n if n in m_ else n[:-1] + a]); N.uv1 = uv; L[n] = N
    KM[KN.index('zopf1')] = KM[KN.index('zopf2')] = KM[KN.index('kopf')]; KW[KN.index('zopf1')] = w1; KW[KN.index('zopf2')] = w2
    return M, W, KM, KW, dict(shirt=top, hose=hose, haut=k, **L), koe_, AN, bilder
def aus_uv(fl, M, W): # wie aus(), dazu je Ecke der Ort im Hautbild
    T, U = [], []
    for f, t in fl:
        if len(f) == 3: T.append(f); U.append(VT[t]); continue
        a, b, c, d = f; p, q, r, s = VT[t]
        if np.linalg.norm(M[a] - M[c]) <= np.linalg.norm(M[b] - M[d]): T += [[a, b, c], [a, c, d]]; U += [[p, q, r], [p, r, s]]
        else: T += [[a, b, d], [b, c, d]]; U += [[p, q, s], [q, r, s]]
    N = Netz(M, W, GW, np.array(T), 0).putz(); N.uv = np.array(U); return N
def innenteile(k): # Mundhöhle und Nasenlöcher tief innen: dort sieht nie jemand hin
    import trimesh
    tm = trimesh.Trimesh(k.M, k.T, process=False); c = tm.triangles_center; n = tm.face_normals; m = (c[:, 1] > .78) & (c[:, 2] > .02); i = np.where(m)[0]; frei = np.zeros(len(i), bool); rng = np.random.default_rng(1)
    for _ in range(40): d = n[i] + rng.normal(size=(len(i), 3)) * .9; d /= np.linalg.norm(d, axis=1, keepdims=True); d = np.where(((d * n[i]).sum(1) < .05)[:, None], n[i], d); frei |= ~tm.ray.intersects_any(c[i] + n[i] * 2e-4, d)
    o = np.zeros(len(k.T), bool); o[i[~frei]] = True; return o

# ---------- Haare, Augen, Brauen, Wimpern von MakeHuman: liegen mit drei Ankerpunkten auf dem Körper ----------
def anlage(datei, V):
    """Teil aus MakeHuman an den Körper V anlegen -> Punkte, Dreiecke, Bildpunkte je Punkt"""
    sk = {}; Z = []; an = False
    for z in open(MH + datei + '.mhclo'):
        q = z.split()
        if not q or q[0][0] == '#': continue
        if q[0] in ('x_scale', 'y_scale', 'z_scale'): sk['xyz'.index(q[0][0])] = (int(q[1]), int(q[2]), float(q[3]))
        elif q[0] == 'verts': an = True
        elif an and q[0].isdigit() and len(q) in (1, 9): Z.append(q)
        elif an and Z: break
    sc = np.array([abs(V[sk[i][0], i] - V[sk[i][1], i]) / sk[i][2] for i in range(3)]); P = np.array([V[int(q[0])] if len(q) == 1 else V[int(q[0])] * float(q[3]) + V[int(q[1])] * float(q[4]) + V[int(q[2])] * float(q[5]) + np.array([float(x) for x in q[6:9]]) * sc for q in Z])
    vt, T, ids, K = [], [], [], {}
    for z in open(MH + datei + '.obj'):
        if z.startswith('vt '): vt.append([float(x) for x in z.split()[1:3]])
        elif z.startswith('f '):
            e = []
            for q in z.split()[1:]:
                a = tuple(int(x) - 1 for x in q.split('/')[:2])
                if a not in K: K[a] = len(ids); ids.append(a)
                e.append(K[a])
            T += [[e[0], e[i], e[i + 1]] for i in range(1, len(e) - 1)]
    ids = np.array(ids); return P[ids[:, 0]], np.array(T), np.array(vt)[ids[:, 1]], ids[:, 0]
HAAR = dict(m='hair/short04/short04', w='hair/ponytail01/ponytail01')
FELD = dict(m=dict(haar=(0, 0, 1024, 704), auge=(0, 704, 320, 1024), braue=(320, 704, 672, 864), wimper=(320, 864, 672, 1024)), w=dict(haar=(0, 0, 1024, 704), auge=(0, 704, 320, 1024), braue=(320, 704, 672, 864), wimper=(320, 864, 672, 1024))) # Plätze im Bild kopf-m / kopf-w
def kopf(M, W):
    """Alles am Kopf mit eigenem Bild. Jeder Körper hat seine eigenen Haare, Brauen und Wimpern (Stoffe haarm, haarw), am anderen Körper liegen sie ungenutzt an derselben Stelle"""
    from PIL import Image, ImageFilter
    KO = KN.index('kopf'); N_ = []; bilder = {}; zopf = {}
    for a, V in (('m', M), ('w', W)):
        bild = Image.new('RGBA', (1024, 1024)); teil = dict(haar=(HAAR[a], HAAR[a] + '_diffuse.png'), auge=('eyes/low-poly/low-poly', 'eyes/materials/brown_eye.png'), braue=('eyebrows/eyebrow010/eyebrow010' if a == 'm' else 'eyebrows/eyebrow001/eyebrow001',) * 1 + (('eyebrows/eyebrow010/eyebrow010' if a == 'm' else 'eyebrows/eyebrow001/eyebrow001') + '.png',), wimper=('eyelashes/eyelashes01/eyelashes01', 'eyelashes/eyelashes01/eyelashes01.png'))
        for n, (d, b) in teil.items():
            P, T, uv, orig = anlage(d, V); x0, y0, x1, y1 = FELD[a][n]; I = Image.open(MH + b).convert('RGBA'); S = I.size[0]; q = np.c_[uv[:, 0], 1 - uv[:, 1]]; lo, hi = np.clip(q.min(0) - .004, 0, 1), np.clip(q.max(0) + .004, 0, 1); I = I.crop(tuple(int(v * S) for v in (*lo, *hi))).resize((x1 - x0 - 8, y1 - y0 - 8), Image.LANCZOS)
            if n != 'auge': # Farbe unter durchsichtigen Stellen auffüllen, sonst gibt es helle Ränder
                v = np.asarray(I).astype(float); al = v[:, :, 3:] / 255; f = v[:, :, :3] * al; g = al.copy()
                for r in (2, 8, 32): w_ = np.asarray(Image.fromarray((np.concatenate([f, g * 255], 2)).clip(0, 255).astype('u1')).filter(ImageFilter.BoxBlur(r))).astype(float); k = np.maximum(w_[:, :, 3:] / 255, 1e-3); z = g < .02; f = np.where(z, w_[:, :, :3], f); g = np.where(z, w_[:, :, 3:] / 255, g)
                I = Image.fromarray(np.concatenate([np.clip(f / np.maximum(g, 1e-3), 0, 255), al * 255], 2).astype('u1'))
            if n == 'haar' and a == 'w': I.paste((60, 40, 30, 0), (int(I.width * .9), 0, I.width, int(I.height * .035))) # Schriftzug der Vorlage
            if n == 'haar' and a == 'm': v = np.asarray(I).astype(float); v[:, :, :3] = v[:, :, :3] * [1.55, 1.18, .95] + [8, 3, 0]; I = Image.fromarray(v.clip(0, 255).astype('u1'))
            bild.paste(I, (x0 + 4, y0 + 4)); uv = (np.array([x0 + 4, y0 + 4]) + (q - lo) / (hi - lo) * [x1 - x0 - 8, y1 - y0 - 8]) / 1024
            B = np.zeros((len(P), NK)); B[:, KO] = 1
            if n == 'haar' and a == 'w': # der Zopf hängt an zwei eigenen Knochen und fällt mit der Schwerkraft
                hi_ = V[pkt('body')]; yA = wuerfel(V, 'l-eye')[1]; hk = hi_[(np.abs(hi_[:, 1] - yA) < .03) & (np.abs(hi_[:, 0]) < .02)][:, 2].min(); frei = P[:, 2] < hk - .012; import scipy.sparse as sp; from scipy.sparse.csgraph import connected_components
                k = np.concatenate([T[:, [0, 1]], T[:, [1, 2]]]); o = orig; nn = o.max() + 1; C = connected_components(sp.csr_matrix((np.ones(len(k)), (o[k[:, 0]], o[k[:, 1]])), (nn, nn)), directed=False)[1][o]; teilz = np.zeros(len(P), bool)
                for c in np.unique(C): m = C == c; teilz |= m & (P[m][:, 1].min() < yA - .10) & (P[m][:, 2].mean() < hk + .01)
                zopf['teil'] = teilz; zopf['P'] = P
            N_.append((n + a if n != 'auge' else 'auge' + a, a, P, T, uv, B))
        bilder[a] = bild
    return N_, bilder, zopf

def bein_(N): return N.B[:, [KN.index(n + S) for S in 'LR' for n in ('bein1', 'bein2', 'wade1', 'wade2', 'fuss', 'zehen')]].sum(1)

def vereinfache(N, fehler, wg=.004):
    """Entfernt Punkte, die man nicht vermisst (Kante auf einen ihrer Endpunkte ziehen). Zählt in beiden Körpern und bei den Gewichten"""
    import heapq
    uv = getattr(N, 'uv', None); n = len(N.M); T = [list(t) for t in N.T]; lebt = [True] * len(T); an = [set() for _ in range(n)]
    for i, t in enumerate(T):
        for v in t: an[v].add(i)
    Q = np.zeros((n, 2, 4, 4))
    for x, P in enumerate((N.M, N.W)):
        t = N.T; k = np.cross(P[t[:, 1]] - P[t[:, 0]], P[t[:, 2]] - P[t[:, 0]]); l = np.linalg.norm(k, axis=1); k = k / np.maximum(l, 1e-12)[:, None]; e = np.c_[k, -(k * P[t[:, 0]]).sum(1)]; q = e[:, :, None] * e[:, None, :]
        for i in range(3): np.add.at(Q[:, x], t[:, i], q)
    fest = np.zeros(n, bool); fest[np.unique(rand(N))] = True
    for v in range(n):
        if len({N.mat[i] for i in an[v]}) > 1: fest[v] = True
    if uv is not None: # jede Ecke kennt ihren Ort im Bild: beim Wandern nimmt sie den Ort des Nachbarn aus demselben Stück
        q = np.round(uv.reshape(-1, 2) * 1e6).astype(np.int64); e = np.unique(np.c_[N.T.ravel(), q], axis=0); fest |= np.bincount(e[:, 0], minlength=n) > 1; EC = [[tuple(c) for c in d] for d in uv]
    H = np.stack([np.c_[N.M, np.ones(n)], np.c_[N.W, np.ones(n)]], 1); stand = [0] * n; heap = []; f2 = fehler * fehler
    def kosten(a, b):
        q = Q[a] + Q[b]; h = H[b]; return max(0., float(h[0] @ q[0] @ h[0])) + max(0., float(h[1] @ q[1] @ h[1])) + float(((N.B[a] - N.B[b]) ** 2).sum()) * (wg * fehler / .0004) ** 2 * .02 + float(((N.M[a] - N.M[b]) ** 2).sum()) * 1e-5
    def nb(v): return {w for i in an[v] for w in T[i]} - {v}
    def rein(a):
        if fest[a]: return
        for b in nb(a): heapq.heappush(heap, (kosten(a, b), a, b, stand[a], stand[b]))
    for v in range(n): rein(v)
    weg = np.zeros(n, bool)
    while heap:
        c, a, b, sa, sb = heapq.heappop(heap)
        if c > f2: break
        if weg[a] or weg[b] or stand[a] != sa or stand[b] != sb: continue
        if len(nb(a) & nb(b)) != 2: continue
        ok = True
        for i in an[a]:
            t = T[i]
            if b in t: continue
            u = [b if v == a else v for v in t]
            for P in (N.M, N.W):
                k0 = np.cross(P[t[1]] - P[t[0]], P[t[2]] - P[t[0]]); k1 = np.cross(P[u[1]] - P[u[0]], P[u[2]] - P[u[0]]); l0, l1 = np.linalg.norm(k0), np.linalg.norm(k1); m = max(np.linalg.norm(P[u[i_]] - P[u[i_ - 1]]) for i_ in range(3))
                if l1 < 1e-12 or k0 @ k1 < .5 * l0 * l1 or l1 < .12 * m * m: ok = False; break
            if not ok: break
        if not ok: continue
        if uv is not None: ort = next(EC[i][T[i].index(b)] for i in an[a] if b in T[i])
        for i in list(an[a]):
            t = T[i]
            if uv is not None and b not in t: EC[i][t.index(a)] = ort
            if b in t:
                lebt[i] = False
                for v in t: an[v].discard(i)
            else: T[i] = [b if v == a else v for v in t]; an[b].add(i)
        an[a] = set(); weg[a] = True; Q[b] += Q[a]; stand[b] += 1
        rein(b)
        for v in nb(b): heapq.heappush(heap, (kosten(v, b), v, b, stand[v], stand[b])) if not fest[v] else None
    l = np.array(lebt); E = Netz(N.M, N.W, N.B, np.array(T)[l], N.mat[l], N.c).putz()
    if uv is not None: E.ec = np.array(EC)[l]
    return E

def schatten(N, P, strahlen=96, weit=.32):
    """wie frei liegt ein Punkt: 1 = offen, 0 = in einer Falte"""
    import trimesh
    tm = trimesh.Trimesh(P, N.T, process=False); n = normalen(P, N.T); rng = np.random.default_rng(3); d = rng.normal(size=(strahlen, 3)); d /= np.linalg.norm(d, axis=1, keepdims=True); frei = np.zeros(len(P)); ge = np.zeros(len(P))
    for r in d:
        c = n @ r; v = np.where(c[:, None] < 0, -r, r); c = np.abs(c); o = P + n * .0015 + v * .001; tr, ray, loc = tm.ray.intersects_id(o, v, multiple_hits=False, return_locations=True)
        a = np.full(len(P), 9.); a[ray] = np.linalg.norm(loc - o[ray], axis=1); frei += c * np.clip(a / weit, 0, 1) ** .5; ge += c
    return np.nan_to_num(frei / np.maximum(ge, 1e-9), nan=1.)

# ---------- Haut als Bild: jeder Bildpunkt kennt seinen Ort auf dem Körper ----------
GROSS, KLEIN = 1536, 1024 # Hautbilder und Fasern, Muskelkarte
def ebnen(k): # Was unter Top und Hose liegt, wird glatt und einfarbig: Die Dateien enthalten nur, was man auch sieht
    A = nachbarn(k); w = np.clip(k.unter * 1.4, 0, 1)[:, None]
    for _ in range(60): k.W = k.W + w * .6 * (A @ k.W - k.W)
    return k
def atlas(haut, stoff):
    """Haut: die Stücke der Vorlage, neu gepackt (Kopf und Hände feiner). Stoff: eigene Stücke -> Punkt je Ecke, Dreiecke, Bildpunkte 0 bis 1"""
    import xatlas, scipy.sparse as sp
    from scipy.sparse.csgraph import connected_components
    def ecken(ids, uv): # gleiche Ecken zusammenlegen
        k = np.c_[ids, np.round(uv * 1e6)]; u, e, i = np.unique(k, axis=0, return_index=True, return_inverse=True); return ids[e], uv[e], i.ravel()
    v1, u1, t1 = ecken(haut.T.ravel(), haut.ec.reshape(-1, 2)); t1 = t1.reshape(-1, 3); A = xatlas.Atlas(); A.add_mesh(stoff.M.astype('f4'), stoff.T.astype('u4')); c = xatlas.ChartOptions(); c.max_cost = 30.; A.generate(c, xatlas.PackOptions()); v2, t2, u2 = A[0]; u2 = u2 * [A.width, A.height]
    def stuecke(t, n): k = np.concatenate([t[:, [0, 1]], t[:, [1, 2]]]); return connected_components(sp.csr_matrix((np.ones(len(k)), (k[:, 0], k[:, 1])), (n, n)), directed=False)[1]
    def eich(P, t, u, st, wie): # jedes Stück so groß, wie es am Körper ist
        a3 = np.linalg.norm(np.cross(P[t[:, 1]] - P[t[:, 0]], P[t[:, 2]] - P[t[:, 0]]), axis=1); d, e = u[t[:, 1]] - u[t[:, 0]], u[t[:, 2]] - u[t[:, 0]]; a2 = np.abs(d[:, 0] * e[:, 1] - d[:, 1] * e[:, 0]); s = st[t[:, 0]]; n = st.max() + 1; f = np.sqrt(np.bincount(s, a3, n) / np.maximum(np.bincount(s, a2, n), 1e-12)); w = np.bincount(s, a3 * wie(P[t].mean(1)), n) / np.maximum(np.bincount(s, a3, n), 1e-12); return u * (f * w)[st][:, None]
    fein = lambda c: 1 + .9 * (c[:, 1] > .78) * (np.abs(c[:, 0]) < .15) + .15 * (np.abs(c[:, 0]) > .5); s1, s2 = stuecke(t1, len(v1)), stuecke(t2, len(v2)); P1, P2 = haut.M[v1], stoff.M[v2]; u1 = eich(P1, t1, u1, s1, fein); u2 = eich(P2, t2, u2, s2, lambda c: np.full(len(c), .5))
    V, U, T_, S_ = np.r_[v1, v2 + len(haut.M)], np.r_[u1, u2], np.r_[t1, t2 + len(v1)], np.r_[s1, s2 + s1.max() + 1]; U = U - np.array([U[S_ == i].min(0) for i in range(S_.max() + 1)])[S_]; lo, hi = 350., 1500.; gr = [U[S_ == i].max(0) for i in range(S_.max() + 1)]
    def packe(d):
        A = xatlas.Atlas(); A.add_uv_mesh((U * d).astype('f4'), T_.astype('u4'), S_[T_[:, 0]].astype('u4').reshape(-1, 1)); p = xatlas.PackOptions(); p.padding = 5; p.bilinear = True; p.texels_per_unit = 1.; p.rotate_charts = True; p.bruteForce = False; A.generate(xatlas.ChartOptions(), p); return A
    for _ in range(8): d = (lo + hi) / 2; A = packe(d); lo, hi = (d, hi) if max(A.width, A.height) <= GROSS else (lo, d)
    A = packe(lo); q, t, uv = A[0]; print(f'  Hautbild: {len(gr)} Stücke, {lo:.0f} Bildpunkte je Meter, Breite {A.width} Höhe {A.height}, genutzt {A.utilization * 100:.0f} %'); return V[q], t.astype(int), uv * [A.width, A.height] / GROSS
def raster(uv, T, n):
    """je Bildpunkt: Dreieck und Lage darin"""
    tri = np.full((n, n), -1); ba = np.zeros((n, n, 3), 'f4'); q = uv * n
    for i, t in enumerate(T):
        a, b, c = q[t]; lo = np.maximum(np.floor(np.minimum(np.minimum(a, b), c) - .5).astype(int), 0); hi = np.minimum(np.ceil(np.maximum(np.maximum(a, b), c) + .5).astype(int), n); d = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        if abs(d) < 1e-9: continue
        x, y = np.meshgrid(np.arange(lo[0], hi[0]) + .5, np.arange(lo[1], hi[1]) + .5); u = ((b[0] - x) * (c[1] - y) - (b[1] - y) * (c[0] - x)) / d; v = ((c[0] - x) * (a[1] - y) - (c[1] - y) * (a[0] - x)) / d; w = 1 - u - v; m = np.minimum(np.minimum(u, v), w) > -1e-4; yy, xx = np.where(m)
        tri[lo[1] + yy, lo[0] + xx] = i; ba[lo[1] + yy, lo[0] + xx] = np.stack([u[m], v[m], w[m]], 1)
    return tri, ba
def auffuellen(B, da): # Ränder der Stücke nach außen verlängern
    from scipy.ndimage import distance_transform_edt
    i = distance_transform_edt(~da, return_distances=False, return_indices=True); return B[i[0], i[1]]
def probe(I, uv): # weich aus einem Bild lesen
    h, w = I.shape[:2]; x = np.clip(uv[:, 0] * w - .5, 0, w - 1.001); y = np.clip((1 - uv[:, 1]) * h - .5, 0, h - 1.001); i, j = x.astype(int), y.astype(int); f, g = (x - i)[:, None], (y - j)[:, None]; return (I[j, i] * (1 - f) + I[j, i + 1] * f) * (1 - g) + (I[j + 1, i] * (1 - f) + I[j + 1, i + 1] * f) * g
def rausch(x, y, s=0): # glattes Rauschen
    def h(i, j): v = np.sin(i * 127.1 + j * 311.7 + s * 74.7) * 43758.5453; return v - np.floor(v)
    i, j = np.floor(x), np.floor(y); f, g = x - i, y - j; f, g = f * f * (3 - 2 * f), g * g * (3 - 2 * g); return (h(i, j) * (1 - f) + h(i + 1, j) * f) * (1 - g) + (h(i, j + 1) * (1 - f) + h(i + 1, j + 1) * f) * g
FAECHER = {'brust': (.178, 1.262, .098), 'lat': (.178, 1.262, .070), 'trapez': (.172, 1.345, .050), 'schulter': (.203, 1.175, .078), 'blatt': (.175, 1.315, .060)} # Ansatz, zu dem die Fasern laufen (Ort in BodyParts3D)
ACHSE = {('seite', 'schraeg'): (-.55, -.80, .25), ('seite', 'saege'): (.25, .45, -.85), ('bauch', 'gerade'): (0, 1, 0), ('po', 'gross'): (.62, -.70, .25), ('ruecken', 'il'): (0, 1, 0), ('ruecken', 'lt'): (0, 1, 0), ('ruecken', 'it'): (0, 1, 0)}
def fasern(A, Q, R, nr):
    """Muskelfasern laufen so wie beim echten Muskel, an den Enden geht er hell in die Sehne über"""
    f = np.full(len(Q), .5); K = [A.rumpf, A.arm, A.bein]
    for i, (g, k) in enumerate(A.koepfe):
        m = nr == i
        if not i or not m.any(): continue
        q, n = Q[m], R[m]
        if g in FAECHER: d = q - np.array(FAECHER[g]); l = np.linalg.norm(d, axis=1); mi = d.mean(0); mi /= np.linalg.norm(mi); nn = n.mean(0); s = np.cross(mi, nn); s /= np.linalg.norm(s); w = np.arctan2(d @ s, d @ mi); u = w * np.maximum(l, .05).mean() * 1.0; v = l; e0, e1 = 0., np.quantile(l, .985); seh = (1 - anatomie.st(.008, .040, l))
        else:
            if (g, k) in ACHSE: a = np.array(ACHSE[(g, k)], float); a /= np.linalg.norm(a); c = q.mean(0)
            else:
                P = np.concatenate([tm.vertices[np.unique(tm.faces[t == i])] for tm, t in K if (t == i).any()]); c = P.mean(0); a = np.linalg.svd(P - c, full_matrices=False)[2][0]
            d = q - c; v = d @ a; o = d - v[:, None] * a; n0 = n.mean(0); n0 = n0 - (n0 @ a) * a; n0 /= np.linalg.norm(n0) + 1e-9; s = np.cross(a, n0); tief = .03; u = np.arctan2(o @ s, o @ n0 + tief) * .05; l0, l1 = np.quantile(v, [.01, .99]); seh = 1 - anatomie.st(.0, .10, np.minimum(v - l0, l1 - v) / (l1 - l0)) if g not in ('bauch', 'seite', 'po', 'ruecken') else np.zeros(len(q))
        if g == 'bauch': seh = 1 - anatomie.st(.001, .007, np.minimum.reduce([np.abs(q[:, 1] - y) for y in (.965, 1.030, 1.090)]))
        b = rausch(u / .0095 + .4 * rausch(u / .03, v / .05, i + 9), v / .11, i); x = rausch(u / .0036, v / .07, i + 3); y = rausch(u / .0021, v / .05, i + 5); z = .42 * b + .36 * x + .22 * y; z = np.clip((z - .5) * 1.5 + .45, 0, .78); f[m] = z * (1 - seh * .8) + (.80 + .18 * x) * seh * .8
    return f
def dicht(k): # dichtes Netz zum Ablesen
    import trimesh
    return trimesh.Trimesh(k.M, k.T, process=False)

def drehpunkte(P, T, B, PV=None, BV=None):
    """Drehmitte je Punkt (Le und Hodgins, Real-time Skeletal Skinning with Optimized Centers of Rotation): Gelenke werden weder dick noch eingedrückt. P, T, B = der ganze Körper ohne Löcher, PV, BV = die Punkte, für die gerechnet wird (Haut und Kleidung)"""
    o = np.argsort(-B, 1)[:, :4]; w = np.take_along_axis(B, o, 1); w /= w.sum(1, keepdims=True); S = np.zeros_like(B); np.put_along_axis(S, o, w, 1); tw = S[T].mean(1); tp = P[T].mean(1); ta = np.linalg.norm(np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]), axis=1) / 2
    # Dreiecke mit fast gleichen Gewichten zusammenfassen
    sch = np.round(tw * 24).astype(int); _, g = np.unique(sch, axis=0, return_inverse=True); g = g.ravel(); n = g.max() + 1; A = np.bincount(g, ta, n); TW = np.stack([np.bincount(g, ta * tw[:, j], n) for j in range(B.shape[1])], 1) / A[:, None]; TP = np.stack([np.bincount(g, ta * tp[:, j], n) for j in range(3)], 1) / A[:, None]
    if PV is not None: P, B = PV, BV; o = np.argsort(-B, 1)[:, :4]; w = np.take_along_axis(B, o, 1); w /= w.sum(1, keepdims=True); S = np.zeros_like(B); np.put_along_axis(S, o, w, 1)
    aus_ = P.copy(); zwei = np.sort(S, 1)[:, -2] > .004; J = np.zeros(len(P)); i = np.where(zwei)[0]; si2 = .1 ** 2
    for a in range(0, len(i), 500):
        v = i[a:a + 500]; sim = np.zeros((len(v), n))
        for x in range(4):
            for y in range(x + 1, 4):
                jx, jy = o[v, x], o[v, y]; wx, wy = w[v, x], w[v, y]; m = (wx > 1e-4) & (wy > 1e-4)
                if not m.any(): continue
                tx, ty = TW[:, jx[m]].T, TW[:, jy[m]].T; sim[m] += 2 * (wx[m] * wy[m])[:, None] * tx * ty * np.exp(-((wx[m][:, None] * ty - wy[m][:, None] * tx) ** 2) / si2)
        s = sim * A; z = s.sum(1); ok = z > 1e-12; aus_[v[ok]] = (s[ok] @ TP) / z[ok][:, None]; J[v[ok]] = 1
    return aus_, J > 0
def mitten_glatt(C, J, N, n=12):
    """benachbarte Punkte bekommen ähnliche Drehmitten, sonst entstehen bei starker Beugung kleine Dellen im Stoff. Starre Punkte zählen nicht mit"""
    A = nachbarn(N); j = J.astype(float); g = A @ j; C = C.copy(); m = J & (g > 1e-6)
    for _ in range(n): C[m] = .4 * C[m] + .6 * (A @ (C * j[:, None]))[m] / g[m][:, None]
    return C

def einfach(T, koe):
    haut = T['haut']; haut.unter = koe.unterTop[cKDTree(koe.M).query(haut.M)[1]]; ebnen(haut); return [vereinfache(T[n], f) for n, f in (('haut', .00060), ('shirt', .0010), ('hose', .0005))]
def schreibe(M, W, KM, KW, T, L, koe, AN, bilder, EM, EW):
    from PIL import Image; from concurrent.futures import ThreadPoolExecutor
    nh = sum(len(x.M) for x in L[:3]); _n = dazu(*L[:3]); _DP = {'m': (koe.M, koe.T, koe.B, _n.M, _n.B), 'w': (koe.W, koe.T, koe.B, _n.W, _n.B)}; arb = ThreadPoolExecutor(2); dre = {a: arb.submit(lambda q: mitten_glatt(*drehpunkte(*q), _n), _DP[a]) for a in 'mw'}
    N = dazu(*L); v_, t_, uv = atlas(L[0], dazu(*L[1:])); mat = N.mat; stoffe = mat != 0
    # Aus jedem Bildpunkt wird ein Ort auf dem dichten Netz: dort stehen Hautbild, Gewichte und Muskel
    tri, ba = raster(uv, t_, GROSS); da = tri >= 0; ii = tri[da]; b = ba[da]; P = (N.M[v_][t_[ii]] * b[:, :, None]).sum(1); nn = normalen(N.M, N.T)[v_]; n = (nn[t_[ii]] * b[:, :, None]).sum(1); n /= np.linalg.norm(n, axis=1, keepdims=True); tm = dicht(koe); ort, ray, ti = tm.ray.intersects_location(P + n * .012, -n, multiple_hits=False); dt = np.full(len(P), -1); dl = np.zeros((len(P), 3)); gut = np.linalg.norm(ort - P[ray], axis=1) < .03; dt[ray[gut]] = ti[gut]; dl[ray[gut]] = ort[gut]
    f = dt < 0; near = cKDTree(koe.M).query(P[f])[1]; eins = np.zeros(len(koe.M), int); eins[koe.T.ravel()] = np.repeat(np.arange(len(koe.T)), 3); dt[f] = eins[near]; dl[f] = koe.M[near]; import trimesh; db = np.clip(trimesh.triangles.points_to_barycentric(koe.M[koe.T[dt]], dl), 0, 1); db /= db.sum(1, keepdims=True); E = koe.T[dt]; mi = lambda X: (X[E] * (db[:, :, None] if X.ndim > 1 else db)).sum(1)
    muv = (koe.uv[dt] * db[:, :, None]).sum(1); ist = ~stoffe[ii]; unter = np.clip(mi(np.maximum(koe.unterTop, koe.tief)) * 1.6, 0, 1)[:, None]; farbe = {}; import glob
    for a, bild in (('m', 'skins/young_caucasian_male/young_lightskinned_male_diffuse.png'), ('w', 'skins/young_caucasian_female/young_lightskinned_female_diffuse.png')):
        I = np.asarray(Image.open(MH + bild).convert('RGB')).astype(float); c = probe(I, muv); mit = np.median(c[ist], 0); u = unter if a == 'w' else np.clip(mi(koe.tief) * 1.6, 0, 1)[:, None]; c = c * (1 - u) + mit * u; c[~ist] = mit; B = np.zeros((GROSS, GROSS, 3)); B[da] = c; B = auffuellen(B, da); farbe[a] = [float((v / 255) ** 2.2) for v in mit]; Image.fromarray(B.clip(0, 255).astype('u1')).save(os.path.join(ZO, f'haut-{a}.webp'), quality=82, method=6)
    M0 = mi(koe.M0); n0 = mi(normalen(koe.M0, koe.T)); s = np.where(M0[:, 0] < 0, -1, 1); n0 = n0 / np.linalg.norm(n0, axis=1, keepdims=True); n0[:, 0] *= s; w = teilgew(mi(koe.B)); Q, R = AN.lage(spiegel(M0), n0, w, orte(M), koe.M0); nr, h = AN.suche(Q, R, w); kopf_ = M0[:, 1] > orte(M)['ko'][1] + .03; hf = mi(koe.B)[:, [i for i, k in enumerate(KN) if k[:-1] in ('hand', 'fuss', 'zehen') or k[:-2] in FI]].sum(1) > .45; nr[kopf_ | hf] = 0
    fa = fasern(AN, Q, R, nr); B = np.full((GROSS, GROSS), .5); B[da] = fa; B = auffuellen(B, da); Image.fromarray((B * 255).clip(0, 255).astype('u1')).save(os.path.join(ZO, 'fasern.webp'), quality=66, method=6)
    K = np.zeros((GROSS, GROSS), 'u1'); K[da] = nr; K = auffuellen(K, da); ix = (np.arange(KLEIN) + .5) * GROSS / KLEIN; ix = ix.astype(int); K = K[np.ix_(ix, ix)]
    for a in 'mw': bilder[a].save(os.path.join(ZO, f'kopf-{a}.webp'), quality=84, alpha_quality=90, method=6)
    # Alles zu einem Netz: Haut und Kleidung mit Nähten, dann der Kopf mit eigenen Bildern
    X = Netz(N.M[v_], N.W[v_], N.B[v_], t_, mat); U = [uv]; teile_ = [X]
    for n_ in ('augem', 'augew', 'brauem', 'brauew', 'wimperm', 'wimperw', 'haarm', 'haarw'): teile_.append(T[n_]); U.append(T[n_].uv1)
    ohne = Netz(N.M, N.W, N.B, N.T[(mat != m_['shirt']) & (mat != m_['bund'])], 0); AO = [np.stack([schatten(ohne, N.M), schatten(N, N.W)], 1)[v_]]
    for n_ in ('augem', 'augew', 'brauem', 'brauew', 'wimperm', 'wimperw', 'haarm', 'haarw'): AO.append(np.ones((len(T[n_].M), 2)))
    CO = {}
    for a, P_ in (('m', N.M), ('w', N.W)): CO[a] = dre[a].result(); d, i = cKDTree(P_[:nh]).query(P_[nh:], k=4); g = 1 / (d + .002) ** 2; g /= g.sum(1)[:, None]; CO[a] = np.concatenate([CO[a], (CO[a][i] * g[:, :, None]).sum(1)])[v_]
    G = dazu(*teile_); UV = np.concatenate(U); AO = np.concatenate(AO); cM = np.concatenate([CO['m'], G.M[len(v_):]]); cW = np.concatenate([CO['w'], G.W[len(v_):]])
    TT = np.zeros_like(G.T); KK = {}; ids = []
    for i, (t, m) in enumerate(zip(G.T, G.mat)):
        for j, v in enumerate(t):
            k = (v, m)
            if k not in KK: KK[k] = len(ids); ids.append(k)
            TT[i, j] = KK[k]
    v = np.array([k[0] for k in ids]); m = np.array([k[1] for k in ids]); n = len(v); assert n < 65536
    folge, neu = [], np.full(n, -1)
    for a in TT.ravel():
        if neu[a] < 0: neu[a] = len(folge); folge.append(a)
    TT = neu[TT]; folge = np.array(folge); v, m = v[folge], m[folge]
    B = G.B[v]; o = np.argsort(-B, 1)[:, :4]; w = np.take_along_axis(B, o, 1); w = np.maximum(w - np.sort(B, 1)[:, -5][:, None], 1e-6); w /= w.sum(1, keepdims=True); q = np.floor(w * 255).astype(int); q[:, 0] += 255 - q.sum(1); o[q == 0] = 0
    boxen = []; blob = []
    for P in (G.M[v], G.W[v]): a, b = P.min(0), P.max(0); boxen.append([a.round(6).tolist(), ((b - a) / 65535).tolist()]); blob.append(np.round((P - a) / (b - a) * 65535).astype('<u2'))
    mitte = [np.round((c[v] - p[v]) * 8000).astype(int) + 32768 for c, p in ((cM, G.M), (cW, G.W))] # Abstand der Drehmitte, auf 1/8 mm
    farben = np.stack([*np.round(np.clip(np.nan_to_num(AO[v], nan=1.), 0, 1) * 255).T, m], 1).astype('u1'); um = np.round(np.clip(UV[v], 0, 1) * 65535).astype(int); grenze = sum(len(x.T) for x in teile_[:3])
    kopf__ = dict(n=n, t=len(TT), fest=grenze, box=dict(m=boxen[0], w=boxen[1]), knochen=KN, eltern=ELT, material=MAT, koepfe=['.'.join(k) for k in AN.koepfe], karte=KLEIN, mittel=farbe, gelenk=dict(m=KM.round(5).tolist(), w=KW.round(5).tolist()), ende=dict(m={k: x.round(5).tolist() for k, x in EM.items()}, w={k: x.round(5).tolist() for k, x in EW.items()}))
    def spalten(A): return np.diff(A.astype(int), axis=0, prepend=0).T.ravel()
    def zz(d): d = ((d + 32768) & 0xffff) - 32768; return ((d << 1) ^ (d >> 31)) & 0xffff
    def zwei(d): d = zz(d).astype('<u2'); return (d & 255).astype('u1').tobytes() + (d >> 8).astype('u1').tobytes()
    roh = zwei(spalten(blob[0])) + zwei(spalten(blob[1])) + zwei(spalten(mitte[0])) + zwei(spalten(mitte[1])) + zwei(spalten(um)) + farben.T.tobytes() + o.astype('u1').T.tobytes() + q.astype('u1').T.tobytes() + zwei(np.diff(TT.ravel(), prepend=0)) + K.tobytes()
    kj = json.dumps(kopf__, separators=(',', ':')).encode(); alles = struct.pack('<I', len(kj)) + kj + roh; z = zlib.compress(alles, 9); os.makedirs(ZO, exist_ok=True); open(ZIEL, 'wb').write(z); print(f'{ZIEL}: {n} Punkte, {len(TT)} Dreiecke, {len(alles) // 1024} KB, gepackt {len(z) // 1024} KB'); [print('  ', f_, os.path.getsize(os.path.join(ZO, f_)) // 1024, 'KB') for f_ in sorted(os.listdir(ZO))]

if __name__ == '__main__':
    M, W, KM, KW, T, koe, AN, bilder = baue(); schreibe(M, W, KM, KW, T, einfach(T, koe), koe, AN, bilder, gelenke(M)[1], gelenke(W)[1])

