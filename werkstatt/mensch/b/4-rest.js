// Hebel an der Stange, Beine und Rumpf
B.knie = {
  ger: [], sicht: [58, 6], mu: [['quad', 1], ['po', 1], ['beinhinten', .5]],
  h: {
    steh: { b: 90, r: 90, k: 90, a: [300, 10, 312, 6], bein: [270, 7, 270, 5], fuss: steht(.17, 0, 16), anker: 'F' },
    tief: { von: 'steh', b: 56, r: 54, k: 82, a: [2, 5, 4, 2], bein: [12, 24, 246, 3] }
  },
  ab: [['steh', 0, .9, 0], ['tief', 1.6, .5, 1], ['steh', 1.2, .4, 2], ['tief', 1.6, .5, 1], ['steh', 1.2, .3, 2]],
  zeig: [[0, 'fussL', 'Zehen leicht nach außen'], [1, 'knieL', 'Knie über den Zehen'], [1, 'po', 'Hüfte nach hinten'], [2, 'ferseR', 'Fersen bleiben am Boden']],
  falsch: { text: 'Die Knie fallen nach innen.', h: { tief: { bein: [12, 2, 246, 16] } }, zeig: [[1, 'knieL', 'Knie nach außen drücken']], sicht: [14, 6] }
};

// ---------- Hebel an der Stange ----------
// fein: setzt zwischen zwei Haltungen Zwischenschritte, damit die Arme auch unterwegs gestreckt bleiben und der Körper unter der Stange hängt. Winkel laufen dabei genau so, wie sie als Zahl dastehen (268 bis 338 vorn herum, 268 bis 122 hinten herum)
const zwi = (x, y, t) => typeof x === 'number' && typeof y === 'number' ? x + (y - x) * t : Array.isArray(x) && Array.isArray(y) ? x.map((v, i) => zwi(v, y[i], t)) : x && y && typeof x === 'object' && typeof y === 'object' ? Object.fromEntries(Object.keys(Object.assign({}, x, y)).map(k => [k, zwi(x[k], y[k], t)])) : t < .5 ? x : y;
const ganz = (H, k) => { const q = H[k], o = q.von ? Object.assign({}, ganz(H, q.von), q, { von: null }) : Object.assign({ s: [0, 0] }, q); if (o.bein) for (const s of ['beinL', 'beinR']) if (!q[s] || !o[s]) o[s] = q[s] || o.bein; return o; };
const fein = U => {
  const mach = (H, ab, v) => { const neu = {}, aus = []; ab.forEach(([k, d, ...rest], i) => { const vor = i && ab[i - 1][0], A = i && ganz(H, vor), B = ganz(H, k), m = !i || vor === k ? 1 : Math.min(12, Math.max(4, Math.ceil(Math.abs(B.b - A.b) / 14))); if (m > 1) { for (let j = 1; j < m; j++) { const z = v + i + '_' + j; neu[z] = zwi(A, B, j / m); aus.push([z, d / m * 1.0013, 0, rest[1], rest[2]]); } } aus.push([k, m > 1 ? d / m : d, ...rest]); }); return [neu, aus]; };
  const f = U.falsch, [h, ab] = mach(U.h, U.ab, 'z'); if (f) { const H = Object.assign({}, U.h); for (const k in f.h) H[k] = Object.assign({}, U.h[k], f.h[k]); const [fh, fab] = mach(H, f.ab || U.ab, f.ab ? 'f' : 'z'); f.h = Object.assign({}, f.h, fh); if (f.ab) f.ab = fab; } U.h = Object.assign({}, U.h, h); U.ab = ab; return U;
};
// gr: Griff an der Stange, der Arm zeigt im Winkel a zur Stange. he: Arme gestreckt, sie drehen sich so, dass der Schwerpunkt genau unter der Stange liegt
const gr = a => st(.25, a, { e: [.5, -Math.cos(a * Math.PI / 180), Math.sin(a * Math.PI / 180)] });
const he = (r, a, bein, m) => Object.assign({ b: r, r, k: r - 8, a: [a, 7, a, 7], bein, hand: gr(a), s: [-12, 2], passe: [['arme', 'lot', 0, 40]] }, m);
const STANGE = [['stange', { y: 2.45, b: 1.15 }]], HOCK = [122, -2, -16, 1], OFFEN = [90, 4, -8, 2], LANG = [1, 2, 1, 2];
// Weg vom Hang in die Hocke: Knie gehen vorn hoch, dann kippt der Körper zurück
const FRONT = {
  hang: he(92, 92, [-92, 3, -98, 3], { k: 86, s: [2, 0] }),
  knie: he(100, 82, [-10, 0, -106, 1], { k: 90, s: [-10, 0] }),
  hock: he(183, 73, HOCK, { k: 172 })
};
B.flt = fein({
  ger: STANGE, sicht: [55, 4], mu: [['lat', 1], ['bauch', 1], ['unterarm', .5]],
  h: Object.assign({ aktiv: { von: 'hock', s: [-20, -2] } }, FRONT),
  ab: [['hang', 0, .7, 0], ['knie', .8, 0, 0], ['hock', 1.4, 1.4, 1], ['aktiv', .5, 1.8, 2], ['knie', 1.5, 0, 2], ['hang', .9, .4, 2]],
  zeig: [[0, 'knieL', 'Knie zur Brust'], [1, 'ruecken', 'Rücken waagerecht'], [1, 'ellbogenL', 'Arme gestreckt'], [2, 'schulterL', 'Schulterblätter nach unten']],
  falsch: { text: 'Die Arme beugen sich, der Po hängt zu tief.', h: { hock: { b: 146, r: 146, k: 136, a: [20, 26, 88, 0], hand: gr(85), bein: [92, 4, -42, 0] }, aktiv: { b: 146, r: 146, k: 136, a: [20, 26, 88, 0], hand: gr(85), bein: [92, 4, -42, 0] } }, zeig: [[1, 'po', 'Po auf Schulterhöhe'], [1, 'ellbogenL', 'Arme strecken']] }
});
B.fla = fein({
  ger: STANGE, sicht: [55, 4], mu: [['lat', 1], ['bauch', 1], ['unterarm', .5]],
  h: Object.assign({ offen: he(181, 67, OFFEN, { k: 172 }), fest: { von: 'offen', s: [-18, -2] } }, FRONT),
  ab: [['hang', 0, .5, 0], ['knie', .8, 0, 0], ['hock', 1.3, .4, 0], ['offen', .9, 1.3, 1], ['fest', .5, 1.7, 2], ['hock', .9, .1, 2], ['knie', 1.4, 0, 2], ['hang', .9, .3, 2]],
  zeig: [[0, 'knieL', 'Erst angehockt'], [1, 'knieL', 'Oberschenkel senkrecht'], [1, 'unten', 'Unterer Rücken gerade'], [2, 'ellbogenL', 'Arme bleiben gestreckt']],
  falsch: { text: 'Der Rücken bleibt rund.', h: { offen: { b: 214, r: 158, k: 146, bein: [122, 4, 0, 2] }, fest: { b: 214, r: 158, k: 146, bein: [122, 4, 0, 2] } }, zeig: [[1, 'unten', 'Rücken gerade machen'], [2, 'unten', 'Rücken gerade machen']] }
});
B.fle = fein({
  ger: STANGE, sicht: [55, 4], mu: [['lat', 1], ['bauch', 1], ['unterarm', .5]],
  h: Object.assign({ offen: he(181, 67, OFFEN, { k: 172 }), links: he(180, 62, OFFEN, { k: 171, beinL: LANG }), rechts: he(180, 62, OFFEN, { k: 171, beinR: LANG }) }, FRONT),
  ab: [['hang', 0, .5, 0], ['knie', .8, 0, 0], ['hock', 1.3, .2, 0], ['offen', .8, .4, 0], ['links', .9, 1.9, 1], ['offen', .8, .1, 2], ['rechts', .8, 1.9, 2], ['hock', 1, 0, 2], ['knie', 1.4, 0, 2], ['hang', .9, .3, 2]],
  zeig: [[0, 'knieL', 'Erst die Hüfte öffnen'], [1, 'fussL', 'Ein Bein lang strecken'], [1, 'huefte', 'Hüfte auf Schulterhöhe'], [2, 'fussR', 'Nach der Hälfte wechseln']],
  falsch: { text: 'Die Hüfte sinkt ab.', h: { links: { b: 156, r: 156, k: 146, bein: [70, 4, -30, 2], beinL: [-22, 2, -22, 2] }, rechts: { b: 156, r: 156, k: 146, bein: [70, 4, -30, 2], beinR: [-22, 2, -22, 2] } }, zeig: [[1, 'huefte', 'Hüfte höher'], [2, 'huefte', 'Hüfte höher']] }
});
B.fl = fein({
  ger: STANGE, sicht: [55, 4], mu: [['lat', 1], ['bauch', 1], ['unterarm', .5]],
  h: Object.assign({ offen: he(181, 67, OFFEN, { k: 172 }), lang: he(180, 57, LANG, { k: 172, s: [-16, 0] }) }, FRONT),
  ab: [['hang', 0, .5, 0], ['knie', .8, 0, 0], ['hock', 1.3, 0, 0], ['lang', 1.2, 1.2, 0], ['lang', 0, 1.8, 1], ['hock', 1.3, 0, 2], ['knie', 1.4, 0, 2], ['hang', .9, .4, 2]],
  zeig: [[0, 'huefte', 'Gerade und waagerecht'], [1, 'po', 'Po und Bauch fest'], [1, 'ellbogenL', 'Arme gestreckt'], [2, 'knieL', 'Anhocken, langsam zurück']],
  falsch: { text: 'Die Hüfte knickt ein.', h: { lang: { b: 158, r: 162, k: 152, bein: [24, 2, 24, 2] } }, zeig: [[0, 'huefte', 'Hüfte hoch, nicht knicken'], [1, 'huefte', 'Hüfte hoch, nicht knicken']] }
});
B.flr = fein({
  ger: STANGE, sicht: [55, 4], mu: [['lat', 1], ['bauch', 1]],
  h: Object.assign({ start: he(104, 80, [30, 4, -98, 1], { k: 96, s: [-4, 0] }) }, FRONT),
  ab: [['start', 0, .8, 0], ['hock', 1.2, .8, 1], ['start', 1.8, .5, 2], ['hock', 1.2, .8, 1], ['start', 1.8, .3, 2]],
  zeig: [[0, 'knieL', 'Knie zur Brust'], [1, 'ellbogenL', 'Arme bleiben gestreckt'], [1, 'ruecken', 'Bis in die Waagerechte'], [2, 'huefte', 'Langsam zurück']],
  falsch: { text: 'Du holst Schwung.', h: { start: { b: 74, r: 78, k: 80, bein: [-70, 4, -170, 2], passe: [['arme', 'lot', -.12, 40]] } }, zeig: [[0, 'knieL', 'Kein Schwung holen'], [2, 'knieL', 'Ruhig und langsam']] }
});

// Rückwärts durch: aus der Hocke weiter über kopfüber (270) bis Bauch nach unten (360) und in den Rückwärtshang (400). Winkel zählen einfach weiter
const HINTEN = Object.assign({}, FRONT, {
  klein: he(243, 78, [210, -3, 58, 1], { r: 182, k: 170, s: [-20, 0] }), // ganz klein machen, damit die Füße zwischen den Armen unter der Stange durchpassen
  durch: he(253, 82, [220, -3, 80, 1], { r: 192, k: 178, s: [-22, 0] }),
  unten: he(274, 86, [239, -3, 101, 1], { r: 214, k: 199, s: [-20, 0] }),
  kopf: he(284, 88, [222, -2, 84, 1], { r: 264, k: 250, s: [-8, 0], a: [88, 9, 88, 9] }),
  bock: he(362, 113, [300, 3, 172, 0], { r: 358, k: 366, s: [-8, 0] })
}), BOFFEN = [272, 3, 182, 2], BLANG = [180, 2, 180, 2];
// rein und raus: der ganze Weg vom Hang durch bis kopfüber und wieder zurück, f = Tempo (größer ist langsamer)
const rein = (f, halt) => [['knie', .85 * f, 0, 0], ['hock', 1.05 * f, 0, 0], ['klein', .6 * f, 0, 0], ['durch', .4 * f, 0, 0], ['unten', .25 * f, 0, 0], ['kopf', .35 * f, halt || 0, 0]];
const raus = f => [['kopf', 1.2 * f, 0, 2], ['unten', .35 * f, 0, 2], ['durch', .25 * f, 0, 2], ['klein', .4 * f, 0, 2], ['hock', .6 * f, 0, 2], ['knie', 1.15 * f, 0, 2], ['hang', .9 * f, .4, 2]];
const TIEF = he(393, 102, [268, 2, 262, 2], { r: 397, k: 394, s: [-6, 0] });
B.ghang = fein({
  ger: STANGE, sicht: [125, 4], mu: [['schulter', 1], ['brust', .5], ['unterarm', .5]],
  h: Object.assign({ tief: TIEF }, HINTEN),
  ab: [['hang', 0, .6, 0], ...rein(1, .3), ['bock', 1.3, 0, 1], ['tief', 1.4, 2.6, 1], ['bock', 1.3, 0, 2], ...raus(1)],
  zeig: [[0, 'knieL', 'Knie zur Brust'], [0, 'fussL', 'Zwischen den Armen durch'], [1, 'fussL', 'Füße nur so tief es guttut'], [2, 'huefte', 'Langsam zurückrollen']],
  falsch: { text: 'Du lässt dich in die Dehnung fallen.', ab: [['hang', 0, .4, 0], ...rein(.9, .2), ['bock', .95, 0, 1], ['tief', .7, 1.8, 1]], h: { tief: { b: 414, r: 420, k: 384, bein: [262, 4, 250, 4], s: [10, 0] } }, zeig: [[0, 'knieL', 'Langsam bleiben'], [1, 'schulterL', 'Nicht fallen lassen']] }
});
B.skin = fein({
  ger: STANGE, sicht: [125, 4], mu: [['schulter', 1], ['lat', .5], ['bauch', 1]],
  h: Object.assign({ tief: he(388, 104, [292, 3, 210, 1], { r: 388, k: 390, s: [-8, 0] }) }, HINTEN),
  ab: [['hang', 0, .7, 0], ...rein(1), ['bock', 1, 0, 0], ['tief', .7, 1.2, 1], ['bock', .7, 0, 2], ...raus(1)],
  zeig: [[0, 'knieL', 'Klein machen und rollen'], [1, 'schulterL', 'Schultern fest halten'], [1, 'huefte', 'Unten kurz stoppen'], [2, 'ellbogenL', 'Arme bleiben gestreckt']],
  falsch: { text: 'Zu schnell und mit Schwung.', ab: [['hang', 0, .3, 0], ['schwung', .75, 0, 0], ...rein(.7), ['bock', .85, 0, 0], ['tief', .45, .3, 1], ['bock', .45, 0, 2], ...raus(.75)], h: { schwung: he(76, 90, [-116, 3, -150, 3], { r: 80, k: 80, s: [0, 0], passe: [['arme', 'lot', -.12, 40]] }) }, zeig: [[0, 'fussL', 'Kein Schwung'], [2, 'huefte', 'Langsamer']] }
});
B.blt = fein({
  ger: STANGE, sicht: [125, 4], mu: [['schulter', 1], ['brust', 1], ['ruecken', .5]],
  h: Object.assign({}, HINTEN),
  ab: [['hang', 0, .5, 0], ...rein(1, .2), ['bock', 1.4, .8, 0], ['bock', 0, 1.4, 1], ['bock', 0, 1.4, 2], ...raus(1)],
  zeig: [[0, 'huefte', 'Rückwärts durchrollen'], [1, 'ellbogenL', 'Arme gestreckt'], [1, 'blick', 'Blick zum Boden'], [2, 'ruecken', 'Rücken gerade']],
  falsch: { text: 'Die Ellbogen beugen sich.', h: { bock: { a: [150, 26, 76, -8], hand: gr(95) } }, zeig: [[0, 'ellbogenL', 'Arme strecken'], [1, 'ellbogenL', 'Arme strecken'], [2, 'ellbogenL', 'Arme strecken']] }
});
B.bla = fein({
  ger: STANGE, sicht: [125, 4], mu: [['schulter', 1], ['brust', 1], ['ruecken', .5]],
  h: Object.assign({ offen: he(360, 118, BOFFEN, { k: 366, s: [-8, 0] }) }, HINTEN),
  ab: [['kopf', 0, .7, 0], ['bock', 1.6, .5, 0], ['offen', 1.1, .5, 0], ['offen', 0, 2, 1], ['bock', 1.1, .3, 2], ['kopf', 1.6, .4, 2]],
  zeig: [[0, 'knieL', 'Knie von der Brust lösen'], [1, 'ruecken', 'Rücken gerade'], [1, 'ellbogenL', 'Arme gestreckt'], [2, 'knieL', 'Zurück in die Hocke']],
  falsch: { text: 'Du machst ein Hohlkreuz.', h: { offen: { b: 340, r: 378, k: 392, bein: [246, 3, 176, 2] } }, zeig: [[0, 'unten', 'Kein Hohlkreuz'], [1, 'bauch', 'Bauch fest machen']] }
});
B.ble = fein({
  ger: STANGE, sicht: [125, 4], mu: [['schulter', 1], ['brust', 1], ['ruecken', .5]],
  h: Object.assign({ offen: he(360, 118, BOFFEN, { k: 366, s: [-8, 0] }), links: he(360, 124, BOFFEN, { k: 366, s: [-8, 0], beinL: BLANG }), rechts: he(360, 124, BOFFEN, { k: 366, s: [-8, 0], beinR: BLANG }) }, HINTEN),
  ab: [['kopf', 0, .5, 0], ['bock', 1.5, 0, 0], ['offen', .9, .5, 0], ['links', 1, .5, 0], ['links', 0, 1.7, 1], ['offen', .8, .1, 2], ['rechts', .8, 1.9, 2], ['offen', .8, 0, 2], ['bock', .8, 0, 2], ['kopf', 1.5, .3, 2]],
  zeig: [[0, 'fussL', 'Ein Bein nach hinten'], [1, 'huefte', 'Hüfte bleibt waagerecht'], [2, 'fussR', 'Nach der Hälfte wechseln']],
  falsch: { text: 'Die Hüfte dreht sich auf.', h: { links: { bd: 40, dr: -40, beinL: [176, 22, 178, 22] }, rechts: { bd: -40, dr: 40, beinR: [176, 22, 178, 22] } }, zeig: [[1, 'huefte', 'Hüfte nicht aufdrehen'], [2, 'huefte', 'Hüfte nicht aufdrehen']], sicht: [158, 10] }
});
B.bl = fein({
  ger: STANGE, sicht: [125, 4], mu: [['schulter', 1], ['brust', 1], ['ruecken', 1]],
  h: Object.assign({ lang: he(360, 132, BLANG, { k: 366, s: [-8, 0] }) }, HINTEN),
  ab: [['hang', 0, .4, 0], ...rein(1), ['bock', 1.3, .2, 0], ['lang', 1.2, 1, 0], ['lang', 0, 1.7, 1], ['bock', 1.2, 0, 2], ...raus(1)],
  zeig: [[0, 'huefte', 'Gerade und waagerecht'], [1, 'po', 'Po fest'], [1, 'ellbogenL', 'Arme gestreckt'], [2, 'knieL', 'Anhocken und zurückrollen']],
  falsch: { text: 'Du machst ein Hohlkreuz.', h: { lang: { b: 338, r: 380, k: 394, bein: [166, 2, 158, 2] } }, zeig: [[0, 'unten', 'Kein Hohlkreuz'], [1, 'bauch', 'Bauch und Po fest machen']] }
});

// ---------- Einbeinige Kniebeugen: Standbein ist links, der Schwerpunkt liegt nach vorn und zur Seite über dem Standfuß ----------
const FUSS1 = steht(.03, 0, 8), VORN = [2, 3, 4, 1], FREI = { oben: [298, -2, 298, -2], mitte: [334, -2, 334, -2], unten: [6, -1, 6, -1] };
const ein = (b, r, k, stand, frei, lot, m) => Object.assign({ b, r, k, a: VORN, beinL: stand, beinR: frei, fussL: FUSS1, fussR: 'h', anker: 'FL', passe: [['rumpf', 'lot', lot, 40]] }, m);
const EIN = {
  oben: ein(90, 90, 88, [272, -7, 268, -5], FREI.oben, .03, { passe: [['alles', 'lot', .03, 20]] }),
  mitte: ein(62, 62, 80, [328, -5, 249, -8], FREI.mitte, .035),
  unten: ein(58, 48, 78, [28, -4, 243, -10], FREI.unten, .04)
};
B.pi = {
  ger: [], sicht: [62, 6], mu: [['quad', 1], ['po', 1], ['bauch', .5], ['wade', .5]],
  h: Object.assign({}, EIN),
  ab: [['oben', 0, 1, 0], ['mitte', 1.1, 0, 1], ['unten', .9, .5, 1], ['mitte', .7, 0, 2], ['oben', .8, .6, 2], ['mitte', 1.1, 0, 1], ['unten', .9, .5, 1], ['mitte', .7, 0, 2], ['oben', .8, .4, 2]],
  zeig: [[0, 'fussR', 'Freies Bein gestreckt'], [0, 'handL', 'Arme als Gegengewicht'], [1, 'ferseL', 'Ferse bleibt am Boden'], [2, 'knieL', 'Ohne Schwung hoch']],
  falsch: { text: 'Der Rücken wird stark rund.', h: { mitte: { b: 74, r: 34, k: 40 }, unten: { b: 80, r: 24, k: 30 } }, zeig: [[1, 'ruecken', 'Brust aufrichten'], [2, 'ruecken', 'Brust aufrichten']] }
};
// Runter auf einem Bein, unten den zweiten Fuß abstellen, mit beiden hoch. Das Gewicht wandert dabei zur Mitte zwischen beide Füße
const FUSS2 = steht(.17, 0, 8, { hub: .06 });
B.pin = {
  ger: [], sicht: [62, 6], mu: [['quad', 1], ['po', 1], ['wade', .5]],
  h: Object.assign({
    beide: { b: 90, r: 90, k: 88, a: VORN, bein: [270, -1, 270, -1], fussL: FUSS1, fussR: FUSS2, anker: 'F' },
    nah: ein(58, 48, 78, [28, 0, 243, -8], [40, 2, 248, -4], .04, { fussR: 'h' }),
    stell: { b: 56, r: 50, k: 78, a: VORN, bein: [26, 10, 243, -4], fussL: FUSS1, fussR: FUSS2, anker: 'F', passe: [['rumpf', 'lot', .04, 40]] }
  }, EIN),
  ab: [['beide', 0, .8, 0], ['oben', .9, .4, 0], ['mitte', 2.2, 0, 1], ['unten', 1.8, .4, 1], ['nah', .7, 0, 2], ['stell', .5, .3, 2], ['beide', 1.3, .4, 2]],
  zeig: [[0, 'handL', 'Arme nach vorn'], [1, 'huefte', '4 Sekunden nach unten'], [1, 'ferseL', 'Ferse bleibt am Boden'], [2, 'fussR', 'Zweiten Fuß abstellen']],
  falsch: { text: 'Du lässt dich das letzte Stück fallen.', ab: [['beide', 0, .6, 0], ['oben', .9, .3, 0], ['mitte', 1.6, .3, 1], ['unten', .38, 1.4, 1, 'schnell'], ['nah', .7, 0, 2], ['stell', .5, .3, 2], ['beide', 1.3, .4, 2]], h: { unten: { b: 78, r: 34, k: 44, a: [345, 8, 357, 3] } }, zeig: [[1, 'huefte', 'Bis ganz unten bremsen']] }
};
// Mit Festhalten: rechte Hand am Pfosten, der Körper darf dadurch etwas weiter hinten bleiben
const PF = { typ: 'pfosten', p: [.3, 1.12, .42], a: 0, e: [.7, -1, -.2] }, halten = (von, a, lot, m) => Object.assign({}, EIN[von], { handR: PF, aR: a, passe: [[von === 'oben' ? 'alles' : 'rumpf', 'lot', lot, 40]] }, m);
B.pih = {
  ger: [['pfosten', { x: -.3, z: .42 }]], sicht: [62, 6], mu: [['quad', 1], ['po', 1], ['wade', .5]], lehnt: 1,
  h: { oben: halten('oben', [312, 6, 340, 2], -.39), mitte: halten('mitte', [340, 12, 10, 2], -.44), unten: halten('unten', [30, 8, 40, 2], -.40) },
  ab: [['oben', 0, 1, 0], ['mitte', 1.1, 0, 1], ['unten', 1, .5, 1], ['mitte', .8, 0, 2], ['oben', .9, .6, 2], ['mitte', 1.1, 0, 1], ['unten', 1, .5, 1], ['mitte', .8, 0, 2], ['oben', .9, .4, 2]],
  zeig: [[0, 'handR', 'Gut festhalten'], [1, 'fussR', 'Freies Bein nach vorn'], [1, 'ferseL', 'Ferse bleibt am Boden'], [2, 'handR', 'So wenig ziehen wie nötig']],
  falsch: { text: 'Die Ferse hebt ab.', h: { mitte: { fussL: ballen(.045, .13, -14, { d: 8 }), beinL: [336, -5, 238, -8] }, unten: { fussL: ballen(.045, .13, -36, { d: 8 }), beinL: [22, -4, 228, -10], passe: [['rumpf', 'lot', -.35, 40]] } }, zeig: [[1, 'ferseL', 'Ferse unten lassen'], [2, 'ferseL', 'Ferse unten lassen']] }
};
B.pis = {
  ger: [['stuhl', { y: .45, z: -.3, r: -1 }]], sicht: [62, 6], mu: [['quad', 1], ['po', 1]], lehnt: 1,
  h: {
    sitz: { b: 88, r: 90, k: 90, a: VORN, beinL: [4, -2, 250, -9], beinR: [352, -2, 352, -2], fussL: FUSS1, fussR: 'h', anker: 'B', ort: [.03, .545, -.285] },
    vor: { von: 'sitz', ort: [.03, .56, -.265], b: 62, r: 58, k: 78, passe: [['rumpf', 'lot', .03, 50]] },
    mitte: ein(62, 62, 80, [328, -5, 249, -8], [334, -2, 334, -2], .035),
    oben: ein(90, 90, 88, [272, -7, 268, -5], [312, -2, 312, -2], .03, { passe: [['alles', 'lot', .03, 20]] })
  },
  ab: [['sitz', 0, 1, 0], ['vor', .7, .2, 1], ['mitte', .6, 0, 1], ['oben', .6, .8, 1], ['mitte', 1.1, 0, 2], ['vor', .9, 0, 2], ['sitz', .7, .8, 2]],
  zeig: [[0, 'fussR', 'Ein Bein gestreckt'], [1, 'brust', 'Vorbeugen, dann hoch'], [1, 'knieL', 'Knie über den Zehen'], [2, 'po', 'Langsam hinsetzen']],
  falsch: { text: 'Das Knie fällt nach innen.', h: { vor: { beinL: [10, -22, 250, 12], beinR: [352, 6, 352, 6] }, mitte: { beinL: [328, -22, 249, 15], beinR: [334, 6, 334, 6] } }, zeig: [[1, 'knieL', 'Knie nach außen drücken'], [2, 'knieL', 'Knie nach außen drücken']], sicht: [32, 8] }
};

// ---------- Auf dem Rücken: Kopf nach hinten (180), Hüfte liegt am Boden (anker B) ----------
const rl = (b, r, k, bein, m) => Object.assign({ b, r, k, bein, anker: 'B', ort: [0, .115, 0] }, m), MATTE = [0, -.02, .36, 1.12];
B.hollow = {
  ger: [], sicht: [74, 10], mu: [['bauch', 1], ['quad', .3]], matte: MATTE,
  h: {
    flach: rl(178, 181, 183, [359, 2, 360, 2], { a: [183, 6, 182, 4] }),
    druck: rl(185, 178, 176, [358, 2, 358, 2], { a: [180, 6, 180, 4] }),
    halt: rl(186, 160, 148, [14, 2, 14, 2], { a: [164, 5, 166, 3] }),
    leicht: rl(188, 158, 146, [88, 2, -6, 2], { a: [162, 5, 164, 3] })
  },
  ab: [['flach', 0, .7, 0], ['druck', .7, .7, 0], ['halt', 1, 2.6, 1], ['leicht', .9, 1.4, 2], ['flach', 1.2, .4, 2]],
  zeig: [[0, 'unten', 'Rücken fest in den Boden'], [1, 'schulterL', 'Schultern knapp anheben'], [1, 'fussL', 'Beine lang und knapp hoch'], [2, 'knieL', 'Zu schwer? Knie anziehen']],
  falsch: { text: 'Der untere Rücken hebt ab.', h: { halt: { b: 150, r: 192, k: 172, bein: [14, 2, 14, 2], a: [176, 5, 176, 3] } }, zeig: [[1, 'unten', 'Rücken an den Boden drücken']], sicht: [86, 5] }
};
const SEITE = bo(.27, .09, { d: 4, e: [1, .25, 0] });
B.beinh = {
  ger: [], sicht: [74, 10], mu: [['bauch', 1], ['quad', .5]], matte: MATTE, lehnt: 1,
  h: {
    tief: rl(184, 179, 183, [6, 1, 6, 1], { a: [352, 6, 2, 2], hand: SEITE }),
    hoch: rl(186, 179, 183, [89, 1, 89, 1], { a: [352, 6, 2, 2], hand: SEITE })
  },
  ab: [['tief', 0, .8, 0], ['hoch', 1.4, .4, 1], ['tief', 2.2, .4, 2], ['hoch', 1.4, .4, 1], ['tief', 2.2, .3, 2]],
  zeig: [[0, 'handL', 'Hände neben dem Po'], [1, 'fussL', 'Gestreckt bis ganz oben'], [2, 'fussL', 'Kurz vor dem Boden stoppen'], [2, 'unten', 'Rücken bleibt am Boden']],
  falsch: { text: 'Hohlkreuz beim Absenken.', h: { tief: { b: 150, r: 192, k: 188 } }, zeig: [[0, 'unten', 'Rücken an den Boden drücken'], [2, 'unten', 'Rücken an den Boden drücken']], sicht: [86, 5] }
};
// Dragon Flag: Hände halten sich hinter dem Kopf am Pfosten fest, das Gewicht liegt auf den Schultern (anker S), der Körper dreht sich um sie
const PFOST = h => ({ typ: 'pfosten', p: [0, h, -.47], a: 180, e: [.75, 1, .25] });
const df = (b, r, k, bein, y, m) => Object.assign({ b, r, k, bein, a: [118, 14, 214, -16], handL: PFOST(.24), handR: PFOST(.15), s: [4, 0], anker: 'S', ort: [0, y, 0] }, m);
const DGER = [['pfosten', { x: 0, z: -.47, y: 1.2 }]], DMATTE = [0, .42, .36, .98];
const DHOCH = df(238, 217, 157, [60, 1, 60, 1], .139), DTIEF = df(188, 187, 174, [8, 1, 8, 1], .122), DHOCK = df(232, 214, 154, [172, 2, 32, 2], .135);
B.dft = {
  ger: DGER, sicht: [74, 8], mu: [['bauch', 1], ['lat', .5], ['ruecken', .3]], matte: DMATTE, lehnt: 1,
  h: {
    start: df(181, 180, 174, [66, 2, 306, 2], .115), brust: df(186, 182, 172, [122, 2, -12, 2], .118),
    oben: DHOCK, tief: df(190, 188, 172, [128, 2, -14, 2], .12)
  },
  ab: [['start', 0, .8, 0], ['brust', .9, .2, 1], ['oben', 1.1, .7, 1], ['tief', 2.6, .3, 2], ['oben', 1.2, .6, 1], ['tief', 2.6, .3, 2], ['start', .9, .3, 0]],
  zeig: [[0, 'handL', 'Gut festhalten'], [1, 'knieL', 'Knie zur Brust'], [1, 'schulterL', 'Gewicht auf den Schultern'], [2, 'unten', 'Rücken bleibt gerade']],
  falsch: { text: 'Du liegst auf dem Nacken.', h: { oben: df(258, 250, 186, [196, 2, 60, 2], .238) }, zeig: [[1, 'kopf', 'Kein Gewicht auf den Nacken']] }
};
B.dfn = {
  ger: DGER, sicht: [74, 8], mu: [['bauch', 1], ['ruecken', .5], ['lat', .5]], matte: DMATTE, lehnt: 1,
  h: { hoch: DHOCH, tief: DTIEF, hock1: df(191, 188, 172, [118, 2, -20, 2], .12), hock2: DHOCK },
  ab: [['hoch', 0, 1.1, 0], ['tief', 4, .3, 1], ['hock1', .9, 0, 2], ['hock2', 1, .1, 2], ['hoch', .9, .8, 2]],
  zeig: [[0, 'schulterL', 'Gewicht auf den Schultern'], [1, 'huefte', 'Gerade wie ein Brett'], [1, 'fussL', '4 Sekunden nach unten'], [2, 'knieL', 'Angehockt wieder hoch']],
  falsch: { text: 'Die Hüfte knickt ein.', h: { tief: { b: 186, r: 184, bein: [48, 1, 48, 1] } }, zeig: [[1, 'huefte', 'Hüfte gestreckt lassen']] }
};
B.df = {
  ger: DGER, sicht: [74, 8], mu: [['bauch', 1], ['ruecken', .5], ['lat', .5]], matte: DMATTE, lehnt: 1,
  h: { hoch: DHOCH, tief: DTIEF },
  ab: [['hoch', 0, 1.1, 0], ['tief', 3, .4, 1], ['hoch', 1.7, .8, 2]],
  zeig: [[0, 'handL', 'Gut festhalten'], [0, 'huefte', 'Ganz gestreckt'], [1, 'fussL', 'Kurz über dem Boden stoppen'], [2, 'huefte', 'Hüfte bleibt gestreckt']],
  falsch: { text: 'Du machst ein Hohlkreuz.', h: { tief: { b: 158, r: 202, k: 178, bein: [354, 1, 350, 1], ort: [0, .143, 0] } }, zeig: [[1, 'unten', 'Kein Hohlkreuz'], [2, 'unten', 'Bauch und Po fest machen']] }
};

// ---------- Kniebeugen auf zwei Füßen: Ort der Hüfte (pos) fest, beide Beine beugen sich passend, Knie zeigen über die Zehen (e) ----------
const VOR2 = [2, 3, 5, 0], hoch2 = { b: 90, r: 90, k: 88, a: [276, 8, 282, 2] };
const SFUSS = steht(.40, 0, 34, { e: [.6, 0, .8] });
const XBEIN = steht(.40, 0, 34, { e: [-.12, 0, 1] });
B.sumo = {
  ger: [], sicht: [26, 8], mu: [['quad', 1], ['po', 1], ['beinhinten', .5]],
  h: {
    oben: Object.assign({ fuss: SFUSS, pos: [0, .952, -.01] }, hoch2),
    unten: { b: 76, r: 78, k: 86, a: VOR2, fuss: SFUSS, pos: [0, .54, -.10], passe: [['rumpf', 'lot', .035, 30]] }
  },
  ab: [['oben', 0, 1.1, 0], ['unten', 1.7, .4, 1], ['oben', 1.1, .5, 2], ['unten', 1.7, .4, 1], ['oben', 1.1, .4, 2]],
  zeig: [[0, 'fussL', 'Sehr breit, Zehen nach außen'], [1, 'knieL', 'Knie über die Zehen'], [1, 'ruecken', 'Rücken bleibt aufrecht'], [2, 'ferseL', 'Über die Fersen hochdrücken']],
  falsch: { text: 'Die Knie fallen nach innen.', h: { oben: { fuss: XBEIN }, unten: { fuss: XBEIN } }, zeig: [[1, 'knieL', 'Knie nach außen drücken'], [2, 'knieL', 'Knie nach außen drücken']], sicht: [6, 6] }
};
// Bulgarisch: vorderer Fuß flach, hinterer Fuß mit dem Fußrücken auf dem Stuhl
const BV = steht(.10, 0, 4, { e: [.05, 0, 1] }), BH = ballen(.12, -.91, -148, { p: [.12, .462, -.91], d: 2, zeh: -172, e: [0, -1, .6] });
B.bulg = {
  ger: [['stuhl', { y: .45, z: -1.0, r: -1 }]], sicht: [66, 6], mu: [['quad', 1], ['po', 1], ['beinhinten', .4]],
  h: {
    oben: { b: 84, r: 86, k: 88, a: [280, 8, 290, 0], fussL: BV, fussR: BH, pos: [0, .955, -.14] },
    unten: { b: 74, r: 76, k: 84, a: [280, 8, 300, 0], fussL: BV, fussR: BH, pos: [0, .555, -.33] }
  },
  ab: [['oben', 0, 1.1, 0], ['unten', 1.7, .3, 1], ['oben', 1.1, .5, 2], ['unten', 1.7, .3, 1], ['oben', 1.1, .4, 2]],
  zeig: [[0, 'fussR', 'Hinterer Fuß auf den Stuhl'], [1, 'knieR', 'Hinteres Knie Richtung Boden'], [1, 'ferseL', 'Vordere Ferse bleibt unten'], [2, 'huefte', 'Mit dem vorderen Bein hoch']],
  falsch: { text: 'Die vordere Ferse hebt ab.', h: { unten: { fussL: ballen(.10, .13, -34, { d: 4, e: [.05, 0, 1] }), pos: [0, .56, -.17] } }, zeig: [[1, 'ferseL', 'Ferse bleibt am Boden'], [2, 'ferseL', 'Fuß weiter nach vorn stellen']] }
};
// Kosak: Füße sehr breit, die Hüfte geht über ein Bein, das andere bleibt lang und steht auf der Ferse
const KF = steht(.595, 0, 24, { e: [.42, 0, .9] }), KL = steht(.595, 0, 14, { p: [.595, .022, 0], a: -48, e: [0, .2, 1] });
const kos = (s, m) => ({ b: 66, r: 68, k: 84, a: VOR2, ['fuss' + (s > 0 ? 'L' : 'R')]: KF, ['fuss' + (s > 0 ? 'R' : 'L')]: KL, pos: [s * .345, .37, -.15], passe: [['rumpf', 'lot', .04, 34]], ...m });
B.kosak = {
  ger: [], sicht: [14, 8], mu: [['quad', 1], ['po', 1], ['beinhinten', .6]],
  h: { oben: Object.assign({ fuss: KF, pos: [0, .835, -.02] }, hoch2, { a: [300, 8, 330, 0] }), links: kos(1), rechts: kos(-1) },
  ab: [['oben', 0, 1, 0], ['links', 1.7, .5, 1], ['oben', 1.2, .3, 2], ['rechts', 1.7, .5, 1], ['oben', 1.2, .4, 2]],
  zeig: [[0, 'fussL', 'Füße sehr weit auseinander'], [1, 'ferseL', 'Ferse bleibt am Boden'], [1, 'knieR', 'Anderes Bein bleibt lang'], [2, 'huefte', 'Zur Mitte, dann andere Seite']],
  falsch: { text: 'Die Ferse hebt ab.', h: { links: { fussL: ballen(.66, .12, -34, { d: 24, e: [.42, 0, .9] }), pos: [.36, .40, -.02] }, rechts: { fussR: ballen(.66, .12, -34, { d: 24, e: [.42, 0, .9] }), pos: [-.36, .40, -.02] } }, zeig: [[1, 'ferseL', 'Ferse unten lassen']] }
};

// ---------- Stütz: Unterarme liegen am Boden, Schultern genau über den Ellbogen, der Körper dreht sich um die Zehen ----------
const UARM = bo(.19, .30, { d: -6, e: [.15, -1, -1] }), OBEN = ['alles', 'schulter', .304];
const stuetz = (w, fuss, m) => Object.assign({ b: w, r: w, k: w - 4, a: [270, 0, 0, 0], hand: UARM, bein: [180 + w, 3, 180 + w, 3], fuss, anker: 'F', s: [0, 8], passe: [OBEN] }, m);
const ZEHEN = ballen(.09, -1.30, -80, { e: [0, -1, .3] }), PMATTE = [0, -.55, .42, 1.05];
B.plank = {
  ger: [], sicht: [66, 10], mu: [['bauch', 1], ['schulter', .4], ['quad', .3], ['po', .3]], matte: PMATTE,
  h: { knie: stuetz(10, ZEHEN, { b: 14, r: 12, bein: [198, 3, 168, 3] }), halt: stuetz(9, ZEHEN) },
  ab: [['knie', 0, 1, 0], ['halt', 1.1, 3.2, 1], ['halt', .2, 1.2, 2], ['knie', 1, .4, 0]],
  zeig: [[0, 'ellbogenL', 'Ellbogen unter die Schultern'], [1, 'huefte', 'Gerade wie ein Brett'], [2, 'bauch', 'Bauch und Po fest'], [2, 'kopf', 'Blick zum Boden']],
  falsch: { text: 'Die Hüfte hängt durch.', h: { halt: { b: 24, r: 4, bein: [184, 3, 178, 3] } }, zeig: [[1, 'huefte', 'Hüfte hängt durch'], [2, 'huefte', 'Bauch und Po fest machen']], sicht: [84, 6] }
};
