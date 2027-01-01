// Prüfstand für den Kamera-Coach: node werkstatt/coach/test.mjs [-v] [übungen …]
// Spielt echte Messwerte der Körpererkennung (daten.json.gz) durch den Code aus index.html. Richtig ausgeführt darf es in höchstens einem von vier Filmen Tadel geben (verwackelte Erkennung), der eingebaute Fehler muss auffallen
import fs from 'node:fs'; import zlib from 'node:zlib';
const hier = new URL('.', import.meta.url), L = fs.readFileSync(new URL('../../index.html', hier), 'utf8'), i = L.indexOf('const KAMX = {'), j = L.indexOf('/* ---------- Kamera zählt mit', i);
const X = new Function(L.slice(i, j) + ';return {KSK,SkillCoach,kGuete,KCH};')(), D = JSON.parse(zlib.gunzipSync(fs.readFileSync(new URL('daten.json.gz', hier))));
const laut = process.argv.includes('-v'), nur = process.argv.slice(2).filter(a => a !== '-v'), P = a => Array.from({ length: 17 }, (_, n) => ({ x: a[n * 3] / 1000, y: a[n * 3 + 1] / 1000, c: a[n * 3 + 2] / 1000 }));
// Diese Fehler sieht eine Kamera von der Seite nicht sicher. Der Coach behauptet dann auch nichts
const BLIND = { fuss: 'Bein hilft mit', bogen: 'gestreckter Arm verdeckt', einh: 'Körper dreht auf', ein: 'Schulter dreht auf', hs: 'Müdigkeit', hp: 'Hohlkreuz kaum sichtbar', lse: 'Knie verdeckt', flr: 'Schwung', bla: 'Hohlkreuz angehockt', ble: 'Hüfte dreht', krz: 'Blick', plr: 'Hüfte sinkt kaum', knie: 'Knie nach innen', pi: 'runder Rücken', pis: 'Knie nach innen', pih: 'Ferse', pin: 'letztes Stück', beinh: 'Hohlkreuz', mus: 'ein Ellbogen zuerst', mu: '' };
function lauf(k, r) {
  const c = new X.SkillCoach(k), x = X.KSK[k], E = r.E.map(z => { const a = P(z[1]), b = P(z[2]); return [z[0], x.um && X.kGuete(b) > X.kGuete(a) ? b : a]; }), S = []; let t = 1;
  for (let u = 0; u < (x.t ? 1 : 3); u++) for (let i = 0; i < E.length - 1; i++) for (let n = 0; n < 4; n++) { const w = n / 4, [a, b] = [E[i], E[i + 1]]; t += (b[0] - a[0]) / r.hz / 4; const e = c.nimm(a[1].map((p, j) => ({ x: p.x + (b[1][j].x - p.x) * w, y: p.y + (b[1][j].y - p.y) * w, c: p.c + (b[1][j].c - p.c) * w })), t); if (e.sag) S.push(t.toFixed(1) + ' ' + e.sag); }
  return [c.ergebnis(), S];
}
let fehler = 0, n = 0, sieht = 0, kann = 0;
for (const k of Object.keys(X.KSK)) {
  if (nur.length && !nur.includes(k)) continue; if (!X.KCH[X.KSK[k].h]) { console.log('FEHLER', k, 'ohne Aufstell-Hinweis'); fehler++; } if (!D[k]) { console.log(k, 'ohne Messwerte'); continue; }
  const t = { r: [], f: [] }; for (const r of D[k]) { const [z, S] = lauf(k, r), schlimm = Math.min(100, ...z.punkte.map(p => p.gut)); t[r.f ? 'f' : 'r'].push({ r, z, S, schlimm, da: z.t ? z.versuche : z.n }); n++; }
  const g = t.r.filter(x => x.schlimm >= 65 && x.da).length, s = t.f.filter(x => x.schlimm < 70 || !x.da).length; kann += BLIND[k] === undefined ? 1 : 0; if (BLIND[k] === undefined && s * 2 >= t.f.length) sieht++;
  const ok = g * 4 >= t.r.length * 3 && (BLIND[k] !== undefined || !t.f.length || s * 2 >= t.f.length); if (!ok) fehler++;
  if (!ok || laut) { console.log(ok ? 'ok    ' : 'FEHLER', k, `richtig ohne Tadel ${g}/${t.r.length}, Fehler erkannt ${s}/${t.f.length}`); for (const a of ['r', 'f']) for (const x of t[a]) console.log('   ', a === 'r' ? 'richtig' : 'falsch ', x.r.art + x.r.dreh, x.z.t ? x.z.best.toFixed(1) + ' s' : x.z.n + 'x', x.z.sauber + ' %', x.z.punkte.filter(p => p.gut < 90).map(p => p.n + ' ' + p.gut).join(', '), laut ? '| ' + x.S.join(' / ') : ''); }
}
console.log(`${n} Durchläufe, ${sieht} von ${kann} sichtbaren Fehlern erkannt, ${Object.keys(BLIND).length} bewusst nicht geprüft, ${fehler} Fehler`); process.exit(fehler ? 1 : 0);
