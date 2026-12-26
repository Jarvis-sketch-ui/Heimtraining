#!/usr/bin/env python3
# Baut den Körper für die 3D-Figur (figur/mensch.bin) aus den freien Daten von MakeHuman (CC0 1.0).
# Quelle: das Paket "anny" 0.6.2 von PyPI, darin anny/data/mpfb2. Nicht im Repo, weil 47 MB groß.
# Aufruf: python3 koerper.py <Ordner mpfb2> [Ziel]   (braucht numpy, scipy, trimesh, embreex)
# Beide Körper (m, w) teilen sich Dreiecke und Gewichte, nur die Orte der Punkte sind verschieden.
# Haut unter der Kleidung kommt gar nicht erst in die Datei.
import json, gzip, sys, os, struct, zlib
import numpy as np
from scipy.spatial import ConvexHull, cKDTree
D = sys.argv[1].rstrip('/') + '/'
HIER = os.path.dirname(os.path.abspath(__file__))
ZIEL = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HIER, '..', '..', 'figur', 'mensch.bin')

# ---------- Rohdaten ----------
V0, F, G = [], [], []; g = ''
for z in open(D + '3dobjs/base.obj'):
    if z.startswith('v '): V0.append([float(q) for q in z.split()[1:4]])
    elif z.startswith('g '): g = z[2:].strip()
    elif z.startswith('f '): F.append([int(q.split('/')[0]) - 1 for q in z.split()[1:]]); G.append(g)
V0 = np.array(V0) * .1; N0 = len(V0)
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
    J = np.array([ort(V, RIG[QUELLE[k]]['head']) if QUELLE[k] else wuerfel(V, f'{k[-1].lower()}-foot-1') for k in KN])
    J[:, 0] = np.where(np.abs(J[:, 0]) < .004, 0, J[:, 0])
    E = {}
    for S in 'LR':
        s = S.lower(); E['spitze' + S] = wuerfel(V, s + '-finger-3-4'); E['zeh' + S] = wuerfel(V, s + '-toe-2-4')
    E['scheitel'] = wuerfel(V, 'head-2'); return J, E

# ---------- Netze ----------
class Netz:
    def __init__(s, M, W, B, T, mat, c=None): s.M, s.W, s.B, s.T = M, W, B, np.asarray(T, int).reshape(-1, 3); s.mat = np.full(len(s.T), mat, int) if np.isscalar(mat) else np.asarray(mat, int); s.c = np.ones((len(M), 3)) if c is None else c
    def kopie(s): return Netz(s.M.copy(), s.W.copy(), s.B.copy(), s.T.copy(), s.mat.copy(), s.c.copy())
    def putz(s):
        """unbenutzte Punkte weg"""
        u = np.unique(s.T); k = np.full(len(s.M), -1); k[u] = np.arange(len(u)); return Netz(s.M[u], s.W[u], s.B[u], k[s.T], s.mat, s.c[u])
    def wahl(s, m): return Netz(s.M, s.W, s.B, s.T[m], s.mat[m], s.c).putz()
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

MAT = ['haut', 'shirt', 'bund', 'hose', 'streif', 'schuh', 'sohle', 'socke', 'haar', 'augweiss', 'iris', 'pupille', 'braue']
m_ = {n: i for i, n in enumerate(MAT)}

def baue():
    MUND = [('mouth/mouth-angles-up', .45)]; M = gestalt('male', .76, .46, .56, .8, MUND); W = gestalt('female', .72, .46, .62, .8, MUND)
    # beide stehen auf demselben Boden und mit der Hüfte über der Mitte
    for V in (M, W): V[:, 0] -= 0
    KM, _ = gelenke(M); KW, _ = gelenke(W); j = lambda n, J=KM: J[KN.index(n)]
    arm = GW[:, [KN.index(n + S) for S in 'LR' for n in ('oberarm1', 'oberarm2', 'unterarm1', 'unterarm2', 'hand')] + [i for i, n in enumerate(KN) if n[:-2] in FI]].sum(1)
    bein = GW[:, [KN.index(n + S) for S in 'LR' for n in ('bein1', 'bein2', 'wade1', 'wade2', 'fuss', 'zehen')]].sum(1)
    def tA(P): # 0 = Schulter, 1 = Ellbogen
        S, E = j('oberarm1L'), j('unterarm1L'); Q = P * [1, 1, 1]; Q[:, 0] = np.abs(Q[:, 0]); return (Q - S) @ (E - S) / ((E - S) @ (E - S))
    def tB(P): # 0 = Hüfte, 1 = Knie
        S, E = j('bein1L'), j('wade1L'); Q = P * [1, 1, 1]; Q[:, 0] = np.abs(Q[:, 0]); return (Q - S) @ (E - S) / ((E - S) @ (E - S))
    ARMK = [KN.index(n + S) for S in 'LR' for n in ('oberarm1', 'oberarm2', 'unterarm1', 'unterarm2', 'hand')] + [i for i, n in enumerate(KN) if n[:-2] in FI]; aB = lambda N: N.B[:, ARMK].sum(1)
    def kragen(P): # > 0 = im Halsausschnitt, in Metern: runde Öffnung um den Hals, vorn tiefer als hinten
        a = .086 - np.hypot(P[:, 0], (P[:, 2] - .004) * .85); b = (P[:, 1] - .7) + .40 * (P[:, 2] - .01); h = np.clip(.5 + .5 * (b - a) / .03, 0, 1); return a * h + b * (1 - h) - .03 * h * (1 - h)
    AERMEL, HOSE = .60, .66
    ganz = aus([f for f, g in zip(F, G) if g == 'helper-tights'], M, W, m_['shirt'])

    # Saum vom Shirt und Bund der Hose gehen beim Beugen gleich mit, sonst stoßen sie durcheinander. Hinten folgt der Stoff dem Bein mehr als vorn
    def hueft(N, t):
        bk = [i for i, n in enumerate(KN) if n.startswith('bein')]; f = 1 - t * (1 - (.34 + .34 * stufe(.03, -.05, N.M[:, 2]))); w = N.B[:, bk].sum(1) * (1 - f); N.B[:, bk] *= f[:, None]; N.B[:, 0] += w
    # Shirt
    def fA(N, t): return np.where(aB(N) > .5, tA(N.M) - t, -1.)
    s = schneide(ganz.kopie(), fA(ganz, AERMEL)); s = schneide(s, .128 - s.M[:, 1]); s = schneide(s, kragen(s.M))
    s = loop(s); a0M, a0W = s.M.copy(), s.W.copy(); nM, nW = normalen(a0M, s.T), normalen(a0W, s.T); t = np.where(aB(s) > .5, tA(s.M), 0.)
    d = .0065 + .008 * stufe(.45, .16, s.M[:, 1]) + .005 * stufe(.2, AERMEL, t); hals = stufe(-.07, 0, kragen(s.M)); d = d * (1 - .45 * hals)
    s = raus(s, d + .004 * (1 - hals)); s = glatt(s, 14, .5, wo=1 - .7 * hals)
    for X, a0, n in (('M', a0M, nM), ('W', a0W, nW)): P = getattr(s, X); h = ((P - a0) * n).sum(1); setattr(s, X, P + n * np.maximum(0, d * .8 - h)[:, None])
    fallen(s, 'M', aB(s), .10, .62); fallen(s, 'W', aB(s), -.02, .43)
    s = glatt(s, 6, .5, wo=1 - .7 * hals); s.mat[:] = m_['shirt']
    # Bündchen am Hals und an den Ärmeln in anderem Ton
    s, f = teile(s, kragen(s.M) + .016); s.mat[seite(s, f)] = m_['bund']
    s, f = teile(s, fA(s, AERMEL - .055)); s.mat[seite(s, f)] = m_['bund']
    hueft(s, np.ones(len(s.M)))
    shirt = s

    # Hose
    s = schneide(ganz.kopie(), ganz.M[:, 1] - .172); s = schneide(s, np.where(bein_(s) > .4, tB(s.M) - HOSE, -1.)); s = loop(s); t = np.where(bein_(s) > .3, np.clip(tB(s.M), 0, 1), 0)
    d = .0055 + .019 * stufe(.05, HOSE, t) - .007 * stufe(.10, .135, s.M[:, 1]); s = raus(s, d); s = glatt(s, 10, .5)
    for X in 'MW':
        P = getattr(s, X); L = s.B[:, [KN.index(n + 'L') for n in ('bein1', 'bein2')]].sum(1) - s.B[:, [KN.index(n + 'R') for n in ('bein1', 'bein2')]].sum(1); u = t > .12
        P[:, 0] = np.where(u & (L > .05), np.maximum(P[:, 0], .004), np.where(u & (L < -.05), np.minimum(P[:, 0], -.004), P[:, 0]))
    s.mat[:] = m_['hose']; s, f = teile(s, np.where(bein_(s) > .3, tB(s.M) - (HOSE - .05), -1.)); s.mat[seite(s, f)] = m_['streif']
    hueft(s, stufe(.07, .13, s.M[:, 1])); hose = s

    # Socken und Schuhe
    yk = j('fussL')[1]; boden = M[:, 1][pkt('body')].min(); fussN = schneide(ganz.kopie(), ganz.M[:, 1] - (yk + .075))
    so = schneide(fussN.kopie(), (yk - .03) - fussN.M[:, 1]); so = schneide(so, (yk - .02) - so.M[:, 1] - .0); so = raus(so, .0022); so.mat[:] = m_['socke']; so = loop(so)
    f = fussN.M; s = schneide(fussN, f[:, 1] - (yk + .012) + .22 * (f[:, 2] - j('fussL')[2])); s = loop(s); zeh = stufe(.09, .15, s.M[:, 2]); s = glatt(s, 26, .5, wo=zeh * .9 + .1); s = raus(s, .0055 + .002 * zeh); s = glatt(s, 3, .5)
    oben = schneide(s, (boden + .010) - s.M[:, 1]); oben.mat[:] = m_['schuh']
    teileS = []
    for v in (1, -1):
        u = s.M[:, 0] * v > 0; Pm, Pw, Bq = s.M[u], s.W[u], s.B[u]; n = 44; ringe = {}
        for X, P in (('M', Pm), ('W', Pw)):
            q = P[P[:, 1] < P[:, 1].min() + .034][:, [0, 2]]; h = q[ConvexHull(q).vertices]; mi = h.mean(0); w = np.linspace(0, 2 * np.pi, n, endpoint=False); r = []
            for a in w: # Strahl von der Mitte bis zum Rand der Hülle
                di = np.array([np.sin(a), np.cos(a)]); b = 9
                for i in range(len(h)):
                    p, e = h[i] - mi, h[(i + 1) % len(h)] - h[i]; de = di[0] * -e[1] + di[1] * e[0]
                    if abs(de) < 1e-12: continue
                    tt = (p[0] * -e[1] + p[1] * e[0]) / de; ss = (di[0] * p[1] - di[1] * p[0]) / de
                    if tt > 0 and -1e-9 <= ss <= 1 + 1e-9: b = min(b, tt)
                r.append(b)
            r = np.array(r)
            for _ in range(2): r = (np.roll(r, 1) + r * 2 + np.roll(r, -1)) / 4
            ringe[X] = (mi, w, r, P[:, 1].min())
        P = {'M': [], 'W': []}; hoehe = [(.026, -.002), (.0225, .0035), (.004, .0045), (-.004, .003), (-.0075, -.003)]
        for X in 'MW':
            mi, w, r, y0 = ringe[X]
            for hh, dr in hoehe:
                heb = .012 * stufe(.07, .13, np.cos(w) * r) if hh < .01 else 0 # vorn leicht hochgezogen
                P[X].append(np.stack([mi[0] + np.sin(w) * (r + dr), np.full(n, y0 + hh) + heb, mi[1] + np.cos(w) * (r + dr)], 1))
            P[X].append(np.array([[mi[0], y0 - .0075, mi[1]]])); P[X] = np.concatenate(P[X])
        T = []; R = len(hoehe)
        for i in range(R - 1):
            for k in range(n): a, b = i * n + k, i * n + (k + 1) % n; T += [[a, a + n, b], [b, a + n, b + n]]
        for k in range(n): T.append([(R - 1) * n + k, R * n, (R - 1) * n + (k + 1) % n])
        _, nah = cKDTree(Pm).query(P['M']); teileS.append(Netz(P['M'], P['W'], Bq[nah], T, m_['sohle']))
    schuhe = dazu(oben, *teileS)

    # Haut: alles, was zu sehen sein kann
    k = aus([f for f, g in zip(F, G) if g == 'body'], M, W, m_['haut'])
    fk = kragen(k.M); arm1 = aB(k) > .5; b1 = bein_(k) > .5
    zu = (fk < -.085) & (k.M[:, 1] < .74) & ~(arm1 & (tA(k.M) > AERMEL - .30)) & ~(b1 & (tB(k.M) > HOSE - .24)); zu |= k.M[:, 1] < yk + .035
    tief = stufe(-.004, -.022, fk) * (k.M[:, 1] < .76) * (~b1) * (1 - stufe(AERMEL - .02, AERMEL + .02, np.where(arm1, tA(k.M), 0))) + stufe(HOSE - .02, HOSE - .10, tB(k.M)) * b1; tief = np.clip(tief, 0, 1)
    k = raus(k, -.007 * tief); k = k.wahl(~zu[k.T].all(1)); haar, auge, braue = kopf(M, W); return M, W, KM, KW, dict(shirt=shirt, hose=hose, socke=so, schuhe=schuhe, haut=k, haar=haar, auge=auge, braue=braue)
HL = np.array([[0, .60], [25, .62], [40, .55], [50, .42], [58, .25], [63, .0], [67, -.15], [72, -.15], [76, .08], [90, .13], [100, .10], [106, -.15], [114, -.42], [130, -.55], [150, -.62], [180, -.64]])
def kopf(M, W):
    from scipy.interpolate import PchipInterpolator; import trimesh
    B = pkt('body'); yA, yT, zc = .8863, M[B, 1].max(), .045; ohr = menge('ears/l-ear-wing-incr', .0003) | menge('ears/r-ear-wing-incr', .0003)
    linie = PchipInterpolator(HL[:, 0], HL[:, 1]); KO = KN.index('kopf')
    phi = lambda P: np.degrees(np.arctan2(np.abs(P[:, 0]), P[:, 2] - zc)); u_ = lambda P: (P[:, 1] - yA) / (yT - yA); feld = lambda P: linie(phi(P)) - u_(P) # < 0 = Haar
    fl = [f for f, g in zip(F, G) if g == 'body' and not ohr[f].any() and M[f, 1].min() > .79]
    h = aus(fl, M, W, m_['haar']); h = loop(h); h = schneide(h, feld(h.M)); f = -feld(h.M) * (yT - yA); p, u = phi(h.M), u_(h.M); R = rand(h); am = np.zeros(len(h.M), bool); am[np.unique(R)] = True
    an = stufe(0, .022, f); an[am] = 0
    dM = .0012 + an * (.0055 + .0145 * stufe(.30, .80, u) + .007 * stufe(60, 10, p) * stufe(.5, .8, u) + .002 * stufe(120, 170, p)); dW = .0012 + an * (.0065 + .0035 * stufe(.3, .9, u))
    rng = np.random.default_rng(7); w = np.sin(np.degrees(np.arctan2(h.M[:, 0], h.M[:, 1] - .93)) * .9) * .0005 * an
    h.M = h.M + normalen(h.M, h.T) * (dM + w)[:, None]; h.W = h.W + normalen(h.W, h.T) * dW[:, None]; h = glatt(h, 2, .4, saum=False); h.c[:] = (.82 + .36 * rng.random(len(h.M)))[:, None]; h.B[:] = 0; h.B[:, KO] = 1
    # Dutt: nur bei der Frau, beim Mann auf einen Punkt im Kopf zusammengezogen
    e = trimesh.creation.icosphere(subdivisions=2); q = np.array(e.vertices); hW = W[B]; yW = wuerfel(W, 'l-eye')[1]; yB = yW + .30 * (hW[:, 1].max() - yW); hi = hW[(np.abs(hW[:, 1] - yB) < .02) & (np.abs(hW[:, 0]) < .02)]; mi = np.array([0, yB, hi[:, 2].min() - .016]); r = 1 + .05 * np.sin(np.arctan2(q[:, 0], q[:, 1]) * 5 + q[:, 2] * 4)
    P = mi + q * np.array([.036, .036, .029]) * r[:, None]; b = np.zeros((len(q), NK)); b[:, KO] = 1; dutt = Netz(np.tile([0, .9, .04], (len(q), 1)).astype(float), P, b, e.faces, m_['haar'], np.repeat((.85 + .3 * rng.random(len(q)))[:, None], 3, 1))
    # Augen: glatte Kugel mit Iris und Pupille
    A = []; n = 18; ri = np.radians([0, 9.5, 25, 26, 48, 78, 100]); mt = ['pupille', 'iris', 'iris', 'augweiss', 'augweiss', 'augweiss']
    for S in 'lr':
        q = pkt(f'helper-{S}-eye'); X = {}
        for k, V in (('M', M), ('W', W)):
            L = np.c_[V[q] * 2, np.ones(len(q))]; s = np.linalg.lstsq(L, (V[q] ** 2).sum(1), rcond=None)[0]; c = s[:3]; rad = np.sqrt(s[3] + c @ c); X[k] = np.concatenate([[c + [0, 0, rad]]] + [np.stack([c[0] + np.sin(a) * rad * np.sin(w := np.linspace(0, 2 * np.pi, n, endpoint=False)), c[1] + np.sin(a) * rad * np.cos(w), np.full(n, c[2] + np.cos(a) * rad)], 1) for a in ri[1:]])
        T, mat = [], []
        for i in range(n): T.append([0, 1 + (i + 1) % n, 1 + i]); mat.append(m_['pupille'])
        for k in range(len(ri) - 2):
            for i in range(n): a, b_ = 1 + k * n + i, 1 + k * n + (i + 1) % n; T += [[a, b_, a + n], [b_, b_ + n, a + n]]; mat += [m_[mt[k + 1]]] * 2
        b = np.zeros((len(X['M']), NK)); b[:, KO] = 1; A.append(Netz(X['M'], X['W'], b, T, mat))
    # Brauen: schmale Streifen, auf die Haut gelegt. Ort im Dreieck gilt für beide Körper
    k = aus([f for f, g in zip(F, G) if g == 'body' and M[f, 1].min() > .85 and M[f, 2].min() > .05], M, W, 0); tm = trimesh.Trimesh(k.M, k.T, process=False); L = []
    for v in (1, -1):
        s = np.linspace(0, 1, 11); x = .0140 + .0405 * s; y = .9032 + .0050 * np.sin(np.pi * np.clip(s * .80, 0, 1)) ** 1.2 - .0020 * stufe(.6, 1, s); d = .0024 * (.55 + .45 * stufe(0, .2, s)) * (1 - stufe(.5, 1, s) * .8); X = []; WW = []; BB = []
        for j_, o in enumerate((-1, 0, 1)):
            P = np.stack([v * x, y + o * d, np.full(11, .4)], 1); tr, ray, loc = tm.ray.intersects_id(P, np.tile([0, 0, -1.], (11, 1)), multiple_hits=False, return_locations=True)[0:3]; bc = trimesh.triangles.points_to_barycentric(tm.triangles[tr], loc); o_ = np.argsort(ray); tr, bc = tr[o_], bc[o_]
            nM, nW = normalen(k.M, k.T), normalen(k.W, k.T); g = lambda Q: (Q[k.T[tr]] * bc[:, :, None]).sum(1); h_ = .0013 if o == 0 else .0003; X.append(g(k.M) + g(nM) * h_); WW.append(g(k.W) + g(nW) * h_)
        X, WW = np.concatenate(X), np.concatenate(WW); T = []
        for r_ in range(2):
            for i in range(10): a = r_ * 11 + i; T += [[a, a + 1, a + 11], [a + 1, a + 12, a + 11]] if v > 0 else [[a, a + 11, a + 1], [a + 1, a + 11, a + 12]]
        b = np.zeros((33, NK)); b[:, KO] = 1; L.append(Netz(X, WW, b, T, m_['braue']))
    wi = aus([f for f, g in zip(F, G) if 'eyelashes' in g], M, W, m_['braue']); wi.B[:] = 0; wi.B[:, KO] = 1
    return dazu(h, dutt), dazu(*A), dazu(*L, wi)
def bein_(N): return N.B[:, [KN.index(n + S) for S in 'LR' for n in ('bein1', 'bein2', 'wade1', 'wade2', 'fuss', 'zehen')]].sum(1)

def vereinfache(N, fehler, wg=.004):
    """Entfernt Punkte, die man nicht vermisst (Kante auf einen ihrer Endpunkte ziehen). Zählt in beiden Körpern und bei den Gewichten"""
    import heapq
    n = len(N.M); T = [list(t) for t in N.T]; lebt = [True] * len(T); an = [set() for _ in range(n)]
    for i, t in enumerate(T):
        for v in t: an[v].add(i)
    Q = np.zeros((n, 2, 4, 4))
    for x, P in enumerate((N.M, N.W)):
        t = N.T; k = np.cross(P[t[:, 1]] - P[t[:, 0]], P[t[:, 2]] - P[t[:, 0]]); l = np.linalg.norm(k, axis=1); k = k / np.maximum(l, 1e-12)[:, None]; e = np.c_[k, -(k * P[t[:, 0]]).sum(1)]; q = e[:, :, None] * e[:, None, :]
        for i in range(3): np.add.at(Q[:, x], t[:, i], q)
    fest = np.zeros(n, bool); fest[np.unique(rand(N))] = True
    for v in range(n):
        if len({N.mat[i] for i in an[v]}) > 1: fest[v] = True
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
        for i in list(an[a]):
            t = T[i]
            if b in t:
                lebt[i] = False
                for v in t: an[v].discard(i)
            else: T[i] = [b if v == a else v for v in t]; an[b].add(i)
        an[a] = set(); weg[a] = True; Q[b] += Q[a]; stand[b] += 1
        rein(b)
        for v in nb(b): heapq.heappush(heap, (kosten(v, b), v, b, stand[v], stand[b])) if not fest[v] else None
    l = np.array(lebt); return Netz(N.M, N.W, N.B, np.array(T)[l], N.mat[l], N.c).putz()

def schatten(N, P, strahlen=96, weit=.32):
    """wie frei liegt ein Punkt: 1 = offen, 0 = in einer Falte"""
    import trimesh
    tm = trimesh.Trimesh(P, N.T, process=False); n = normalen(P, N.T); rng = np.random.default_rng(3); d = rng.normal(size=(strahlen, 3)); d /= np.linalg.norm(d, axis=1, keepdims=True); frei = np.zeros(len(P)); ge = np.zeros(len(P))
    for r in d:
        c = n @ r; v = np.where(c[:, None] < 0, -r, r); c = np.abs(c); o = P + n * .0015 + v * .001; tr, ray, loc = tm.ray.intersects_id(o, v, multiple_hits=False, return_locations=True)
        a = np.full(len(P), 9.); a[ray] = np.linalg.norm(loc - o[ray], axis=1); frei += c * np.clip(a / weit, 0, 1) ** .5; ge += c
    return np.nan_to_num(frei / np.maximum(ge, 1e-9), nan=1.)

def schreibe(M, W, KM, KW, T, EM, EW):
    ST = {'haut': .0011, 'shirt': .0026, 'hose': .0026, 'socke': .0022, 'schuhe': .0016, 'haar': .0022}; L = []
    for n, N in T.items():
        v = len(N.M); N = vereinfache(N, ST[n]) if n in ST else N; print(f'  {n}: {v} -> {len(N.M)} Punkte, {len(N.T)} Dreiecke'); L.append(N)
    N = dazu(*L); ao = np.minimum(schatten(N, N.M), 1)
    lip = np.zeros(N0)
    for q, w in (('mouth/mouth-upperlip-volume-incr', 1), ('mouth/mouth-lowerlip-volume-incr', 1)):
        d = np.zeros(N0)
        for i, x in zeilen(q): d[i] = np.linalg.norm(x)
        lip = np.maximum(lip, np.clip(d / d.max() * 1.6, 0, 1))
    nah, ix = cKDTree(M[:13380]).query(N.M); lp = np.where(nah < 1e-5, lip[ix], 0)
    # Farbgrenzen: Punkte an der Naht verdoppeln, damit die Kante scharf bleibt
    K = {}; ids = []; TT = np.zeros_like(N.T)
    for i, (t, m) in enumerate(zip(N.T, N.mat)):
        for j, v in enumerate(t):
            k = (v, m)
            if k not in K: K[k] = len(ids); ids.append(k)
            TT[i, j] = K[k]
    v = np.array([k[0] for k in ids]); m = np.array([k[1] for k in ids]); n = len(v); assert n < 65536
    # Dreiecke nach Material und Ort ordnen (packt besser und zeichnet schneller), Punkte in der Reihenfolge des Gebrauchs
    folge, neu = [], np.full(n, -1)
    for a in TT.ravel():
        if neu[a] < 0: neu[a] = len(folge); folge.append(a)
    TT = neu[TT]; folge = np.array(folge); v, m = v[folge], m[folge]
    B = N.B[v]; o = np.argsort(-B, 1)[:, :4]; w = np.take_along_axis(B, o, 1); w /= w.sum(1, keepdims=True); q = np.floor(w * 255).astype(int); q[:, 0] += 255 - q.sum(1); o[q == 0] = 0
    boxen = []; blob = []
    for P in (N.M[v], N.W[v]): a, b = P.min(0), P.max(0); boxen.append([a.round(6).tolist(), ((b - a) / 65535).tolist()]); blob.append(np.round((P - a) / (b - a) * 65535).astype('<u2'))
    farbe = np.stack([np.round(ao[v] * 255), np.round(lp[v] * 255), np.round(np.clip(N.c[v, 0] * 128, 0, 255)), m], 1).astype('u1')
    kopf_ = dict(n=n, t=len(TT), box=dict(m=boxen[0], w=boxen[1]), knochen=KN, eltern=ELT, material=MAT, gelenk=dict(m=KM.round(5).tolist(), w=KW.round(5).tolist()), ende=dict(m={k: x.round(5).tolist() for k, x in EM.items()}, w={k: x.round(5).tolist() for k, x in EW.items()}))
    # Punkte zerlegt in Unterschiede zum Vorgänger, Spalte für Spalte: lässt sich viel kleiner packen
    def spalten(A): A = A.astype(int); d = np.diff(A, axis=0, prepend=0).T.ravel(); return d
    def zz(d): d = ((d + 32768) & 0xffff) - 32768; return ((d << 1) ^ (d >> 31)) & 0xffff # Unterschied auf 16 Bit falten
    def zwei(d): d = zz(d).astype('<u2'); return (d & 255).astype('u1').tobytes() + (d >> 8).astype('u1').tobytes()
    roh = zwei(spalten(blob[0])) + zwei(spalten(blob[1])) + farbe.T.tobytes() + o.astype('u1').T.tobytes() + q.astype('u1').T.tobytes() + zwei(np.diff(TT.ravel(), prepend=0))
    kj = json.dumps(kopf_, separators=(',', ':')).encode(); alles = struct.pack('<I', len(kj)) + kj + roh; z = zlib.compress(alles, 9)
    os.makedirs(os.path.dirname(ZIEL), exist_ok=True); open(ZIEL, 'wb').write(z); print(f'{ZIEL}: {n} Punkte, {len(TT)} Dreiecke, {len(alles) // 1024} KB, gepackt {len(z) // 1024} KB')

if __name__ == '__main__':
    M, W, KM, KW, T = baue(); schreibe(M, W, KM, KW, T, gelenke(M)[1], gelenke(W)[1])
