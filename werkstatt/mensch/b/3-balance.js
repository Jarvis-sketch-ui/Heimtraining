// Balance: Frogstand, Handstand, Planche
B.kr = {
  ger: [], sicht: [62, 10], mu: [['schulter', 1], ['trizeps', .6], ['bauch', .5]],
  h: {
    hock: { b: 40, r: 26, k: 34, a: [262, 12, 284, 6], bein: [2, 34, 232, -6], hand: bo(.23, 0), fuss: ballen(.12, -.37, -48, { d: 16 }), anker: 'H', passe: [['rumpf', 'huefte', .36]] },
    vor: { b: 24, r: -4, k: 26, a: [222, 19.5, 290, 0], bein: [330, 40, 210, -20], hand: bo(.23, 0), fuss: ballen(.10, -.50, -70, { d: 8 }), anker: 'H', knieArm: .8, passe: [['rumpf', 'knie', .8], ['arme', 'lot', -.05, 40]] },
    eins: { von: 'vor', fussL: 'p', beinL: [330, 40, 168, -34], passe: [['rumpf', 'knie', .8], ['arme', 'lot', .0, 40]] },
    frei: { von: 'vor', fuss: 'p', bein: [330, 40, 162, -34], k: 34, passe: [['rumpf', 'knie', .8], ['arme', 'lot', .035, 40]] }
  },
  ab: [['hock', 0, .8, 0], ['vor', 1.4, .5, 0], ['eins', .9, .5, 1], ['frei', .8, 2.4, 2], ['vor', .9, .25, 2], ['hock', 1.1, .3, 2]],
  zeig: [[0, 'knieL', 'Knie an die Oberarme'], [1, 'fussL', 'Erst einen Fuß lösen'], [2, 'fingerL', 'Mit den Fingern bremsen'], [2, 'blick', 'Blick vor die Hände']],
  falsch: { text: 'Du springst hinein, statt dich vorzulehnen.', h: { frei: { passe: [['rumpf', 'knie', .8], ['arme', 'lot', -.07, 40]] } }, zeig: [[2, 'schulterL', 'Schultern weiter nach vorn']] }, eng: .2
};
B.krz = {
  ger: [], sicht: [62, 10], mu: [['schulter', 1], ['trizeps', .5], ['bauch', .5]],
  h: {
    hock: B.kr.h.hock,
    knie: Object.assign({}, B.kr.h.vor, { passe: [['rumpf', 'knie', .8], ['arme', 'lot', -.12, 40]] }),
    lehn: { von: 'knie', k: 30, passe: [['rumpf', 'knie', .8], ['arme', 'lot', -.02, 40]] }
  },
  ab: [['hock', 0, .9, 0], ['knie', 1.2, .6, 1], ['lehn', 1.1, 2.5, 2], ['knie', 1, 0, 2], ['hock', 1.1, .3, 2]],
  zeig: [[0, 'handL', 'Hände schulterbreit'], [1, 'knieL', 'Knie außen an die Oberarme'], [2, 'schulterL', 'Langsam vorlehnen'], [2, 'zehenL', 'Zehen bleiben unten']],
  falsch: { text: 'Der Blick geht zu den Füßen.', h: { lehn: { k: -58 } }, zeig: [[2, 'blick', 'Schau vor die Hände']] }, eng: .2
};

/* Mit dem Bauch zur Wand: Hände und Füße laufen. Die Wand ist bei z = 0. Gerechnet wird mit gekippter Welt (g), dann passen die Höhen an der Wand auch für die Frau.
   Geschrieben wird mit normalen Winkeln und Orten, wand() rechnet um */
const wand = p => { const o = Object.assign({}, p, { g: [90, 0, 0] }); for (const k in p) if (/^[brk]$/.test(k)) o[k] = p[k] + 90; else if (/^(a|bein)[LR]?$/.test(k)) o[k] = [p[k][0] + 90, p[k][1], p[k][2] + 90, p[k][3]]; return o; };
const wh = (x, z, y) => ({ typ: 'boden', p: [x, z, -(y || 0)], a: 90, d: 0, e: [.5, -1, 0] }), wb = (x, z, a) => ({ typ: 'ballen', p: [x, z, 0], a: a + 90, d: 0, zeh: 90 }), wf = (x, y, a, weg) => ({ typ: 'ballen', p: [x, .03 + (weg || 0), -y], a: a + 90, d: 0, zeh: 0 }); // Hand am Boden, Fuß am Boden, Fuß an der Wand
/* Laufen in Stufen: je Stufe [Hand links, Hand rechts, Fuß links, Fuß rechts, Abstand Hüfte bis Knöchel], Hände = Abstand zur Wand, Füße = Höhe an der Wand (0 = am Boden).
   Der Rumpf richtet sich so, dass das längere Bein fast gestreckt ist. Zwischen zwei Stufen hebt sich, was sich bewegt */
function lauf(L) {
  const ARM = .547, RUMPF = .53, RA = Math.PI / 180, w = (z, y) => (Math.atan2(y, z) / RA + 360) % 360, H = [], kl = (v, a, b) => Math.max(a, Math.min(b, v)), m = (a, b) => (a + b) / 2;
  const knoechel = (y, a, weg) => [(y ? .03 : .1) + (weg || 0) - .132 * Math.cos(a * RA) - .067 * Math.sin(a * RA), y - .132 * Math.sin(a * RA) + .067 * Math.cos(a * RA) + .02], neig = (y, l) => y ? kl(l + 80, 225, 262) : kl(l + 80, 280, 300), sz = q => m(q[0], q[1]) - .07;
  const huefte = (q, b) => [sz(q) - RUMPF * Math.cos(b * RA), .575 - RUMPF * Math.sin(b * RA)], fuss = (h, y, weg) => { let a = 250, f; for (let j = 0; j < 4; j++) { f = knoechel(y, a, weg); a = neig(y, w(f[0] - h[0], f[1] - h[1])); } return { a, l: w(f[0] - h[0], f[1] - h[1]), f }; };
  const neigung = (q, y) => { let b = 340; for (let i = 0; i < 6; i++) { const f = fuss(huefte(q, b), y).f, d = [f[0] - sz(q), f[1] - .575], l = Math.hypot(...d); b = w(...d) + 180 - Math.acos(kl((RUMPF * RUMPF + l * l - q[4] * q[4]) / (2 * RUMPF * l), -1, 1)) / RA; } return b; };
  const bau = (q, b, ho, weg, st) => {
    const h = huefte(q, b), F = [0, 1].map(i => fuss(h, q[2 + i] || (weg[i] ? .001 : 0), weg[i])), arm = i => { const x = 270 + Math.asin((q[i] - .07 - sz(q)) / ARM) / RA; return [x, 3, x, 3]; }, bein = i => [F[i].l + 40, 1, F[i].l - 40, 1], fu = i => q[2 + i] || weg[i] ? wf(.115, q[2 + i], F[i].a, weg[i]) : wb(.115, .1, F[i].a);
    return wand({ b: b + 2, r: b - 3, k: b + 4, aL: arm(0), aR: arm(1), beinL: bein(0), beinR: bein(1), handL: wh(.22, q[0], ho[0]), handR: wh(.22, q[1], ho[1]), fussL: fu(0), fussR: fu(1), anker: st });
  };
  const steil = q => Math.max(neigung(q, q[2]), neigung(q, q[3])), S = L.map(q => q[4] ? q : [...q, .842]).map(q => ({ q, b: steil(q) }));
  S.forEach((s, i) => { if (i) { const p = S[i - 1], n = j => p.q[j] !== s.q[j], q = s.q.map((v, j) => m(p.q[j], v)); H.push(bau(q, Math.max(m(p.b, s.b), steil(q)), [n(0) ? .05 : 0, n(1) ? .05 : 0], [n(2) ? .09 : 0, n(3) ? .09 : 0], n(0) ? 'HR' : n(1) ? 'HL' : 'H')); } H.push(bau(s.q, s.b, [0, 0], [0, 0], 'H')); });
  return H;
}
const nenne = (H, n) => Object.fromEntries(H.map((p, i) => [n + i, p])), rauf = (n, t, k = 'h') => Array.from({ length: n - 1 }, (x, i) => [k + (i + 1), t, 0, 0]), runter = (n, t, s, k = 'h') => Array.from({ length: n }, (x, i) => [k + (n - 1 - i), t, i === n - 1 ? .4 : 0, s]);
const WEG = lauf([[1.42, 1.42, 0, 0], [1.42, 1.42, .4, 0], [1.42, 1.42, .4, .76], [1.42, 1.42, 1.04, .76], [1.42, 1.24, 1.04, 1.26], [1.16, 1.24, 1.42, 1.26], [1.16, 1.04, 1.42, 1.58, .81], [1.04, 1.04, 1.59, 1.59]]);
const SCHRAEG = wand({ b: 309, r: 306, k: 318, a: [270, 3, 270, 3], bein: [128, 0, 128, 0], hand: wh(.22, 1.04), fuss: wf(.115, 1.59, 225), anker: 'F', passe: [['alles', 'arm', .997]] });
B.wand = {
  ger: [['wand', { z: 0, r: -1 }]], sicht: [70, 6], mu: [['schulter', 1], ['bauch', .5], ['trizeps', .5]], lehnt: 1,
  h: Object.assign(nenne(WEG, 'h'), { schraeg: SCHRAEG }),
  ab: [['h0', 0, .8, 0], ...rauf(WEG.length, .3507), ['schraeg', .4, 3, 1], ...runter(WEG.length, .3807, 2)],
  zeig: [[0, 'fussL', 'Mit den Füßen hochlaufen'], [1, 'schulterL', 'Boden wegdrücken'], [1, 'bauch', 'Bauch zur Wand'], [2, 'fussL', 'Langsam herunterlaufen']],
  falsch: { text: 'Hohlkreuz und gebeugte Arme.', h: { schraeg: wand({ b: 290, r: 330, k: 344, a: [238, 26, 300, 0], bein: [118, 0, 118, 0], passe: [['alles', 'arm', .94]] }) }, zeig: [[1, 'huefte', 'Bauch und Po fest machen'], [1, 'ellbogenL', 'Arme strecken']] }
};
const NAH = lauf([[1.04, 1.04, 1.59, 1.59], [1.04, .82, 1.59, 1.59, .83], [.64, .82, 1.72, 1.59, .825], [.64, .47, 1.72, 1.85], [.295, .47, 1.88, 1.85], [.295, .295, 1.88, 1.88, .86]]), FERN = lauf([[1.04, 1.04, 1.59, 1.59], [1.04, .8, 1.59, 1.59, .82], [.54, .8, 1.72, 1.59, .815], [.54, .54, 1.72, 1.84, .83], [.54, .54, 1.87, 1.87, .85]]);
B.hsb = {
  ger: [['wand', { z: 0, r: -1 }]], sicht: [70, 6], mu: [['schulter', 1], ['bauch', .6], ['trizeps', .5], ['unterarm', .5]], lehnt: 1,
  h: Object.assign(nenne(NAH, 'h'), {
    schraeg: SCHRAEG, steh: wand({ b: 273.8, r: 270.8, k: 304, a: [273.8, 3, 273.8, 3], bein: [94.8, .5, 94.8, .5], hand: wh(.22, .295), fuss: 'p', s: [8, 0] })
  }),
  ab: [['schraeg', 0, .8, 0], ...rauf(NAH.length, .3507), ['steh', .7, 1.8, 1], ['steh', 0, 1.6, 2], ...runter(NAH.length, .3507, 2).slice(0, -1), ['schraeg', .4, .4, 2]],
  zeig: [[0, 'handL', 'Hände laufen zur Wand'], [1, 'schulterL', 'Schultern zu den Ohren'], [1, 'huefte', 'Rippen rein, Po fest'], [2, 'blick', 'Blick zwischen die Hände']],
  falsch: {
    text: 'Hohlkreuz.', h: Object.assign(nenne(FERN, 'f'), { steh: wand({ b: 262, r: 306, k: 332, a: [272, 3, 272, 3], bein: [110, 1, 96, 1], hand: wh(.22, .54), fuss: wf(.115, 1.87, 225) }) }),
    ab: [['schraeg', 0, .8, 0], ...rauf(FERN.length, .3507, 'f'), ['steh', .7, 1.8, 1], ['steh', 0, 1.6, 2], ...runter(FERN.length, .3507, 2, 'f').slice(0, -1), ['schraeg', .4, .4, 2]],
    zeig: [[1, 'huefte', 'Rippen rein, Po fest'], [2, 'bauch', 'Bauch fest machen']], sicht: [84, 5]
  }
};
B.zeh = {
  ger: [['wand', { z: 0, r: -1 }]], sicht: [84, 5], mu: [['unterarm', 1], ['schulter', 1], ['bauch', .5]], lehnt: 1,
  h: {
    steh: wand({ b: 272.2, r: 269.2, k: 303, a: [272.2, 3, 272.2, 3], bein: [93.2, .5, 93.2, .5], hand: wh(.22, .235), fuss: 'p', s: [8, 0] }),
    frei: wand({ b: 270, r: 266, k: 302, a: [270, 3, 270, 3], bein: [94, .5, 94, .5], hand: wh(.22, .235), fuss: 'p', s: [8, 0], passe: [['alles', 'lot', .2]] })
  },
  ab: [['steh', 0, 1.2, 0], ['frei', 1.1, .6, 1], ['frei', 0, 1.8, 2], ['steh', 1.1, .5, 2]],
  zeig: [[0, 'zehenL', 'Zehen an der Wand'], [1, 'fingerL', 'Finger in den Boden drücken'], [1, 'zehenL', 'Zehen lösen sich'], [2, 'zehenL', '2 Sekunden frei stehen']],
  falsch: { text: 'Du stößt dich mit den Füßen ab.', h: { frei: wand({ b: 262, r: 274, k: 306, a: [271, 3, 271, 3], beinL: [84, 1, 58, 1], beinR: [90, 1, 48, 1], passe: 0 }) }, ab: [['steh', 0, 1.2, 0], ['frei', .4, .9, 1, 'schnell'], ['steh', .8, .8, 2]], zeig: [[1, 'zehenL', 'Nicht abstoßen'], [2, 'fingerL', 'Nur mit den Fingern steuern']] }
};
/* Aufschwingen: ein Bein vorn, eins hinten, erst schwingt das hintere Bein hoch, dann folgt das andere. Zurück auf demselben Weg */
const SCHWUNG = {
  ansatz: { b: 318, r: 315, k: 330, a: [278, 3, 278, 3], beinL: [262, 1, 214, 1], beinR: [300, 2, 240, 2], hand: bo(.22, 0), fussL: ballen(.11, -.96, -70, { d: 0 }), fussR: ballen(.11, -.5, -22, { d: 0 }), s: [4, 0] },
  loes: { von: 'ansatz', b: 311, r: 308, k: 325, a: [276.5, 3, 276.5, 3], beinL: [241, 1, 221, 1], fussL: 'p', fussR: ballen(.11, -.5, -36, { d: 0 }) },
  abdruck: { von: 'ansatz', b: 297, r: 294, k: 316, a: [273, 3, 273, 3], beinL: [156, 1, 148, 1], beinR: [285, 2, 235, 2], fussL: 'p', fussR: ballen(.11, -.5, -66, { d: 0 }) },
  spagat: { von: 'ansatz', b: 281, r: 278, k: 308, a: [270, 3, 270, 3], beinL: [100, 1, 95, 1], beinR: [188, 2, 168, 2], fussL: 'p', fussR: 'p', s: [8, 0] },
  oben: { b: 270, r: 268, k: 302, a: [270, 3, 270, 3], bein: [90, .5, 90, .5], hand: bo(.22, 0), fuss: 'p', s: [8, 0], passe: [['alles', 'lot', -.02]] }
};
const hoch = (s, halt) => [['loes', .26, 0, s], ['abdruck', .36, 0, s], ['spagat', .4, 0, s], ['oben', .57, halt, s]], herab = (s, halt) => [['spagat', .67, 0, s], ['abdruck', .55, 0, s], ['loes', .36, 0, s], ['ansatz', .27, halt, s]];
/* Mit dem Rücken zur Wand: die ganze Person ist umgedreht (g), so steht die Wand hinten im Bild und die Person im Licht. Zu sehen ist ihre rechte Seite */
const rueck = h => Object.fromEntries(Object.entries(h).map(([k, p]) => [k, Object.assign({}, p, { g: [0, 180, 0] })])), WAND_R = ['wand', { z: -.254, r: -1 }];
const LEHNT = { b: 264, r: 265, k: 300, a: [267, 3, 267, 3], bein: [82, 1, 82, 1], hand: bo(.22, 0), fuss: 'p', s: [8, 0] };
B.kick = {
  ger: [WAND_R], sicht: [68, 6], mu: [['schulter', 1], ['bauch', .5], ['quad', .4]], lehnt: 1, tempo: 7, ruck: 2.6,
  h: rueck(Object.assign({}, SCHWUNG, { oben: LEHNT })),
  ab: [['ansatz', 0, 1, 0], ...hoch(1, 1.4), ...herab(2, .5)],
  zeig: [[0, 'handR', 'Eine Handlänge vor die Wand'], [0, 'fussL', 'Ein Bein nach hinten'], [1, 'ferseR', 'Ferse berührt die Wand leicht'], [2, 'fussR', 'Zurück auf ein Bein']],
  falsch: { text: 'Zu viel Schwung, die Arme sind gebeugt.', h: { abdruck: { a: [244, 26, 306, -8] }, spagat: { a: [240, 28, 300, -10] }, oben: { b: 250, r: 283, k: 316, a: [250, 26, 290, -14], bein: [81, 5, 71, 5] } }, zeig: [[1, 'ellbogenR', 'Arme strecken'], [2, 'fussR', 'Weniger Schwung']], ab: [['ansatz', 0, .8, 0], ['loes', .2, 0, 1], ['abdruck', .29, 0, 1], ['spagat', .35, 0, 1], ['oben', .57, 1.4, 1], ...herab(2, .5)] }
};
B.hs = {
  ger: [], sicht: [66, 6], mu: [['schulter', 1], ['unterarm', 1], ['bauch', .5]], tempo: 6, ruck: 2.4,
  h: SCHWUNG,
  ab: [['ansatz', 0, .9, 0], ...hoch(1, 3), ...herab(2, .6)],
  zeig: [[0, 'fussL', 'Ein Bein nach hinten'], [1, 'fingerL', 'Mit den Fingern steuern'], [1, 'knieL', 'Körper lang machen'], [2, 'fussR', 'Erst einen Fuß aufsetzen']],
  falsch: { text: 'Du übst weiter, obwohl du müde bist.', h: { oben: { b: 254, r: 288, k: 312, a: [252, 24, 292, -12], beinL: [104, 6, 96, 6], beinR: [80, 8, 66, 8], s: [-6, 0], passe: [['alles', 'lot', -.01]] } }, zeig: [[1, 'ellbogenL', 'Arme knicken ein'], [1, 'huefte', 'Hohlkreuz: mach Pause']] }
};
