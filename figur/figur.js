/* Mantaro: die Person, die Übungen vormacht.
   Zeichnet einen echten 3D-Körper mit WebGL2, ohne fremde Bibliothek. Der Körper liegt in mensch.bin (gebaut von werkstatt/mensch/koerper.py
   aus den freien Daten von MakeHuman, CC0), dazu Bilder für Haut, Haare und Muskelfasern (haut-*.webp, kopf-*.webp, fasern.webp).
   Lage und Form der Muskeln: BodyParts3D, (c) The Database Center for Life Science, CC Attribution 4.0 International. Die Bewegungen stehen in bewegung.js.

   Achsen: y nach oben, z nach vorn (wohin die Person im Stehen schaut), x zu ihrer linken Seite. Maße in Metern, der Boden ist y = 0.
   Winkel von der Seite gesehen, in Grad: 0 = nach vorn, 90 = nach oben, 180 = nach hinten, 270 = nach unten. */
(function () {
  'use strict';
  const PI = Math.PI, RAD = PI / 180;
  /* ---------- Rechnen mit Vektoren und Drehungen ---------- */
  const add = (a, b) => [a[0] + b[0], a[1] + b[1], a[2] + b[2]], sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]], mal = (a, s) => [a[0] * s, a[1] * s, a[2] * s], dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], len = a => Math.hypot(a[0], a[1], a[2]);
  const kreuz = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], norm = a => { const l = len(a) || 1; return [a[0] / l, a[1] / l, a[2] / l]; }, mix = (a, b, t) => a + (b - a) * t, mixV = (a, b, t) => a.map((v, i) => mix(v, b[i], t));
  const klemm = (v, a, b) => Math.max(a, Math.min(b, v)), stufe = (a, b, x) => { const t = klemm((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
  const senkrecht = (a, n) => sub(a, mal(n, dot(a, n))); // Anteil von a senkrecht zu n (n hat Länge 1)
  const qm = (a, b) => [a[3] * b[0] + a[0] * b[3] + a[1] * b[2] - a[2] * b[1], a[3] * b[1] - a[0] * b[2] + a[1] * b[3] + a[2] * b[0], a[3] * b[2] + a[0] * b[1] - a[1] * b[0] + a[2] * b[3], a[3] * b[3] - a[0] * b[0] - a[1] * b[1] - a[2] * b[2]];
  const qk = q => [-q[0], -q[1], -q[2], q[3]], qn = q => { const l = Math.hypot(q[0], q[1], q[2], q[3]) || 1; return q.map(v => v / l); };
  const qa = (achse, grad) => { const h = grad * RAD / 2, s = Math.sin(h); return [achse[0] * s, achse[1] * s, achse[2] * s, Math.cos(h)]; };
  const qv = (q, v) => { const t = mal(kreuz(q, v), 2); return add(add(v, mal(t, q[3])), kreuz(q, t)); };
  const qmix = (a, b, t) => { const s = a[0] * b[0] + a[1] * b[1] + a[2] * b[2] + a[3] * b[3] < 0 ? -1 : 1; return qn(a.map((v, i) => v * (1 - t) + b[i] * s * t)); };
  const qzu = (a, b) => { const c = dot(a, b); if (c < -.99999) { const n = norm(kreuz(a, Math.abs(a[0]) < .8 ? [1, 0, 0] : [0, 1, 0])); return [n[0], n[1], n[2], 0]; } const k = kreuz(a, b); return qn([k[0], k[1], k[2], 1 + c]); }; // kürzeste Drehung von a nach b
  const X = [1, 0, 0], Y = [0, 1, 0], Z = [0, 0, 1], EIN = [0, 0, 0, 1];
  function qf(a, b, c) { // Drehung, die die Achsen X, Y, Z auf a, b, c legt
    const t = a[0] + b[1] + c[2]; let q; if (t > 0) { const s = Math.sqrt(t + 1) * 2; q = [(b[2] - c[1]) / s, (c[0] - a[2]) / s, (a[1] - b[0]) / s, s / 4]; } else if (a[0] > b[1] && a[0] > c[2]) { const s = Math.sqrt(1 + a[0] - b[1] - c[2]) * 2; q = [s / 4, (b[0] + a[1]) / s, (c[0] + a[2]) / s, (b[2] - c[1]) / s]; } else if (b[1] > c[2]) { const s = Math.sqrt(1 + b[1] - a[0] - c[2]) * 2; q = [(b[0] + a[1]) / s, s / 4, (c[1] + b[2]) / s, (c[0] - a[2]) / s]; } else { const s = Math.sqrt(1 + c[2] - a[0] - b[1]) * 2; q = [(c[0] + a[2]) / s, (c[1] + b[2]) / s, s / 4, (a[1] - b[0]) / s]; }
    return qn(q);
  }
  const rahmen = (lang, quer) => { const a = norm(lang), b = norm(senkrecht(quer, a)); return qf(a, b, kreuz(a, b)); }, vonNach = (l0, q0, l1, q1) => qm(rahmen(l1, q1), qk(rahmen(l0, q0)));
  const teilDreh = (q, t) => { const s = q[3] < 0 ? -1 : 1, w = Math.acos(klemm(q[3] * s, -1, 1)) * 2, n = Math.hypot(q[0], q[1], q[2]); return n < 1e-7 ? EIN : qa([q[0] * s / n, q[1] * s / n, q[2] * s / n], w * t / RAD); }; // Teil einer Drehung
  const drall = (q, achse) => { const p = dot(q, achse); return qn([achse[0] * p, achse[1] * p, achse[2] * p, q[3]]); }; // Anteil der Drehung um eine Achse
  const ri = (w, s, v) => { const c = Math.cos((s || 0) * RAD); return [Math.sin((s || 0) * RAD) * v, Math.sin(w * RAD) * c, Math.cos(w * RAD) * c]; }; // Richtung aus Winkel von der Seite und Winkel nach außen; v = 1 links, -1 rechts

  /* ---------- Körper laden ---------- */
  let LADE = null; const BASIS = (() => { try { return new URL('.', document.currentScript.src).href; } catch (e) { return 'figur/'; } })();
  function entpacke(z) { // für ältere Geräte ohne DecompressionStream
    let p = 2, bit = 0, n = 0, o = 0, aus = new Uint8Array(1 << 20); const B = k => { while (n < k) { bit |= z[p++] << n; n += 8; } const v = bit & ((1 << k) - 1); bit >>>= k; n -= k; return v; };
    const raum = k => { if (o + k > aus.length) { const a = new Uint8Array(Math.max(aus.length * 2, o + k)); a.set(aus); aus = a; } }, baum = L => { const c = new Uint16Array(16), f = new Uint16Array(16), s = new Uint16Array(L.length); L.forEach(l => c[l]++); c[0] = 0; for (let i = 1; i < 16; i++) f[i] = f[i - 1] + c[i - 1]; L.forEach((l, i) => { if (l) s[f[l]++] = i; }); return { c, s }; };
    const lies = b => { let k = 0, a = 0, x = 0; for (let l = 1; l < 16; l++) { k |= B(1); const c = b.c[l]; if (k - c < a) return b.s[x + k - a]; x += c; a = (a + c) << 1; k <<= 1; } throw Error('kaputt'); };
    const LB = [3, 4, 5, 6, 7, 8, 9, 10, 11, 13, 15, 17, 19, 23, 27, 31, 35, 43, 51, 59, 67, 83, 99, 115, 131, 163, 195, 227, 258], LE = [0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 2, 2, 2, 2, 3, 3, 3, 3, 4, 4, 4, 4, 5, 5, 5, 5, 0], DB = [1, 2, 3, 4, 5, 7, 9, 13, 17, 25, 33, 49, 65, 97, 129, 193, 257, 385, 513, 769, 1025, 1537, 2049, 3073, 4097, 6145, 8193, 12289, 16385, 24577], DE = [0, 0, 0, 0, 1, 1, 2, 2, 3, 3, 4, 4, 5, 5, 6, 6, 7, 7, 8, 8, 9, 9, 10, 10, 11, 11, 12, 12, 13, 13], OR = [16, 17, 18, 0, 8, 7, 9, 6, 10, 5, 11, 4, 12, 3, 13, 2, 14, 1, 15];
    for (let ende = 0; !ende;) {
      ende = B(1); const art = B(2);
      if (!art) { bit = 0; n = 0; const l = z[p] | z[p + 1] << 8; p += 4; raum(l); aus.set(z.subarray(p, p + l), o); p += l; o += l; continue; }
      let a, b; if (art === 1) { const L = []; for (let i = 0; i < 288; i++) L.push(i < 144 ? 8 : i < 256 ? 9 : i < 280 ? 7 : 8); a = baum(L); b = baum(Array(30).fill(5)); } else { const hl = B(5) + 257, hd = B(5) + 1, hc = B(4) + 4, C = Array(19).fill(0); for (let i = 0; i < hc; i++) C[OR[i]] = B(3); const cb = baum(C), L = []; while (L.length < hl + hd) { const s = lies(cb); if (s < 16) L.push(s); else { const v = s === 16 ? L[L.length - 1] : 0; let k = s === 16 ? 3 + B(2) : s === 17 ? 3 + B(3) : 11 + B(7); while (k--) L.push(v); } } a = baum(L.slice(0, hl)); b = baum(L.slice(hl)); }
      for (;;) { const s = lies(a); if (s < 256) { raum(1); aus[o++] = s; } else if (s === 256) break; else { const l = LB[s - 257] + B(LE[s - 257]), d = lies(b), w = DB[d] + B(DE[d]); raum(l); for (let i = 0; i < l; i++, o++) aus[o] = aus[o - w]; } }
    }
    return aus.subarray(0, o);
  }
  async function hole(url) {
    const r = await fetch(url); if (!r.ok) throw Error('Datei fehlt'); const roh = new Uint8Array(await r.arrayBuffer()); if (roh[0] !== 0x78) return roh;
    if (window.DecompressionStream) try { return new Uint8Array(await new Response(new Blob([roh]).stream().pipeThrough(new DecompressionStream('deflate'))).arrayBuffer()); } catch (e) {} return entpacke(roh);
  }
  function lies(u8) {
    const dv = new DataView(u8.buffer, u8.byteOffset, u8.byteLength), kl = dv.getUint32(0, true), K = JSON.parse(new TextDecoder().decode(u8.subarray(4, 4 + kl))); let o = 4 + kl; const n = K.n, t = K.t * 3;
    const zwei = k => { const a = new Uint16Array(k); for (let i = 0; i < k; i++) a[i] = u8[o + i] | u8[o + k + i] << 8; o += k * 2; return a; }, zz = v => (v >> 1) ^ -(v & 1);
    const orte = b => { const a = zwei(n * 3), P = new Float32Array(n * 3); for (let c = 0; c < 3; c++) { let v = 0; for (let i = 0; i < n; i++) { v = (v + zz(a[c * n + i])) & 65535; P[i * 3 + c] = b[0][c] + v * b[1][c]; } } return P; }, vier = () => { const a = new Uint8Array(n * 4); for (let c = 0; c < 4; c++) for (let i = 0; i < n; i++) a[i * 4 + c] = u8[o + c * n + i]; o += n * 4; return a; };
    const werte = c => { const a = zwei(n * c), A = new Uint16Array(n * c); for (let j = 0; j < c; j++) { let v = 0; for (let i = 0; i < n; i++) { v = (v + zz(a[j * n + i])) & 65535; A[i * c + j] = v; } } return A; }, mitte = P => { const A = werte(3), M = new Float32Array(n * 3); for (let i = 0; i < n * 3; i++) M[i] = P[i] + (A[i] - 32768) / 8000; return M; };
    const Pm = orte(K.box.m), Pw = orte(K.box.w), Cm = mitte(Pm), Cw = mitte(Pw), uv = werte(2), fa = u8.subarray(o, o += n * 3), farbe = new Uint8Array(n * 4), kn = vier(), gw = vier(), d = zwei(t), T = new Uint16Array(t); let v = 0; for (let i = 0; i < t; i++) { v = (v + zz(d[i])) & 65535; T[i] = v; } for (let i = 0; i < n; i++) { farbe[i * 4] = fa[i]; farbe[i * 4 + 1] = fa[n + i]; farbe[i * 4 + 3] = fa[n * 2 + i]; }
    return { K, P: { m: Pm, w: Pw }, C: { m: Cm, w: Cw }, uv, farbe, kn, gw, T, karte: u8.subarray(o, o + K.karte * K.karte), bild: {} };
  }
  function normalen(P, T) { // weiche Normalen; Punkte am selben Ort (Farbnaht) zählen zusammen
    const n = P.length / 3, N = new Float32Array(n * 3), M = new Map(), an = new Uint32Array(n); for (let i = 0; i < n; i++) { const k = P[i * 3].toFixed(5) + P[i * 3 + 1].toFixed(5) + P[i * 3 + 2].toFixed(5); let j = M.get(k); if (j === undefined) M.set(k, j = i); an[i] = j; }
    for (let i = 0; i < T.length; i += 3) { const a = T[i] * 3, b = T[i + 1] * 3, c = T[i + 2] * 3, ux = P[b] - P[a], uy = P[b + 1] - P[a + 1], uz = P[b + 2] - P[a + 2], vx = P[c] - P[a], vy = P[c + 1] - P[a + 1], vz = P[c + 2] - P[a + 2], x = uy * vz - uz * vy, y = uz * vx - ux * vz, z = ux * vy - uy * vx; for (const e of [T[i], T[i + 1], T[i + 2]]) { const j = an[e] * 3; N[j] += x; N[j + 1] += y; N[j + 2] += z; } }
    for (let i = 0; i < n; i++) { const j = an[i] * 3; if (an[i] === i) { const l = Math.hypot(N[j], N[j + 1], N[j + 2]) || 1; N[j] /= l; N[j + 1] /= l; N[j + 2] /= l; } else { N[i * 3] = N[j]; N[i * 3 + 1] = N[j + 1]; N[i * 3 + 2] = N[j + 2]; } } return N;
  }
  const bildLaden = n => new Promise((ja, nein) => { const b = new Image(); b.onload = () => (b.decode ? b.decode().catch(() => {}) : Promise.resolve()).then(() => ja(b)); b.onerror = () => nein(Error('Bild fehlt: ' + n)); b.src = BASIS + n; });
  /* art 'm' oder 'w' lädt auch die Bilder dieses Körpers. Ohne art nur die Maße (reicht zum Rechnen) */
  const laden = art => { LADE = LADE || hole(BASIS + 'mensch.bin').then(lies).catch(e => { LADE = null; throw e; }); return art ? LADE.then(D => { D.warte = D.warte || {}; return (D.warte[art] = D.warte[art] || Promise.all([`haut-${art}.webp`, `kopf-${art}.webp`, 'fasern.webp'].map(bildLaden)).then(b => { D.bild[art] = b; }).catch(e => { delete D.warte[art]; throw e; })).then(() => D); }) : LADE; };

  /* ---------- Skelett: Maße des Körpers und feste Richtungen in der Ruhehaltung ---------- */
  function skelett(D, art) {
    const K = D.K, J = K.gelenk[art].map(p => p.slice()), E = K.ende[art], ix = {}; K.knochen.forEach((k, i) => ix[k] = i); const P = D.P[art]; let boden = 9; for (let i = 1; i < P.length; i += 3) boden = Math.min(boden, P[i]);
    J.forEach(p => p[1] -= boden); const EE = {}; for (const k in E) EE[k] = [E[k][0], E[k][1] - boden, E[k][2]]; const S = { J, E: EE, ix, eltern: K.eltern, boden, s: {} }, g = k => J[ix[k]];
    for (const [s, v] of [['L', 1], ['R', -1]]) {
      const o = sub(g('unterarm1' + s), g('oberarm1' + s)), u = sub(g('hand' + s), g('unterarm1' + s)), t = sub(g('wade1' + s), g('bein1' + s)), w = sub(g('fuss' + s), g('wade1' + s)), a = norm(sub(g('mittel1' + s), g('hand' + s))), q = norm(senkrecht(sub(g('zeige1' + s), g('klein1' + s)), a)); let n = kreuz(a, q); if (dot(n, sub(EE['spitze' + s], g('mittel1' + s))) < 0) n = mal(n, -1); // n zeigt aus der Handfläche heraus
      let dicke = 0, h = g('hand' + s), hi = ix['hand' + s]; for (let i = 0; i < K.n; i++) if (D.kn[i * 4] === hi && D.gw[i * 4] > 150) { const p = [P[i * 3], P[i * 3 + 1] - boden, P[i * 3 + 2]], d = sub(p, h); if (dot(d, a) > .02) dicke = Math.max(dicke, dot(d, n)); }
      S.s[s] = { v, oa: len(o), ua: len(u), os: len(t), us: len(w), o0: norm(o), u0: norm(u), ha: norm(kreuz(o, u)), t0: norm(t), w0: norm(w), a, q, n, dicke, handL: len(sub(g('mittel1' + s), h)), daum: (() => { const d = sub(g('daumen3' + s), g('daumen1' + s)), si = Math.sign(dot(kreuz(a, q), n)); return si * Math.atan2(dot(d, n), dot(d, q)) / RAD; })(), ballen: sub(g('zehen' + s), g('fuss' + s)) };
    }
    // wie weit der Rumpf vorn über die Wirbelsäule hinaussteht, je Abschnitt (für die Prüfung: Schenkel nicht im Bauch)
    const SP = ['becken', 'bauch1', 'bauch2', 'brust1', 'brust2', 'brust3', 'hals1'].map(k => ix[k]); S.sp = SP; S.vorn = SP.slice(1).map((e, i) => { const a = J[SP[i]], b = J[e]; let m = 0; for (let v = 0; v < K.n; v++) { const y = P[v * 3 + 1] - boden, t = (y - a[1]) / ((b[1] - a[1]) || 1); if (D.kn[v * 4] > 5 || Math.abs(P[v * 3]) > .09 || t < 0 || t > 1) continue; m = Math.max(m, P[v * 3 + 2] - mix(a[2], b[2], t)); } return m; });
    S.hoch = EE.scheitel[1]; S.mass = S.hoch / 1.82; return S;
  }

  /* ---------- Haltung: aus Winkeln und festen Griffen werden Knochen ---------- */
  const FINGER = { flach: [0, 0, 0], locker: [16, 34, 46], stange: [52, 128, 178], faust: [70, 160, 225], breit: [6, 12, 14], kante: [38, 92, 120] };
  const HAND0 = { typ: 'frei' };
  // Wie tief steckt der Oberschenkel (Hüfte h, Knie k) im Rumpf, in Metern. Das obere Drittel zählt nicht, dort gehört er dazu
  function schenkelTief(S, P, R, h, k) {
    let m = -1; const sp = S.sp, vo = S.vorn, n = vo.length; for (let j = 0; j < 9; j++) { const t = .36 + .64 * j / 8, p = mixV(h, k, t), r = mix(.080, .054, t) * S.mass; for (let i = 1; i < n; i++) { const a = P[sp[i]], b = P[sp[i + 1]], q = sub(p, a), l = sub(b, a), y = dot(q, l) / dot(l, l); if ((y < 0 && i > 1) || (y > 1 && i < n - 1) || y < -.5 || y > 1.3) continue; const x = Math.abs(dot(q, qv(R[sp[i]], X))) / (.17 * S.mass), d = dot(q, qv(R[sp[i]], Z)); if (x >= 1 || d < -.12) continue; const v = mix(vo[i], vo[Math.min(n - 1, i + 1)], klemm(y, 0, 1) * .5) * mix(1, .5, stufe(1, 1.3, y)); m = Math.max(m, (v + r) * Math.sqrt(1 - x * x) - d); } } return m;
  }
  const imBauch = (S, e) => { const o = {}; for (const s of ['L', 'R']) o[s] = schenkelTief(S, e.P, e.R, e.P[S.ix['bein1' + s]], e.P[S.ix['wade1' + s]]); return o; };
  const WEICH = .03; // so viel dürfen sich Bauch und Schenkel eindrücken
  /* Eine Haltung: { b: Becken, r: Brust, k: Kopf (Winkel von der Seite), sn: Neigung zur Seite, dr: Drehung der Brust,
     aL/aR: [Oberarm, außen, Unterarm, außen], bL/bR: [Oberschenkel, außen, Unterschenkel, außen], fL/fR: Fuß (Winkel), hL/hR: Griff, sL/sR: [Schulter hoch, Schulter vor], pos: Ort der Hüfte, g: Drehung der ganzen Person } */
  function loese(S, h) {
    const J = S.J, ix = S.ix, R = new Array(J.length), P = new Array(J.length), I = k => ix[k], von = (k, e) => { const i = I(k), p = e == null ? S.eltern[i] : I(e); P[i] = add(P[p], qv(R[p], sub(J[i], J[p]))); return i; };
    const G = h.g ? qm(qm(qa(Y, h.g[1] || 0), qa(Z, h.g[2] || 0)), qa(X, h.g[0] || 0)) : EIN, W = v => qv(G, v);
    // Rumpf
    const qb = qm(G, qm(qa(X, 90 - h.b), qa(Y, h.bd || 0))), rel = qm(qa(X, h.b - h.r), qm(qa(Z, -(h.sn || 0)), qa(Y, h.dr || 0))), teil = [0, .14, .38, .64, .86, 1];
    const REIHE = ['becken', 'bauch1', 'bauch2', 'brust1', 'brust2', 'brust3']; P[0] = h.pos ? h.pos.slice() : [0, 1, 0]; REIHE.forEach((k, i) => { R[I(k)] = qm(qb, teilDreh(rel, teil[i])); if (i) von(k); }); const qc = R[I('brust3')];
    // Kopf: Blick nach vorn, der Hals verteilt die Drehung
    const kq = qm(G, qm(qa(X, 90 - h.k), qa(Y, h.kd || 0))), kr = qm(qk(qc), kq); [['hals1', .34], ['hals2', .68], ['kopf', 1]].forEach(([k, t]) => { R[I(k)] = qm(qc, teilDreh(kr, t)); von(k); });
    const aus = { R, P, W, kontakt: {} };
    for (const s of ['L', 'R']) {
      const m = S.s[s], v = m.v, a = h['a' + s], gr = h['h' + s] || HAND0, sch = h['s' + s] || [0, 0]; let u = W(ri(a[0], a[1], v)), f = W(ri(a[2], a[3], v));
      // Schultergürtel geht mit, wenn der Arm über Kopf oder nach vorn geht
      const lok = qv(qk(qc), u), heb = stufe(-.35, 1, lok[1]) * 24 + sch[0], vor = klemm(lok[2], -1, 1) * 9 * (1 - Math.abs(lok[1]) * .6) + sch[1], kl = qm(qa(Z, v * heb), qa(Y, -v * vor));
      R[I('schluessel' + s)] = qm(qc, teilDreh(kl, .75)); von('schluessel' + s); R[I('schulter' + s)] = qm(qc, kl); von('schulter' + s); const so = von('oberarm1' + s), Sch = P[so];
      // fester Griff: Hand liegt genau am Ziel, der Ellbogen folgt
      let hq = null, ziel = null; const w0 = gr.w == null ? 1 : gr.w; if (gr.typ !== 'frei') { const g = greif(S, m, gr, f, W); hq = g.q; ziel = g.p; }
      if (ziel) {
        const el0 = add(Sch, mal(u, m.oa)), ha0 = add(el0, mal(f, m.ua)), Zi = w0 < 1 ? mixV(ha0, ziel, w0) : ziel; let d = sub(Zi, Sch), l = len(d); const mx = (m.oa + m.ua) * .9995; aus.kontakt['hand' + s] = Math.max(0, l - mx); if (l > mx) l = mx; const n = norm(d), c = klemm((m.oa * m.oa + l * l - m.ua * m.ua) / (2 * m.oa * l), -1, 1); let pol = gr.e ? W([gr.e[0] * v, gr.e[1], gr.e[2]]) : senkrecht(sub(el0, Sch), n); pol = senkrecht(pol, n); if (len(pol) < .012) pol = senkrecht(W(add(ri(a[0] - 90, 0, v), [v * .5, 0, 0])), n); pol = norm(pol);
        const el = add(Sch, add(mal(n, c * m.oa), mal(pol, Math.sqrt(1 - c * c) * m.oa))), ha = add(Sch, mal(n, l)); u = norm(sub(el, Sch)); f = norm(sub(ha, el));
      }
      // Ellbogen-Achse: aus der Beugung, bei gestrecktem Arm zeigt der Ellbogen nach hinten
      const beu = kreuz(u, f), sb = len(beu), wi = Math.atan2(dot(u, qv(G, Y)), dot(u, qv(G, Z))) / RAD, st = norm(kreuz(add(W(ri(wi - 90, 0, v)), mal(qv(qc, X), v * .55)), u)), ac = norm(add(mal(st, .16 * (1 - stufe(.1, .5, sb))), beu));
      const qo = vonNach(m.o0, m.ha, u, ac), sw = qm(qzu(qv(qc, m.o0), u), qc), dv = drall(qm(qo, qk(sw)), u); R[so] = qm(teilDreh(dv, .45), sw); R[I('oberarm2' + s)] = qm(teilDreh(dv, .92), sw); von('oberarm2' + s); P[I('oberarm2' + s)] = add(Sch, mal(u, len(sub(J[I('oberarm2' + s)], J[so]))));
      const ue = I('unterarm1' + s); P[ue] = add(Sch, mal(u, m.oa)); const qu = vonNach(m.u0, m.ha, f, ac); if (!hq || w0 < 1) { const fr = qm(qa(f, -v * (h['d' + s] || 0)), qu); hq = hq ? qmix(fr, hq, w0) : fr; }
      const hd = drall(qm(hq, qk(qu)), f); R[ue] = qm(teilDreh(hd, .18), qu); R[I('unterarm2' + s)] = qm(teilDreh(hd, .68), qu); P[I('unterarm2' + s)] = add(P[ue], mal(f, len(sub(J[I('unterarm2' + s)], J[ue])))); const hi = I('hand' + s); R[hi] = hq; P[hi] = add(P[ue], mal(f, m.ua));
      // Finger: Winkel zur Handfläche, je Glied weiter gebeugt
      const fi = FINGER[gr.f || (gr.typ === 'frei' ? 'locker' : gr.typ === 'boden' ? 'flach' : 'stange')], fa = h['f_' + s] || fi; ['zeige', 'mittel', 'ring', 'klein'].forEach((n, j) => { for (let k = 1; k < 4; k++) { const i = I(n + k + s), e = k < 3 ? J[I(n + (k + 1) + s)] : null, r0 = k < 3 ? norm(sub(e, J[i])) : norm(sub(J[i], J[I(n + '2' + s)])), b0 = Math.atan2(dot(r0, m.n), dot(r0, m.a)) / RAD, z = (Array.isArray(fa) ? fa : fi)[k - 1] + (gr.typ === 'frei' ? j * 3 : 0); P[i] = add(P[S.eltern[i]], qv(R[S.eltern[i]], sub(J[i], J[S.eltern[i]]))); R[i] = qm(hq, qa(m.q, (b0 - z) * -Math.sign(dot(kreuz(m.a, m.q), m.n)) * -1)); } });
      const dz = (gr.f || gr.typ) === 'boden' || gr.f === 'flach' ? 0 : gr.typ === 'frei' ? .35 : 1; for (let k = 1; k < 4; k++) { const i = I('daumen' + k + s); P[i] = add(P[S.eltern[i]], qv(R[S.eltern[i]], sub(J[i], J[S.eltern[i]]))); const z1 = qa(m.a, dz ? v * 38 * dz : -m.daum), z2 = qa(m.q, 0), z3 = qa(norm(kreuz(m.n, sub(J[I('daumen3' + s)], J[I('daumen1' + s)]))), 0); R[i] = qm(hq, qm(z1, k > 1 ? qa(m.n, v * -(k - 1) * 20 * dz) : z3)); void z2; }

      // Bein
      const b = h['b' + s], fz = h['f' + s]; let t = W(ri(b[0], b[1], v)), w = W(ri(b[2], b[3], v)); const Hf = von('bein1' + s), Hu = P[Hf], fu = fussLage(S, m, fz, w, W, v); let zf = fu.p;
      if (zf) {
        const kn0 = add(Hu, mal(t, m.os)), an0 = add(kn0, mal(w, m.us)), wf = fz.w == null ? 1 : fz.w; if (wf < 1) zf = mixV(an0, zf, wf); let d = sub(zf, Hu), l = len(d); const mx = (m.os + m.us) * .9995; aus.kontakt['fuss' + s] = Math.max(0, l - mx); if (l > mx) l = mx; const n = norm(d), c = klemm((m.os * m.os + l * l - m.us * m.us) / (2 * m.os * l), -1, 1); let pol = fz.e ? W([fz.e[0] * v, fz.e[1], fz.e[2]]) : senkrecht(sub(kn0, Hu), n); pol = senkrecht(pol, n); if (len(pol) < .015) pol = senkrecht(qv(qb, Z), n); pol = norm(pol);
        const kn = add(Hu, add(mal(n, c * m.os), mal(pol, Math.sqrt(1 - c * c) * m.os))), an = add(Hu, mal(n, l)); t = norm(sub(kn, Hu)); w = norm(sub(an, kn));
      }
      // Der Oberschenkel bleibt vor dem Bauch: Ein freies Bein öffnet sich in der Hüfte, bei festem Fuß geht das Knie etwas nach außen
      { const tf = u => schenkelTief(S, P, R, Hu, add(Hu, mal(u, m.os))), wf = zf ? (fz.w == null ? 1 : fz.w) : 0; if (tf(t) > WEICH) {
        const such = (dreh, G) => { let a = 0, b = 2; while (b < G && tf(dreh(b)) > WEICH) { a = b; b += 2; } for (let i = 0; i < 6; i++) { const c = (a + b) / 2; if (tf(dreh(c)) > WEICH) a = c; else b = c; } return b; }, quer = qv(qb, X), ob = qv(qb, Y);
        if (wf < 1) { const wo = dot(qv(qa(quer, 5), t), ob) < dot(t, ob) ? 1 : -1, d = u => norm(qv(qa(quer, u * wo), t)); const g = such(d, 60) * (1 - wf), ger = 1 - stufe(.25, .6, len(kreuz(t, w))); t = d(g); w = norm(qv(qa(quer, g * ger * wo), w)); }
        if (wf > 0 && tf(t) > WEICH) { const an = add(add(Hu, mal(t, m.os)), mal(w, m.us)), n = norm(sub(an, Hu)), wo = (dot(qv(qa(n, 5), t), quer) - dot(t, quer)) * v > 0 ? 1 : -1, d = u => norm(qv(qa(n, u * wo), t)); t = d(such(d, 16) * wf); w = norm(sub(an, add(Hu, mal(t, m.os)))); } } }
      // Ein freier Fuß taucht nie in den Boden: Er wird so weit gehoben, dass Zehen und Ferse darüber bleiben, das Knie beugt sich mit
      const los = zf ? 1 - (fz.w == null ? 1 : fz.w) : 1;
      if (los > 0 && !h.tief) {
        const k1 = kreuz(t, w), l1 = norm(senkrecht(qv(qa(t, -v * (h['x' + s] || 0)), qv(qb, X)), t)), a1 = norm(add(mal(l1, .2 * (1 - stufe(.1, .5, len(k1)))), k1)), qf0 = fussLage(S, m, zf ? { a: fz.los } : fz, w, W, v, a1).q, q1 = zf ? qmix(qf0, fussLage(S, m, fz, w, W, v, a1).q, 1 - los) : qf0, an = add(Hu, add(mal(t, m.os), mal(w, m.us))), ze = add(an, qv(q1, sub(J[I('zehen' + s)], J[I('fuss' + s)]))), fe = add(an, qv(q1, [0, -J[I('fuss' + s)][1], -.045]));
        const fehlt = Math.max(.012 - ze[1], .002 - fe[1]) + .012, heb = Math.min(1, los * 5) * (fehlt <= 0 ? 0 : fehlt < .024 ? fehlt * fehlt / .048 : fehlt - .012);
        if (heb > 0) { const d = sub(add(an, [0, heb, 0]), Hu), l = Math.min(len(d), (m.os + m.us) * .9995), n = norm(d), c = klemm((m.os * m.os + l * l - m.us * m.us) / (2 * m.os * l), -1, 1); let pol = senkrecht(mal(t, m.os), n); if (len(pol) < .015) pol = senkrecht(qv(qb, Z), n); pol = norm(pol); const kn = add(Hu, add(mal(n, c * m.os), mal(pol, Math.sqrt(1 - c * c) * m.os))); t = norm(sub(kn, Hu)); w = norm(sub(add(Hu, mal(n, l)), kn)); }
      }
      const kb = kreuz(t, w), lat = norm(senkrecht(qv(qa(t, -v * (h['x' + s] || 0)), qv(qb, X)), t)), ka = norm(add(mal(lat, .2 * (1 - stufe(.1, .5, len(kb)))), kb)), h0 = norm(senkrecht(X, m.t0)), h1 = norm(senkrecht(X, m.w0)), qt = vonNach(m.t0, h0, t, ka), ts = qm(qzu(qv(qb, m.t0), t), qb), td = drall(qm(qt, qk(ts)), t);
      R[Hf] = qm(teilDreh(td, .5), ts); R[I('bein2' + s)] = qm(teilDreh(td, .95), ts); von('bein2' + s); P[I('bein2' + s)] = add(Hu, qv(R[Hf], sub(J[I('bein2' + s)], J[Hf]))); const kni = I('wade1' + s); P[kni] = add(Hu, mal(t, m.os)); const qw = vonNach(m.w0, h1, w, ka); R[kni] = qw;
      const wfr = fz && fz.typ && fz.w != null ? fz.w : 1, fq0 = fussLage(S, m, fz, w, W, v, ka).q, fq = wfr < 1 ? qmix(fussLage(S, m, { a: fz.los }, w, W, v, ka).q, fq0, wfr) : fq0, fd = drall(qm(fq, qk(qw)), w); R[I('wade2' + s)] = qm(teilDreh(fd, .4), qw); P[I('wade2' + s)] = add(P[kni], qv(qw, sub(J[I('wade2' + s)], J[kni]))); const fi_ = I('fuss' + s); P[fi_] = add(P[kni], mal(w, m.us)); R[fi_] = fq; von('zehen' + s); const zi = I('zehen' + s); R[zi] = fz && fz.typ === 'ballen' ? (wfr < 1 ? qmix(fq, fu.zeh, wfr) : fu.zeh) : qm(fq, qa(X, -(fz && fz.zeh || 0)));
    }
    // Der Zopf hängt nach unten, bleibt aber hinter Kopf und Nacken
    if (ix.zopf1 != null) { const kq = R[I('kopf')], r0 = norm(sub(J[ix.zopf2], J[ix.zopf1])); let p = R[I('kopf')]; for (const [k, hint] of [['zopf1', .16], ['zopf2', .05]]) { const u = qv(qk(kq), [0, -1, 0]), d = norm([u[0] * .8, u[1] - .22, Math.min(u[2], -hint)]); const i = I(k); P[i] = add(P[S.eltern[i]], qv(p, sub(J[i], J[S.eltern[i]])));
        // Im Liegen legt er sich auf den Boden, statt hindurchzuhängen: nach oben vom Kopf weg
        let D = qv(kq, d); const lz = len(sub(J[ix.zopf2], J[ix.zopf1])) * 1.25, tief = (.03 - P[i][1]) / lz; if (D[1] < tief) { const y = Math.min(tief, .8), o = qv(kq, Y); let q = [D[0] + o[0] * .9, 0, D[2] + o[2] * .9]; if (len(q) < .05) q = [0, 0, -1]; q = mal(norm(q), Math.sqrt(1 - y * y)); D = [q[0], y, q[2]]; } R[i] = p = qm(qzu(qv(kq, r0), D), kq); } }
    return aus;
  }
  /* Schwerpunkt des Körpers aus den Anteilen der Körperteile (Winter, Biomechanics and Motor Control of Human Movement) */
  function schwer(S, e) {
    const g = k => e.P[S.ix[k]], m = (a, b, t) => mixV(a, b, t), T = [[m(g('becken'), mixV(g('oberarm1L'), g('oberarm1R'), .5), .5), .497], [add(g('kopf'), qv(e.R[S.ix.kopf], [0, .06, .01])), .081]]; for (const s of ['L', 'R']) T.push([m(g('oberarm1' + s), g('unterarm1' + s), .44), .028], [m(g('unterarm1' + s), g('hand' + s), .43), .016], [m(g('hand' + s), g('mittel2' + s), .5), .006], [m(g('bein1' + s), g('wade1' + s), .43), .1], [m(g('wade1' + s), g('fuss' + s), .43), .0465], [m(g('fuss' + s), g('zehen' + s), .6), .0145]);
    const o = [0, 0, 0]; let w = 0; for (const [p, k] of T) { w += k; for (let c = 0; c < 3; c++) o[c] += p[c] * k; } return mal(o, 1 / w);
  }
  /* Haltung einpassen: passe = [[was, ziel, wert]]. was dreht 'alles', 'arme', 'rumpf', 'beine', 'unterarme' oder 'becken'. ziel: 'arm' = Armstreckung (1 = ganz gestreckt), 'lot' = Schwerpunkt so viel vor der Stütze,
     'schulter' oder 'huefte' = Höhe über dem Boden, 'knie' = Oberschenkel reicht genau bis zur Stelle am Oberarm */
  const DREH = { alles: ['b', 'r', 'k', 'aL', 'aR', 'bL', 'bR'], rumpf: ['b', 'r', 'k'], arme: ['aL', 'aR'], beine: ['bL', 'bR'], becken: ['b'], oberkoerper: ['r', 'k'] };
  function gedreht(o, was, d) { const n = Object.assign({}, o); if (was === 'unterarme' || was === 'oberarme' || was === 'schenkel') { const i = was === 'unterarme' ? 2 : 0; for (const s of ['L', 'R']) { const k = (was === 'schenkel' ? 'b' : 'a') + s; n[k] = o[k].slice(); n[k][i] += d; } return n; } for (const k of DREH[was]) n[k] = Array.isArray(o[k]) ? [o[k][0] + d, o[k][1], o[k][2] + d, o[k][3]] : o[k] + d; return n; }
  function knieZiel(S, e, s, t) { const m = S.s[s], so = e.P[S.ix['oberarm1' + s]], el = e.P[S.ix['unterarm1' + s]], u = norm(sub(el, so)), q = norm(senkrecht([m.v * .85, .1, -.62], u)); return add(mixV(so, el, t), mal(q, .083 * S.mass)); }
  function miss(S, o, ziel, wert) {
    const e = loese(S, o), I = k => S.ix[k]; if (ziel === 'arm') { let x = 0, n = 0; for (const s of ['L', 'R']) if (o['h' + s].typ !== 'frei') { const m = S.s[s], g = greif(S, m, o['h' + s], null, e.W).p; x += len(sub(g, e.P[I('oberarm1' + s)])) / (m.oa + m.ua); n++; } return x / n - wert; }
    if (ziel === 'lot') { const c = schwer(S, e); let z = 0, n = 0, h = 0; for (const s of ['L', 'R']) if (o['h' + s].typ !== 'frei') { z += o['h' + s].p[2]; n++; h = 1; } if (!h) for (const s of ['L', 'R']) if (o['f' + s] && o['f' + s].typ) { z += o['f' + s].p[2]; n++; } return c[2] - z / n - wert * S.mass; }
    if (ziel === 'schulter') return (e.P[I('oberarm1L')][1] + e.P[I('oberarm1R')][1]) / 2 - wert * S.mass; if (ziel === 'huefte') return e.P[0][1] - wert * S.mass; if (ziel === 'knie') return len(sub(knieZiel(S, e, 'L', wert), e.P[I('bein1L')])) - S.s.L.os; return 0;
  }
  function einpassen(S, o, L, ort) {
    for (let runde = 0; runde < (L.length > 1 ? 8 : 1); runde++) {
      let rest = 0; for (const [was, ziel, wert, weit] of L) {
        const W = weit || 70, f = d => miss(S, ort(gedreht(o, was, d)), ziel, wert); let d = 0, y = f(0); rest = Math.max(rest, Math.abs(y)); if (Math.abs(y) < 2e-4) continue;
        let d1 = 1.5, y1 = f(d1); for (let i = 0; i < 9 && Math.abs(y1) > 5e-5; i++) { const k = Math.abs(y1 - y) < 1e-9 ? 0 : (y1 - y) / (d1 - d), n = klemm(k ? d1 - y1 / k : d1 + 3, d1 - 14, d1 + 14); d = d1; y = y1; d1 = n; y1 = f(d1); }
        if (Math.abs(y1) > 2e-4 || Math.abs(d1) > W) { d1 = 0; y1 = f(0); for (let k = 2; k <= W; k += 2) for (const v of [k, -k]) { const z = f(v); if (Math.abs(z) < Math.abs(y1)) { y1 = z; d1 = v; } } let h = 1; while (h > .02) { let gut = 0; for (const v of [d1 - h, d1 + h]) { const z = f(v); if (Math.abs(z) < Math.abs(y1)) { y1 = z; d1 = v; gut = 1; } } if (!gut) h /= 2; } }
        o = ort(gedreht(o, was, d1));
      }
      if (rest < 3e-4) break;
    }
    return o;
  }
  /* Hände. typ: 'boden' (flach, p = Mitte der Handfläche), 'stange' (Stange quer, p = Griffpunkt), 'barren' (Stange nach vorn), 'pfosten' (senkrecht), 'kante' (Kante hinter dem Körper).
     a = Winkel der Hand um die Stange (90 = hängt darunter, 0 = liegt oben drauf), d = Finger nach außen drehen, um = Untergriff */
  function greif(S, m, g, f, W) {
    const v = m.v; let a, q, n, L; const p = W([g.p[0] * v, g.p[1], g.p[2]]);
    if (g.typ === 'boden') { const d = (g.d == null ? 12 : g.d) * RAD, neig = (g.a || 0); a = [Math.sin(d) * v, 0, Math.cos(d)]; n = [0, -1, 0]; if (g.vz) a = mal(a, g.vz); if (neig) { const r = qa(norm(kreuz(a, n)), -neig); a = qv(r, a); n = qv(r, n); } q = kreuz(n, a); L = .055; }
    else if (g.typ === 'barren') { const w = (g.a == null ? 0 : g.a) * RAD; a = [Math.cos(w) * v, Math.sin(w), 0]; n = [Math.sin(w) * v, -Math.cos(w), 0]; q = [0, 0, 1]; L = mix(.045, .07, Math.max(0, Math.sin(w))); }
    else if (g.typ === 'pfosten') { const w = (g.a || 0) * RAD, o = g.um ? -1 : 1; q = [0, o, 0]; a = [Math.sin(w) * v, 0, Math.cos(w)]; n = kreuz(q, a); if (v < 0) n = mal(n, -1); L = .07; }
    else { const w = (g.a == null ? 90 : g.a) * RAD, u = g.um ? -1 : 1; a = [0, Math.sin(w), Math.cos(w) * u]; n = [0, -Math.cos(w), Math.sin(w) * u]; q = [-v * u, 0, 0]; L = mix(.045, .078, Math.max(0, Math.sin(w))); }
    a = W(a); n = W(n); q = W(q); // rechte und linke Hand sind Spiegelbilder: Reihenfolge der Achsen muss zur Ruhehaltung passen
    const s0 = dot(kreuz(m.a, m.q), m.n) > 0 ? 1 : -1, s1 = dot(kreuz(a, q), n) > 0 ? 1 : -1; if (s0 !== s1) q = mal(q, -1); const qh = vonNach(m.a, m.q, a, q), r = g.typ === 'boden' ? 0 : g.r == null ? .016 : g.r, tief = m.dicke + r;
    return { q: qh, p: sub(p, add(mal(a, g.typ === 'boden' ? m.handL * .62 : L), mal(n, tief))) };
  }
  /* Füße. Zahl oder { a: Winkel der Fußspitze } = frei; { typ: 'flach', p: [x, y, z], d: außen } steht; { typ: 'ballen', p, a: Winkel } steht auf dem Ballen */
  function fussLage(S, m, z, w, W, v, ka) {
    const o = typeof z === 'object' && z ? z : { a: z }, d = o.d == null ? (o.typ ? 9 : 0) : o.d; if (o.typ === 'flach') return { q: qm(W2(W), qm(qa(Y, v * d), qa(X, o.a || 0))), p: add(W([o.p[0] * v, o.p[1], o.p[2]]), [0, S.J[S.ix['fuss' + (v > 0 ? 'L' : 'R')]][1], 0]) };
    if (o.typ === 'ballen') { const q = qm(W2(W), qm(qa(Y, v * d), qa(X, -(o.a || 0) < -360 ? 0 : -(((o.a || 0) + 540) % 360 - 180)))), b = W([o.p[0] * v, o.p[1], o.p[2]]), k = S.J[S.ix['zehen' + (v > 0 ? 'L' : 'R')]][1]; return { q, p: sub(add(b, [0, k, 0]), qv(q, m.ballen)), zeh: qm(W2(W), qm(qa(Y, v * d), qa(X, -(o.zeh || 0)))) }; }
    // frei: a = 'p' gestreckt, 'h' angezogen oder fester Winkel; gerechnet zum Unterschenkel
    const q0 = ka ? vonNach(m.w0, norm(senkrecht(X, m.w0)), w, ka) : EIN; const ex = o.a === 'p' || o.a == null ? 48 : o.a === 'h' ? -8 : o.a === 'l' ? 22 : null; if (ex != null) return { q: qm(q0, qa(X, ex)) };
    return { q: qm(W2(W), qa(X, -(((o.a + 540) % 360) - 180))) };
  }
  const W2 = W => { const a = W(X), b = W(Y), c = W(Z); return qf(a, b, c); };

  /* ---------- Haltungen der Übung: Grundwerte, Spiegeln, Verankern ---------- */
  const GRUND = { b: 90, r: 90, k: 90, sn: 0, dr: 0, bd: 0, kd: 0, a: [272, 8, 278, 6], bn: [270, 4, 270, 4], f: 0, s: [0, 0], x: 0, d: 0 };
  function voll(S, H, p) { // eine Haltung vollständig machen; p darf auf einer anderen aufbauen (von)
    let q = Object.assign({}, p); while (q.von) { const o = H[q.von]; q = Object.assign({}, o, q, { von: o.von }); } const w = (k, i) => q[k + i] !== undefined ? q[k + i] : q[k] !== undefined ? q[k] : GRUND[k === 'b_' ? 'bn' : k], o = { b: q.b == null ? (q.r == null ? 90 : q.r) : q.b, r: q.r == null ? 90 : q.r, sn: q.sn || 0, dr: q.dr || 0, bd: q.bd || 0, kd: q.kd || 0, g: q.g || null }; o.k = q.k == null ? o.r : q.k;
    for (const s of ['L', 'R']) { const a = w('a', s), b = q['bein' + s] || q.bein || GRUND.bn; o['a' + s] = a.length === 2 ? [a[0], GRUND.a[1], a[1], GRUND.a[3]] : a.slice(); o['b' + s] = b.length === 2 ? [b[0], GRUND.bn[1], b[1], GRUND.bn[3]] : b.slice(); o['f' + s] = q['fuss' + s] !== undefined ? q['fuss' + s] : q.fuss !== undefined ? q.fuss : 'p'; o['h' + s] = q['hand' + s] || q.hand || HAND0; o['s' + s] = w('s', s); o['x' + s] = w('x', s); o['d' + s] = w('d', s); }
    // Punkte gelten für den Mann, für andere Größen rechnen sie sich mit. Höhen von Geräten bleiben
    for (const k of ['hL', 'hR', 'fL', 'fR']) if (o[k] && o[k].p) o[k] = Object.assign({}, o[k], { p: [o[k].p[0] * S.mass, o[k].p[1], o[k].p[2] * S.mass] }, k[0] === 'f' ? { bal: S.s[k[1]].ballen, bx: S.s[k[1]].ballen[0] * S.s[k[1]].v } : {}); const an = q.anker || (o.hL.typ !== 'frei' || o.hR.typ !== 'frei' ? 'H' : 'F');
    const ort = o => { if (q.pos) return Object.assign(o, { pos: mal(q.pos, S.mass) }); // Ort der Hüfte aus dem festen Punkt rechnen
      const z = Object.assign({}, o, { pos: [0, 0, 0], tief: 1 }); for (const s of ['L', 'R']) { z['h' + s] = HAND0; if (typeof o['f' + s] === 'object') z['f' + s] = Object.assign({}, o['f' + s], { p: null, typ: null }); } const e = loese(S, z), I = k => S.ix[k], W = e.W; let soll = [], ist = [];
      for (const s of ['L', 'R']) { const m = S.s[s]; if (an[0] === 'H' && (!an[1] || an[1] === s) && o['h' + s].typ !== 'frei') { soll.push(greif(S, m, o['h' + s], null, W).p); ist.push(e.P[I('hand' + s)]); } if (an[0] === 'F' && (!an[1] || an[1] === s) && o['f' + s] && o['f' + s].typ) { soll.push(fussLage(S, m, o['f' + s], [0, -1, 0], W, m.v).p); ist.push(e.P[I('fuss' + s)]); } }
      const or = q.ort && [q.ort[0] * S.mass, q.ort[1], q.ort[2] * S.mass]; if (an === 'B') { soll = [W(or || [0, .11, 0])]; ist = [[0, 0, 0]]; } if (an === 'S') { soll = [W(or || [0, .1, 0])]; ist = [mal(add(e.P[I('oberarm1L')], e.P[I('oberarm1R')]), .5)]; }
      if (!soll.length) { soll = [[0, S.J[0][1], 0]]; ist = [[0, 0, 0]]; } const n = soll.length, d = [0, 0, 0]; soll.forEach((p, i) => { for (let c = 0; c < 3; c++) d[c] += (p[c] - ist[i][c]) / n; }); if (q.vers) for (let c = 0; c < 3; c++) d[c] += q.vers[c] * S.mass; return Object.assign(o, { pos: d }); };
    Object.assign(o, ort(o)); if (q.passe) Object.assign(o, einpassen(S, o, q.passe, ort));
    if (q.knieArm) { const e = loese(S, o); for (const s of ['L', 'R']) { const d = norm(sub(knieZiel(S, e, s, q.knieArm), e.P[S.ix['bein1' + s]])), v = S.s[s].v, k = o['b' + s].slice(); k[0] = Math.atan2(d[1], d[2]) / RAD; k[1] = Math.asin(klemm(d[0] * v, -1, 1)) / RAD; o['b' + s] = k; } }
    return o;
  }
  const kurz = (a, b, t) => a + (((b - a + 540) % 360) - 180) * t; // Winkel auf kurzem Weg
  function zwischen(A, B, t, roh) {
    const w = roh ? mix : kurz, o = { b: w(A.b, B.b, t), r: w(A.r, B.r, t), k: w(A.k, B.k, t) }; if (!roh) { o.r = o.b + mix(kurzD(A.b, A.r), kurzD(B.b, B.r), t); o.k = o.r + mix(kurzD(A.r, A.k), kurzD(B.r, B.k), t); } for (const k of ['sn', 'dr', 'bd', 'kd']) o[k] = mix(A[k], B[k], t); o.g = A.g || B.g ? mixV(A.g || [0, 0, 0], B.g || [0, 0, 0], t) : null; o.pos = mixV(A.pos, B.pos, t);
    for (const s of ['L', 'R']) {
      for (const k of ['a', 'b']) { const a = A[k + s], b = B[k + s]; o[k + s] = [w(a[0], b[0], t), mix(a[1], b[1], t), w(a[2], b[2], t), mix(a[3], b[3], t)]; } o['s' + s] = mixV(A['s' + s], B['s' + s], t); o['x' + s] = mix(A['x' + s], B['x' + s], t); o['d' + s] = mix(A['d' + s], B['d' + s], t); o['h' + s] = mixG(A['h' + s], B['h' + s], t, 'frei'); o['f' + s] = mixF(A['f' + s], B['f' + s], t);
    }
    return o;
  }
  const kurzD = (a, b) => ((b - a + 540) % 360) - 180;
  // Halt gibt es ganz oder teilweise: w = 1 fest, 0 frei. Beim Lösen und Greifen gleitet w, nichts springt
  const halt = z => z.typ && z.typ !== 'frei' ? (z.w == null ? 1 : z.w) : 0, haltMix = (a, b, t) => a + (b - a) * (b > a ? stufe(.12, 1, t) : stufe(0, .88, t));
  function mixG(a, b, t) {
    const wa = halt(a), wb = halt(b); if (!wa && !wb) return t < .5 ? a : b; const w = haltMix(wa, wb, t); let g; if (a.typ === b.typ) { g = Object.assign({}, b); g.p = mixV(a.p, b.p, t); const st = z => z.a == null ? (z.typ === 'stange' ? 90 : 0) : z.a; g.a = mix(st(a), st(b), t); if (a.d != null || b.d != null) g.d = mix(a.d == null ? 12 : a.d, b.d == null ? 12 : b.d, t); g.e = a.e && b.e ? mixV(a.e, b.e, t) : t < .5 ? a.e : b.e; g.f = t < .5 ? a.f : b.f; if (b.hub && len(sub(a.p, b.p)) > .001) g.p[1] += Math.sin(t * PI) * b.hub; g.w = w; }
    else if (wa && wb) { const k = t < .5 ? a : b; g = Object.assign({}, k, { w: t < .5 ? wa * (1 - stufe(0, .5, t)) : wb * stufe(.5, 1, t) }); } else g = Object.assign({}, wa ? a : b, { w }); if (g.w < .7) g.f = 'locker'; return g;
  }
  const alsBallen = z => { if (z.typ !== 'flach') return z; const d = (z.d == null ? 9 : z.d) * RAD, b = z.bal || [0, 0, .12]; return Object.assign({}, z, { typ: 'ballen', a: 0, p: [z.p[0] + Math.abs(b[0]) * Math.cos(d) * 0 + Math.sin(d) * b[2] + (z.bx || 0) * Math.cos(d), z.p[1], z.p[2] + Math.cos(d) * b[2] - (z.bx || 0) * Math.sin(d)] }); };
  function mixF(a, b, t) {
    const o = z => typeof z === 'object' && z ? z : { a: z }; let A = o(a), B = o(b); const wa = halt(A), wb = halt(B); if (!wa && !wb) return t < .5 ? A : B; const w = haltMix(wa, wb, t);
    if (A.typ && B.typ) { if (A.typ !== B.typ) { A = alsBallen(A); B = alsBallen(B); } const q = Object.assign({}, B, { p: mixV(A.p, B.p, t), a: mix(A.a || 0, B.a || 0, t), d: mix(A.d == null ? 9 : A.d, B.d == null ? 9 : B.d, t), zeh: mix(A.zeh || 0, B.zeh || 0, t), w }); if (B.hub && len(sub(A.p, B.p)) > .001) q.p[1] += Math.sin(t * PI) * B.hub; return q; }
    return Object.assign({}, wa ? A : B, { w, los: wa ? B.a : A.a });
  }

  /* ---------- Zeichnen ---------- */
  /* Haut biegt sich um optimierte Drehmitten (Le und Hodgins 2016): Schultern, Hüften und Knie werden beim Beugen weder dick noch eingedrückt */
  const VS = `#version 300 es
layout(location=0) in vec3 p; layout(location=1) in vec3 n; layout(location=2) in vec4 f; layout(location=3) in uvec4 b; layout(location=4) in vec4 w; layout(location=5) in vec3 m; layout(location=6) in vec2 u;
uniform vec4 K[136]; uniform mat4 V, L; uniform float tief, frau; out vec3 oN, oP, oR; out vec2 oU; out float oA; out vec4 oL, oQ; flat out int oM;
vec3 dr(vec4 q, vec3 v){ return v+2.*cross(q.xyz,cross(q.xyz,v)+q.w*v); }
void main(){ vec4 r=vec4(0.), r0=K[b.x*2u]; vec3 c=vec3(0.); for(int i=0;i<4;i++){ vec4 q=K[b[i]*2u]; r+=q*(dot(q,r0)<0.?-w[i]:w[i]); c+=(dr(q,m)+K[b[i]*2u+1u].xyz)*w[i]; } r=normalize(r);
 vec3 P=dr(r,p-m)+c; oN=dr(r,n); oP=P; oR=p; oQ=r; oU=u; oA=frau>.5?f.y:f.x; oM=int(f.w*255.+.5); oL=L*vec4(P+normalize(oN)*.006,1.); gl_Position=tief>.5?L*vec4(P,1.):V*vec4(P,1.); }`;
  const FT_ = `#version 300 es
precision mediump float; in vec2 oU; flat in int oM; uniform sampler2D H; void main(){ if(oM>=8&&oM<=14&&oM!=10&&texture(H,oU).a<.5) discard; }`;
  /* Karte der arbeitenden Muskeln: aus der Nummer je Bildpunkt wird die Stärke, weich am Rand. rot = Stärke, grün = Grenze zum Nachbarn */
  const VK = `#version 300 es
void main(){ vec2 p=vec2(gl_VertexID==1?3.:-1.,gl_VertexID==2?3.:-1.); gl_Position=vec4(p,0.,1.); }`;
  const FK = `#version 300 es
precision highp float; precision highp usampler2D; uniform usampler2D N; uniform float A[80]; out vec4 c;
void main(){ ivec2 p=ivec2(gl_FragCoord.xy), g=textureSize(N,0)-1; uint m=texelFetch(N,p,0).r; float s=0., w=0., e=0.; for(int y=-2;y<=2;y++) for(int x=-2;x<=2;x++){ uint i=texelFetch(N,clamp(p+ivec2(x,y),ivec2(0),g),0).r; float k=exp(-float(x*x+y*y)*.35); s+=A[i]*k; w+=k; if(i!=m) e+=k; } c=vec4(s/w,e/w,0.,1.); }`;
  const FS = `#version 300 es
precision highp float; precision highp sampler2DShadow; in vec3 oN, oP, oR; in vec2 oU; in float oA; in vec4 oL, oQ; flat in int oM; uniform sampler2DShadow S; uniform sampler2D T, H, G, Q; uniform vec4 F[24]; uniform vec3 au, li; uniform float hell, muA, soft; out vec4 c;
float ha(vec2 p){ return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453); } float ra(vec2 p){ vec2 i=floor(p), f=fract(p); f=f*f*(3.-2.*f); return mix(mix(ha(i),ha(i+vec2(1.,0.)),f.x),mix(ha(i+vec2(0.,1.)),ha(i+vec2(1.,1.)),f.x),f.y); }
float schatten(){ vec3 q=oL.xyz/oL.w*.5+.5; if(q.x<0.||q.y<0.||q.x>1.||q.y>1.||q.z>1.) return 1.; float s=0., z=q.z-.0012, a=fract(sin(dot(gl_FragCoord.xy,vec2(12.9898,78.233)))*43758.5)*6.283; mat2 R=mat2(cos(a),sin(a),-sin(a),cos(a)); for(int i=0;i<8;i++){ float r=sqrt((float(i)+.5)/8.)*.0034, w=float(i)*2.399; s+=texture(S,vec3(q.xy+R*vec2(cos(w),sin(w))*r,z)); } return s/8.; }
vec3 dr(vec4 q, vec3 v){ return v+2.*cross(q.xyz,cross(q.xyz,v)+q.w*v); }
vec3 beule(vec3 n, float h, float k){ vec3 x=dFdx(oP), y=dFdy(oP), a=cross(y,n), b=cross(n,x); float d=dot(x,a); vec3 g=sign(d)*(dFdx(h)*a+dFdy(h)*b)*k; return normalize(abs(d)*n-clamp(g,-abs(d)*.9,abs(d)*.9)); }
float ggx(float nh, float nv, float nl, float ro){ float a=ro*ro, a2=a*a, d=nh*nh*(a2-1.)+1., k=a*.5; return a2/(3.1416*d*d)*.25/max((nl*(1.-k)+k)*(nv*(1.-k)+k),.02); }
void main(){ vec3 n=normalize(oN), v=normalize(au-oP); bool hinten=!gl_FrontFacing; if(hinten&&oM==0) discard; if(hinten) n=-n; vec3 g=F[oM].rgb; float ro=F[oM].a, al=1., mus=0., fas=.5, ao=oA; bool haut=oM==0, stoff=(oM>=1&&oM<=4)||oM==7||oM>=21, haar=oM==8||oM==9, kopf=oM>=8&&oM<=14;
 if(oM<=4){ vec4 k=texture(Q,oU); mus=smoothstep(.02,.85,k.r)*muA; fas=texture(G,oU).r; if(haut){ vec3 t=texture(T,oU).rgb; g*=pow(t,vec3(2.2)); float po=ra(oR.xy*420.+oR.z*300.); ro*=mix(.88,1.12,po); g*=mix(.96,1.03,ra(oR.xy*26.+oR.z*19.)); mus*=mix(1.,.72,smoothstep(.15,.5,k.g)); if(mus>.01) n=beule(n,fas*.0022*mus,1.); } else mus*=.5; }
 if(stoff){ float we=sin(oR.x*2400.)*sin(oR.y*2400.+oR.z*900.); g*=1.+we*.045; n=beule(n,(ra(vec2(oR.x*16.+oR.y*9.,oR.y*26.-oR.z*12.))+.5*ra(vec2(oR.x*40.-oR.z*30.,oR.y*34.)))*.0030,1.); }
 if(kopf){ vec4 t=texture(H,oU); g=pow(t.rgb,vec3(2.2)); al=t.a; if(oM==10){ if(al<.5) discard; al=1.; float e=max(g.r-g.g*1.7,0.); g=vec3(g.r-e*.62,g.g+e*.20,g.b+e*.07); } else { if(soft<.5){ if(al<(oM>=13?.8:.5)) discard; al=1.; } else { if(al>=(oM>=13?.8:.5)||al<.03) discard; al=oM>=13?al*.8:smoothstep(.02,.5,al); } } if(haar){ g*=F[oM].rgb; if(hinten) g*=.55; } if(oM==11||oM==12) g=g*vec3(1.1,.8,.62)+vec3(.022,.012,.007); }
 if(hinten&&!kopf) g*=.4;
 float sh=schatten(), nl=dot(n,li), nv=max(dot(n,v),.02); vec3 h=normalize(li+v); float nh=max(dot(n,h),0.), vh=max(dot(h,v),0.), fr=pow(1.-vh,5.);
 vec3 li2=normalize(vec3(-li.x*1.1,.30,-li.z*1.0)), h2=normalize(li2+v), dif, glanz=vec3(0.);
 // Haut lässt Licht durch: Rot läuft weiter in den Schatten hinein als Blau
 if(haut){ vec3 we=vec3(.34,.15,.10); dif=clamp((vec3(nl)+we)/(1.+we),0.,1.); dif=dif*dif*(3.-2.*dif)*.35+dif*.65; vec3 s3=mix(vec3(0.),vec3(1.),pow(vec3(sh),vec3(.62,.95,1.05))); dif*=mix(vec3(.10,.03,.02),vec3(1.),s3)*smoothstep(-.35,.05,nl); glanz=vec3((.028+.97*fr)*(ggx(nh,nv,max(nl,0.),ro)*.62+ggx(nh,nv,max(nl,0.),ro*.72)*.14)*max(nl,0.)*sh); }
 else { dif=vec3(max(nl,0.)*sh); if(stoff) dif=vec3(max(nl*.85+.15*nl*nl,0.)*sh); glanz=vec3((.04+.96*fr)*ggx(nh,nv,max(nl,0.),ro)*max(nl,0.)*sh)*(stoff?.35:1.); }
 if(haar){ vec3 t=normalize(dr(oQ,vec3(0.,-.55,-.83))); t=normalize(t-n*dot(t,n)+n*(ra(oU*vec2(260.,90.))-.5)*.35); float th=dot(t,h), sn=sqrt(max(1.-th*th,0.)); glanz=(vec3(.035)*pow(sn,60.)+g*.55*pow(sqrt(max(1.-pow(th+.12,2.),0.)),22.))*max(nl*.6+.4,0.)*sh; dif=vec3(max(nl*.7+.3,0.)*mix(.25,1.,sh)); }
 if(oM==10){ glanz=vec3(smoothstep(.965,.99,nh)*1.2*sh); g*=mix(.45,1.,smoothstep(.0,.6,ao)); }
 float oben=n.y*.5+.5, hof=mix(.35,1.,ao); vec3 him=mix(vec3(.25,.225,.215),vec3(.56,.60,.66),oben)*hof*mix(.6,1.,ao); if(hell>.5) him*=1.25; if(haut) him*=mix(vec3(1.16,.96,.90),vec3(1.),ao);
 float kante=pow(1.-nv,3.)*(.35+.65*oben)*ao, fl=max(dot(n,li2),0.); vec3 o=g*(him+dif*vec3(1.55,1.50,1.44)+fl*vec3(.34,.38,.44)*ao)+glanz*vec3(2.3,2.25,2.15)+kante*(haut?.10:stoff?.07:.05)*vec3(.9,.96,1.)+(haut?.045:.02)*pow(max(dot(n,h2),0.),24.)*ao;
 if(mus>.003){ vec3 rot=mix(vec3(.22,.006,.006),vec3(.74,.055,.030),smoothstep(.10,.70,fas)); rot=mix(rot,vec3(.84,.50,.40),smoothstep(.76,.95,fas)*.8); if(!haut) rot=mix(g,vec3(.62,.03,.025),.9); vec3 m=rot*(him*1.05+dif*vec3(2.0,1.95,1.9)+fl*.35*ao)+glanz*(haut?2.6:.5)*mix(.5,1.3,fas); o=mix(o,m,mus*.95); }
 o=o*(1.+o*.06)/(1.+o*.42); o=pow(max(o,0.),vec3(.4545)); c=vec4(o*al,al); }`;
  const VB = `#version 300 es
layout(location=0) in vec3 p; uniform mat4 V, L; out vec3 oP; out vec4 oL; void main(){ oP=p; oL=L*vec4(p,1.); gl_Position=V*vec4(p,1.); }`;
  const FB = `#version 300 es
precision highp float; precision highp sampler2DShadow; in vec3 oP; in vec4 oL; uniform sampler2DShadow S; uniform vec4 A[36]; uniform int an; uniform vec3 mitte, akz; uniform float hell, matte, rad; uniform vec4 mg; out vec4 c;
float kapsel(vec3 q, vec4 a, vec4 b){ vec3 d=b.xyz-a.xyz; float t=clamp(dot(q-a.xyz,d)/max(dot(d,d),1e-6),0.,1.); vec3 e=a.xyz+d*t-q; float r=mix(a.w,b.w,t), l=length(e); return clamp(r*r/(l*l+r*r*.25),0.,1.)*max(e.y/l,0.); }
void main(){ vec3 q=oL.xyz/oL.w*.5+.5; float s=1.; if(q.x>0.&&q.x<1.&&q.y>0.&&q.y<1.&&q.z<1.){ s=0.; float a=fract(sin(dot(gl_FragCoord.xy,vec2(12.9898,78.233)))*43758.5)*6.283; mat2 R=mat2(cos(a),sin(a),-sin(a),cos(a)); for(int i=0;i<14;i++){ float r=sqrt((float(i)+.5)/14.)*.012, w=float(i)*2.399; s+=texture(S,vec3(q.xy+R*vec2(cos(w),sin(w))*r,q.z-.0015)); } s/=14.; }
 float o=1.; for(int i=0;i<an;i++) o*=1.-.62*kapsel(oP,A[i*2],A[i*2+1]); float rf=1.-smoothstep(rad*.55,rad,length(oP.xz-mitte.xz)); float du=(1.-o)*.62+(1.-s)*.26; du=min(du,.85);
 float ma=0., kante=0.; if(matte>.5){ vec2 d=abs(oP.xz-mg.xy)-mg.zw+.05; float e=length(max(d,0.))+min(max(d.x,d.y),0.)-.05; float px=fwidth(e); ma=1.-smoothstep(-px,px,e); kante=ma*smoothstep(-.022,-.014,e); }
 vec3 mf=mix(akz*.30+vec3(.05,.055,.07),akz*.42+vec3(.42,.43,.45),hell); mf=mix(mf,mf*1.35,kante*.5)*(1.-du*.85); mf=pow(mf,vec3(.4545)); float bo=(1.-ma)*rf; vec3 bf=vec3(hell>.5?.10:.0); float ba=du*rf*(hell>.5?.55:.80); float scheibe=(hell>.5?.05:.055)*rf; vec3 sf=hell>.5?vec3(.0,.02,.06):vec3(1.); float al=ma+(1.-ma)*(ba+scheibe*(1.-ba)); vec3 fa=ma>0.?mix((bf*ba+sf*scheibe*(1.-ba)),mf,ma):bf*ba+sf*scheibe*(1.-ba); c=vec4(fa,al); }`;
  function m4(a, b) { const o = new Float32Array(16); for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) o[j * 4 + i] = a[i] * b[j * 4] + a[i + 4] * b[j * 4 + 1] + a[i + 8] * b[j * 4 + 2] + a[i + 12] * b[j * 4 + 3]; return o; }
  function blick(au, ziel, ob) { const z = norm(sub(au, ziel)), x = norm(kreuz(ob || Y, z)), y = kreuz(z, x); return new Float32Array([x[0], y[0], z[0], 0, x[1], y[1], z[1], 0, x[2], y[2], z[2], 0, -dot(x, au), -dot(y, au), -dot(z, au), 1]); }
  const persp = (fy, as, n, f) => { const t = 1 / Math.tan(fy / 2); return new Float32Array([t / as, 0, 0, 0, 0, t, 0, 0, 0, 0, (f + n) / (n - f), -1, 0, 0, 2 * f * n / (n - f), 0]); }, ortho = (r, n, f) => new Float32Array([1 / r, 0, 0, 0, 0, 1 / r, 0, 0, 0, 0, 2 / (n - f), 0, 0, 0, (f + n) / (n - f), 1]);
  const lin = h => { const n = parseInt(h.slice(1), 16); return [n >> 16 & 255, n >> 8 & 255, n & 255].map(v => Math.pow(v / 255, 2.2)); };
  /* Geräte: einfache Körper aus Rohren und Kästen. mat 13 = Metall, 14 = Holz, 15 = Wand, 16 = Polster */
  function geraete(L, ma = 1, S) {
    let kno = S.J.length; const P = [], N = [], T = [], M = [], KN = [], punkt = (p, n, m) => { P.push(...p); N.push(...n); M.push(m); KN.push(kno); return P.length / 3 - 1; };
    const rohr = (a, b, r, m, n = 20) => { const d = norm(sub(b, a)), u = norm(kreuz(d, Math.abs(d[1]) > .9 ? X : Y)), w = kreuz(d, u), ring = (o, q, s) => { const i = P.length / 3; for (let k = 0; k <= n; k++) { const f = k / n * 2 * PI, e = add(mal(u, Math.cos(f)), mal(w, Math.sin(f))); punkt(add(o, mal(e, r * s)), q || e, m); } return i; }; let i = ring(a, 0, 1), j = ring(b, 0, 1); for (let k = 0; k < n; k++) T.push(i + k, j + k, i + k + 1, i + k + 1, j + k, j + k + 1); for (const [o, q] of [[a, mal(d, -1)], [b, d]]) { const c = punkt(o, q, m), g = ring(o, q, 1); for (let k = 0; k < n; k++) T.push(c, g + k, g + k + 1); } };
    const kasten = (mi, gr, m, f = .012, dreh = 0) => { // Kasten mit gebrochenen Kanten
      const h = mal(gr, .5), q = qa(Y, dreh), A = [[1, 0, 0], [0, 1, 0], [0, 0, 1]]; for (let c = 0; c < 3; c++) for (const s of [1, -1]) { const u = (c + 1) % 3, w = (c + 2) % 3, n = mal(A[c], s), i = P.length / 3; for (const [x, y] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { const p = [0, 0, 0]; p[c] = s * h[c]; p[u] = x * (h[u] - f); p[w] = y * (h[w] - f); punkt(add(mi, qv(q, p)), qv(q, n), m); } T.push(...(s > 0 ? [i, i + 1, i + 2, i, i + 2, i + 3] : [i, i + 2, i + 1, i, i + 3, i + 2])); }
      for (let c = 0; c < 3; c++) for (const s of [1, -1]) for (const z of [1, -1]) { const u = (c + 1) % 3, w = (c + 2) % 3, i = P.length / 3, n = [0, 0, 0]; n[u] = s * .707; n[w] = z * .707; for (const [x, k] of [[-1, 0], [1, 0], [1, 1], [-1, 1]]) { const p = [0, 0, 0]; p[c] = x * (h[c] - f); p[u] = s * (h[u] - (k ? f : 0)); p[w] = z * (h[w] - (k ? 0 : f)); punkt(add(mi, qv(q, p)), qv(q, n), m); } T.push(...(s * z > 0 ? [i, i + 1, i + 2, i, i + 2, i + 3] : [i, i + 2, i + 1, i, i + 3, i + 2])); }
    };
    for (const g of L) {
      const t = Array.isArray(g) ? g[0] : g, o = Object.assign({}, Array.isArray(g) ? g[1] : {}); for (const k of ['z', 'x']) if (o[k] != null) o[k] *= ma;
      if (t === 'stange') { const y = o.y || 2.5, z = o.z || 0, b = o.b || .72; rohr([-b, y, z], [b, y, z], .0155, 13); for (const s of [-1, 1]) { rohr([s * b, 0, z], [s * b, y + .02, z], .024, 13); kasten([s * b, .012, z], [.09, .024, .5], 13, .008); } }
      if (t === 'barren') { const y = o.y || 1.25, x = o.x || .27, l = o.l || .42; for (const s of [-1, 1]) { rohr([s * x, y, -l], [s * x, y, l], .0185, 13); for (const z of [-l * .8, l * .8]) { rohr([s * x, 0, z], [s * x, y, z], .02, 13); } kasten([s * x, .012, 0], [.11, .024, l * 2], 13, .008); } }
      if (t === 'griffe') { const y = o.y || .11, x = o.x || .25, l = o.l || .13; for (const s of [-1, 1]) { rohr([s * x, y, -l + (o.z || 0)], [s * x, y, l + (o.z || 0)], .018, 14); for (const z of [-l * .72, l * .72]) { rohr([s * x, .02, z + (o.z || 0)], [s * x, y, z + (o.z || 0)], .013, 13); kasten([s * x, .01, z + (o.z || 0)], [.12, .02, .045], 13, .006); } } }
      if (t === 'tisch') { const y = o.y || .74, z = o.z || 0, l = o.l || .75; kasten([0, y - .016, z], [1.35, .032, l], 14, .006); for (const s of [-1, 1]) for (const k of [-1, 1]) kasten([s * .60, (y - .032) / 2, z + k * (l / 2 - .06)], [.05, y - .032, .05], 14, .005); }
      if (t === 'kiste') { const h = o.y || .45; kasten([0, h / 2, o.z || 0], [o.b || .9, h, o.t || .45], 16, .02); }
      if (t === 'stuhl') { const y = o.y || .45, z = o.z || 0, r = o.r || -1; kasten([0, y - .02, z], [.44, .04, .42], 14, .012); for (const s of [-1, 1]) { for (const k of [-1, 1]) kasten([s * .19, (y - .04) / 2, z + k * .18], [.032, y - .04, .032], 14, .004); kasten([s * .19, y + .22, z + r * .18], [.032, .46, .032], 14, .004); } kasten([0, y + .36, z + r * .18], [.40, .14, .022], 14, .006); }
      if (t === 'wand') { const z = o.z || 0; kasten([0, 1.3, z + (o.r || 1) * .04], [2.1, 2.6, .08], 15, .01); }
      if (t === 'pfosten') rohr([o.x || 0, 0, o.z || 0], [o.x || 0, o.y || 2.6, o.z || 0], .024, 13); if (t === 'pfosten') kasten([o.x || 0, .012, o.z || 0], [.4, .024, .4], 13, .008);
      if (t === 'kissen') { const y = o.y || .07; kasten([o.x || 0, y / 2, o.z || 0], [.42, y, o.t || .32], 16, .03); }
      // Was die Person in der Hand oder auf dem Rücken hat, hängt an ihren Knochen und bewegt sich mit
      const lage = (i0, o, x, y, z) => { for (let i = i0 * 3; i < P.length; i += 3) { const p = P.slice(i, i + 3), n = N.slice(i, i + 3); for (let c = 0; c < 3; c++) { P[i + c] = o[c] + x[c] * p[0] + y[c] * p[1] + z[c] * p[2]; N[i + c] = x[c] * n[0] + y[c] * n[1] + z[c] * n[2]; } } }, hoch = p => [p[0], p[1] + S.boden, p[2]], seiten = o.s ? [o.s] : ['L', 'R'];
      if (t === 'hantel') for (const s of seiten) { const m = S.s[s], i0 = P.length / 3; kno = S.ix['hand' + s]; rohr([-.085, 0, 0], [.085, 0, 0], .0145, 13); for (const v of [-1, 1]) { rohr([v * .075, 0, 0], [v * .10, 0, 0], .052, 16); rohr([v * .10, 0, 0], [v * .125, 0, 0], .043, 16); } lage(i0, hoch(add(S.J[kno], add(mal(m.a, .072), mal(m.n, m.dicke + .016)))), m.q, m.n, m.a); kno = S.J.length; }
      if (t === 'sack') { const i0 = P.length / 3; if (o.wo === 'ruecken') { kno = S.ix.brust2; kasten([0, 0, 0], [.30, .44, .15], 3, .04); kasten([0, -.07, -.09], [.22, .20, .05], 4, .02); for (const v of [-1, 1]) { kasten([v * .115, .10, .315], [.034, .26, .018], 4, .006); kasten([v * .115, .235, .20], [.034, .018, .24], 4, .006); } lage(i0, hoch(add(S.J[kno], [0, -.06, -.20])), X, Y, Z); } else { const m = S.s.L; kno = S.ix.handL; kasten([0, 0, 0], [.30, .38, .17], 3, .04); kasten([0, -.06, .10], [.22, .18, .05], 4, .02); lage(i0, hoch(add(S.J[kno], add(mal(m.a, .05), mal(m.n, m.dicke + .155)))), m.n, m.q, m.a); } kno = S.J.length; }
      if (t === 'band') for (const s of seiten) { const m = S.s[s], h = S.ix['hand' + s], f = S.ix['fuss' + s], z = S.ix['zehen' + s], u = mixV(S.J[f], S.J[z], .7), i0 = P.length / 3; rohr(hoch([u[0], .004, u[2]]), hoch(add(S.J[h], add(mal(m.a, .072), mal(m.n, m.dicke + .012)))), .0085, 2, 10); for (let i = i0; i < P.length / 3; i++) KN[i] = i < i0 + 11 || (i >= i0 + 22 && i < i0 + 34) ? f : h; }
      if (t === 'sofa') { kasten([0, .21, o.z || 0], [1.3, .42, .7], 16, .05); }
    }
    return { P: new Float32Array(P), N: new Float32Array(N), T: new Uint16Array(T), M, KN };
  }
  const FARB = { haut: ['#c08f72', '#c48d72'], haar: ['#e0d2c8', '#cdb9a8'] };
  function Buehne(cv, D, o) {
    const gl = cv.getContext('webgl2', { alpha: true, antialias: true, premultipliedAlpha: true, preserveDrawingBuffer: !!o.behalten, powerPreference: 'low-power' }); if (!gl) throw Error('kein WebGL');
    const sh = (t, s) => { const x = gl.createShader(t); gl.shaderSource(x, s); gl.compileShader(x); if (!gl.getShaderParameter(x, gl.COMPILE_STATUS) && !gl.isContextLost()) throw Error(gl.getShaderInfoLog(x)); return x; }, prog = (v, f) => { const p = gl.createProgram(); gl.attachShader(p, sh(gl.VERTEX_SHADER, v)); gl.attachShader(p, sh(gl.FRAGMENT_SHADER, f)); gl.linkProgram(p); if (!gl.getProgramParameter(p, gl.LINK_STATUS) && !gl.isContextLost()) throw Error(gl.getProgramInfoLog(p)); const U = {}, n = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); for (let i = 0; i < n; i++) { const a = gl.getActiveUniform(p, i); U[a.name.replace('[0]', '')] = gl.getUniformLocation(p, a.name); } return { p, U }; };
    const pH = prog(VS, FS), pT = prog(VS, FT_), pB = prog(VB, FB), pK = prog(VK, FK), art = o.koerper === 'w' ? 'w' : 'm', S = skelett(D, art), B = D.P[art], MAT = D.K.material; const puffer = (loc, d, g, t, nm, ganz) => { const b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, d, gl.STATIC_DRAW); gl.enableVertexAttribArray(loc); if (ganz) gl.vertexAttribIPointer(loc, g, t, 0, 0); else gl.vertexAttribPointer(loc, g, t, nm, 0, 0); return b; };
    const netz = (P, N, F, K, W, T, C, U) => { const a = gl.createVertexArray(); gl.bindVertexArray(a); const bf = [puffer(0, P, 3, gl.FLOAT, false), puffer(1, N, 3, gl.FLOAT, false), puffer(2, F, 4, gl.UNSIGNED_BYTE, true), puffer(3, K, 4, gl.UNSIGNED_BYTE, false, true), puffer(4, W, 4, gl.UNSIGNED_BYTE, true)]; if (C) bf.push(puffer(5, C, 3, gl.FLOAT, false), puffer(6, U, 2, gl.UNSIGNED_SHORT, true)); const e = gl.createBuffer(); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, e); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, T, gl.STATIC_DRAW); gl.bindVertexArray(null); return { a, n: T.length, bf: bf.concat(e) }; };
    /* Je Körper: erst alles Feste (das Sport-Top trägt nur die Frau), danach Haare, Brauen und Wimpern mit durchsichtigen Rändern */
    const TE = D['T' + art] || (D['T' + art] = (() => { const A = [], H = [], g = D.K.fest * 3, weg = art === 'w' ? [] : [1, 2]; for (let i = 0; i < D.T.length; i += 3) { const m = D.farbe[D.T[i] * 4 + 3], x = [D.T[i], D.T[i + 1], D.T[i + 2]]; if (i < g) { if (!weg.includes(m)) A.push(...x); } else if (MAT[m].slice(-1) === art) H.push(...x); } return { T: new Uint16Array(A.concat(H)), f: A.length, h: H.length }; })());
    const NO = D['N' + art] || (D['N' + art] = (() => { const N = normalen(B, D.T), k = D.K.gelenk[art][S.ix.kopf], z = [0, k[1] + .07, k[2] - .01]; for (let i = 0; i < D.K.n; i++) { const m = D.farbe[i * 4 + 3]; if (m < 8 || m === 10) continue; const r = norm([B[i * 3] - z[0], Math.max(B[i * 3 + 1] - z[1], -.06), B[i * 3 + 2] - z[2]]); let g = [N[i * 3], N[i * 3 + 1], N[i * 3 + 2]]; if (dot(g, r) < 0) g = mal(g, -1); const e = norm(mixV(g, r, .65)); N.set(e, i * 3); } return N; })());
    const koe = netz(B, NO, D.farbe, D.kn, D.gw, TE.T, D.C[art], D.uv); let ger = null; const boV = gl.createVertexArray(); gl.bindVertexArray(boV); puffer(0, new Float32Array([-5, 0, -5, 5, 0, -5, -5, 0, 5, 5, 0, 5]), 3, gl.FLOAT, false); gl.bindVertexArray(null);
    const GR = o.schatten || 1024, tx = gl.createTexture(), fb = gl.createFramebuffer(); gl.bindTexture(gl.TEXTURE_2D, tx); gl.texImage2D(gl.TEXTURE_2D, 0, gl.DEPTH_COMPONENT24, GR, GR, 0, gl.DEPTH_COMPONENT, gl.UNSIGNED_INT, null); for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE], [gl.TEXTURE_COMPARE_MODE, gl.COMPARE_REF_TO_TEXTURE], [gl.TEXTURE_COMPARE_FUNC, gl.LEQUAL]]) gl.texParameteri(gl.TEXTURE_2D, k, v); gl.bindFramebuffer(gl.FRAMEBUFFER, fb); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.TEXTURE_2D, tx, 0); gl.drawBuffers([gl.NONE]); gl.readBuffer(gl.NONE); gl.bindFramebuffer(gl.FRAMEBUFFER, null);
    // Bilder: Haut, Kopf, Fasern; dazu die Karte mit den Nummern der Muskeln und die daraus gemalte Karte der arbeitenden
    const an = gl.getExtension('EXT_texture_filter_anisotropic'), filter = (mip, g) => { for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, mip ? gl.LINEAR_MIPMAP_LINEAR : g || gl.LINEAR], [gl.TEXTURE_MAG_FILTER, g || gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, k, v); if (mip && an) gl.texParameterf(gl.TEXTURE_2D, an.TEXTURE_MAX_ANISOTROPY_EXT, 4); };
    gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL, gl.NONE); const BI = D.bild[art].map((b, i) => { const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); if (i === 2) gl.texImage2D(gl.TEXTURE_2D, 0, gl.R8, gl.RED, gl.UNSIGNED_BYTE, b); else gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, gl.RGBA, gl.UNSIGNED_BYTE, b); gl.generateMipmap(gl.TEXTURE_2D); filter(true); return t; });
    const KG = D.K.karte, tN = gl.createTexture(), tA = gl.createTexture(), fA = gl.createFramebuffer(); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1); gl.bindTexture(gl.TEXTURE_2D, tN); gl.texImage2D(gl.TEXTURE_2D, 0, gl.R8UI, KG, KG, 0, gl.RED_INTEGER, gl.UNSIGNED_BYTE, D.karte); filter(false, gl.NEAREST); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 4); gl.bindTexture(gl.TEXTURE_2D, tA); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, KG, KG, 0, gl.RGBA, gl.UNSIGNED_BYTE, null); gl.bindFramebuffer(gl.FRAMEBUFFER, fA); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, tA, 0); gl.bindFramebuffer(gl.FRAMEBUFFER, null);
    const KK = new Float32Array(136 * 4), PA = new Float32Array(24 * 4), farbe = (i, h, r) => { PA.set([...lin(h), r], i * 4); }; let akz = lin('#4d8dff'), hell = false, KAPS = [];
    /* l = [[Muskel, Stärke], …]. Muskel ist eine Gruppe ('schulter') oder ein einzelner Kopf ('schulter.hinten') */
    const muskel = l => { const A = new Float32Array(80); D.K.koepfe.forEach((k, i) => { for (const [n, v] of l || []) if (k === n || k.split('.')[0] === n) A[i] = Math.max(A[i], v); }); A[0] = 0; gl.bindVertexArray(boV); gl.bindFramebuffer(gl.FRAMEBUFFER, fA); gl.viewport(0, 0, KG, KG); gl.disable(gl.DEPTH_TEST); gl.disable(gl.BLEND); gl.useProgram(pK.p); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, tN); gl.uniform1i(pK.U.N, 0); gl.uniform1fv(pK.U.A, A); gl.drawArrays(gl.TRIANGLES, 0, 3); gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.bindVertexArray(null); gl.bindTexture(gl.TEXTURE_2D, tA); gl.generateMipmap(gl.TEXTURE_2D); filter(true); };
    const kleid = f => { hell = !!f.hell; const a = f.akzent || '#4d8dff', aL = akz = lin(a), misch = (x, y, t) => x.map((v, i) => mix(v, y[i], t)), setz = (i, v, r) => PA.set([...v, r], i * 4), w = art === 'w' ? 1 : 0; setz(0, lin(f.haut || FARB.haut[w]).map((v, i) => v / D.K.mittel[art][i]), .47); setz(1, misch(aL, [.10, .11, .13], .12), .92); setz(2, misch(aL, [.01, .012, .02], .5), .92); farbe(3, '#1b1d23', .82); farbe(4, '#2b2e36', .8); farbe(8, f.haar || FARB.haar[0], .5); farbe(9, f.haar || FARB.haar[1], .5); farbe(17, hell ? '#8d95a3' : '#a4adbd', .35); farbe(18, '#b98a5a', .6); farbe(19, hell ? '#cfd4dd' : '#474d5a', .95); farbe(20, hell ? '#5a6272' : '#59617a', .85); for (const [n, v] of [[21, 2], [22, 3], [23, 4]]) PA.copyWithin(n * 4, v * 4, v * 4 + 4); };
    kleid(o.farben || {}); muskel([]);
    const st = { gl, S, D, art, kleid, muskel, geraete(L) { if (ger) { gl.deleteVertexArray(ger.a); ger.bf.forEach(b => gl.deleteBuffer(b)); ger = null; } if (!L || !L.length) return; const g = geraete(L, S.mass, S), k = g.M.length; if (!k) return; const F = new Uint8Array(k * 4), K = new Uint8Array(k * 4), W = new Uint8Array(k * 4); for (let i = 0; i < k; i++) { F.set([255, 255, 0, g.M[i] + (g.M[i] >= 13 ? 4 : 19)], i * 4); K[i * 4] = g.KN[i]; W[i * 4] = 255; } ger = netz(g.P, g.N, F, K, W, g.T); } };
    st.knochen = e => { // je Knochen: Drehung und Verschiebung
      for (let i = 0; i < e.R.length; i++) { const q = e.R[i], j = S.J[i]; KK.set(q, i * 8); KK.set(sub(e.P[i], qv(q, [j[0], j[1] + S.boden, j[2]])), i * 8 + 4); } KK.set([0, 0, 0, 1, 0, 0, 0, 0], e.R.length * 8);
      const g = k => e.P[S.ix[k]], c = (a, b, r, q) => KAPS.push([...a, r], [...b, q == null ? r : q]); KAPS = []; c(g('becken'), g('brust2'), .13, .14); c(g('brust2'), g('hals1'), .14, .09); c(g('hals2'), add(g('kopf'), mal(sub(g('kopf'), g('hals1')), .9)), .07, .10); for (const s of ['L', 'R']) { c(g('oberarm1' + s), g('unterarm1' + s), .06, .045); c(g('unterarm1' + s), g('hand' + s), .045, .03); c(g('hand' + s), g('mittel3' + s), .038, .02); c(g('bein1' + s), g('wade1' + s), .09, .06); c(g('wade1' + s), g('fuss' + s), .06, .04); c(g('fuss' + s), g('zehen' + s), .05, .045); }
    };
    st.male = (kam, w, h) => { // kam: { von, nach, fov }
      if (gl.isContextLost()) return; const zi = kam.nach, bl = Math.atan2(kam.von[0] - zi[0], kam.von[2] - zi[2]) + .66, li = norm(kam.licht || [Math.sin(bl) * .67, .82, Math.cos(bl) * .67]), // das Licht steht immer schräg hinter der Kamera
        A = blick(add(zi, mal(li, 4)), zi, Math.abs(li[1]) > .98 ? Z : Y), L = m4(ortho(kam.r || 1.55, 1, 8), A), V = m4(persp((kam.fov || 26) * RAD, w / h, .2, 30), blick(kam.von, kam.nach)); st.V = V; const tex = (i, t) => { gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, t); }; tex(1, BI[0]); tex(2, BI[1]); tex(3, BI[2]); tex(4, tA);
      const setz = p => { gl.useProgram(p.p); gl.uniformMatrix4fv(p.U.V, false, V); gl.uniformMatrix4fv(p.U.L, false, L); if (p.U.K) gl.uniform4fv(p.U.K, KK); if (p.U.tief) gl.uniform1f(p.U.tief, p === pT ? 1 : 0); if (p.U.frau) gl.uniform1f(p.U.frau, art === 'w' ? 1 : 0); if (p.U.H) gl.uniform1i(p.U.H, 2); }, zeich = (x, a, n) => { if (!x) return; gl.bindVertexArray(x.a); gl.drawElements(gl.TRIANGLES, n == null ? x.n : n, gl.UNSIGNED_SHORT, (a || 0) * 2); };
      gl.enable(gl.DEPTH_TEST); gl.depthMask(true); gl.disable(gl.BLEND); gl.bindFramebuffer(gl.FRAMEBUFFER, fb); gl.viewport(0, 0, GR, GR); gl.clear(gl.DEPTH_BUFFER_BIT); gl.enable(gl.POLYGON_OFFSET_FILL); gl.polygonOffset(1.5, 3); setz(pT); zeich(koe); zeich(ger); gl.disable(gl.POLYGON_OFFSET_FILL); gl.bindFramebuffer(gl.FRAMEBUFFER, null);
      gl.viewport(0, 0, w, h); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT); tex(0, tx);
      setz(pH); gl.uniform1i(pH.U.S, 0); gl.uniform1i(pH.U.T, 1); gl.uniform1i(pH.U.G, 3); gl.uniform1i(pH.U.Q, 4); gl.uniform4fv(pH.U.F, PA); gl.uniform3fv(pH.U.au, kam.von); gl.uniform3fv(pH.U.li, li); gl.uniform1f(pH.U.hell, hell ? 1 : 0); gl.uniform1f(pH.U.muA, kam.mu == null ? 1 : kam.mu); gl.uniform1f(pH.U.soft, 0); zeich(koe); zeich(ger);
      gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); gl.depthMask(false); gl.uniform1f(pH.U.soft, 1); zeich(koe, TE.f, TE.h); gl.depthMask(true); gl.activeTexture(gl.TEXTURE0);
      if (kam.von[1] > .02) { setz(pB); gl.uniform1i(pB.U.S, 0); gl.uniform4fv(pB.U.A, KAPS.flat()); gl.uniform1i(pB.U.an, KAPS.length / 2); gl.uniform3fv(pB.U.mitte, [zi[0], 0, zi[2]]); gl.uniform3fv(pB.U.akz, akz); gl.uniform1f(pB.U.hell, hell ? 1 : 0); gl.uniform1f(pB.U.matte, kam.matte ? 1 : 0); gl.uniform4fv(pB.U.mg, kam.matte || [0, 0, 1, 1]); gl.uniform1f(pB.U.rad, kam.rad || 1.7); gl.bindVertexArray(boV); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); } gl.disable(gl.BLEND); gl.bindVertexArray(null);
    };
    st.auf = p => { const V = st.V, x = V[0] * p[0] + V[4] * p[1] + V[8] * p[2] + V[12], y = V[1] * p[0] + V[5] * p[1] + V[9] * p[2] + V[13], w = V[3] * p[0] + V[7] * p[1] + V[11] * p[2] + V[15]; return [x / w * .5 + .5, .5 - y / w * .5, w]; };
    st.ende = () => { const x = gl.getExtension('WEBGL_lose_context'); if (x) x.loseContext(); }; return st;
  }

  /* ---------- Vormachen: Ablauf, Kamera, Beschriftung ---------- */
  /* Eine Übung in bewegung.js: { ger: Geräte, sicht: [Drehung, Neigung], mu: Muskeln, h: { Name: Haltung }, ab: [[Haltung, Sekunden dorthin, Sekunden halten, Schritt]],
     zeig: [[Schritt, Körperstelle, Text, Ausgleich?]], falsch: { text, h: { Name: andere Werte }, zeig, sicht }, matte: [x, z, halbe Breite, halbe Länge] } */
  function ablauf(S, U, falsch) {
    const H = Object.assign({}, U.h); if (falsch) for (const k in falsch.h) H[k] = Object.assign({}, U.h[k], falsch.h[k]); const V = {}, hol = k => V[k] = V[k] || voll(S, H, H[k]), AB = (falsch && falsch.ab) || U.ab, T = []; let t = 0; AB.forEach(([k, d, h, s, wie], i) => { const p = hol(k); T.push({ k, p, a: t, b: t + (i ? d : 0), c: t + (i ? d : 0) + h, s: s || 0, wie, i }); t += (i ? d : 0) + h; });
    // Stücke ohne Halten dazwischen laufen in einem Zug durch
    let j = 0; for (let i = 1; i < T.length; i++) { if (T[i - 1].c > T[i - 1].b || i === 1) j = i; T[i].z0 = j; } for (let i = T.length - 1, e = i; i > 0; i--) { if (T[i].c > T[i].b || i === T.length - 1) e = i; T[i].z1 = e; }
    const roh = t0 => { let i = T.findIndex(x => t0 <= x.c); if (i < 0) i = T.length - 1; const x = T[i]; if (!i || t0 >= x.b) return x.p; const a = T[x.z0].a, b = T[x.z1].b, u = klemm((t0 - a) / (b - a), 0, 1), e = x.wie === 'schnell' ? 1 - Math.pow(1 - u, 2.2) : x.wie === 'gleich' ? u : u * u * (3 - 2 * u), tt = a + e * (b - a); let k = x.z0; while (k < x.z1 && tt > T[k].b) k++; const y = T[k], v = T[k - 1]; return zwischen(v.p, y.p, klemm((tt - y.a) / (y.b - y.a), 0, 1)); };
    const bei = t0 => { const d = .07, a = roh(klemm(t0 - d, 0, t)), b = roh(klemm(t0 + d, 0, t)); return a === b ? a : zwischen(a, b, .5); }; const schritt = t0 => { const x = T.find(x => t0 <= x.c) || T[T.length - 1]; return x.s; }; const rund = T[0].k === T[T.length - 1].k || U.rund;
    return { T, bei, schritt, dauer: t, rund };
  }
  const STELLE = { kopf: ['kopf', 0, .09, .02], kinn: ['kopf', 0, 0, .09], blick: ['kopf', 0, .05, .12], hals: ['hals1', 0, 0, 0], brust: ['brust3', 0, -.02, .13], ruecken: ['brust1', 0, 0, -.11], unten: ['bauch2', 0, 0, -.10], bauch: ['bauch2', 0, .03, .12], huefte: ['becken', 0, 0, 0], po: ['becken', 0, -.06, -.12] };
  function stelle(S, e, k) { const q = STELLE[k]; if (q) { const i = S.ix[q[0]]; return add(e.P[i], qv(e.R[i], [q[1], q[2], q[3]])); } const n = { schulter: 'oberarm1', ellbogen: 'unterarm1', hand: 'hand', finger: 'mittel2', knie: 'wade1', oberschenkel: 'bein2', ferse: 'fuss', fuss: 'zehen', zehen: 'zehen', unterarm: 'unterarm2' }, m = /^(.*?)([LR])?$/.exec(k), nm = (n[m[1]] || m[1]) + (m[2] || 'L'); return e.P[S.ix[nm] == null ? 0 : S.ix[nm]]; }
  /* Prüft einen Ablauf wie ein strenger Trainer: Kontakt, Rutschen, Boden, Gelenke, Gleichgewicht, Sprünge, Körperteile ineinander. Rückgabe: Liste von Texten */
  function pruefe(S, U, falsch) {
    const A = ablauf(S, U, falsch), F = [], n = Math.ceil(A.dauer * 20), g = (e, k) => e.P[S.ix[k]], sag = (t, x) => { const o = F.find(f => f.x === x); if (o) { o.n++; return; } F.push({ x, t, n: 1 }); }; let vor = null, vV = null; const W = (a, b) => Math.acos(klemm(dot(norm(a), norm(b)), -1, 1)) / RAD;
    for (let i = 0; i <= n; i++) {
      const t = A.dauer * i / n, h = A.bei(t), e = loese(S, h), z = t.toFixed(1) + ' s: '; for (const k in e.kontakt) { const q = h[(k[0] === 'h' ? 'h' : 'f') + k.slice(-1)]; if (e.kontakt[k] > .012 && (q.w == null || q.w > .98)) sag(z + k + ' erreicht den Halt nicht, es fehlen ' + (e.kontakt[k] * 100).toFixed(1) + ' cm', 'kontakt' + k); }
      for (const [k, r] of [['kopf', .07], ['hals1', .06], ['oberarm1L', .05], ['oberarm1R', .05], ['unterarm1L', .035], ['unterarm1R', .035], ['handL', .015], ['handR', .015], ['becken', .09], ['wade1L', .045], ['wade1R', .045], ['fussL', .04], ['fussR', .04], ['zehenL', .012], ['zehenR', .012], ['mittel3L', .004], ['mittel3R', .004]]) if (g(e, k)[1] < r * (U.weich || 1) - .012) sag(z + k + ' steckt ' + ((r - g(e, k)[1]) * 100).toFixed(1) + ' cm im Boden', 'boden' + k);
      for (const s of ['L', 'R']) { const kn = W(sub(g(e, 'wade1' + s), g(e, 'bein1' + s)), sub(g(e, 'fuss' + s), g(e, 'wade1' + s))), el = W(sub(g(e, 'unterarm1' + s), g(e, 'oberarm1' + s)), sub(g(e, 'hand' + s), g(e, 'unterarm1' + s))); if (kn > 154) sag(z + 'Knie ' + s + ' zu stark gebeugt (' + kn.toFixed(0) + ')', 'knie' + s); if (el > 156) sag(z + 'Ellbogen ' + s + ' zu stark gebeugt (' + el.toFixed(0) + ')', 'ell' + s); const q = qm(qk(e.R[0]), EIN), th = qv(q, norm(sub(g(e, 'wade1' + s), g(e, 'bein1' + s)))), sh = qv(q, norm(sub(g(e, 'fuss' + s), g(e, 'wade1' + s)))), hb = Math.atan2(th[2], -th[1]) / RAD; if (hb < -28) sag(z + 'Bein ' + s + ' zu weit nach hinten (' + hb.toFixed(0) + ')', 'hues' + s); const kr = kreuz(th, sh)[0]; if (kn > 12 && kr < -.12 && Math.abs(th[0]) < .55) sag(z + 'Knie ' + s + ' knickt nach vorn durch', 'durch' + s); }
      const bi = ((h.r - h.b + 540) % 360) - 180; if (Math.abs(bi) > 62) sag(z + 'Rücken zu stark gebogen (' + bi.toFixed(0) + ')', 'ruecken'); const nk = ((h.k - h.r + 540) % 360) - 180; if (Math.abs(nk) > 66) sag(z + 'Hals zu stark gebogen (' + nk.toFixed(0) + ')', 'hals');
      // Gleichgewicht nur, wenn die Person ruhig hält
      const x = A.T.find(x => t >= x.b + .1 && t <= x.c - .1), fest = []; for (const s of ['L', 'R']) { const a = h['h' + s], b = h['f' + s]; if (halt(a) > .98) { fest.push([a, 'h']); } if (b && halt(b) > .98) fest.push([b, 'f']); } if (x && fest.length && !U.lehnt && !falsch) { const c = schwer(S, e), haengt = fest.every(f => f[0].typ === 'stange' || f[0].typ === 'pfosten') && c[1] < fest[0][0].p[1]; let z0 = 9, z1 = -9; for (const [f, a] of fest) { const v = a === 'h' ? [f.typ === 'boden' ? -.09 : -.03, f.typ === 'boden' ? .11 : .03] : f.typ === 'flach' ? [-.07, .19] : [-.05, .06]; z0 = Math.min(z0, f.p[2] + v[0]); z1 = Math.max(z1, f.p[2] + v[1]); } if (haengt) { z0 = fest[0][0].p[2] - .05; z1 = fest[0][0].p[2] + .05; } if (U.halt) { z0 -= 9; z1 += 9; } if (c[2] < z0 || c[2] > z1) sag(z + 'nicht im Gleichgewicht, Schwerpunkt ' + (c[2] < z0 ? ((z0 - c[2]) * 100).toFixed(0) + ' cm zu weit hinten' : ((c[2] - z1) * 100).toFixed(0) + ' cm zu weit vorn'), 'lot'); }
      // Sprünge und Rutschen
      if (vor) for (const k of ['kopf', 'handL', 'handR', 'fussL', 'fussR', 'wade1L', 'wade1R', 'unterarm1L', 'unterarm1R', 'becken']) { const v = mal(sub(g(e, k), g(vor.e, k)), n / A.dauer), l = len(v); if (l > (U.tempo || 4.2)) sag(z + k + ' springt (' + l.toFixed(1) + ' m/s)', 'spr' + k); if (vV && vV[k] && len(sub(v, vV[k])) > (U.ruck || 1.6)) sag(z + k + ' ruckt', 'ruck' + k); (vor.v = vor.v || {})[k] = v; }
      if (vor) for (const s of ['L', 'R']) for (const [a, b] of [['h', 'hand'], ['f', 'fuss']]) { const p = h[a + s], q = vor.h[a + s]; if (p && q && halt(p) > .98 && halt(q) > .98 && p.p && len(sub(p.p, q.p)) < 1e-5 && (a === 'h' || p.typ === 'flach') && len(sub(g(e, b + s), g(vor.e, b + s))) > .006) sag(z + b + s + ' rutscht', 'rutsch' + b + s); }
      // Körperteile ineinander: Kapseln
      const K = []; for (const s of ['L', 'R']) K.push(['Oberarm' + s, g(e, 'oberarm1' + s), g(e, 'unterarm1' + s), .042], ['Unterarm' + s, g(e, 'unterarm1' + s), g(e, 'hand' + s), .033], ['Oberschenkel' + s, g(e, 'bein1' + s), g(e, 'wade1' + s), .062], ['Unterschenkel' + s, g(e, 'wade1' + s), g(e, 'fuss' + s), .045]); K.push(['Bauch', g(e, 'becken'), g(e, 'brust1'), .10], ['Kopf', g(e, 'kopf'), add(g(e, 'kopf'), qv(e.R[S.ix.kopf], [0, .10, .01])), .085]); for (let a = 0; a < K.length; a++) for (let b = a + 1; b < K.length; b++) { const p = K[a], q = K[b], na = p[0].slice(0, -1), nb = q[0].slice(0, -1); if ((p[0].slice(-1) === q[0].slice(-1) && ((na === 'Oberarm' && nb === 'Unterarm') || (na === 'Oberschenkel' && nb === 'Unterschenkel'))) || (na === 'Oberschenkel' && (nb === 'Oberschenkel' || q[0] === 'Bauch'))) continue; const d = strecken(p[1], p[2], q[1], q[2]), so = (p[3] + q[3]) * S.mass * (U.eng || .72); if (d < so) sag(z + p[0] + ' steckt in ' + q[0] + ' (' + ((so - d) * 100).toFixed(1) + ' cm)', 'in' + p[0] + q[0]); }
      const tb = imBauch(S, e); for (const s of ['L', 'R']) if (tb[s] > .052) sag(z + 'Oberschenkel' + s + ' steckt im Bauch (' + (tb[s] * 100).toFixed(1) + ' cm)', 'bauch' + s);
      if (vor) vV = vor.v; vor = { e, h };
    }
    if (A.rund) { const a = loese(S, A.bei(0)), b = loese(S, A.bei(A.dauer)); if (len(sub(g(a, 'kopf'), g(b, 'kopf'))) > .02) F.push({ t: 'Anfang und Ende passen nicht zusammen', n: 1 }); } else F.push({ t: 'Hinweis: läuft nicht rund, am Ende wird überblendet', n: 0 }); return F.map(f => f.t + (f.n > 1 ? ' (' + f.n + ' Bilder)' : ''));
  }
  function strecken(p1, q1, p2, q2) { // kleinster Abstand zweier Strecken
    const d1 = sub(q1, p1), d2 = sub(q2, p2), r = sub(p1, p2), a = dot(d1, d1), e = dot(d2, d2), f = dot(d2, r), c = dot(d1, r), b = dot(d1, d2), n = a * e - b * b; let s = n > 1e-9 ? klemm((b * f - c * e) / n, 0, 1) : 0, t = (b * s + f) / e; if (t < 0) { t = 0; s = klemm(-c / a, 0, 1); } else if (t > 1) { t = 1; s = klemm((b - c) / a, 0, 1); } return len(sub(add(p1, mal(d1, s)), add(p2, mal(d2, t))));
  }
  const umriss = (S, e) => ['kopf', 'handL', 'handR', 'mittel3L', 'mittel3R', 'unterarm1L', 'unterarm1R', 'wade1L', 'wade1R', 'zehenL', 'zehenR', 'fussL', 'fussR', 'becken', 'brust3'].map(k => { const p = e.P[S.ix[k]]; return k === 'kopf' ? add(p, qv(e.R[S.ix.kopf], [0, .15, 0])) : p; });
  const ausschnitt = (PK, U, d, n, w, h) => { const a = d * RAD, b = n * RAD, r = [Math.cos(a), 0, -Math.sin(a)], v = [Math.sin(a) * Math.cos(b), Math.sin(b), Math.cos(a) * Math.cos(b)], u = kreuz(v, r); let x0 = 9, x1 = -9, y0 = 9, y1 = -9, z0 = 9, z1 = -9; for (const p of PK) { const x = dot(p, r), y = dot(p, u), z = dot(p, v); x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); z0 = Math.min(z0, z); z1 = Math.max(z1, z); } const ra = U.rand || .14, bx = x1 - x0 + ra * 2, by = y1 - y0 + ra * 2, f = 24, t = Math.tan(f * RAD / 2), ab = Math.max(by / 2 / t, bx / 2 / t / (w / h)) + (z1 - z0) / 2 * .6, mi = add(add(mal(r, (x0 + x1) / 2), mal(u, (y0 + y1) / 2)), mal(v, (z0 + z1) / 2)); return { nach: mi, ab, v, f }; };
  /* Standbild für Listen: die wichtigste Haltung der Übung, durchsichtiger Hintergrund. Eine kleine Bühne für alle, sie räumt sich nach kurzer Zeit weg */
  let KL = null, KLT = 0; const wichtig = (A, U) => { const l = A.T.filter(x => x.s === (U.bild == null ? 1 : U.bild) && x.i), x = l.sort((a, b) => (b.c - b.b) - (a.c - a.b))[0] || A.T[Math.min(1, A.T.length - 1)]; return (x.b + x.c) / 2; };
  function bild(U, o) {
    return laden(o.koerper === 'w' ? 'w' : 'm').then(D => {
      const art = o.koerper === 'w' ? 'w' : 'm', w = o.w || 200, h = o.h || w; if (KL && (KL.art !== art || KL.gl.isContextLost())) { KL.ende(); KL = null; }
      if (!KL) KL = Buehne(document.createElement('canvas'), D, { koerper: art, schatten: 512, behalten: true }); clearTimeout(KLT); KLT = setTimeout(() => { KL && KL.ende(); KL = null; }, 4000);
      const cv = KL.gl.canvas; if (cv.width !== w || cv.height !== h) { cv.width = w; cv.height = h; } KL.kleid(o.farben || {}); KL.geraete(U.ger || []); KL.muskel(U.mu || []);
      const A = ablauf(KL.S, U), e = loese(KL.S, A.bei(wichtig(A, U))), si = U.sicht || [60, 8], z = ausschnitt(umriss(KL.S, e), Object.assign({}, U, { rand: .07 }), si[0], si[1], w, h); KL.knochen(e);
      KL.male({ von: add(z.nach, mal(z.v, z.ab)), nach: z.nach, fov: z.f, matte: U.matte, mu: 1, r: U.weit || 1.7 }, w, h); return cv.toDataURL('image/webp', .86);
    });
  }
  let AKTIV = null;
  /* Startet die Vorführung in einem Kasten. o: { uebung, koerper, farben, still (nur ein Bild), schritt(i), bereit(), fehler(e) } */
  function zeige(kasten, U, o) {
    if (AKTIV) AKTIV.ende(); const cv = document.createElement('canvas'), ov = document.createElement('div'); cv.className = 'fgc'; ov.className = 'fgo'; ov.setAttribute('aria-hidden', 'true'); kasten.append(cv, ov);
    const H = { lebt: true, lauf: !o.still, tempo: 1, t: 0, falsch: false, nur: -1 }; AKTIV = H; let B, AB, PK, raf = 0, zuletzt = 0, sicht = true, dreh = (U.sicht || [60, 8])[0], neig = (U.sicht || [60, 8])[1], zDreh = dreh, zNeig = neig, kam = null, blende = 1, langsam = 0, dpr = Math.min(window.devicePixelRatio || 1, 2), wache = null, letzterS = -1, neu = true;
    const vorbereiten = () => { const f = H.falsch && U.falsch; AB = ablauf(B.S, U, f); PK = []; const n = Math.max(8, Math.min(40, Math.round(AB.dauer * 5))); for (let i = 0; i <= n; i++) { const e = loese(B.S, AB.bei(AB.dauer * i / n)); PK.push(...umriss(B.S, e)); } H.dauer = AB.dauer; H.t = 0; kam = null; };
    const rahmenK = (d, n, w, h) => ausschnitt(PK, U, d, n, w, h);
    const rahmenZ = () => { const w = kasten.clientWidth, h = kasten.clientHeight; const cw = Math.round(w * dpr), ch = Math.round(h * dpr); if (cv.width !== cw || cv.height !== ch) { cv.width = cw; cv.height = ch; neu = true; } return [cw, ch]; };
    const BE = []; // Beschriftung
    /* Beschriftung steht neben der Person, nie auf ihr: rechts, links, darüber oder darunter, wo Platz ist und es am nächsten liegt */
    const beschrifte = (e, s, w, h, dt) => {
      const f = H.falsch && U.falsch, L = (f ? U.falsch.zeig || [] : U.zeig || []).filter(z => z[0] === s).slice(0, 2), W = w / dpr, HH = h / dpr, R = 8, G = 12; while (BE.length < 2) { const d = document.createElement('div'); d.className = 'fgm'; d.innerHTML = '<u></u><i></i><b></b>'; ov.append(d); BE.push({ d, l: d.children[0], i: d.children[1], b: d.children[2], t: '' }); }
      let x0 = W, x1 = 0, y0 = HH, y1 = 0; for (const p of umriss(B.S, e)) { const q = B.auf(p), x = q[0] * W, y = q[1] * HH; x0 = Math.min(x0, x - 14); x1 = Math.max(x1, x + 14); y0 = Math.min(y0, y - 10); y1 = Math.max(y1, y + 10); }
      BE.forEach((x, i) => {
        const z = L[i]; if (!z) { x.d.classList.remove('an'); x.t = ''; return; } const p = B.auf(stelle(B.S, e, z[1])), X = klemm(p[0], .02, .98) * W, Y_ = klemm(p[1], .02, .98) * HH, neuT = x.t !== z[2];
        if (neuT) { x.t = z[2]; x.b.textContent = z[2]; x.br = x.b.offsetWidth; x.hh = x.b.offsetHeight; }
        /* Wertung je Platz: Weg zur Stelle, dazu Strafe, wenn das Schild die Person oder das andere Schild verdeckt. Gewechselt wird nur, wenn es deutlich besser wird */
        const v = i && BE[0].t ? BE[0] : null, kl = ([a, b]) => [klemm(a, R, W - x.br - R), klemm(b, R, HH - x.hh - R)], decke = (a, b, c, d, e2, f2) => Math.max(0, Math.min(Math.min(a + x.br, e2) - Math.max(a, c), Math.min(b + x.hh, f2) - Math.max(b, d))), O = [[x1 + G, Y_ - x.hh / 2], [x0 - G - x.br, Y_ - x.hh / 2], [X - x.br / 2, y0 - G - x.hh], [X - x.br / 2, y1 + G]].map(kl);
        const P = O.map(([a, b]) => Math.hypot(klemm(X, a, a + x.br) - X, klemm(Y_, b, b + x.hh) - Y_) + decke(a, b, x0 + 14, y0 + 10, x1 - 14, y1 - 10) * 9 + (v ? decke(a, b, v.zx - 5, v.zy - 5, v.zx + v.br + 5, v.zy + v.hh + 5) * 60 : 0)), best = P.indexOf(Math.min(...P)); if (neuT || x.o == null || P[best] < P[x.o] * .6) x.o = best;
        let [a, b] = O[x.o]; if (v && decke(a, b, v.zx - 5, v.zy - 5, v.zx + v.br + 5, v.zy + v.hh + 5) > 0) b = b + x.hh / 2 < v.zy + v.hh / 2 && v.zy - x.hh - 6 >= R ? v.zy - x.hh - 6 : v.zy + v.hh + 6;
        if (X > a - 10 && X < a + x.br + 10 && Y_ > b - 10 && Y_ < b + x.hh + 10) b = Y_ - x.hh - 16 >= R ? Y_ - x.hh - 16 : Y_ + 16;
        const g = neuT ? 1 : 1 - Math.pow(.01, dt); x.zx = neuT ? a : mix(x.zx, a, g); x.zy = neuT ? b : mix(x.zy, b, g);
        const ex = klemm(X, x.zx + 12, x.zx + x.br - 12), ey = klemm(Y_, x.zy, x.zy + x.hh), dx = ex - X, dy = ey - Y_; x.i.style.transform = `translate(${X.toFixed(1)}px,${Y_.toFixed(1)}px)`; x.b.style.transform = `translate(${x.zx.toFixed(1)}px,${x.zy.toFixed(1)}px)`; x.l.style.transform = `translate(${X.toFixed(1)}px,${Y_.toFixed(1)}px) rotate(${Math.atan2(dy, dx).toFixed(4)}rad)`; x.l.style.width = Math.hypot(dx, dy).toFixed(1) + 'px'; x.d.classList.add('an'); x.d.classList.toggle('rot', !!f);
      });
    };
    const bild = jetzt => { if (window.FIGUR.ruhe && window.FIGUR.ruhe() && H.lebt && sicht && !document.hidden) { zuletzt = jetzt; raf = requestAnimationFrame(bild); return; }
      raf = 0; if (!H.lebt) return; const dt = Math.min(.1, (jetzt - zuletzt) / 1000 || 0); zuletzt = jetzt; const [w, h] = rahmenZ(); if (w && h) {
        if (H.lauf) { H.t += dt * H.tempo; if (H.nur >= 0) { const A = AB.T.filter(x => x.s === H.nur), a = A.length ? A[0].a : 0, b = A.length ? A[A.length - 1].c : AB.dauer; if (H.t < a || H.t > b + .35) { H.t = a; blende = 0; } } else if (H.t > AB.dauer) { H.t = AB.rund ? H.t - AB.dauer : 0; if (!AB.rund) blende = 0; } }
        blende = Math.min(1, blende + dt * 3.2); const g = 1 - Math.pow(.002, dt); dreh += (zDreh - dreh) * g; neig += (zNeig - neig) * g; const e = loese(B.S, AB.bei(Math.min(H.t, AB.dauer))), s = AB.schritt(H.t); B.knochen(e); const z = rahmenK(dreh, neig, w, h); if (!kam || o.still) kam = z; else { kam.nach = mixV(kam.nach, z.nach, g); kam.ab = mix(kam.ab, z.ab, g); kam.v = z.v; kam.f = z.f; }
        B.male({ von: add(kam.nach, mal(kam.v, kam.ab)), nach: kam.nach, fov: kam.f, matte: U.matte, mu: H.muskel === false ? 0 : 1, r: U.weit || 1.7 }, w, h); cv.style.opacity = blende < 1 ? .25 + .75 * blende : ''; if (!o.still) beschrifte(e, s, w, h, dt); if (s !== letzterS) { letzterS = s; o.schritt && o.schritt(s); } if (neu) { neu = false; o.bereit && o.bereit(); }
        if (dt > .05) { if (++langsam > 24 && dpr > 1) { dpr = Math.max(1, dpr - .5); langsam = 0; } } else langsam = Math.max(0, langsam - 1);
      }
      if ((H.lauf || Math.abs(zDreh - dreh) > .1 || Math.abs(zNeig - neig) > .1 || blende < 1) && sicht && !document.hidden) raf = requestAnimationFrame(bild);
    };
    const los = () => { if (H.lebt && B && !raf && sicht && !document.hidden) { zuletzt = performance.now(); raf = requestAnimationFrame(bild); } };
    // Mit dem Finger drehen; senkrechtes Wischen bleibt dem Scrollen
    let zug = null; cv.addEventListener('pointerdown', e => { zug = [e.clientX, e.clientY, zDreh, zNeig, e.pointerId]; }); cv.addEventListener('pointermove', e => { if (!zug || e.pointerId !== zug[4]) return; const x = e.clientX - zug[0]; if (Math.abs(x) > 6) { try { cv.setPointerCapture(e.pointerId); } catch (f) {} H.gedreht = true; o.gedreht && o.gedreht(); } zDreh = zug[2] - x * .55; zNeig = klemm(zug[3] + (e.pointerType === 'mouse' ? (e.clientY - zug[1]) * .25 : 0), -4, 50); los(); }); for (const k of ['pointerup', 'pointercancel']) cv.addEventListener(k, () => { zug = null; });
    const sichtbar = () => los(); document.addEventListener('visibilitychange', sichtbar); const gr = window.ResizeObserver ? new ResizeObserver(los) : null; gr && gr.observe(kasten); if (window.IntersectionObserver) { wache = new IntersectionObserver(l => { sicht = l[l.length - 1].isIntersecting; los(); }, { threshold: .05 }); wache.observe(kasten); }
    H.pause = an => { H.lauf = !an; los(); }; H.setTempo = x => { H.tempo = x; }; H.schritt = i => { H.nur = i; if (i >= 0) { const x = AB.T.find(x => x.s === i); if (x) { H.t = x.a; } } H.lauf = true; los(); }; H.halt = () => { if (!B) return; H.lauf = false; H.t = wichtig(AB, U); los(); }; H.seite = (d, n) => { zDreh = d; if (n != null) zNeig = n; los(); }; H.winkel = () => zDreh; H.zeigFehler = an => { if (!B) return; H.falsch = !!an; H.nur = -1; vorbereiten(); BE.forEach(x => { x.t = ''; x.o = null; }); const s = (an && U.falsch.sicht) || U.sicht || [60, 8]; zDreh = s[0]; zNeig = s[1]; blende = 0; letzterS = -1; los(); };
    H.kleid = f => { B && B.kleid(f); los(); }; H.ende = () => { if (!H.lebt) return; H.lebt = false; cancelAnimationFrame(raf); wache && wache.disconnect(); gr && gr.disconnect(); document.removeEventListener('visibilitychange', sichtbar); B && B.ende(); cv.remove(); ov.remove(); if (AKTIV === H) AKTIV = null; };
    cv.addEventListener('webglcontextlost', e => { e.preventDefault(); if (H.lebt) { H.ende(); o.fehler && o.fehler(Error('Grafik weg')); } });
    laden(o.koerper === 'w' ? 'w' : 'm').then(D => { if (!H.lebt) return; B = Buehne(cv, D, { koerper: o.koerper, farben: o.farben }); B.geraete(U.ger || []); B.muskel(U.mu || []); H.S = B.S; vorbereiten(); if (o.still) { H.t = o.zeit == null ? AB.dauer / 2 : o.zeit; } los(); }).catch(e => { if (H.lebt) { H.ende(); o.fehler && o.fehler(e); } });
    return H;
  }

  window.FIGUR = { laden, lies, skelett, loese, voll, zwischen, normalen, Buehne, ablauf, zeige, bild, schwer, stelle, pruefe, V: { add, sub, mal, dot, len, kreuz, norm, qm, qk, qa, qv, ri, mix, stufe, klemm }, GRUND, FINGER, BASIS };
})();
