// Körperpunkte im Hintergrund: MoveNet (17 Punkte) läuft auf dem Gerät, kein Bild verlässt es
/* global ort */
importScripts('ort.wasm.min.js');
ort.env.wasm.numThreads = 1; ort.env.wasm.wasmPaths = new URL('./', self.location.href).href;
let S = null;
async function laden() {
  const url = new URL('koerper.onnx', self.location.href).href; let c = null, r = null; try { c = await caches.open('ht-ki-1'); r = await c.match(url); } catch (e) {}
  let b; if (r) b = await r.arrayBuffer(); else {
    const f = await fetch(url); if (!f.ok) throw new Error('laden'); const teile = [], rd = f.body.getReader(); let n = 0; for (;;) { const { done, value } = await rd.read(); if (done) break; teile.push(value); n += value.length; postMessage({ t: 'laden', p: Math.min(99, Math.round(n / 9413268 * 100)) }); }
    const u = new Uint8Array(n); let o = 0; for (const x of teile) { u.set(x, o); o += x.length; } if (n < 9e6) throw new Error('laden'); if (c) try { await c.put(url, new Response(u.slice(0))); } catch (e) {} b = u.buffer;
  }
  S = await ort.InferenceSession.create(new Uint8Array(b), { executionProviders: ['wasm'] }); await S.run({ input: new ort.Tensor('int32', new Int32Array(110592), [1, 192, 192, 3]) }); postMessage({ t: 'bereit' });
}
const start = laden().catch(e => { postMessage({ t: 'fehler', m: String(e && e.message || e) }); throw e; }); start.catch(() => {});
onmessage = async e => {
  try { await start; const d = new Uint8Array(e.data.px), x = new Int32Array(110592); for (let i = 0, j = 0; i < d.length; i += 4) { x[j++] = d[i]; x[j++] = d[i + 1]; x[j++] = d[i + 2]; }
    const r = await S.run({ input: new ort.Tensor('int32', x, [1, 192, 192, 3]) }), m = { t: 'da', id: e.data.id, r: Array.from(r.output_0.data) };
    // Kopfüber (Handstand): dasselbe Bild noch einmal auf den Kopf gedreht, die App nimmt das bessere Ergebnis
    if (e.data.um) { const u = new Int32Array(110592); for (let i = 0, j = 110589; i < 110592; i += 3, j -= 3) { u[i] = x[j]; u[i + 1] = x[j + 1]; u[i + 2] = x[j + 2]; } const q = (await S.run({ input: new ort.Tensor('int32', u, [1, 192, 192, 3]) })).output_0.data; m.r2 = Array.from(q, (v, i) => i % 3 === 2 ? v : 1 - v); }
    postMessage(m); } catch (x) { if (S) postMessage({ t: 'fehler', id: e.data.id, m: String(x && x.message || x) }); }
};
