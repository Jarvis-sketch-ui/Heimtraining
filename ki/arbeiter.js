// Bilderkennung im Hintergrund: lädt das Modell einmal, vergleicht danach Bilder mit den Lebensmittelnamen
/* global ort */
importScripts('ort.wasm.min.js');
ort.env.wasm.numThreads = 1; ort.env.wasm.wasmPaths = new URL('./', self.location.href).href;
const CACHE = 'ht-ki-1'; let S = null, W = null, L = null;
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
  if (S) return;
  L = JSON.parse(new TextDecoder().decode(await hole('liste.json'))); W = new Int8Array(await hole('worte.bin'));
  const M = new Uint8Array(L.gross); let o = 0, da = 0, alt = -1;
  const melde = n => { da += n; const p = Math.round(da / L.gross * 100); if (p !== alt) { alt = p; postMessage({ t: 'laden', p }); } };
  for (let i = 0; i < L.teile; i++) { const b = new Uint8Array(await hole('modell-' + i, melde)); M.set(b, o); o += b.length; }
  if (o !== L.gross) { try { await caches.delete(CACHE); } catch (e) {} throw new Error('laden'); }
  postMessage({ t: 'start' }); S = await ort.InferenceSession.create(M, { executionProviders: ['wasm'] });
}
async function schau(px) { // px: Float32Array 3x224x224, Ergebnis: Wahrscheinlichkeit je Name
  const r = await S.run({ pixel_values: new ort.Tensor('float32', px, [1, 3, 224, 224]) }, ['pooler_output']), v = r.pooler_output.data, D = v.length, n = L.namen.length, s = new Float32Array(n);
  let nv = 0; for (let i = 0; i < D; i++) nv += v[i] * v[i]; nv = Math.sqrt(nv);
  let mx = -9; for (let k = 0; k < n; k++) { let d = 0, w = 0; for (let i = 0, j = k * D; i < D; i++, j++) { d += v[i] * W[j]; w += W[j] * W[j]; } s[k] = d / nv / Math.sqrt(w); if (s[k] > mx) mx = s[k]; }
  let sum = 0; const e = Array.from(s, x => { const y = Math.exp((x - mx) * 112); sum += y; return y; }), out = {};
  e.forEach((y, k) => { out[L.namen[k]] = Math.max(out[L.namen[k]] || 0, 0) + y / sum; });
  return Object.keys(out).map(k => [k, out[k]]).sort((a, b) => b[1] - a[1]).slice(0, 8);
}
let reihe = Promise.resolve();
onmessage = e => { const d = e.data; reihe = reihe.then(async () => { try { await laden(); if (d.px) postMessage({ t: 'da', id: d.id, r: await schau(d.px) }); } catch (x) { S = null; postMessage({ t: 'fehler', id: d.id, m: String(x && x.message || x) }); } }); };
