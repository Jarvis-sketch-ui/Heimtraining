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
