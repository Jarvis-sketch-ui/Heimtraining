// Nur in der Testfassung (bauen.py setzt es mit beispiel.js mitten in die App): stellt mit „-HTProbe laden1“ bis „laden7“ die Seiten für die Bilder im App Store.
// Alles ist erfunden: das Beispiel-Konto der Testseite, der Lauf geht über das Tempelhofer Feld in Berlin.
if (/^laden\d/.test(window.HT_PROBE || '')) setTimeout(function stell() {
  if (S.cfg.demo !== APP_VER + today() || $('#start')) return setTimeout(stell, 300);
  const n = +window.HT_PROBE.slice(5), t = today(); document.documentElement.classList.add('laden');
  // Heute schon etwas geschafft, sonst sind die Kreise leer
  planItems(wd(t)).slice(0, 3).forEach((it, i) => { for (let k = 0; k < (i < 2 ? it.sets : 1); k++) addEntry(t, it.x, it.target, it.id, 2); });
  S.cfg.runs = S.cfg.runs.filter(r => r.d !== t); const P = [], N = 220; let m = 0;
  for (let i = 0; i <= N; i++) { const w = i / N * 2 * Math.PI, q = 1 + .05 * Math.sin(3 * w) + .03 * Math.cos(5 * w); P.push([52.4735 + .0042 * q * Math.sin(w), 13.404 + .0142 * q * Math.cos(w), 0, 0]); if (i) m += LM.weg(P[i - 1], P[i]); P[i][2] = Math.round(m * .342); }
  const km = Math.round(m / 10) / 100, id = newId(); S.cfg.runs.push({ id, d: t, km, s: Math.round(m * .342), t: Date.now() - 36e5, g: 1, rt: 1, hm: 12, sp: Array.from({ length: Math.floor(km) }, (_, i) => 349 - i * 4 + (i % 2) * 5) }); try { localStorage.setItem(RTK(id), RTE.zu(P)); } catch (e) {}
  S.cfg.set.karte = 1; C = null; touchCfg();
  [0, () => A.tab({ t: 'today' }), () => { A.tab({ t: 'plan' }); A.guide({ x: 'pu' }); }, () => A.tab({ t: 'plan' }), () => { A.tab({ t: 'today' }); A.laufAn({ id }); }, () => A.tab({ t: 'coach' }), () => A.tab({ t: 'food' }), () => { ui.range = 90; ui.metric = 'max'; A.tab({ t: 'stats' }); }][n](); render();
  setTimeout(() => console.log('PROBE laden ' + n + ' ' + ui.tab), 1500);
}, 1500);
