// Schreibt Vergleichsdaten für den Android-Test (LaufMotorTest.kt). Nach Änderungen am Lauf-Motor neu starten.
import fs from 'fs'; import path from 'path'; import { LM, HIER } from './motor.mjs';
let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647, g = () => (rnd() + rnd() + rnd() + rnd() + rnd() + rnd() - 3) / .7071;
const G = 48.7758, C = Math.cos(G * Math.PI / 180), Z = path.join(HIER, '../../android-app/android/app/src/test/resources/lauf/'); fs.mkdirSync(Z, { recursive: true });
const weg = m => { const a = 240, b = 140; let s = m % 760; if (s < a) return [s, 0]; s -= a; if (s < b) return [a, s]; s -= b; if (s < a) return [a - s, b]; return [0, b - (s - a)]; };
const F = { gut: { km: 5, pace: 330, noise: 5, v: 1 }, ohneTempo: { km: 3, pace: 330, noise: 5 }, ampel: { km: 3, pace: 300, noise: 4, v: 1, st: [[900, 50], [1800, 40]] }, ausreisser: { km: 2, pace: 330, noise: 5, jump: .03, v: 1 }, tunnel: { km: 2, pace: 300, noise: 4, v: 1, loch: [700, 860] }, pause: { km: 3, pace: 330, noise: 4, v: 1, pau: [1000, 1300] }, gehen: { km: 1.5, pace: 700, noise: 5 },
  pausenloch: { km: 3, pace: 330, noise: 4, v: 1, st: [[900, 25]], loch: [905, 2400] }, uhr: { km: 2, pace: 330, noise: 4, v: 1, uhr: 800 } };
const erg = [];
for (const [n, o] of Object.entries(F)) { const L = LM.neu(true), Z0 = []; let t = 1.8e12, m = 0, ex = 0, ey = 0, pa = false; const st = (o.st || []).map(x => x.slice());
  while (m < o.km * 1000) { const h = st.find(x => m >= x[0] && x[1] > 0); if (h) h[1]--; else m += 1000 / o.pace; ex = ex * .97 + g() * o.noise * .243; ey = ey * .97 + g() * o.noise * .243; let [x, y] = weg(m); x += ex + g() * .4; y += ey + g() * .4; if (o.jump && rnd() < o.jump) x += 160; if (o.uhr && m > o.uhr) { o.uhr = 0; t -= 36e5; } t += 1000; if (o.loch && m > o.loch[0] && m < o.loch[1]) continue;
    if (o.pau) { const w = m > o.pau[0] && m < o.pau[1]; if (w !== pa) { pa = w; LM.pause(L, w); Z0.push(`${t - 500},,${w ? 1 : 0},0,,`); } }
    const p = { t, lat: G + y / 110574, lon: 9.18 + x / (111320 * C), acc: +(5 + rnd() * 5).toFixed(2), alt: null, spd: o.v ? +Math.max(0, (h ? 0 : 1000 / o.pace) + g() * .25).toFixed(3) : null }; LM.punkt(L, p); Z0.push([p.t, p.lat, p.lon, p.acc, '', p.spd ?? ''].join(',')); }
  fs.writeFileSync(Z + n + '.csv', Z0.join('\n') + '\n'); erg.push([n, L.m, L.ms, L.sp.join(' ')].join(';')); }
fs.writeFileSync(Z + 'soll.txt', erg.join('\n') + '\n'); console.log(erg.join('\n'));
