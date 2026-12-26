// Balance: Frogstand, Handstand, Planche
B.kr = {
  ger: [], sicht: [62, 10], mu: [['schulter', 1], ['trizeps', .6], ['bauch', .5]],
  h: {
    hock: { b: 40, r: 26, k: 30, a: [262, 12, 284, 6], bein: [2, 34, 232, -6], hand: bo(.23, 0), fuss: ballen(.12, -.37, -48, { d: 16 }), anker: 'H', passe: [['arme', 'huefte', .44]] },
    vor: { b: 24, r: -4, k: 26, a: [222, 20, 290, 0], bein: [330, 40, 210, -20], hand: bo(.23, 0), fuss: ballen(.10, -.50, -70, { d: 8 }), anker: 'H', knieArm: .8, passe: [['rumpf', 'knie', .8], ['arme', 'lot', -.05, 40]] },
    eins: { von: 'vor', fussL: 'p', beinL: [330, 40, 168, -34], passe: [['rumpf', 'knie', .8], ['arme', 'lot', .0, 40]] },
    frei: { von: 'vor', fuss: 'p', bein: [330, 40, 162, -34], k: 34, passe: [['rumpf', 'knie', .8], ['arme', 'lot', .035, 40]] }
  },
  ab: [['hock', 0, .8, 0], ['vor', 1.4, .5, 0], ['eins', .9, .5, 1], ['frei', .8, 2.4, 2]],
  zeig: [[0, 'knieL', 'Knie an die Oberarme'], [1, 'fussL', 'Erst einen Fuß lösen'], [2, 'fingerL', 'Mit den Fingern bremsen'], [2, 'blick', 'Blick vor die Hände']],
  falsch: { text: 'Du springst hinein, statt dich vorzulehnen.', h: { frei: { passe: [['rumpf', 'knie', .8], ['arme', 'lot', -.07, 40]] } }, zeig: [[2, 'schulterL', 'Schultern weiter nach vorn']] }, eng: .3
};
B.krz = {
  ger: [], sicht: [62, 10], mu: [['schulter', 1], ['trizeps', .5], ['bauch', .5]],
  h: {
    hock: Object.assign({}, B.kr.h.hock, { passe: [['arme', 'huefte', .46]] }),
    knie: Object.assign({}, B.kr.h.vor, { passe: [['rumpf', 'knie', .8], ['arme', 'lot', -.12, 40]] }),
    lehn: { von: 'knie', k: 30, passe: [['rumpf', 'knie', .8], ['arme', 'lot', -.02, 40]] }
  },
  ab: [['hock', 0, .9, 0], ['knie', 1.2, .6, 1], ['lehn', 1.1, 2.5, 2], ['knie', 1, 0, 2], ['hock', 1.1, .3, 2]],
  zeig: [[0, 'handL', 'Hände schulterbreit'], [1, 'knieL', 'Knie außen an die Oberarme'], [2, 'schulterL', 'Langsam vorlehnen'], [2, 'zehenL', 'Zehen bleiben unten']],
  falsch: { text: 'Der Blick geht zu den Füßen.', h: { lehn: { k: -58 } }, zeig: [[2, 'blick', 'Schau vor die Hände']] }, eng: .3
};

/* Mit dem Bauch zur Wand: Hände und Füße laufen. Die Wand ist bei z = 0. Gerechnet wird mit gekippter Welt (g), dann passen die Höhen an der Wand auch für die Frau.
   Geschrieben wird mit normalen Winkeln und Orten, wand() rechnet um */
const wand = p => { const o = Object.assign({}, p, { g: [90, 0, 0] }); for (const k in p) if (/^[brk]$/.test(k)) o[k] = p[k] + 90; else if (/^(a|bein)[LR]?$/.test(k)) o[k] = [p[k][0] + 90, p[k][1], p[k][2] + 90, p[k][3]]; return o; };
const wh = (x, z, y) => ({ typ: 'boden', p: [x, z, -(y || 0)], a: 90, d: 0 }), wb = (x, z, a) => ({ typ: 'ballen', p: [x, z, 0], a: a + 90, d: 0, zeh: 90 }), wf = (x, y, a, weg) => ({ typ: 'ballen', p: [x, .03 + (weg || 0), -y], a: a + 90, d: 0, zeh: 0 }); // Hand am Boden, Fuß am Boden, Fuß an der Wand
/* Laufen in Stufen: je Stufe [Hand links, Hand rechts, Fuß links, Fuß rechts], Hände = Abstand zur Wand, Füße = Höhe an der Wand (0 = am Boden).
   Der Rumpf richtet sich so, dass das längere Bein fast gestreckt ist. Zwischen zwei Stufen hebt sich, was sich bewegt */
function lauf(L) {
  const ARM = .547, RUMPF = .53, BEIN = .862, RA = Math.PI / 180, w = (z, y) => (Math.atan2(y, z) / RA + 360) % 360, H = [], kl = (v, a, b) => Math.max(a, Math.min(b, v)), m = (a, b) => (a + b) / 2;
  const knoechel = (y, a, weg) => [(y ? .03 : .1) + (weg || 0) - .132 * Math.cos(a * RA) - .067 * Math.sin(a * RA), y - .132 * Math.sin(a * RA) + .067 * Math.cos(a * RA) + .02], neig = (y, l) => y ? kl(l + 80, 225, 262) : kl(l + 80, 280, 300), sz = q => m(q[0], q[1]) - .07;
  const huefte = (q, b) => [sz(q) - RUMPF * Math.cos(b * RA), .575 - RUMPF * Math.sin(b * RA)], fuss = (h, y, weg) => { let a = 250, f; for (let j = 0; j < 4; j++) { f = knoechel(y, a, weg); a = neig(y, w(f[0] - h[0], f[1] - h[1])); } return { a, l: w(f[0] - h[0], f[1] - h[1]), f }; };
  const neigung = (q, y) => { let b = 340; for (let i = 0; i < 6; i++) { const f = fuss(huefte(q, b), y).f, d = [f[0] - sz(q), f[1] - .575], l = Math.hypot(...d); b = w(...d) + 180 - Math.acos(kl((RUMPF * RUMPF + l * l - BEIN * BEIN) / (2 * RUMPF * l), -1, 1)) / RA; } return b; };
  const bau = (q, b, ho, weg, st) => {
    const h = huefte(q, b), F = [0, 1].map(i => fuss(h, q[2 + i] || (weg[i] ? .001 : 0), weg[i])), arm = i => { const x = 270 + Math.asin((q[i] - .07 - sz(q)) / ARM) / RA; return [x, 3, x, 3]; }, bein = i => [F[i].l + 40, 1, F[i].l - 40, 1], fu = i => q[2 + i] || weg[i] ? wf(.115, q[2 + i], F[i].a, weg[i]) : wb(.115, .1, F[i].a);
    return wand({ b: b + 2, r: b - 3, k: b + 4, aL: arm(0), aR: arm(1), beinL: bein(0), beinR: bein(1), handL: wh(.22, q[0], ho[0]), handR: wh(.22, q[1], ho[1]), fussL: fu(0), fussR: fu(1), anker: st });
  };
  const S = L.map(q => ({ q, b: Math.min(neigung(q, q[2]), neigung(q, q[3])) }));
  S.forEach((s, i) => { if (i) { const p = S[i - 1], n = j => p.q[j] !== s.q[j], q = s.q.map((v, j) => m(p.q[j], v)); H.push(bau(q, Math.min(m(p.b, s.b), neigung(q, q[2]), neigung(q, q[3])), [n(0) ? .05 : 0, n(1) ? .05 : 0], [n(2) ? .09 : 0, n(3) ? .09 : 0], n(0) ? 'HR' : n(1) ? 'HL' : 'H')); } H.push(bau(s.q, s.b, [0, 0], [0, 0], 'H')); });
  return H;
}
const nenne = (H, n) => Object.fromEntries(H.map((p, i) => [n + i, p])), rauf = (n, t) => Array.from({ length: n - 1 }, (x, i) => ['h' + (i + 1), t, 0, 0]), runter = (n, t, s) => Array.from({ length: n }, (x, i) => ['h' + (n - 1 - i), t, i === n - 1 ? .4 : 0, s]);
const WEG = lauf([[1.44, 1.44, 0, 0], [1.44, 1.44, .45, 0], [1.44, 1.44, .45, .85], [1.44, 1.44, 1.2, .85], [1.2, 1.44, 1.2, 1.45], [1.2, .98, 1.7, 1.45], [.98, .98, 1.7, 1.7]]);
B.wand = {
  ger: [['wand', { z: 0, r: -1 }]], sicht: [66, 6], mu: [['schulter', 1], ['bauch', .5], ['trizeps', .5]], lehnt: 1,
  h: Object.assign(nenne(WEG, 'h'), {
    schraeg: wand({ b: 309, r: 306, k: 318, a: [270, 3, 270, 3], bein: [128, 0, 128, 0], hand: wh(.22, .98), fuss: wf(.115, 1.7, 225), anker: 'F', passe: [['alles', 'arm', .997]] })
  }),
  ab: [['h0', 0, .8, 0], ...rauf(WEG.length, .3307), ['schraeg', .4, 3, 1], ...runter(WEG.length, .3307, 2)],
  zeig: [[0, 'fussL', 'Mit den Füßen hochlaufen'], [1, 'schulterL', 'Boden wegdrücken'], [1, 'bauch', 'Bauch zur Wand'], [2, 'fussL', 'Langsam herunterlaufen']],
  falsch: { text: 'Hohlkreuz und gebeugte Arme.', h: { schraeg: wand({ b: 326, r: 292, a: [240, 20, 300, 0] }) }, zeig: [[1, 'huefte', 'Bauch und Po fest machen'], [1, 'ellbogenL', 'Arme strecken']] }
};
