// Prüft sw.js ohne Browser: node werkstatt/tests/neu33/sw.mjs
import fs from 'fs'; import vm from 'vm'; import path from 'path'; import { fileURLToPath } from 'url';
const Q = path.join(path.dirname(fileURLToPath(import.meta.url)), '../../../sw.js'), H = {}, S = new Map(); let netz = true, log = [], schlecht = 0;
const ok = (g, t, m) => { console.log((g ? 'ok     ' : 'FEHLER ') + t, g ? '' : JSON.stringify(m || '')); if (!g) schlecht++; };
const url = x => typeof x === 'string' ? new URL(x, 'https://a.de/H/').href : x.url, ohne = u => u.split('?')[0];
const fach = n => { if (!S.has(n)) S.set(n, new Map()); const m = S.get(n); return { match: async (r, o) => { const u = url(r); for (const [k, v] of m) if (o && o.ignoreSearch ? ohne(k) === ohne(u) : k === u) return v.clone(); }, put: async (r, v) => { m.set(url(r), v); }, addAll: async L => { for (const f of L) m.set(url(f), new Response('neu ' + f)); } }; };
const caches = { open: async n => fach(n), keys: async () => [...S.keys()], delete: async n => S.delete(n), match: async (r, o) => { for (const n of o && o.cacheName ? [o.cacheName] : S.keys()) if (S.has(n)) { const h = await fach(n).match(r, o); if (h) return h; } } };
const fetch = async r => { log.push(url(r)); if (!netz) throw new TypeError('kein Netz'); return new Response('netz ' + url(r)); };
const self = { addEventListener: (n, f) => { H[n] = f; }, skipWaiting: async () => {}, clients: { claim: async () => {} } };
vm.runInNewContext(fs.readFileSync(Q, 'utf8'), { self, caches, fetch, URL, Response, Promise, setTimeout, location: { origin: 'https://a.de' }, console });
const los = async (n, x = {}) => { const W = []; await H[n]({ waitUntil: p => W.push(p), ...x }); await Promise.all(W); };
const hol = async (u, mode = 'no-cors') => { let p = null; H.fetch({ request: { url: u, method: 'GET', mode }, respondWith: x => { p = x; } }); if (!p) return null; try { const r = await p, t = await r.text(); await new Promise(f => setTimeout(f, 20)); return t; } catch (e) { return 'Fehler'; } };
S.set('heimtraining-v32', new Map()); S.set('htest-v3', new Map()); S.set('ht-ki-1', new Map([['x', 1]])); await los('install'); await los('activate');
ok(!S.has('heimtraining-v32') && S.has('htest-v3') && S.has('ht-ki-1'), 'Nur der alte Speicher der eigenen Seite wird gelöscht', [...S.keys()]);
const K = 'https://a.de/H/ki/'; ok(await hol(K + 'arbeiter2.js') === 'netz ' + K + 'arbeiter2.js', 'Programm der Bilderkennung kommt frisch aus dem Netz'); ok(await hol(K + 'modell-0') === null && await hol(K + 'koerper.onnx') === null, 'Große Dateien bleiben bei der Bilderkennung selbst');
ok(await hol('https://a.de/H/v.txt') === null, 'Versionsnummer kommt nie aus dem Speicher'); ok(await hol('https://b.de/x.js') === null, 'Fremde Seiten bleiben unberührt'); await hol('https://a.de/H/?x=1', 'navigate');
netz = false; ok(await hol(K + 'arbeiter2.js?1') === 'netz ' + K + 'arbeiter2.js', 'Ohne Netz startet die Bilderkennung aus dem Speicher'); ok(await hol(K + 'koerper.js') === 'Fehler', 'Ohne Netz und nie geladen: ehrlicher Fehler'); ok(/^netz /.test(await hol('https://a.de/H/?y=2', 'navigate')), 'Ohne Netz öffnet sich die App aus dem Speicher');
console.log('Fehler:', schlecht); process.exit(schlecht ? 1 : 0);
