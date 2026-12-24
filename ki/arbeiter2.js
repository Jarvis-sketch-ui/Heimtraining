// Bilderkennung im Hintergrund, Version 2: findet mehrere Lebensmittel auf einem Bild.
// Das Modell liefert für jedes der 14 x 14 Felder Merkmale. Ein kleiner Zusatz (kopf-1.onnx) fasst sie je Bildbereich zusammen,
// danach wird jeder Bereich mit den Namen verglichen. So reicht ein Durchgang für den ganzen Teller.
/* global ort */
importScripts('ort.wasm.min.js');
ort.env.wasm.numThreads = 1; ort.env.wasm.wasmPaths = new URL('./', self.location.href).href;
const CACHE = 'ht-ki-1', G = 14, Z = G * G; let S = null, K = null, W = null, L = null, F = null, FN = 0;
const hole = async (name, melde) => {
  const url = new URL(name, self.location.href).href; let c = null, r = null;
  try { c = await caches.open(CACHE); r = await c.match(url); } catch (e) {}
  if (r) { const b = await r.arrayBuffer(); if (melde) melde(b.byteLength); return b; }
  const f = await fetch(url); if (!f.ok) throw new Error('laden');
  const teile = [], rd = f.body.getReader(); let n = 0; for (;;) { const { done, value } = await rd.read(); if (done) break; teile.push(value); n += value.length; if (melde) melde(value.length); }
  const b = new Uint8Array(n); let o = 0; for (const t of teile) { b.set(t, o); o += t.length; }
  if (c) try { await c.put(url, new Response(b.slice(0))); } catch (e) {}
  return b.buffer;
};
async function laden() {
  if (S && K) return;
  L = JSON.parse(new TextDecoder().decode(await hole('liste2.json'))); const D = L.breite, Q = new Int8Array(await hole('worte2.bin'));
  // Namen einmal auf Länge 1 bringen, damit später nur noch multipliziert wird
  W = new Float32Array(Q.length); for (let k = 0; k < L.namen.length; k++) { let w = 0; for (let j = k * D; j < (k + 1) * D; j++) w += Q[j] * Q[j]; w = Math.sqrt(w); for (let j = k * D; j < (k + 1) * D; j++) W[j] = Q[j] / w; }
  const ges = L.gross + L.kopf, M = new Uint8Array(L.gross); let o = 0, da = 0, alt = -1;
  const melde = n => { da += n; const p = Math.min(100, Math.round(da / ges * 100)); if (p !== alt) { alt = p; postMessage({ t: 'laden', p }); } };
  for (let i = 0; i < L.teile; i++) { const b = new Uint8Array(await hole('modell-' + i, melde)); M.set(b, o); o += b.length; }
  const kb = new Uint8Array(await hole('kopf-1.onnx', melde));
  if (o !== L.gross || kb.length !== L.kopf) { try { await caches.delete(CACHE); } catch (e) {} throw new Error('laden'); }
  postMessage({ t: 'start' }); S = await ort.InferenceSession.create(M, { executionProviders: ['wasm'] }); K = await ort.InferenceSession.create(kb, { executionProviders: ['wasm'] });
  const w = L.fenster, n = G - w + 1; FN = n * n; F = new Float32Array(FN * Z); for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) for (let j = 0; j < w; j++) F.fill(1, (y * n + x) * Z + (y + j) * G + x, (y * n + x) * Z + (y + j) * G + x + w);
}
let UN = null, UX = null; // Namen ohne Doppelte und zu welchem Namen jede Zeile gehört
function werte(v, a) { // Merkmale ab Stelle a: Sicherheit je Name
  const D = L.breite, n = L.namen.length, s = new Float32Array(n), o = new Float32Array(UN.length); let nv = 0, mx = -1e9, sum = 0; for (let i = 0; i < D; i++) nv += v[a + i] * v[a + i]; nv = 112 / Math.sqrt(nv);
  for (let k = 0; k < n; k++) { let d = 0; for (let i = 0, j = k * D; i < D; i += 4, j += 4) d += v[a + i] * W[j] + v[a + i + 1] * W[j + 1] + v[a + i + 2] * W[j + 2] + v[a + i + 3] * W[j + 3]; s[k] = d * nv; if (s[k] > mx) mx = s[k]; }
  for (let k = 0; k < n; k++) { const y = s[k] - mx > -30 ? Math.exp(s[k] - mx) : 0; sum += y; o[UX[k]] += y; } for (let k = 0; k < o.length; k++) o[k] /= sum; return o;
}
const beste = (p, m) => Array.from(p, (x, i) => [UN[i], x]).sort((a, b) => b[1] - a[1]).slice(0, m);
async function karte(px, auch) { // Merkmale je Feld, daraus die Sicherheit je Name und Feld (14 x 14 x Namen)
  const r = await S.run({ pixel_values: new ort.Tensor('float32', px, [1, 3, 224, 224]) }, ['last_hidden_state', 'pooler_output']), D = L.breite, N = UN.length;
  const e = (await K.run({ T: new ort.Tensor('float32', r.last_hidden_state.data, [Z, D]), M: new ort.Tensor('float32', F, [FN, Z]) })).P.data, A = new Float32Array(Z * N), C = new Float32Array(Z);
  for (let f = 0; f < FN; f++) { const p = werte(e, f * D); for (let c = 0; c < Z; c++) if (F[f * Z + c]) { C[c]++; for (let k = 0; k < N; k++) A[c * N + k] += p[k]; } }
  for (let c = 0; c < Z; c++) for (let k = 0; k < N; k++) A[c * N + k] /= C[c]; return { A, g: auch ? beste(werte(r.pooler_output.data, 0), 8) : null };
}
function bereiche(A, R) { // R Felder je Seite: je Feld der wahrscheinlichste Name, daraus Flächen. c zählt immer in Feldern des 14er-Rasters.
  const N = UN.length, B = {}, je = (R / G) ** 2, T = new Int16Array(R * R).fill(-1); for (let c = 0; c < R * R; c++) { let k = 0; for (let q = 1; q < N; q++) if (A[c * N + q] > A[c * N + k]) k = q; if (UN[k] !== '-' && A[c * N + k] >= .25) { (B[k] = B[k] || []).push(c); T[c] = k; } }
  // na: welcher Anteil des Rands grenzt an welche andere Fläche. b: Rahmen ohne einzelne Ausreißer.
  const rand = f => { const n = {}; let ges = 0; for (const c of f) { const x = c % R, y = (c - x) / R; for (const [u, v] of [[x - 1, y], [x + 1, y], [x, y - 1], [x, y + 1]]) { const q = u < 0 || v < 0 || u >= R || v >= R ? -1 : T[v * R + u]; if (q === T[c]) continue; ges++; if (q >= 0) n[UN[q]] = (n[UN[q]] || 0) + 1; } } for (const k in n) n[k] = Math.round(n[k] / ges * 100) / 100; return n; };
  const rahmen = f => { const X = f.map(c => c % R).sort((a, b) => a - b), Y = f.map(c => Math.floor(c / R)).sort((a, b) => a - b), i = Math.floor(f.length * .06), j = f.length - 1 - i; return [X[i] / R, Y[i] / R, (X[j] + 1) / R, (Y[j] + 1) / R]; };
  return Object.keys(B).map(k => { k = +k; const f = B[k], m = new Float32Array(N); for (const c of f) for (let q = 0; q < N; q++) m[q] += A[c * N + q] / f.length; return { n: UN[k], c: f.length / je, m: m[k], na: rand(f), b: rahmen(f), cx: f.reduce((a, c) => a + c % R + .5, 0) / f.length / R, cy: f.reduce((a, c) => a + Math.floor(c / R) + .5, 0) / f.length / R, zw: beste(m, 4).filter(x => x[0] !== UN[k] && x[1] > .05).map(x => x[0]) }; });
}
let letzt = null;
async function schau(px) {
  if (!UN) { UN = [...new Set(L.namen)]; UX = L.namen.map(n => UN.indexOf(n)); }
  if (!Array.isArray(px)) { letzt = await karte(px, 1); return { g: letzt.g, z: bereiche(letzt.A, G) }; }
  // vier überlappende Viertel (je 58 %): auf ein doppelt so feines Raster legen und mit dem ganzen Bild mitteln
  const R = 2 * G, N = UN.length, A = new Float32Array(R * R * N), C = new Float32Array(R * R); if (letzt) for (let y = 0; y < R; y++) for (let x = 0; x < R; x++) { const a = ((y >> 1) * G + (x >> 1)) * N, b = (y * R + x) * N; for (let k = 0; k < N; k++) A[b + k] = letzt.A[a + k] * L.ganz; C[y * R + x] = L.ganz; }
  for (let q = 0; q < 4; q++) { const Q = (await karte(px[q])).A, x0 = q % 2 * .42, y0 = (q >> 1) * .42; for (let y = 0; y < R; y++) { const v = ((y + .5) / R - y0) / .58; if (v < 0 || v >= 1) continue; for (let x = 0; x < R; x++) { const u = ((x + .5) / R - x0) / .58; if (u < 0 || u >= 1) continue; const a = (Math.floor(v * G) * G + Math.floor(u * G)) * N, b = (y * R + x) * N; for (let k = 0; k < N; k++) A[b + k] += Q[a + k]; C[y * R + x]++; } } }
  for (let c = 0; c < R * R; c++) for (let k = 0; k < N; k++) A[c * N + k] /= C[c]; return { g: letzt ? letzt.g : [], z: bereiche(A, R) };
}
let reihe = Promise.resolve();
onmessage = e => { const d = e.data; reihe = reihe.then(async () => { try { await laden(); if (d.px) postMessage({ t: 'da', id: d.id, r: await schau(d.px) }); } catch (x) { S = K = null; postMessage({ t: 'fehler', id: d.id, m: String(x && x.message || x) }); } }); };
