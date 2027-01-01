/* Mantaro: wie die Person die Übungen vormacht. Erzeugt aus werkstatt/mensch/b/, nicht von Hand ändern. */
window.BEWEGUNG = (() => {
const B = {};
const st = (x, a, m) => Object.assign({ typ: 'stange', p: [x, 2.45, 0], a }, m), bo = (x, z, m) => Object.assign({ typ: 'boden', p: [x, 0, z] }, m), ba = (x, y, z, m) => Object.assign({ typ: 'barren', p: [x, y, z], a: 0 }, m);
const steht = (x, z, d, m) => Object.assign({ typ: 'flach', p: [x, 0, z], d }, m), ballen = (x, z, a, m) => Object.assign({ typ: 'ballen', p: [x, 0, z], a }, m);
const zugLang = [['oberarme', 'arm', .997, 30], ['arme', 'lot', 0, 25]], zugStange = [['stange', { y: 2.45 }]];
const zugSt = (x, a, y, m) => Object.assign(st(x, a, m), { p: [x, y, 0] }); // Stange in anderer Höhe
const zugKlimm = (x, e, m = {}) => {
  const g = Object.assign({ e }, m.um ? { um: 1 } : {}), an = m.aussen || 8, zu = m.zurueck || 0, Y = m.y || 2.45, dy = Y - 2.45, hand = zugSt(x, 90, Y, g), lang = { hand, passe: zugLang };
  const o = (y, z, p) => Object.assign({ hand, anker: 'S', ort: [0, y + dy, z + zu], passe: [['alles', 'lot', 0, 25]], bein: [276, -1, 268, -1] }, p);
  return {
    hang: Object.assign({ b: 90, r: 90, k: 86, a: [93, an, 89, an], bein: [270, -1, 266, -1], s: [6, 2] }, lang),
    schulter: Object.assign({ b: 91, r: 95, k: 90, a: [93, an, 89, an], bein: [271, -1, 267, -1], s: [-10, -2] }, lang),
    mitte: o(2.08, -.07, { b: 100, r: 104, k: 96, a: [20, 50, 88, 0], s: [-12, -4] }),
    vorbei: o(2.22, -.12, { b: 104, r: 110, k: 100, a: [320, 45, 88, -6], s: [-12, -6] }),
    oben: o(m.hoch || 2.32, -.095, { b: 104, r: 110, k: 92, a: [290, 34, 88, -10], s: [-10, -8] })
  };
};
const zugAb = [['hang', 0, 1.1, 0], ['schulter', .7, .3, 1], ['mitte', .55, 0, 1], ['vorbei', .35, 0, 1], ['oben', .4, .7, 2], ['vorbei', .5, 0, 2], ['mitte', .6, 0, 2], ['hang', 1.1, .5, 2]];
B.haeng = {
  ger: zugStange, sicht: [62, 3], 
  h: {
    locker: { b: 90, r: 90, k: 86, a: [93, 7.5, 89, 7.5], bein: [270, -1, 266, -1], hand: st(.28, 90), s: [10, 2], passe: zugLang },
    aktiv: { von: 'locker', b: 90, r: 93, k: 87, s: [-10, -2], bein: [272, -1, 268, -1] },
    atem: { von: 'aktiv', r: 95, k: 88, s: [-8, -2] }
  },
  ab: [['locker', 0, 1.2, 0], ['aktiv', 1, 1.1, 1], ['atem', 1.1, .1, 2], ['aktiv', 1.2, .1, 2], ['atem', 1.1, .1, 2], ['aktiv', 1.2, .3, 2], ['locker', 1, .3, 2]],
  zeig: [[0, 'handL', 'Schulterbreit greifen'], [0, 'handR', 'Daumen herum'], [1, 'schulterL', 'Schultern weg von den Ohren'], [2, 'bauch', 'Bauch fest'], [2, 'fussL', 'Beine still']],
  falsch: {
    text: 'Du hängst locker in den Schultern und schaukelst.',
    h: { locker: { s: [16, 4] }, vor: { b: 100, r: 92, k: 84, a: [93, 7.5, 89, 7.5], bein: [286, -1, 270, -1], hand: st(.28, 90), s: [16, 4], passe: [zugLang[0], ['alles', 'lot', .17]] }, rueck: { b: 84, r: 90, k: 84, a: [93, 7.5, 89, 7.5], bein: [262, -1, 244, -1], hand: st(.28, 90), s: [16, 4], passe: [zugLang[0], ['alles', 'lot', -.17]] } },
    ab: [['locker', 0, 1, 0], ['vor', .8, .02, 1], ['rueck', 1.2, .02, 1], ['vor', 1.2, .02, 2], ['rueck', 1.2, .02, 2], ['locker', .9, .2, 2]],
    zeig: [[0, 'schulterL', 'Schultern an den Ohren'], [1, 'schulterL', 'Schultern an den Ohren'], [2, 'fussL', 'Nicht schaukeln']]
  }
};
B.schub = {
  ger: zugStange, sicht: [152, 4], 
  h: {
    hang: { b: 90, r: 90, k: 86, a: [93, 7.5, 89, 7.5], bein: [270, -1, 266, -1], hand: st(.28, 90), s: [8, 2], passe: zugLang },
    oben: { von: 'hang', b: 91, r: 96, k: 90, bein: [271, -1, 267, -1], s: [-12, -6] }
  },
  ab: [['hang', 0, 1, 0], ['oben', .8, .4, 1], ['oben', 0, .7, 2], ['hang', 1.3, .4, 2], ['oben', .8, .4, 1], ['oben', 0, .7, 2], ['hang', 1.3, .3, 2]],
  zeig: [[0, 'ellbogenL', 'Arme bleiben gestreckt'], [1, 'ruecken', 'Nur die Schulterblätter runter'], [2, 'ruecken', '1 Sekunde halten']],
  falsch: { text: 'Die Arme beugen sich.', h: { oben: { a: [36, 50, 92, 4], s: [-6, 0], r: 97, k: 88, passe: [['arme', 'lot', 0, 30]] } }, ab: [['hang', 0, 1, 0], ['oben', 1.1, .3, 1], ['oben', 0, .4, 2], ['hang', 1.3, .4, 2]], zeig: [[1, 'ellbogenL', 'Ellbogen nicht beugen'], [2, 'ellbogenL', 'Ellbogen nicht beugen']] }
};
B.klimm = {
  ger: zugStange, sicht: [142, 4], h: zugKlimm(.29, [.8, -.6, .55]), ab: zugAb,
  zeig: [[0, 'handL', 'Schulterbreit greifen'], [1, 'schulterL', 'Erst Schultern runter'], [1, 'ellbogenR', 'Ellbogen zu den Rippen'], [2, 'kinn', 'Kinn über die Stange']],
  falsch: { text: 'Du schwingst mit den Beinen.', h: { hang: { bein: [244, -1, 232, -1], b: 84, r: 88, passe: [zugLang[0]] }, schulter: { bein: [252, -1, 238, -1], passe: [zugLang[0]] }, mitte: { bein: [306, -1, 276, -1], b: 112, r: 108, passe: null }, vorbei: { bein: [330, -1, 296, -1], b: 120, r: 114, passe: null }, oben: { bein: [326, -1, 288, -1], b: 116, r: 112, passe: null } }, zeig: [[1, 'knieL', 'Kein Schwung'], [2, 'fussL', 'Beine still halten']], sicht: [108, 5] }
};
const zugFalschHalb = (x, e, m) => ({ hang: Object.assign({}, zugKlimm(x, e, m).mitte, { a: [40, 40, 90, 4], ort: [0, 1.98, -.045], b: 95, r: 99, k: 88, bein: [272, -1, 266, -1] }) }); // unten bleiben die Arme gebeugt
B.unterg = {
  ger: zugStange, sicht: [38, 4], h: zugKlimm(.215, [.12, -.5, 1], { um: 1 }), ab: zugAb,
  zeig: [[0, 'handL', 'Handflächen zum Gesicht'], [1, 'schulterL', 'Erst Schultern runter'], [1, 'ellbogenL', 'Ellbogen vor dem Körper'], [2, 'kinn', 'Kinn über die Stange']],
  falsch: { text: 'Unten bleiben die Arme gebeugt.', h: zugFalschHalb(.215, [.12, -.5, 1], { um: 1 }), zeig: [[0, 'ellbogenL', 'Arme ganz strecken'], [2, 'ellbogenL', 'Arme ganz strecken']] }
};
B.klimmeng = {
  ger: zugStange, sicht: [40, 4], h: zugKlimm(.075, [.35, -.5, 1], { zurueck: -.035, aussen: -8 }), ab: zugAb,
  zeig: [[0, 'handL', 'Hände fast zusammen'], [1, 'schulterL', 'Erst Schultern runter'], [1, 'ellbogenL', 'Ellbogen nach vorn unten'], [2, 'kinn', 'Kinn über die Stange']],
  falsch: { text: 'Unten bleiben die Arme gebeugt.', h: zugFalschHalb(.075, [.35, -.5, 1]), zeig: [[0, 'ellbogenL', 'Arme ganz strecken'], [2, 'ellbogenL', 'Arme ganz strecken']] }
};
B.untereng = {
  ger: zugStange, sicht: [36, 4], h: zugKlimm(.075, [.3, -.5, 1], { um: 1, zurueck: -.012, aussen: -8 }), ab: zugAb,
  zeig: [[0, 'handL', 'Handflächen zum Gesicht'], [0, 'handR', 'Hände fast zusammen'], [1, 'ellbogenL', 'Ellbogen vor dem Körper'], [2, 'kinn', 'Kinn über die Stange']],
  falsch: { text: 'Unten bleiben die Arme gebeugt.', h: zugFalschHalb(.075, [.3, -.5, 1], { um: 1 }), zeig: [[0, 'ellbogenL', 'Arme ganz strecken'], [2, 'ellbogenL', 'Arme ganz strecken']] }
};
B.klimmbreit = {
  ger: zugStange, sicht: [152, 4], h: zugKlimm(.46, [1, -.45, .12], { aussen: 27 }), ab: zugAb,
  zeig: [[0, 'handL', 'Weiter als die Schultern'], [1, 'schulterL', 'Erst Schultern runter'], [1, 'ellbogenR', 'Ellbogen seitlich nach unten'], [2, 'kinn', 'Kinn über die Stange']],
  falsch: { text: 'Unten bleiben die Arme gebeugt.', h: zugFalschHalb(.46, [1, -.45, .12]), zeig: [[0, 'ellbogenL', 'Arme ganz strecken'], [2, 'ellbogenL', 'Arme ganz strecken']] }
};
const zugL = (y, p) => Object.assign({ hand: st(.29, 90, { e: [.8, -.6, .5] }), anker: 'S', ort: [0, y, -.165], b: 92, r: 96, k: 92, bein: [1, -1, 1, -1] }, p);
B.klimml = {
  ger: zugStange, sicht: [66, 5], 
  h: {
    hang: { b: 90, r: 91, k: 88, a: [105, 8, 101, 8], bein: [1, -1, 1, -1], hand: st(.29, 90, { e: [.8, -.6, .5] }), s: [4, 2], passe: [zugLang[0], ['arme', 'lot', 0, 40]] },
    schulter: { von: 'hang', r: 95, k: 90, s: [-10, -2] },
    mitte: zugL(2.08, { a: [20, 50, 88, 0], s: [-12, -4] }),
    vorbei: zugL(2.22, { a: [320, 45, 88, -6], s: [-12, -6], k: 95 }),
    oben: zugL(2.32, { a: [290, 34, 88, -10], s: [-10, -8], ort: [0, 2.32, -.15] })
  },
  ab: zugAb,
  zeig: [[0, 'fussL', 'Beine waagerecht halten'], [1, 'schulterL', 'Erst Schultern runter'], [1, 'knieL', 'Knie bleiben gestreckt'], [2, 'kinn', 'Kinn über die Stange']],
  falsch: { text: 'Die Beine sinken beim Hochziehen.', h: { mitte: { bein: [330, -1, 318, -1], ort: [0, 2.08, -.155] }, vorbei: { bein: [318, -1, 300, -1], ort: [0, 2.22, -.16] }, oben: { bein: [312, -1, 294, -1], ort: [0, 2.32, -.14] } }, zeig: [[1, 'fussL', 'Beine sinken'], [2, 'fussL', 'Beine wieder hoch']] }
};
const zugB = (s, seite, vor, beuge, p) => { const t = s === 'L' ? 'R' : 'L', g = e => st(.5, 90, { e }); return Object.assign({ ['hand' + s]: g([.55, -.7, .3]), ['hand' + t]: g([.1, -1, -.35]), ['a' + t]: [vor, seite - 5, vor, seite + 5], ['a' + s]: beuge, anker: 'H' + t, b: 100, r: 106, k: 96, bein: [276, -1, 268, -1], sn: s === 'L' ? 5 : -5, passe: [['alles', 'lot', 0, 25]] }, p); };
const zugBogen = s => ({
  ['mitte' + s]: zugB(s, 52, 80, [30, 45, 88, 4], { s: [-8, -2], kd: s === 'L' ? 8 : -8 }),
  ['vorbei' + s]: zugB(s, 66, 58, [330, 45, 88, -2], { s: [-10, -4], r: 108, k: 100, kd: s === 'L' ? 14 : -14 }),
  ['oben' + s]: zugB(s, 77, 30, [292, 34, 88, -8], { s: [-10, -6], b: 102, r: 108, k: 92, kd: s === 'L' ? 18 : -18 })
});
B.klimmbogen = {
  ger: [['stange', { y: 2.45, b: .86 }]], sicht: [18, 3], 
  h: Object.assign({
    hang: { b: 90, r: 90, k: 86, a: [93, 31, 89, 31], bein: [270, -1, 266, -1], hand: st(.5, 90, { e: [.4, -.9, -.1] }), s: [4, 2], passe: zugLang },
    schulter: { von: 'hang', b: 91, r: 95, k: 90, s: [-8, -2] }
  }, zugBogen('L'), zugBogen('R')),
  ab: [['hang', 0, 1, 0], ['schulter', .6, .2, 0], ['mitteL', .6, 0, 1], ['vorbeiL', .4, 0, 1], ['obenL', .45, .7, 1], ['vorbeiL', .5, 0, 1], ['mitteL', .6, 0, 1], ['schulter', .8, .4, 1], ['mitteR', .6, 0, 2], ['vorbeiR', .4, 0, 2], ['obenR', .45, .7, 2], ['vorbeiR', .5, 0, 2], ['mitteR', .6, 0, 2], ['schulter', .8, 0, 2], ['hang', .5, .3, 2]],
  zeig: [[0, 'handL', 'Sehr breit greifen'], [1, 'kinn', 'Zu einer Hand hochziehen'], [1, 'ellbogenR', 'Dieser Arm bleibt lang'], [2, 'kinn', 'Dann die andere Seite']],
  falsch: {
    text: 'Beide Arme beugen sich, du ziehst dich in der Mitte hoch.',
    h: (() => { const k = zugKlimm(.5, [.9, -.6, .2], { aussen: 31 }), o = {}; for (const s of ['L', 'R']) for (const n of ['mitte', 'vorbei', 'oben']) o[n + s] = Object.assign({ ['hand' + s]: k[n].hand, ['hand' + (s === 'L' ? 'R' : 'L')]: k[n].hand, aL: k[n].a, aR: k[n].a, sn: 0, kd: 0 }, k[n], { ort: [s === 'L' ? .04 : -.04, k[n].ort[1], k[n].ort[2] - .01] }); return o; })(),
    zeig: [[1, 'ellbogenR', 'Dieser Arm soll lang bleiben'], [2, 'ellbogenL', 'Dieser Arm soll lang bleiben']]
  }
};
B.hoch = {
  ger: zugStange, sicht: [118, 4], ruck: 3.2,
  h: Object.assign(zugKlimm(.32, [.7, -.7, .3], { aussen: 11 }), {
    hang: { b: 92, r: 92, k: 88, a: [93, 11, 89, 11], bein: [282, -1, 276, -1], hand: st(.32, 90, { e: [.7, -.7, .3] }), s: [4, 2], passe: zugLang },
    spann: { von: 'hang', b: 94, r: 98, k: 94, s: [-10, -2], bein: [284, -1, 278, -1] },
    zug: { hand: st(.32, 90, { e: [.7, -.7, .3] }), anker: 'S', ort: [0, 2.14, -.17], b: 106, r: 112, k: 104, a: [10, 48, 88, -2], s: [-12, -6], bein: [292, -1, 282, -1] },
    oben: { hand: st(.3201, 66, { e: [.7, -.7, -.35] }), anker: 'S', ort: [0, 2.49, -.235], b: 108, r: 114, k: 100, a: [262, 36, 62, -8], s: [-14, -12], bein: [300, -1, 286, -1] }
  }),
  ab: [['hang', 0, 1.1, 0], ['spann', .5, .1, 1], ['zug', .3, 0, 1, 'schnell'], ['oben', .4, .18, 1, 'schnell'], ['zug', .8, 0, 2], ['hang', 1.2, .9, 2]],
  zeig: [[0, 'fussL', 'Beine leicht vor dem Körper'], [1, 'brust', 'Brust an die Stange'], [2, 'schulterL', 'Kontrolliert ablassen'], [2, 'fussL', 'Kurz sammeln']],
  falsch: {
    text: 'Die Wiederholungen werden niedriger. Dann hör auf.',
    h: { tiefer: zugKlimm(.32, [.7, -.7, .3]).vorbei, tief: Object.assign({}, zugKlimm(.32, [.7, -.7, .3]).mitte, { ort: [0, 2.12, -.09] }) },
    ab: [['hang', 0, .6, 0], ['spann', .4, .1, 0], ['zug', .3, 0, 0, 'schnell'], ['oben', .4, .18, 0, 'schnell'], ['zug', .7, 0, 0], ['hang', 1, .4, 0], ['tiefer', .9, .2, 1], ['hang', 1.2, .4, 1], ['tief', 1.1, .4, 2], ['hang', 1.1, .4, 2]],
    zeig: [[0, 'brust', 'Die erste ist noch hoch'], [1, 'brust', 'Schon niedriger'], [2, 'kinn', 'Jetzt Pause machen']]
  }
};
const zugTisch = [['tisch', { y: .78, z: .375, l: .75 }]], zugKante = { typ: 'kante', p: [.27, .753, .016], a: 86, f: 'kante', e: [.75, -.7, .15] };
const zugFerse = z => ({ typ: 'flach', p: [.09, -.017, z], a: -74, d: 6 });
B.rudern = {
  ger: zugTisch, sicht: [113, 6], weit: 2,
  h: {
    lang: { b: 174, r: 174, k: 170, a: [78, 6, 78, 6], bein: [354, 1, 354, 1], hand: zugKante, fuss: zugFerse(1.13), anker: 'F', s: [0, 8], passe: [['alles', 'arm', .995]] },
    oben: { von: 'lang', b: 162, r: 162, k: 158, a: [290, 40, 86, 0], bein: [342, 1, 342, 1], s: [-8, -14], passe: [['alles', 'schulter', .58]] }
  },
  ab: [['lang', 0, .8, 0], ['lang', 0, .7, 1], ['oben', 1, .5, 2], ['lang', 1.7, .3, 2], ['oben', 1, .5, 2], ['lang', 1.7, .3, 2]],
  zeig: [[0, 'handL', 'Kante fest greifen'], [1, 'huefte', 'Gerade wie ein Brett'], [1, 'ferseL', 'Fersen am Boden'], [2, 'brust', 'Brust zur Kante']],
  falsch: { text: 'Die Hüfte hängt durch.', h: { oben: { b: 146, r: 156, bein: [6, 1, 354, 1] } }, zeig: [[2, 'huefte', 'Hüfte hängt durch'], [2, 'bauch', 'Bauch und Po fest machen']] }
};
B.rudknie = {
  ger: zugTisch, sicht: [113, 6], weit: 2,
  h: {
    lang: { b: 200, r: 200, k: 164, a: [78, 6, 78, 6], bein: [20, 3, 270, 1], hand: zugKante, fuss: steht(.13, .69, 8), anker: 'F', s: [0, 8], passe: [['alles', 'arm', .995]] },
    oben: { von: 'lang', b: 180, r: 180, k: 168, a: [290, 40, 86, 0], bein: [0, 3, 272, 1], s: [-8, -14], passe: [['alles', 'schulter', .55]] }
  },
  ab: B.rudern.ab,
  zeig: [[0, 'handL', 'Kante fest greifen'], [1, 'knieL', 'Knie gebeugt, Füße flach'], [1, 'huefte', 'Hüfte oben lassen'], [2, 'brust', 'Brust zur Kante']],
  falsch: { text: 'Die Hüfte hängt durch.', h: { lang: { b: 188, r: 190, k: 160, bein: [36, 3, 264, 1] }, oben: { b: 156, r: 166, bein: [38, 3, 264, 1] } }, zeig: [[1, 'huefte', 'Hüfte hängt durch'], [2, 'huefte', 'Po fest machen']] }
};
const zugAuf = (x, z, a, m) => Object.assign({ typ: 'ballen', p: [x, .5, z], a, d: 4 }, m), zugOhne = (p, m) => Object.assign({}, p, { passe: null }, m);
const zugN = zugKlimm(.29, [.8, -.6, .55], { y: 2.05, zurueck: -.018 }), zugWeg = { bein: [268, -1, 190, -1], fuss: 'p' };
const zugHock = p => Object.assign({ b: 78, r: 84, k: 84, a: [91, 8, 87, 8], hand: zugN.hang.hand, beinL: [20, 6, 240, 0], beinR: [20, 6, 240, 0], s: [-9, 0], passe: [zugLang[0]] }, p), zugDrauf = zugAuf(.09, .275, 0);
B.neg = {
  ger: [['stange', { y: 2.05 }], ['stuhl', { y: .5, z: .385, r: 1 }]], sicht: [58, 7], ruck: 3,
  h: {
    stand: zugOhne(zugN.oben, { bein: [298, 2, 258, 0], fuss: zugAuf(.09, .275, -37) }),
    frei: zugOhne(zugN.oben, zugWeg), vorbei: zugOhne(zugN.vorbei, zugWeg), mitte: zugOhne(zugN.mitte, zugWeg), hang: Object.assign({}, zugN.hang, zugWeg),
    halb1: zugHock({ b: 74, r: 83, beinL: [292, 1, 196, 0], beinR: [262, -1, 192, -1], fuss: 'l' }),
    knie1: zugHock({ b: 73, r: 82, beinL: [350, 2, 204, 0], beinR: [266, -1, 196, -1], fuss: 'l' }),
    hoch1: zugHock({ beinL: [34, 6, 244, 0], fussL: 'h', beinR: [270, -1, 200, -1], fussR: 'l' }),
    fuss1: zugHock({ b: 77, r: 83, fussL: zugDrauf, beinR: [272, -1, 200, -1], fussR: 'l' }),
    knie2: zugHock({ b: 76, r: 83, fussL: zugDrauf, beinR: [350, 2, 204, 0], fussR: 'l' }),
    hoch2: zugHock({ b: 75, r: 82, fussL: zugDrauf, beinR: [34, 6, 244, 0], fussR: 'h' }),
    fuss2: zugHock({ b: 75, r: 82, fuss: zugDrauf }),
    steig: zugOhne(zugN.mitte, { bein: [300, 4, 250, 0], fuss: zugAuf(.09, .275, -10) }),
    steig2: zugOhne(zugN.vorbei, { bein: [290, 3, 258, 0], fuss: zugAuf(.09, .275, -24) })
  },
  ab: [['stand', 0, 1, 0], ['frei', .8, .2, 1], ['vorbei', 1.1, 0, 1], ['mitte', 1.5, 0, 1], ['hang', 2.4, .4, 1], ['halb1', .4, 0, 2], ['knie1', .35, 0, 2], ['hoch1', .45, 0, 2], ['fuss1', .35, .05, 2], ['knie2', .5, 0, 2], ['hoch2', .4, 0, 2], ['fuss2', .35, .1, 2], ['steig', .8, 0, 2], ['steig2', .5, 0, 2], ['stand', .5, .2, 2]],
  zeig: [[0, 'kinn', 'Kinn über die Stange'], [0, 'fussL', 'Fest auf dem Stuhl'], [1, 'schulterL', '5 Sekunden lang ablassen'], [2, 'knieL', 'Hochsteigen, nicht ziehen']],
  falsch: { text: 'Du fällst die zweite Hälfte schnell nach unten.', h: {}, ab: [['stand', 0, .8, 0], ['frei', .8, .1, 1], ['vorbei', .9, 0, 1], ['mitte', 1, .1, 1], ['hang', .38, 1.1, 1, 'schnell'], ['halb1', .4, 0, 2], ['knie1', .35, 0, 2], ['hoch1', .45, 0, 2], ['fuss1', .35, .05, 2], ['knie2', .5, 0, 2], ['hoch2', .4, 0, 2], ['fuss2', .35, .1, 2], ['steig', .8, 0, 2], ['steig2', .5, 0, 2], ['stand', .5, .2, 2]], zeig: [[1, 'schulterL', 'Bis unten langsam bleiben']] }
};
const zugF = zugKlimm(.29, [.8, -.6, .55], { y: 2.03, zurueck: -.018 }), zugHilf = (p, a, m) => Object.assign({}, p, { beinL: [20, 5, 250, 0], fussL: zugAuf(.10, .34, a), beinR: [268, -1, 194, -1], fussR: 'p', passe: null }, m);
B.fuss = {
  ger: [['stange', { y: 2.03 }], ['stuhl', { y: .5, z: .38, r: 1 }]], sicht: [58, 7], 
  h: { hang: zugHilf(zugF.hang, 0, { passe: [zugLang[0]] }), schulter: zugHilf(zugF.schulter, 0, { passe: [zugLang[0]] }), mitte: zugHilf(zugF.mitte, -14), vorbei: zugHilf(zugF.vorbei, -34), oben: zugHilf(zugF.oben, -46) },
  ab: zugAb,
  zeig: [[0, 'fussL', 'Ein Fuß auf den Stuhl'], [1, 'schulterL', 'Arme und Rücken ziehen'], [1, 'fussL', 'Bein hilft nur wenig'], [2, 'ellbogenL', 'Bis die Arme lang sind']],
  falsch: {
    text: 'Das Bein macht die meiste Arbeit.',
    h: { mitte: { beinR: [282, -1, 206, -1], b: 116, r: 108, ort: [0, 1.62, -.14], s: [8, 0], fussL: zugAuf(.10, .34, -10) }, vorbei: { beinR: [284, -1, 208, -1], b: 124, r: 114, ort: [0, 1.80, -.20], s: [8, 0], fussL: zugAuf(.10, .34, -20) }, oben: { beinR: [286, -1, 210, -1], b: 128, r: 116, ort: [0, 1.88, -.22], s: [8, 0], fussL: zugAuf(.10, .34, -28) } },
    ab: [['hang', 0, .9, 0], ['mitte', .5, 0, 1], ['vorbei', .3, 0, 1], ['oben', .35, .9, 1], ['vorbei', .5, 0, 2], ['mitte', .6, 0, 2], ['hang', 1, .5, 2]],
    zeig: [[1, 'knieL', 'Das Bein drückt zu viel'], [1, 'schulterL', 'Rücken und Arme tun nichts'], [2, 'knieL', 'Bein nur wenig helfen lassen']], sicht: [70, 6]
  }
};
const zugUp = Y => {
  const g = (i, a, e) => zugSt(.28 + i * .0004, a, Y, { e }), o = (i, a, e, y, z, p) => Object.assign({ hand: g(i, a, e), anker: 'S', ort: [0, Y + y, z] }, p);
  return {
    hang: { b: 90, r: 90, k: 86, a: [93, 8, 89, 8], bein: [270, -1, 266, -1], hand: g(0, 90, [.7, -.6, .5]), s: [4, 2], passe: zugLang },
    zug: o(1, 84, [.65, -.8, .15], -.34, -.17, { b: 108, r: 110, k: 100, a: [330, 42, 82, 0], s: [-12, -4], bein: [294, -1, 286, -1] }),
    brust: o(2, 62, [.5, -.9, -.4], -.05, -.225, { b: 108, r: 108, k: 98, a: [275, 34, 74, -6], s: [-12, -8], bein: [298, -1, 288, -1] }),
    bauch: o(3, 34, [.4, -.5, -1], .14, -.20, { b: 102, r: 96, k: 88, a: [235, 30, 35, -8], s: [-8, -6], bein: [296, -1, 284, -1] }),
    drueber: o(4, 4, [.35, .25, -1], .25, -.02, { b: 74, r: 60, k: 72, a: [186, 22, 330, -6], s: [0, -2], bein: [280, -1, 272, -1] }),
    dip: o(5, -4, [.35, .3, -1], .27, .03, { b: 66, r: 52, k: 70, a: [182, 20, 312, -4], s: [0, 0], bein: [270, -1, 262, -1] }),
    stuetz: { b: 70, r: 78, k: 84, a: [257, 7, 257, 5], bein: [274, -1, 270, -1], hand: g(6, -8, [.2, 0, -1]), s: [-10, 4], passe: [['oberarme', 'arm', .997, 30], ['arme', 'lot', -.015, 30]] }
  };
};
B.mu = {
  ger: [['stange', { y: 2.35 }]], sicht: [74, 4], tempo: 7, ruck: 5, weit: 2.2,
  h: Object.assign(zugUp(2.35), {
    rueck: { b: 82, r: 92, k: 88, a: [93, 8, 89, 8], bein: [258, -1, 244, -1], hand: zugSt(.28, 90, 2.35, { e: [.7, -.6, .5] }), s: [2, 2], passe: [zugLang[0], ['alles', 'lot', -.04]] },
    vor: { b: 102, r: 100, k: 92, a: [93, 8, 89, 8], bein: [294, -1, 288, -1], hand: zugSt(.28, 90, 2.35, { e: [.7, -.6, .5] }), s: [-6, 2], passe: [zugLang[0], ['alles', 'lot', .06]] }
  }),
  ab: [['hang', 0, .7, 0], ['rueck', .6, 0, 0], ['vor', .65, .04, 0], ['zug', .3, 0, 1], ['brust', .2, 0, 1], ['bauch', .16, 0, 1], ['drueber', .24, 0, 1], ['dip', .16, .06, 1], ['stuetz', .7, .8, 2], ['dip', 1.1, 0, 2], ['drueber', .4, 0, 2], ['bauch', .6, 0, 2], ['brust', .5, 0, 2], ['zug', .5, 0, 2], ['hang', 1, .4, 2]],
  zeig: [[0, 'fussL', 'Leicht vorschwingen'], [1, 'handL', 'Stange Richtung Bauch'], [1, 'brust', 'Brust schnell darüber'], [2, 'ellbogenL', 'In den Stütz drücken']]
};
const handAuf = (x, y, z, m) => bo(x, z, Object.assign({ p: [x, y, z] }, m)), zehenAuf = (x, y, z, a, m) => ballen(x, z, a, Object.assign({ p: [x, y, z] }, m));
const brett = (oben, tief, m = {}) => ({
  oben: Object.assign({ b: 19, r: 19, k: 14, a: [274, 6, 270, 4], bein: [199, 3, 199, 3], anker: 'F', s: [0, 10], passe: [['alles', 'arm', .997]] }, oben),
  mitte: Object.assign({ von: 'oben', s: [-2, 0], passe: [['alles', 'schulter', (tief + (m.hoch || .54)) / 2]] }, m.mitte),
  unten: Object.assign({ von: 'oben', k: 14, s: [-4, -8], passe: [['alles', 'schulter', tief]] }, m.unten)
});
const einmal = (runter, hoch, warte) => [['mitte', runter / 2, 0, 1], ['unten', runter / 2, .3, 1], ['mitte', hoch / 2, 0, 2], ['oben', hoch / 2, warte, 2]];
const zweimal = (runter, hoch) => [['oben', 0, 1.1, 0], ...einmal(runter, hoch, .5), ...einmal(runter, hoch, .4)];
const knieAb = { e: [0, -1, .3] }; // Knie zeigen im Stütz zum Boden
B.lieg = {
  ger: [], sicht: [62, 12], matte: [0, -.62, .42, 1.05],
  h: brett({ hand: bo(.27, 0, { e: [.77, .15, -.63] }), fuss: ballen(.09, -1.335, -78, knieAb) }, .185),
  ab: zweimal(1.5, 1.0),
  zeig: [[0, 'handL', 'Etwas breiter als die Schultern'], [0, 'huefte', 'Gerade wie ein Brett'], [1, 'ellbogenL', 'Ellbogen schräg nach hinten'], [2, 'ruecken', 'Schulterblätter auseinander']],
  falsch: { text: 'Die Hüfte hängt durch.', h: { oben: { b: 38, r: 16, bein: [194, 3, 186, 3] }, unten: { passe: [['alles', 'schulter', .24]] } }, zeig: [[0, 'huefte', 'Hüfte hängt durch'], [1, 'huefte', 'Bauch und Po fest machen']] }
};
B.lhoch = {
  ger: [['kiste', { y: .42, z: .16, t: .45, b: 1.0 }]], sicht: [66, 10], 
  h: brett({ b: 38, r: 38, k: 32, bein: [218, 3, 218, 3], hand: handAuf(.27, .42, 0, { e: [.7, .1, -.7] }), fuss: ballen(.09, -1.28, -64, knieAb) }, .62, { hoch: .98, unten: { k: 30 } }),
  ab: [['oben', 0, 1.2, 0], ['oben', .3, .9, 1], ['mitte', .9, 0, 1], ['unten', .9, .4, 2], ['mitte', .6, 0, 2], ['oben', .6, .5, 2], ['mitte', .8, 0, 2], ['unten', .8, .4, 2], ['mitte', .6, 0, 2], ['oben', .6, .4, 2]],
  zeig: [[0, 'handL', 'Feste Kante, breiter Griff'], [1, 'huefte', 'Gerade wie ein Brett'], [1, 'ellbogenL', 'Ellbogen schräg nach hinten'], [2, 'brust', 'Brust bis zur Kante']],
  falsch: { text: 'Die Hüfte hängt durch.', h: { oben: { b: 58, r: 38, bein: [213, 3, 204, 3] } }, zeig: [[1, 'huefte', 'Hüfte hängt durch'], [2, 'huefte', 'Bauch und Po fest machen']], sicht: [84, 8] }
};
B.leng = {
  ger: [], sicht: [48, 16], matte: [0, -.62, .42, 1.05],
  h: brett({ hand: bo(.10, 0, { d: 0, e: [.2, .2, -1] }), fuss: ballen(.09, -1.28, -78, knieAb) }, .20),
  ab: zweimal(1.6, 1.0),
  zeig: [[0, 'handL', 'Daumen nah beieinander'], [1, 'ellbogenL', 'Ellbogen eng am Körper'], [2, 'huefte', 'Körper bleibt gerade']],
  falsch: { text: 'Die Ellbogen gehen nach außen.', h: { oben: { hand: bo(.10, 0, { d: 0, e: [1, 0, .1] }) } }, zeig: [[1, 'ellbogenL', 'Ellbogen an die Rippen']] }
};
B.breit = {
  ger: [], sicht: [40, 18], matte: [0, -.62, .56, 1.05],
  h: brett({ hand: bo(.42, 0, { d: 22, e: [1, .5, -.45] }), fuss: ballen(.09, -1.335, -78, knieAb) }, .185, { hoch: .51 }),
  ab: zweimal(1.6, 1.0),
  zeig: [[0, 'handL', 'Hände weit auseinander'], [1, 'brust', 'Brust fast bis zum Boden'], [2, 'huefte', 'Körper bleibt gerade']],
  falsch: { text: 'Du gehst nur halb runter.', h: { mitte: { passe: [['alles', 'schulter', .44]] }, unten: { passe: [['alles', 'schulter', .36]] } }, zeig: [[1, 'brust', 'Brust viel tiefer']] }
};
B.diamant = {
  ger: [], sicht: [30, 26], matte: [0, -.62, .42, 1.05],
  h: brett({ hand: bo(.09, 0, { d: -36, e: [.6, .2, -.8] }), fuss: ballen(.09, -1.27, -78, knieAb) }, .20),
  ab: zweimal(1.6, 1.0),
  zeig: [[0, 'fingerL', 'Finger bilden eine Raute'], [1, 'brust', 'Brust zu den Händen'], [2, 'huefte', 'Körper bleibt gerade']],
  falsch: { text: 'Der Po geht nach oben.', h: { oben: { b: -8, r: 30, bein: [214, 3, 214, 3] }, unten: { k: 20 } }, zeig: [[0, 'po', 'Po steht zu hoch'], [1, 'po', 'Gerade bleiben']], sicht: [66, 12] }
};
B.wandli = {
  ger: [['wand', { z: 0 }]], sicht: [112, 6], lehnt: 1,
  h: {
    oben: { b: 82, r: 82, k: 82, a: [4, 8, 0, 4], bein: [262, 3, 262, 3], hand: handAuf(.26, 1.27, 0, { a: 90, e: [.6, -.8, -.2] }), fuss: steht(.12, -.80, 8), anker: 'F', s: [0, 10], passe: [['alles', 'arm', .997]] },
    unten: { von: 'oben', b: 68, r: 68, k: 80, bein: [248, 3, 248, 3], s: [-4, -6], passe: 0 }
  },
  ab: [['oben', 0, 1.1, 0], ['unten', 1.6, .3, 1], ['oben', 1.3, .5, 2], ['unten', 1.6, .3, 1], ['oben', 1.3, .4, 2]],
  zeig: [[0, 'handL', 'Hände auf Brusthöhe'], [1, 'huefte', 'Gerade wie ein Brett'], [1, 'brust', 'Brust zur Wand'], [2, 'ellbogenL', 'Arme ganz strecken']],
  falsch: { text: 'Die Hüfte fällt zur Wand.', h: { oben: { b: 104, r: 84, bein: [257, 3, 247, 3], passe: [['alles', 'arm', .99]] }, unten: { b: 92, r: 68, k: 82, bein: [246, 3, 237, 3] } }, zeig: [[0, 'huefte', 'Hüfte hängt durch'], [1, 'huefte', 'Bauch und Po fest machen']], sicht: [95, 4] }
};
B.knieli = {
  ger: [], sicht: [64, 12], matte: [0, -.58, .42, .98],
  h: { // gedreht wird um die Knie, die Unterschenkel bleiben liegen
    oben: { b: 34, r: 34, k: 28, a: [274, 6, 270, 4], bein: [213.5, 3, 167.5, 3], hand: bo(.27, 0, { e: [.77, .15, -.63] }), fuss: ballen(.12, -1.265, -60), anker: 'F', s: [0, 10], passe: [['rumpf', 'arm', .997]] },
    mitte: { von: 'oben', b: 22, r: 21, k: 20, bein: [203.5, 3, 167.5, 3], s: [-2, 0], passe: [['rumpf', 'schulter', .41]] },
    unten: { von: 'oben', b: 11, r: 7, k: 16, bein: [194, 3, 167.5, 3], s: [-4, -8], passe: [['rumpf', 'schulter', .225]] }
  },
  ab: zweimal(1.6, 1.0),
  zeig: [[0, 'knieL', 'Knie am Boden'], [0, 'huefte', 'Gerade von Knie bis Kopf'], [1, 'brust', 'Brust fast bis zum Boden'], [2, 'ellbogenL', 'Arme ganz strecken']],
  falsch: { text: 'Der Po bleibt hinten.', h: { oben: { b: 6, r: 24, bein: [248, 3, 167.5, 3] }, mitte: { b: -10, r: 4, bein: [240, 3, 167.5, 3] }, unten: { b: -26, r: -8, k: 14, bein: [230, 3, 167.5, 3] } }, zeig: [[0, 'po', 'Po ist zu weit hinten'], [1, 'huefte', 'Hüfte nach vorn']] }
};
B.fusshoch = {
  ger: [['stuhl', { y: .45, z: -1.45, r: -1 }]], sicht: [66, 10], 
  h: brett({ b: 1, r: 1, k: 2, bein: [181, 3, 181, 3], hand: bo(.27, 0, { e: [.77, .15, -.63] }), fuss: zehenAuf(.09, .45, -1.32, -84, knieAb) }, .20, { hoch: .56, unten: { k: 14 } }),
  ab: zweimal(1.6, 1.1),
  zeig: [[0, 'fussL', 'Zehen auf den Stuhl'], [0, 'huefte', 'Gerade wie ein Brett'], [1, 'brust', 'Brust fast bis zum Boden'], [2, 'ellbogenL', 'Arme ganz strecken']],
  falsch: { text: 'Die Hüfte hängt durch.', h: { oben: { b: 21, r: -3, bein: [173, 3, 162, 3] }, unten: { passe: [['alles', 'schulter', .26]] } }, zeig: [[0, 'huefte', 'Hüfte hängt durch'], [1, 'huefte', 'Bauch und Po fest machen']] }
};
const spitz = (oben, mitte, unten, tief, hoch) => ({
  oben: Object.assign({ anker: 'F', s: [10, 0], passe: [['rumpf', 'arm', .997]] }, oben),
  mitte: Object.assign({ von: 'oben', s: [4, 0], passe: [['rumpf', 'schulter', (tief + hoch) / 2]] }, mitte),
  unten: Object.assign({ von: 'oben', s: [0, 0], passe: [['rumpf', 'schulter', tief]] }, unten)
});
B.pike = {
  ger: [], sicht: [70, 8], matte: [0, -.42, .42, .85],
  h: spitz(
    { b: 316, r: 316, k: 306, a: [292, 6, 292, 4], bein: [241.5, 3, 241.5, 3], hand: bo(.25, 0, { d: 6, e: [.45, 0, -1] }), fuss: ballen(.10, -1.02, -62) },
    { b: 306, r: 306, k: 300, bein: [229, 3, 229, 3] },
    { b: 313, r: 313, k: 306, bein: [216, 3, 216, 3] }, .33, .5),
  ab: zweimal(1.7, 1.2),
  zeig: [[0, 'po', 'Hüfte hoch wie ein V'], [1, 'kopf', 'Kopf vor die Hände'], [2, 'ellbogenL', 'Ellbogen nach hinten']],
  falsch: { text: 'Die Hüfte sinkt ab. Der Kopf geht zwischen die Hände.', h: { oben: { b: 325, r: 325, k: 320, bein: [208, 3, 208, 3], fuss: ballen(.10, -1.18, -66), hand: bo(.25, .17, { d: 6, e: [.45, 0, -1] }) }, mitte: { b: 330, r: 330, k: 325, bein: [205, 3, 205, 3] }, unten: { b: 338, r: 338, k: 330, bein: [201, 3, 201, 3], passe: [['rumpf', 'schulter', .26]] } }, zeig: [[0, 'po', 'Hüfte ist zu tief'], [1, 'kopf', 'Kopf muss vor die Hände']] }
};
B.pikeh = {
  ger: [['stuhl', { y: .45, z: -1.01, r: -1 }]], sicht: [72, 8], 
  h: spitz(
    { b: 274, r: 274, k: 270, a: [274, 6, 274, 4], bein: [211.5, 3, 211.5, 3], hand: bo(.25, 0, { d: 6, e: [.45, 0, -1] }), fuss: zehenAuf(.10, .45, -.88, -72) },
    { b: 277, r: 277, k: 274, bein: [203.5, 3, 203.5, 3] },
    { b: 280, r: 280, k: 280, bein: [195.5, 3, 195.5, 3] }, .34, .54),
  ab: zweimal(1.8, 1.3),
  zeig: [[0, 'fussL', 'Zehen auf den Stuhl'], [0, 'po', 'Hüfte über die Hände'], [1, 'kopf', 'Kopf vor die Hände'], [2, 'ellbogenL', 'Arme ganz strecken']],
  falsch: { text: 'Die Hüfte ist zu tief, es wird ein Liegestütz.', h: { oben: { b: 345, r: 350, k: 350, bein: [186, 3, 186, 3], hand: bo(.25, .33, { d: 6, e: [.45, 0, -1] }) }, mitte: { b: 340, r: 345, k: 350, bein: [180, 3, 180, 3] }, unten: { b: 336, r: 344, k: 354, bein: [174, 3, 174, 3], passe: [['rumpf', 'schulter', .22]] } }, zeig: [[0, 'po', 'Hüfte ist zu tief'], [1, 'po', 'Hüfte über die Hände']] }
};
const einarm = (b, hand, fuss, tief, m = {}) => brett(Object.assign({ b, r: b, k: b - 5, bein: [180 + b, 14.3, 180 + b, 14.3], aR: [160 + b, 26, 180 + b, -70], sR: [0, 0], handL: hand, fuss }, m.oben), tief, Object.assign({}, m, { mitte: Object.assign({ sR: [0, 0] }, m.mitte), unten: Object.assign({ sR: [0, 0] }, m.unten) }));
const aufgedreht = b => ({ bd: -12, dr: -13, aR: [151 + b, 15, 229 + b, -58] }); // Fehler: die freie Schulter dreht nach oben
B.ein = {
  ger: [], sicht: [58, 14], matte: [0, -.62, .52, 1.05],
  h: einarm(19, bo(.14, 0, { d: 4, e: [.35, .2, -1] }), ballen(.33, -1.31, -78, knieAb), .20),
  ab: [['oben', 0, .7, 0], ['oben', .3, .9, 1], ['mitte', .9, 0, 1], ['unten', .9, .3, 2], ['mitte', .6, 0, 2], ['oben', .6, .6, 2], ['mitte', .9, 0, 2], ['unten', .9, .3, 2], ['mitte', .6, 0, 2], ['oben', .6, .5, 2]],
  zeig: [[0, 'handL', 'Hand unter die Schulter'], [0, 'fussR', 'Füße breit'], [1, 'ellbogenL', 'Ellbogen nah am Körper'], [1, 'bauch', 'Alles fest anspannen'], [2, 'brust', 'Tief runter, in einem Zug hoch']],
  falsch: { text: 'Die Schulter dreht weit auf.', h: { oben: aufgedreht(19) }, zeig: [[1, 'schulterR', 'Schulter dreht auf'], [2, 'schulterR', 'Schultern waagerecht halten']] }, eng: .5
};
B.einh = {
  ger: [['kiste', { y: .42, z: .16, t: .45, b: 1.0 }]], sicht: [62, 12], 
  h: einarm(38, handAuf(.14, .42, 0, { d: 4, e: [.35, .1, -1] }), ballen(.33, -1.24, -64, knieAb), .64, { hoch: .98, unten: { k: 30 } }),
  ab: [['oben', 0, 1.1, 0], ['oben', .3, 1, 1], ['mitte', .9, 0, 2], ['unten', .9, .3, 2], ['mitte', .6, 0, 2], ['oben', .6, .6, 2], ['mitte', .9, 0, 2], ['unten', .9, .3, 2], ['mitte', .6, 0, 2], ['oben', .6, .5, 2]],
  zeig: [[0, 'handL', 'Eine Hand auf die Kante'], [0, 'fussR', 'Füße breit'], [1, 'handR', 'Andere Hand auf den Rücken'], [1, 'huefte', 'Gerade wie ein Brett'], [2, 'brust', 'Langsam runter, dann hoch']],
  falsch: { text: 'Der Körper dreht sich zur Seite auf.', h: { oben: aufgedreht(38) }, zeig: [[1, 'schulterR', 'Schulter dreht auf'], [2, 'schulterR', 'Schultern waagerecht halten']] }, eng: .5
};
const zweiHaende = bo(.27, 0, { e: [.77, .15, -.63] });
B.einn = {
  ger: [], sicht: [-34, 16], matte: [0, -.62, .52, 1.05],
  h: Object.assign(einarm(19, bo(.17, 0, { d: 4, e: [.45, .2, -.9] }), ballen(.33, -1.31, -78, knieAb), .20), {
    raus: { von: 'unten', aR: [172, 66, 196, 24], sR: [-4, -4] }, // die freie Hand kommt außen herum zum Boden
    ueber: { von: 'unten', aR: [165, 66, 225, 14], handR: handAuf(.42, .17, -.13, { e: [.77, .15, -.63] }), sR: [-4, -8] },
    stell: { von: 'unten', aR: [190, 50, 290, 0], handR: zweiHaende, sR: [-4, -8] },
    druck: { von: 'mitte', aR: [220, 45, 300, 0], handR: zweiHaende, sR: [-2, 0] },
    hoch: { von: 'oben', aR: [293, 6, 289, 4], handR: zweiHaende, sR: [0, 10] },
    heb: { von: 'oben', aR: [240, 40, 270, 10], handR: handAuf(.36, .20, -.10, { e: [.77, .15, -.63] }), sR: [0, 0], passe: [['alles', 'arm', .9038]] }, // Mittel aus dem gestreckten und dem gehobenen Arm
    weg: { von: 'oben', aR: [200, 52, 178, 30], sR: [0, 0] }
  }),
  ab: [['oben', 0, 1.1, 0], ['mitte', 2, 0, 1, 'gleich'], ['unten', 2, .4, 1, 'gleich'], ['raus', .5, 0, 2], ['ueber', .5, 0, 2], ['stell', .3, .3, 2], ['druck', .6, 0, 2], ['hoch', .6, .5, 2], ['heb', .35, 0, 2], ['weg', .4, 0, 0], ['oben', .5, .5, 0]],
  zeig: [[0, 'fussR', 'Füße breit'], [0, 'handR', 'Freie Hand auf den Rücken'], [1, 'brust', 'Zähl langsam bis vier'], [2, 'handR', 'Zweite Hand dazu']],
  falsch: { text: 'Du lässt dich fallen.', ab: [['oben', 0, 1.2, 0], ['mitte', .22, 0, 1], ['unten', .22, 1.4, 1], ['raus', .5, 0, 2], ['ueber', .5, 0, 2], ['stell', .3, .3, 2], ['druck', .6, 0, 2], ['hoch', .6, .5, 2], ['heb', .35, 0, 2], ['weg', .4, 0, 0], ['oben', .5, .5, 0]], h: {}, zeig: [[1, 'brust', 'Nicht fallen, 4 Sekunden']] }, eng: .5
};
B.bogen = (() => { // Archer: der gestreckte Arm führt. Der ganze Körper schwenkt um die Füße (g), Hände und Füße bleiben stehen, darum werden ihre Punkte zurückgedreht
  const HX = .52, FX = .055, FZ = -1.36, e = [.6, .4, -.7];
  const punkt = (x, z, dreh) => { const w = dreh * Math.PI / 180; return [x * Math.cos(w) - z * Math.sin(w), z * Math.cos(w) + x * Math.sin(w)]; };
  const seite = (v, arm, w, neig, dreh) => { // v = 1: Brust zur linken Hand; arm = wie weit der gestreckte Arm zur Seite zeigt
    const A = v > 0 ? 'L' : 'R', G = v > 0 ? 'R' : 'L', nah = punkt(HX, 0, dreh), fern = punkt(-HX, 0, dreh), f1 = punkt(FX, FZ, dreh), f2 = punkt(-FX, FZ, dreh);
    return { b: neig, r: neig, k: neig + 8, g: [0, v * dreh, 0], anker: 'H' + G, s: [-2, 0], bein: [180 + neig, 4, 180 + neig, 4],
      ['a' + G]: [w, arm, w, arm], ['a' + A]: [190, 50, 268, 4], ['hand' + A]: bo(nah[0], nah[1], { d: 32 - dreh, e }), ['hand' + G]: bo(-fern[0], fern[1], { d: 32 + dreh, e }),
      ['fuss' + A]: ballen(f1[0], f1[1], -78, { d: 9 - dreh, e: [0, -1, .3] }), ['fuss' + G]: ballen(-f2[0], f2[1], -78, { d: 9 + dreh, e: [0, -1, .3] }) };
  };
  const S = [[45, 254, 11.6, 2.6], [53, 247.5, 9.4, 3.6], [61, 239.5, 7, 4.2], [68, 227, 4.2, 4.6]], h = { oben: { b: 16, r: 16, k: 12, a: [274, 30, 270, 30], bein: [196, 4, 196, 4], hand: bo(HX, 0, { d: 32, e }), fuss: ballen(FX, FZ, -78, { e: [0, -1, .3] }), anker: 'F', s: [0, 8], passe: [['alles', 'arm', .997]] } };
  S.forEach((q, i) => { h['l' + (i + 1)] = seite(1, ...q); h['r' + (i + 1)] = seite(-1, ...q); });
  const falsch = (tief, dreh) => Object.assign({}, seite(1, 0, 0, 16, dreh), { anker: 'F', aR: [190, 50, 268, 4], passe: [['alles', 'schulter', tief]] });
  const weg = (x, s) => [[x + 1, .45, 0, s], [x + 2, .45, 0, s], [x + 3, .45, 0, s], [x + 4, .45, .4, s], [x + 3, .3, 0, 2], [x + 2, .3, 0, 2], [x + 1, .3, 0, 2], ['oben', .35, .6, 2]];
  return {
    ger: [], sicht: [16, 20], matte: [0, -.62, .62, 1.05], h,
    ab: [['oben', 0, 1.1, 0], ...weg('l', 1), ...weg('r', 2)],
    zeig: [[0, 'handL', 'Hände sehr weit auseinander'], [1, 'schulterL', 'Brust zu einer Hand'], [1, 'ellbogenR', 'Der Arm bleibt gestreckt'], [2, 'huefte', 'Hochdrücken, Seite wechseln']],
    falsch: { text: 'Der gestreckte Arm beugt sich.', h: { f1: falsch(.34, 1.2), f2: falsch(.20, 2.2) }, ab: [['oben', 0, 1, 0], ['f1', .9, 0, 1], ['f2', .9, 1, 1], ['f1', .7, 0, 2], ['oben', .7, .6, 2]], zeig: [[0, 'handL', 'Hände sehr weit auseinander'], [1, 'ellbogenR', 'Der Arm muss gerade bleiben']] }
  };
})();
B.dips = {
  ger: [['barren', { y: 1.25, x: .26 }]], sicht: [58, 6], 
  h: {
    oben: { b: 82, r: 84, k: 84, a: [270, 7, 270, 7], bein: [268, 2, 226, 2], fuss: 'p', hand: ba(.26, 1.25, 0, { e: [.25, 0, -1] }), s: [-10, 4], passe: [['arme', 'lot', 0]] },
    unten: { von: 'oben', b: 64, r: 62, k: 72, a: [180, 10, 292, 4], bein: [262, 2, 218, 2], s: [-8, 0], passe: [['unterarme', 'lot', 0]] }
  },
  ab: [['oben', 0, 1.1, 0], ['unten', 1.6, .3, 1], ['oben', 1.1, .6, 2], ['unten', 1.6, .3, 1], ['oben', 1.1, .4, 2]],
  zeig: [[0, 'ellbogenL', 'Arme gestreckt'], [1, 'ellbogenL', 'Oberarme waagerecht'], [2, 'schulterL', 'Schultern bleiben unten']],
  falsch: { text: 'Du gehst zu tief, die Schultern gehen hoch.', h: { unten: { a: [140, 14, 292, 4], s: [26, 0], b: 68, r: 66, bein: [262, 2, 200, 2] } }, zeig: [[1, 'schulterL', 'Schultern an den Ohren'], [2, 'ellbogenL', 'Nur bis waagerecht runter']] }
};
B.sdips = {
  ger: [['stange', { y: 1.15 }]], sicht: [54, 8], 
  h: {
    oben: { b: 70, r: 72, k: 76, a: [262, 8, 262, 8], bein: [264, 2, 260, 2], fuss: 'p', hand: st(.27, 0, { p: [.27, 1.15, 0], e: [.3, .2, -1] }), s: [-8, 6], passe: [['arme', 'lot', -.01, 30]] },
    unten: { von: 'oben', b: 50, r: 46, k: 64, a: [175, 14, 300, 4], bein: [286, 2, 282, 2], s: [-6, 0], passe: [['unterarme', 'lot', -.025, 30]] }
  },
  ab: [['oben', 0, 1.1, 0], ['unten', 1.6, .3, 1], ['oben', 1.1, .6, 2], ['unten', 1.6, .3, 1], ['oben', 1.1, .4, 2]],
  zeig: [[0, 'handL', 'Hände auf der Stange'], [1, 'brust', 'Brust zur Stange'], [1, 'ellbogenL', 'Ellbogen nach hinten'], [2, 'ellbogenL', 'Arme ganz strecken']],
  falsch: { text: 'Die Ellbogen gehen weit nach außen.', h: { oben: { hand: st(.27, 0, { p: [.27, 1.15, 0], e: [1, .2, -.1] }) } }, zeig: [[1, 'ellbogenL', 'Ellbogen nach hinten führen']], sicht: [24, 8] }
};
B.stuhldips = {
  ger: [['stuhl', { y: .45, z: -.25, r: -1 }]], sicht: [66, 8], 
  h: {
    oben: { b: 98, r: 97, k: 92, a: [254, 4, 254, 4], bein: [350, 3, 290, 3], fuss: steht(.13, .80, 6, { e: [0, 1, .4] }), hand: { typ: 'kante', p: [.19, .45, -.075], a: 0, r: 0, f: 'kante', e: [.15, 0, -1] }, s: [-10, 0], anker: 'H' },
    unten: { von: 'oben', b: 96, r: 94, k: 90, a: [180, 4, 294, 4], bein: [5, 3, 280, 3], s: [-2, 0] }
  },
  ab: [['oben', 0, 1.1, 0], ['unten', 1.5, .3, 1], ['oben', 1.0, .5, 2], ['unten', 1.5, .3, 1], ['oben', 1.0, .4, 2]],
  zeig: [[0, 'handL', 'Hände an die Stuhlkante'], [0, 'fussL', 'Beine nach vorn'], [1, 'po', 'Po dicht am Stuhl'], [2, 'ellbogenL', 'Arme ganz strecken']],
  falsch: { text: 'Der Po ist zu weit weg vom Stuhl.', h: { oben: { a: [236, 4, 236, 4], b: 94, r: 93 }, unten: { a: [186, 4, 268, 4], b: 90, r: 88 } }, zeig: [[0, 'po', 'Po zu weit vorn'], [1, 'po', 'Dicht am Stuhl bleiben']] }
};
B.kr = {
  ger: [], sicht: [62, 10], 
  h: {
    hock: { b: 40, r: 26, k: 34, a: [262, 12, 284, 6], bein: [2, 34, 232, -6], hand: bo(.23, 0), fuss: ballen(.12, -.37, -48, { d: 16 }), anker: 'H', passe: [['rumpf', 'huefte', .36]] },
    vor: { b: 24, r: -4, k: 26, a: [222, 19.5, 290, 0], bein: [330, 40, 210, -20], hand: bo(.23, 0), fuss: ballen(.10, -.50, -70, { d: 8 }), anker: 'H', knieArm: .8, passe: [['rumpf', 'knie', .8], ['arme', 'lot', -.05, 40]] },
    eins: { von: 'vor', fussL: 'p', beinL: [330, 40, 168, -34], passe: [['rumpf', 'knie', .8], ['arme', 'lot', .0, 40]] },
    frei: { von: 'vor', fuss: 'p', bein: [330, 40, 162, -34], k: 52, passe: [['rumpf', 'knie', .8], ['arme', 'lot', .035, 40]] }
  },
  ab: [['hock', 0, .8, 0], ['vor', 1.4, .5, 0], ['eins', .9, .5, 1], ['frei', .8, 2.4, 2], ['vor', .9, .25, 2], ['hock', 1.1, .3, 2]],
  zeig: [[0, 'knieL', 'Knie an die Oberarme'], [1, 'fussL', 'Erst einen Fuß lösen'], [2, 'fingerL', 'Mit den Fingern bremsen'], [2, 'blick', 'Blick vor die Hände']],
  falsch: { text: 'Du springst hinein, statt dich vorzulehnen.', h: { frei: { passe: [['rumpf', 'knie', .8], ['arme', 'lot', -.07, 40]] } }, zeig: [[2, 'schulterL', 'Schultern weiter nach vorn']] }, eng: .2
};
B.krz = {
  ger: [], sicht: [62, 10], 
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
  ger: [['wand', { z: 0, r: -1 }]], sicht: [70, 6], lehnt: 1,
  h: Object.assign(nenne(WEG, 'h'), { schraeg: SCHRAEG }),
  ab: [['h0', 0, .8, 0], ...rauf(WEG.length, .3507), ['schraeg', .4, 3, 1], ...runter(WEG.length, .3807, 2)],
  zeig: [[0, 'fussL', 'Mit den Füßen hochlaufen'], [1, 'schulterL', 'Boden wegdrücken'], [1, 'bauch', 'Bauch zur Wand'], [2, 'fussL', 'Langsam herunterlaufen']],
  falsch: { text: 'Hohlkreuz und gebeugte Arme.', h: { schraeg: wand({ b: 290, r: 330, k: 344, a: [238, 26, 300, 0], bein: [118, 0, 118, 0], passe: [['alles', 'arm', .94]] }) }, zeig: [[1, 'huefte', 'Bauch und Po fest machen'], [1, 'ellbogenL', 'Arme strecken']] }
};
const NAH = lauf([[1.04, 1.04, 1.59, 1.59], [1.04, .82, 1.59, 1.59, .83], [.64, .82, 1.72, 1.59, .825], [.64, .47, 1.72, 1.85], [.295, .47, 1.88, 1.85], [.295, .295, 1.88, 1.88, .86]]), FERN = lauf([[1.04, 1.04, 1.59, 1.59], [1.04, .8, 1.59, 1.59, .82], [.54, .8, 1.72, 1.59, .815], [.54, .54, 1.72, 1.84, .83], [.54, .54, 1.87, 1.87, .85]]);
B.hsb = {
  ger: [['wand', { z: 0, r: -1 }]], sicht: [70, 6], lehnt: 1,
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
  ger: [['wand', { z: 0, r: -1 }]], sicht: [84, 5], lehnt: 1,
  h: {
    steh: wand({ b: 272.2, r: 269.2, k: 303, a: [272.2, 3, 272.2, 3], bein: [93.2, .5, 93.2, .5], hand: wh(.22, .235), fuss: 'p', s: [8, 0] }),
    frei: wand({ b: 270, r: 266, k: 302, a: [270, 3, 270, 3], bein: [94, .5, 94, .5], hand: wh(.22, .235), fuss: 'p', s: [8, 0], passe: [['alles', 'lot', .2]] })
  },
  ab: [['steh', 0, 1.2, 0], ['frei', 1.1, .6, 1], ['frei', 0, 1.8, 2], ['steh', 1.1, .5, 2]],
  zeig: [[0, 'zehenL', 'Zehen an der Wand'], [1, 'fingerL', 'Finger in den Boden drücken'], [1, 'zehenL', 'Zehen lösen sich'], [2, 'zehenL', '2 Sekunden frei stehen']],
  falsch: { text: 'Du stößt dich mit den Füßen ab.', h: { frei: wand({ b: 262, r: 274, k: 306, a: [271, 3, 271, 3], beinL: [84, 1, 58, 1], beinR: [90, 1, 48, 1], passe: 0 }) }, ab: [['steh', 0, 1.2, 0], ['frei', .4, .9, 1, 'schnell'], ['steh', .8, .8, 2]], zeig: [[1, 'zehenL', 'Nicht abstoßen'], [2, 'fingerL', 'Nur mit den Fingern steuern']] }
};
const SCHWUNG = {
  ansatz: { b: 318, r: 315, k: 330, a: [278, 3, 278, 3], beinL: [262, 1, 214, 1], beinR: [300, 2, 240, 2], hand: bo(.22, 0), fussL: ballen(.11, -.96, -70, { d: 0 }), fussR: ballen(.11, -.6, -26, { d: 0 }), s: [4, 0] },
  loes: { von: 'ansatz', b: 311, r: 308, k: 325, a: [276.5, 3, 276.5, 3], beinL: [241, 1, 221, 1], fussL: 'p', fussR: ballen(.11, -.6, -38, { d: 0 }) },
  abdruck: { von: 'ansatz', b: 297, r: 294, k: 316, a: [273, 3, 273, 3], beinL: [156, 1, 148, 1], beinR: [285, 2, 235, 2], fussL: 'p', fussR: ballen(.11, -.6, -66, { d: 0 }) },
  spagat: { von: 'ansatz', b: 281, r: 278, k: 308, a: [270, 3, 270, 3], beinL: [100, 1, 95, 1], beinR: [188, 2, 168, 2], fussL: 'p', fussR: 'p', s: [8, 0] },
  oben: { b: 270, r: 268, k: 302, a: [270, 3, 270, 3], bein: [90, .5, 90, .5], hand: bo(.22, 0), fuss: 'p', s: [8, 0], passe: [['alles', 'lot', -.02]] }
};
const hoch = (s, halt) => [['loes', .26, 0, s], ['abdruck', .36, 0, s], ['spagat', .4, 0, s], ['oben', .57, halt, s]], herab = (s, halt) => [['spagat', .67, 0, s], ['abdruck', .55, 0, s], ['loes', .36, 0, s], ['ansatz', .27, halt, s]];
const rueck = h => Object.fromEntries(Object.entries(h).map(([k, p]) => [k, Object.assign({}, p, { g: [0, 180, 0] })])), WAND_R = ['wand', { z: -.254, r: -1 }];
const LEHNT = { b: 264, r: 265, k: 300, a: [267, 3, 267, 3], bein: [82, 1, 82, 1], hand: bo(.22, 0), fuss: 'p', s: [8, 0] };
B.kick = {
  ger: [WAND_R], sicht: [68, 6], lehnt: 1, tempo: 7, ruck: 2.6,
  h: rueck(Object.assign({}, SCHWUNG, { oben: LEHNT })),
  ab: [['ansatz', 0, 1, 0], ...hoch(1, 1.4), ...herab(2, .5)],
  zeig: [[0, 'handR', 'Eine Handlänge vor die Wand'], [0, 'fussL', 'Ein Bein nach hinten'], [1, 'ferseR', 'Ferse berührt die Wand leicht'], [2, 'fussR', 'Zurück auf ein Bein']],
  falsch: { text: 'Zu viel Schwung, die Arme sind gebeugt.', h: { abdruck: { a: [244, 26, 306, -8] }, spagat: { a: [240, 28, 300, -10] }, oben: { b: 250, r: 283, k: 316, a: [250, 26, 290, -14], bein: [81, 5, 71, 5] } }, zeig: [[1, 'ellbogenR', 'Arme strecken'], [2, 'fussR', 'Weniger Schwung']], ab: [['ansatz', 0, .8, 0], ['loes', .2, 0, 1], ['abdruck', .29, 0, 1], ['spagat', .35, 0, 1], ['oben', .57, 1.4, 1], ...herab(2, .5)] }
};
B.hs = {
  ger: [], sicht: [66, 6], tempo: 6, ruck: 2.4,
  h: SCHWUNG,
  ab: [['ansatz', 0, .9, 0], ...hoch(1, 3), ...herab(2, .6)],
  zeig: [[0, 'fussL', 'Ein Bein nach hinten'], [1, 'fingerL', 'Mit den Fingern steuern'], [1, 'knieL', 'Körper lang machen'], [2, 'fussR', 'Erst einen Fuß aufsetzen']],
  falsch: { text: 'Du übst weiter, obwohl du müde bist.', h: { oben: { b: 254, r: 288, k: 312, a: [252, 24, 292, -12], beinL: [104, 6, 96, 6], beinR: [80, 8, 66, 8], s: [-6, 0], passe: [['alles', 'lot', -.01]] } }, zeig: [[1, 'ellbogenL', 'Arme knicken ein'], [1, 'huefte', 'Hohlkreuz: mach Pause']] }
};
B.knie = {
  ger: [], sicht: [58, 6], 
  h: {
    steh: { b: 90, r: 90, k: 90, a: [300, 10, 312, 6], bein: [270, 7, 270, 5], fuss: steht(.17, 0, 16), anker: 'F' },
    tief: { von: 'steh', b: 56, r: 54, k: 82, a: [2, 5, 4, 2], bein: [12, 24, 246, 3] }
  },
  ab: [['steh', 0, .9, 0], ['tief', 1.6, .5, 1], ['steh', 1.2, .4, 2], ['tief', 1.6, .5, 1], ['steh', 1.2, .3, 2]],
  zeig: [[0, 'fussL', 'Zehen leicht nach außen'], [1, 'knieL', 'Knie über den Zehen'], [1, 'po', 'Hüfte nach hinten'], [2, 'ferseR', 'Fersen bleiben am Boden']],
  falsch: { text: 'Die Knie fallen nach innen.', h: { tief: { bein: [12, 2, 246, 16] } }, zeig: [[1, 'knieL', 'Knie nach außen drücken']], sicht: [14, 6] }
};
const zwi = (x, y, t) => typeof x === 'number' && typeof y === 'number' ? x + (y - x) * t : Array.isArray(x) && Array.isArray(y) ? x.map((v, i) => zwi(v, y[i], t)) : x && y && typeof x === 'object' && typeof y === 'object' ? Object.fromEntries(Object.keys(Object.assign({}, x, y)).map(k => [k, zwi(x[k], y[k], t)])) : t < .5 ? x : y;
const ganz = (H, k) => { const q = H[k], o = q.von ? Object.assign({}, ganz(H, q.von), q, { von: null }) : Object.assign({ s: [0, 0] }, q); if (o.bein) for (const s of ['beinL', 'beinR']) if (!q[s] || !o[s]) o[s] = q[s] || o.bein; return o; };
const fein = U => {
  const mach = (H, ab, v) => { const neu = {}, aus = []; ab.forEach(([k, d, ...rest], i) => { const vor = i && ab[i - 1][0], A = i && ganz(H, vor), B = ganz(H, k), m = !i || vor === k ? 1 : Math.min(12, Math.max(4, Math.ceil(Math.abs(B.b - A.b) / 14))); if (m > 1) { for (let j = 1; j < m; j++) { const z = v + i + '_' + j; neu[z] = zwi(A, B, j / m); aus.push([z, d / m * 1.0013, 0, rest[1], rest[2]]); } } aus.push([k, m > 1 ? d / m : d, ...rest]); }); return [neu, aus]; };
  const f = U.falsch, [h, ab] = mach(U.h, U.ab, 'z'); if (f) { const H = Object.assign({}, U.h); for (const k in f.h) H[k] = Object.assign({}, U.h[k], f.h[k]); const [fh, fab] = mach(H, f.ab || U.ab, f.ab ? 'f' : 'z'); f.h = Object.assign({}, f.h, fh); if (f.ab) f.ab = fab; } U.h = Object.assign({}, U.h, h); U.ab = ab; return U;
};
const gr = a => st(.25, a, { e: [.5, -Math.cos(a * Math.PI / 180), Math.sin(a * Math.PI / 180)] });
const he = (r, a, bein, m) => Object.assign({ b: r, r, k: r - 8, a: [a, 7, a, 7], bein, hand: gr(a), s: [-12, 2], passe: [['arme', 'lot', 0, 40]] }, m);
const STANGE = [['stange', { y: 2.45, b: 1.15 }]], HOCK = [122, -2, -16, 1], OFFEN = [90, 4, -8, 2], LANG = [1, 2, 1, 2];
const FRONT = {
  hang: he(92, 92, [-92, 3, -98, 3], { k: 86, s: [2, 0] }),
  knie: he(100, 82, [-10, 0, -106, 1], { k: 90, s: [-10, 0] }),
  hock: he(183, 73, HOCK, { k: 172 })
};
B.flt = fein({
  ger: STANGE, sicht: [55, 4], 
  h: Object.assign({ aktiv: { von: 'hock', s: [-20, -2] } }, FRONT),
  ab: [['hang', 0, .7, 0], ['knie', .8, 0, 0], ['hock', 1.4, 1.4, 1], ['aktiv', .5, 1.8, 2], ['knie', 1.5, 0, 2], ['hang', .9, .4, 2]],
  zeig: [[0, 'knieL', 'Knie zur Brust'], [1, 'ruecken', 'Rücken waagerecht'], [1, 'ellbogenL', 'Arme gestreckt'], [2, 'schulterL', 'Schulterblätter nach unten']],
  falsch: { text: 'Die Arme beugen sich, der Po hängt zu tief.', h: { hock: { b: 146, r: 146, k: 136, a: [20, 26, 88, 0], hand: gr(85), bein: [92, 4, -42, 0] }, aktiv: { b: 146, r: 146, k: 136, a: [20, 26, 88, 0], hand: gr(85), bein: [92, 4, -42, 0] } }, zeig: [[1, 'po', 'Po auf Schulterhöhe'], [1, 'ellbogenL', 'Arme strecken']] }
});
B.fla = fein({
  ger: STANGE, sicht: [55, 4], 
  h: Object.assign({ offen: he(181, 67, OFFEN, { k: 172 }), fest: { von: 'offen', s: [-18, -2] } }, FRONT),
  ab: [['hang', 0, .5, 0], ['knie', .8, 0, 0], ['hock', 1.3, .4, 0], ['offen', .9, 1.3, 1], ['fest', .5, 1.7, 2], ['hock', .9, .1, 2], ['knie', 1.4, 0, 2], ['hang', .9, .3, 2]],
  zeig: [[0, 'knieL', 'Erst angehockt'], [1, 'knieL', 'Oberschenkel senkrecht'], [1, 'unten', 'Unterer Rücken gerade'], [2, 'ellbogenL', 'Arme bleiben gestreckt']],
  falsch: { text: 'Der Rücken bleibt rund.', h: { offen: { b: 214, r: 158, k: 146, bein: [122, 4, 0, 2] }, fest: { b: 214, r: 158, k: 146, bein: [122, 4, 0, 2] } }, zeig: [[1, 'unten', 'Rücken gerade machen'], [2, 'unten', 'Rücken gerade machen']] }
});
B.fle = fein({
  ger: STANGE, sicht: [55, 4], 
  h: Object.assign({ offen: he(181, 67, OFFEN, { k: 172 }), links: he(180, 62, OFFEN, { k: 171, beinL: LANG }), rechts: he(180, 62, OFFEN, { k: 171, beinR: LANG }) }, FRONT),
  ab: [['hang', 0, .5, 0], ['knie', .8, 0, 0], ['hock', 1.3, .2, 0], ['offen', .8, .4, 0], ['links', .9, 1.9, 1], ['offen', .8, .1, 2], ['rechts', .8, 1.9, 2], ['hock', 1, 0, 2], ['knie', 1.4, 0, 2], ['hang', .9, .3, 2]],
  zeig: [[0, 'knieL', 'Erst die Hüfte öffnen'], [1, 'fussL', 'Ein Bein lang strecken'], [1, 'huefte', 'Hüfte auf Schulterhöhe'], [2, 'fussR', 'Nach der Hälfte wechseln']],
  falsch: { text: 'Die Hüfte sinkt ab.', h: { links: { b: 156, r: 156, k: 146, bein: [70, 4, -30, 2], beinL: [-22, 2, -22, 2] }, rechts: { b: 156, r: 156, k: 146, bein: [70, 4, -30, 2], beinR: [-22, 2, -22, 2] } }, zeig: [[1, 'huefte', 'Hüfte höher'], [2, 'huefte', 'Hüfte höher']] }
});
B.fl = fein({
  ger: STANGE, sicht: [55, 4], 
  h: Object.assign({ offen: he(181, 67, OFFEN, { k: 172 }), lang: he(180, 57, LANG, { k: 172, s: [-16, 0] }) }, FRONT),
  ab: [['hang', 0, .5, 0], ['knie', .8, 0, 0], ['hock', 1.3, 0, 0], ['lang', 1.2, 1.2, 0], ['lang', 0, 1.8, 1], ['hock', 1.3, 0, 2], ['knie', 1.4, 0, 2], ['hang', .9, .4, 2]],
  zeig: [[0, 'huefte', 'Gerade und waagerecht'], [1, 'po', 'Po und Bauch fest'], [1, 'ellbogenL', 'Arme gestreckt'], [2, 'knieL', 'Anhocken, langsam zurück']],
  falsch: { text: 'Die Hüfte knickt ein.', h: { lang: { b: 158, r: 162, k: 152, bein: [24, 2, 24, 2] } }, zeig: [[0, 'huefte', 'Hüfte hoch, nicht knicken'], [1, 'huefte', 'Hüfte hoch, nicht knicken']] }
});
B.flr = fein({
  ger: STANGE, sicht: [55, 4], 
  h: Object.assign({ start: he(104, 80, [30, 4, -98, 1], { k: 96, s: [-4, 0] }) }, FRONT),
  ab: [['start', 0, .8, 0], ['hock', 1.2, .8, 1], ['start', 1.8, .5, 2], ['hock', 1.2, .8, 1], ['start', 1.8, .3, 2]],
  zeig: [[0, 'knieL', 'Knie zur Brust'], [1, 'ellbogenL', 'Arme bleiben gestreckt'], [1, 'ruecken', 'Bis in die Waagerechte'], [2, 'huefte', 'Langsam zurück']],
  falsch: { text: 'Du holst Schwung.', h: { start: { b: 74, r: 78, k: 80, bein: [-70, 4, -170, 2], passe: [['arme', 'lot', -.12, 40]] } }, zeig: [[0, 'knieL', 'Kein Schwung holen'], [2, 'knieL', 'Ruhig und langsam']] }
});
const HINTEN = Object.assign({}, FRONT, {
  klein: he(243, 78, [210, -3, 58, 1], { r: 182, k: 170, s: [-20, 0] }), // ganz klein machen, damit die Füße zwischen den Armen unter der Stange durchpassen
  durch: he(253, 82, [220, -3, 80, 1], { r: 192, k: 178, s: [-22, 0] }),
  unten: he(274, 86, [239, -3, 101, 1], { r: 214, k: 199, s: [-20, 0] }),
  kopf: he(284, 88, [222, -2, 84, 1], { r: 264, k: 250, s: [-8, 0], a: [88, 9, 88, 9] }),
  bock: he(362, 113, [300, 3, 172, 0], { r: 358, k: 366, s: [-8, 0] })
}), BOFFEN = [272, 3, 182, 2], BLANG = [180, 2, 180, 2];
const rein = (f, halt) => [['knie', .85 * f, 0, 0], ['hock', 1.05 * f, 0, 0], ['klein', .6 * f, 0, 0], ['durch', .4 * f, 0, 0], ['unten', .25 * f, 0, 0], ['kopf', .35 * f, halt || 0, 0]];
const raus = f => [['kopf', 1.2 * f, 0, 2], ['unten', .35 * f, 0, 2], ['durch', .25 * f, 0, 2], ['klein', .4 * f, 0, 2], ['hock', .6 * f, 0, 2], ['knie', 1.15 * f, 0, 2], ['hang', .9 * f, .4, 2]];
const TIEF = he(393, 102, [268, 2, 262, 2], { r: 397, k: 394, s: [-6, 0] });
B.ghang = fein({
  ger: STANGE, sicht: [125, 4], 
  h: Object.assign({ tief: TIEF }, HINTEN),
  ab: [['hang', 0, .6, 0], ...rein(1, .3), ['bock', 1.3, 0, 1], ['tief', 1.4, 2.6, 1], ['bock', 1.3, 0, 2], ...raus(1)],
  zeig: [[0, 'knieL', 'Knie zur Brust'], [0, 'fussL', 'Zwischen den Armen durch'], [1, 'fussL', 'Füße nur so tief es guttut'], [2, 'huefte', 'Langsam zurückrollen']],
  falsch: { text: 'Du lässt dich in die Dehnung fallen.', ab: [['hang', 0, .4, 0], ...rein(.9, .2), ['bock', .95, 0, 1], ['tief', .7, 1.8, 1]], h: { tief: { b: 414, r: 420, k: 384, bein: [262, 4, 250, 4], s: [10, 0] } }, zeig: [[0, 'knieL', 'Langsam bleiben'], [1, 'schulterL', 'Nicht fallen lassen']] }
});
B.skin = fein({
  ger: STANGE, sicht: [125, 4], 
  h: Object.assign({ tief: he(388, 104, [292, 3, 210, 1], { r: 388, k: 390, s: [-8, 0] }) }, HINTEN),
  ab: [['hang', 0, .7, 0], ...rein(1), ['bock', 1, 0, 0], ['tief', .7, 1.2, 1], ['bock', .7, 0, 2], ...raus(1)],
  zeig: [[0, 'knieL', 'Klein machen und rollen'], [1, 'schulterL', 'Schultern fest halten'], [1, 'huefte', 'Unten kurz stoppen'], [2, 'ellbogenL', 'Arme bleiben gestreckt']],
  falsch: { text: 'Zu schnell und mit Schwung.', ab: [['hang', 0, .3, 0], ['schwung', .75, 0, 0], ...rein(.7), ['bock', .85, 0, 0], ['tief', .45, .3, 1], ['bock', .45, 0, 2], ...raus(.75)], h: { schwung: he(76, 90, [-116, 3, -150, 3], { r: 80, k: 80, s: [0, 0], passe: [['arme', 'lot', -.12, 40]] }) }, zeig: [[0, 'fussL', 'Kein Schwung'], [2, 'huefte', 'Langsamer']] }
});
B.blt = fein({
  ger: STANGE, sicht: [125, 4], 
  h: Object.assign({}, HINTEN),
  ab: [['hang', 0, .5, 0], ...rein(1, .2), ['bock', 1.4, .8, 0], ['bock', 0, 1.4, 1], ['bock', 0, 1.4, 2], ...raus(1)],
  zeig: [[0, 'huefte', 'Rückwärts durchrollen'], [1, 'ellbogenL', 'Arme gestreckt'], [1, 'blick', 'Blick zum Boden'], [2, 'ruecken', 'Rücken gerade']],
  falsch: { text: 'Die Ellbogen beugen sich.', h: { bock: { a: [150, 26, 76, -8], hand: gr(95) } }, zeig: [[0, 'ellbogenL', 'Arme strecken'], [1, 'ellbogenL', 'Arme strecken'], [2, 'ellbogenL', 'Arme strecken']] }
});
B.bla = fein({
  ger: STANGE, sicht: [125, 4], 
  h: Object.assign({ offen: he(360, 118, BOFFEN, { k: 366, s: [-8, 0] }) }, HINTEN),
  ab: [['kopf', 0, .7, 0], ['bock', 1.6, .5, 0], ['offen', 1.1, .5, 0], ['offen', 0, 2, 1], ['bock', 1.1, .3, 2], ['kopf', 1.6, .4, 2]],
  zeig: [[0, 'knieL', 'Knie von der Brust lösen'], [1, 'ruecken', 'Rücken gerade'], [1, 'ellbogenL', 'Arme gestreckt'], [2, 'knieL', 'Zurück in die Hocke']],
  falsch: { text: 'Du machst ein Hohlkreuz.', h: { offen: { b: 340, r: 378, k: 392, bein: [246, 3, 176, 2] } }, zeig: [[0, 'unten', 'Kein Hohlkreuz'], [1, 'bauch', 'Bauch fest machen']] }
});
B.ble = fein({
  ger: STANGE, sicht: [125, 4], 
  h: Object.assign({ offen: he(360, 118, BOFFEN, { k: 366, s: [-8, 0] }), links: he(360, 124, BOFFEN, { k: 366, s: [-8, 0], beinL: BLANG }), rechts: he(360, 124, BOFFEN, { k: 366, s: [-8, 0], beinR: BLANG }) }, HINTEN),
  ab: [['kopf', 0, .5, 0], ['bock', 1.5, 0, 0], ['offen', .9, .5, 0], ['links', 1, .5, 0], ['links', 0, 1.7, 1], ['offen', .8, .1, 2], ['rechts', .8, 1.9, 2], ['offen', .8, 0, 2], ['bock', .8, 0, 2], ['kopf', 1.5, .3, 2]],
  zeig: [[0, 'fussL', 'Ein Bein nach hinten'], [1, 'huefte', 'Hüfte bleibt waagerecht'], [2, 'fussR', 'Nach der Hälfte wechseln']],
  falsch: { text: 'Die Hüfte dreht sich auf.', h: { links: { bd: 40, dr: -40, beinL: [176, 22, 178, 22] }, rechts: { bd: -40, dr: 40, beinR: [176, 22, 178, 22] } }, zeig: [[1, 'huefte', 'Hüfte nicht aufdrehen'], [2, 'huefte', 'Hüfte nicht aufdrehen']], sicht: [158, 10] }
});
B.bl = fein({
  ger: STANGE, sicht: [125, 4], 
  h: Object.assign({ lang: he(360, 132, BLANG, { k: 366, s: [-8, 0] }) }, HINTEN),
  ab: [['hang', 0, .4, 0], ...rein(1), ['bock', 1.3, .2, 0], ['lang', 1.2, 1, 0], ['lang', 0, 1.7, 1], ['bock', 1.2, 0, 2], ...raus(1)],
  zeig: [[0, 'huefte', 'Gerade und waagerecht'], [1, 'po', 'Po fest'], [1, 'ellbogenL', 'Arme gestreckt'], [2, 'knieL', 'Anhocken und zurückrollen']],
  falsch: { text: 'Du machst ein Hohlkreuz.', h: { lang: { b: 338, r: 380, k: 394, bein: [166, 2, 158, 2] } }, zeig: [[0, 'unten', 'Kein Hohlkreuz'], [1, 'bauch', 'Bauch und Po fest machen']] }
});
const FUSS1 = steht(.03, 0, 8), VORN = [2, 3, 4, 1], FREI = { oben: [298, -2, 298, -2], mitte: [334, -2, 334, -2], unten: [6, -1, 6, -1] };
const ein = (b, r, k, stand, frei, lot, m) => Object.assign({ b, r, k, a: VORN, beinL: stand, beinR: frei, fussL: FUSS1, fussR: 'h', anker: 'FL', passe: [['rumpf', 'lot', lot, 40]] }, m);
const EIN = {
  oben: ein(90, 90, 88, [272, -7, 268, -5], FREI.oben, .03, { passe: [['alles', 'lot', .03, 20]] }),
  mitte: ein(62, 62, 80, [328, -5, 249, -8], FREI.mitte, .035),
  unten: ein(58, 48, 78, [28, -4, 243, -10], FREI.unten, .04)
};
B.pi = {
  ger: [], sicht: [62, 6], 
  h: Object.assign({}, EIN),
  ab: [['oben', 0, 1, 0], ['mitte', 1.1, 0, 1], ['unten', .9, .5, 1], ['mitte', .7, 0, 2], ['oben', .8, .6, 2], ['mitte', 1.1, 0, 1], ['unten', .9, .5, 1], ['mitte', .7, 0, 2], ['oben', .8, .4, 2]],
  zeig: [[0, 'fussR', 'Freies Bein gestreckt'], [0, 'handL', 'Arme als Gegengewicht'], [1, 'ferseL', 'Ferse bleibt am Boden'], [2, 'knieL', 'Ohne Schwung hoch']],
  falsch: { text: 'Der Rücken wird stark rund.', h: { mitte: { b: 74, r: 34, k: 40 }, unten: { b: 80, r: 24, k: 30 } }, zeig: [[1, 'ruecken', 'Brust aufrichten'], [2, 'ruecken', 'Brust aufrichten']] }
};
const FUSS2 = steht(.17, 0, 8, { hub: .06 });
B.pin = {
  ger: [], sicht: [62, 6], 
  h: Object.assign({
    beide: { b: 90, r: 90, k: 88, a: VORN, bein: [270, -1, 270, -1], fussL: FUSS1, fussR: FUSS2, anker: 'F' },
    nah: ein(58, 48, 78, [28, 0, 243, -8], [40, 2, 248, -4], .04, { fussR: 'h' }),
    stell: { b: 56, r: 50, k: 78, a: VORN, bein: [26, 10, 243, -4], fussL: FUSS1, fussR: FUSS2, anker: 'F', passe: [['rumpf', 'lot', .04, 40]] }
  }, EIN),
  ab: [['beide', 0, .8, 0], ['oben', .9, .4, 0], ['mitte', 2.2, 0, 1], ['unten', 1.8, .4, 1], ['nah', .7, 0, 2], ['stell', .5, .3, 2], ['beide', 1.3, .4, 2]],
  zeig: [[0, 'handL', 'Arme nach vorn'], [1, 'huefte', '4 Sekunden nach unten'], [1, 'ferseL', 'Ferse bleibt am Boden'], [2, 'fussR', 'Zweiten Fuß abstellen']],
  falsch: { text: 'Du lässt dich das letzte Stück fallen.', ab: [['beide', 0, .6, 0], ['oben', .9, .3, 0], ['mitte', 1.6, .3, 1], ['unten', .38, 1.4, 1, 'schnell'], ['nah', .7, 0, 2], ['stell', .5, .3, 2], ['beide', 1.3, .4, 2]], h: { unten: { b: 78, r: 34, k: 44, a: [345, 8, 357, 3] } }, zeig: [[1, 'huefte', 'Bis ganz unten bremsen']] }
};
const PF = { typ: 'pfosten', p: [.3, 1.12, .42], a: 0, e: [.7, -1, -.2] }, halten = (von, a, lot, m) => Object.assign({}, EIN[von], { handR: PF, aR: a, passe: [[von === 'oben' ? 'alles' : 'rumpf', 'lot', lot, 40]] }, m);
B.pih = {
  ger: [['pfosten', { x: -.3, z: .42 }]], sicht: [62, 6], lehnt: 1,
  h: { oben: halten('oben', [312, 6, 340, 2], -.39), mitte: halten('mitte', [340, 12, 10, 2], -.44), unten: halten('unten', [30, 8, 40, 2], -.40) },
  ab: [['oben', 0, 1, 0], ['mitte', 1.1, 0, 1], ['unten', 1, .5, 1], ['mitte', .8, 0, 2], ['oben', .9, .6, 2], ['mitte', 1.1, 0, 1], ['unten', 1, .5, 1], ['mitte', .8, 0, 2], ['oben', .9, .4, 2]],
  zeig: [[0, 'handR', 'Gut festhalten'], [1, 'fussR', 'Freies Bein nach vorn'], [1, 'ferseL', 'Ferse bleibt am Boden'], [2, 'handR', 'So wenig ziehen wie nötig']],
  falsch: { text: 'Die Ferse hebt ab.', h: { mitte: { fussL: ballen(.045, .13, -14, { d: 8 }), beinL: [336, -5, 238, -8] }, unten: { fussL: ballen(.045, .13, -36, { d: 8 }), beinL: [22, -4, 228, -10], passe: [['rumpf', 'lot', -.35, 40]] } }, zeig: [[1, 'ferseL', 'Ferse unten lassen'], [2, 'ferseL', 'Ferse unten lassen']] }
};
B.pis = {
  ger: [['stuhl', { y: .45, z: -.3, r: -1 }]], sicht: [62, 6], lehnt: 1,
  h: {
    sitz: { b: 88, r: 90, k: 90, a: VORN, beinL: [4, -2, 250, -9], beinR: [352, -2, 352, -2], fussL: FUSS1, fussR: 'h', anker: 'B', ort: [.03, .545, -.285] },
    vor: { von: 'sitz', ort: [.03, .56, -.265], b: 62, r: 58, k: 78, beinR: [336, -2, 336, -2], passe: [['rumpf', 'lot', -.02, 50]] },
    mitte: ein(62, 62, 80, [328, -5, 249, -8], [334, -2, 334, -2], .035),
    oben: ein(90, 90, 88, [272, -7, 268, -5], [312, -2, 312, -2], .03, { passe: [['alles', 'lot', .03, 20]] })
  },
  ab: [['sitz', 0, 1, 0], ['vor', .7, .2, 1], ['mitte', .6, 0, 1], ['oben', .6, .8, 1], ['mitte', 1.1, 0, 2], ['vor', .9, 0, 2], ['sitz', .7, .8, 2]],
  zeig: [[0, 'fussR', 'Ein Bein gestreckt'], [1, 'brust', 'Vorbeugen, dann hoch'], [1, 'knieL', 'Knie über den Zehen'], [2, 'po', 'Langsam hinsetzen']],
  falsch: { text: 'Das Knie fällt nach innen.', h: { vor: { beinL: [10, -22, 250, 12], beinR: [352, 6, 352, 6] }, mitte: { beinL: [328, -22, 249, 15], beinR: [334, 6, 334, 6] } }, zeig: [[1, 'knieL', 'Knie nach außen drücken'], [2, 'knieL', 'Knie nach außen drücken']], sicht: [32, 8] }
};
const rl = (b, r, k, bein, m) => Object.assign({ b, r, k, bein, anker: 'B', ort: [0, .115, 0] }, m), MATTE = [0, -.02, .36, 1.12];
B.hollow = {
  ger: [], sicht: [74, 10], matte: MATTE,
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
  ger: [], sicht: [74, 10], matte: MATTE, lehnt: 1,
  h: {
    tief: rl(184, 179, 183, [6, 1, 6, 1], { a: [352, 6, 2, 2], hand: SEITE }),
    hoch: rl(186, 179, 183, [89, 1, 89, 1], { a: [352, 6, 2, 2], hand: SEITE })
  },
  ab: [['tief', 0, .8, 0], ['hoch', 1.4, .4, 1], ['tief', 2.2, .4, 2], ['hoch', 1.4, .4, 1], ['tief', 2.2, .3, 2]],
  zeig: [[0, 'handL', 'Hände neben dem Po'], [1, 'fussL', 'Gestreckt bis ganz oben'], [2, 'fussL', 'Kurz vor dem Boden stoppen'], [2, 'unten', 'Rücken bleibt am Boden']],
  falsch: { text: 'Hohlkreuz beim Absenken.', h: { tief: { b: 150, r: 192, k: 188 } }, zeig: [[0, 'unten', 'Rücken an den Boden drücken'], [2, 'unten', 'Rücken an den Boden drücken']], sicht: [86, 5] }
};
const PFOST = h => ({ typ: 'pfosten', p: [0, h, -.47], a: 180, e: [.75, 1, .25] });
const df = (b, r, k, bein, y, m) => Object.assign({ b, r, k, bein, a: [118, 14, 214, -16], handL: PFOST(.24), handR: PFOST(.15), s: [4, 0], anker: 'S', ort: [0, y, 0] }, m);
const DGER = [['pfosten', { x: 0, z: -.47, y: 1.2 }]], DMATTE = [0, .42, .36, .98];
const DHOCH = df(238, 217, 157, [60, 1, 60, 1], .139), DTIEF = df(188, 187, 174, [8, 1, 8, 1], .122), DHOCK = df(232, 214, 154, [172, 2, 32, 2], .135);
B.dft = {
  ger: DGER, sicht: [74, 8], matte: DMATTE, lehnt: 1,
  h: {
    start: df(181, 180, 174, [66, 2, 306, 2], .115), brust: df(186, 182, 172, [122, 2, -12, 2], .118),
    oben: DHOCK, tief: df(190, 188, 172, [128, 2, -14, 2], .12)
  },
  ab: [['start', 0, .8, 0], ['brust', .9, .2, 1], ['oben', 1.1, .7, 1], ['tief', 2.6, .3, 2], ['oben', 1.2, .6, 1], ['tief', 2.6, .3, 2], ['start', .9, .3, 0]],
  zeig: [[0, 'handL', 'Gut festhalten'], [1, 'knieL', 'Knie zur Brust'], [1, 'schulterL', 'Gewicht auf den Schultern'], [2, 'unten', 'Rücken bleibt gerade']],
  falsch: { text: 'Du liegst auf dem Nacken.', h: { oben: df(258, 250, 186, [196, 2, 60, 2], .238) }, zeig: [[1, 'kopf', 'Kein Gewicht auf den Nacken']] }
};
B.dfn = {
  ger: DGER, sicht: [74, 8], matte: DMATTE, lehnt: 1,
  h: { hoch: DHOCH, tief: DTIEF, hock1: df(191, 188, 172, [118, 2, -20, 2], .12), hock2: DHOCK },
  ab: [['hoch', 0, 1.1, 0], ['tief', 4, .3, 1], ['hock1', .9, 0, 2], ['hock2', 1, .1, 2], ['hoch', .9, .8, 2]],
  zeig: [[0, 'schulterL', 'Gewicht auf den Schultern'], [1, 'huefte', 'Gerade wie ein Brett'], [1, 'fussL', '4 Sekunden nach unten'], [2, 'knieL', 'Angehockt wieder hoch']],
  falsch: { text: 'Die Hüfte knickt ein.', h: { tief: { b: 186, r: 184, bein: [48, 1, 48, 1] } }, zeig: [[1, 'huefte', 'Hüfte gestreckt lassen']] }
};
B.df = {
  ger: DGER, sicht: [74, 8], matte: DMATTE, lehnt: 1,
  h: { hoch: DHOCH, tief: DTIEF },
  ab: [['hoch', 0, 1.1, 0], ['tief', 3, .4, 1], ['hoch', 1.7, .8, 2]],
  zeig: [[0, 'handL', 'Gut festhalten'], [0, 'huefte', 'Ganz gestreckt'], [1, 'fussL', 'Kurz über dem Boden stoppen'], [2, 'huefte', 'Hüfte bleibt gestreckt']],
  falsch: { text: 'Du machst ein Hohlkreuz.', h: { tief: { b: 158, r: 202, k: 178, bein: [354, 1, 350, 1], ort: [0, .143, 0] } }, zeig: [[1, 'unten', 'Kein Hohlkreuz'], [2, 'unten', 'Bauch und Po fest machen']] }
};
const VOR2 = [2, 3, 5, 0], hoch2 = { b: 90, r: 90, k: 88, a: [276, 8, 282, 2] };
const SFUSS = steht(.40, 0, 34, { e: [.6, 0, .8] });
const XBEIN = steht(.40, 0, 34, { e: [-.12, 0, 1] });
B.sumo = {
  ger: [], sicht: [26, 8], 
  h: {
    oben: Object.assign({ fuss: SFUSS, pos: [0, .952, -.01] }, hoch2),
    unten: { b: 76, r: 78, k: 86, a: VOR2, fuss: SFUSS, pos: [0, .54, -.10], passe: [['rumpf', 'lot', .035, 30]] }
  },
  ab: [['oben', 0, 1.1, 0], ['unten', 1.7, .4, 1], ['oben', 1.1, .5, 2], ['unten', 1.7, .4, 1], ['oben', 1.1, .4, 2]],
  zeig: [[0, 'fussL', 'Sehr breit, Zehen nach außen'], [1, 'knieL', 'Knie über die Zehen'], [1, 'ruecken', 'Rücken bleibt aufrecht'], [2, 'ferseL', 'Über die Fersen hochdrücken']],
  falsch: { text: 'Die Knie fallen nach innen.', h: { oben: { fuss: XBEIN }, unten: { fuss: XBEIN } }, zeig: [[1, 'knieL', 'Knie nach außen drücken'], [2, 'knieL', 'Knie nach außen drücken']], sicht: [6, 6] }
};
const BV = steht(.10, 0, 4, { e: [.05, 0, 1] }), BH = ballen(.12, -.91, -148, { p: [.12, .462, -.91], d: 2, zeh: -172, e: [0, -1, .6] });
B.bulg = {
  ger: [['stuhl', { y: .45, z: -1.0, r: -1 }]], sicht: [66, 6], 
  h: {
    oben: { b: 84, r: 86, k: 88, a: [280, 8, 290, 0], fussL: BV, fussR: BH, pos: [0, .955, -.14] },
    unten: { b: 74, r: 76, k: 84, a: [280, 8, 300, 0], fussL: BV, fussR: BH, pos: [0, .555, -.33] }
  },
  ab: [['oben', 0, 1.1, 0], ['unten', 1.7, .3, 1], ['oben', 1.1, .5, 2], ['unten', 1.7, .3, 1], ['oben', 1.1, .4, 2]],
  zeig: [[0, 'fussR', 'Hinterer Fuß auf den Stuhl'], [1, 'knieR', 'Hinteres Knie Richtung Boden'], [1, 'ferseL', 'Vordere Ferse bleibt unten'], [2, 'huefte', 'Mit dem vorderen Bein hoch']],
  falsch: { text: 'Die vordere Ferse hebt ab.', h: { unten: { fussL: ballen(.10, .13, -34, { d: 4, e: [.05, 0, 1] }), pos: [0, .56, -.17] } }, zeig: [[1, 'ferseL', 'Ferse bleibt am Boden'], [2, 'ferseL', 'Fuß weiter nach vorn stellen']] }
};
const KF = steht(.595, 0, 24, { e: [.42, 0, .9] }), KL = steht(.595, 0, 14, { p: [.595, .022, 0], a: -48, e: [0, .2, 1] });
const kos = (s, m) => ({ b: 66, r: 68, k: 84, a: VOR2, ['fuss' + (s > 0 ? 'L' : 'R')]: KF, ['fuss' + (s > 0 ? 'R' : 'L')]: KL, pos: [s * .345, .37, -.15], passe: [['rumpf', 'lot', .04, 34]], ...m });
B.kosak = {
  ger: [], sicht: [14, 8], 
  h: { oben: Object.assign({ fuss: KF, pos: [0, .835, -.02] }, hoch2, { a: [300, 8, 330, 0] }), links: kos(1), rechts: kos(-1) },
  ab: [['oben', 0, 1, 0], ['links', 1.7, .5, 1], ['oben', 1.2, .3, 2], ['rechts', 1.7, .5, 1], ['oben', 1.2, .4, 2]],
  zeig: [[0, 'fussL', 'Füße sehr weit auseinander'], [1, 'ferseL', 'Ferse bleibt am Boden'], [1, 'knieR', 'Anderes Bein bleibt lang'], [2, 'huefte', 'Zur Mitte, dann andere Seite']],
  falsch: { text: 'Die Ferse hebt ab.', h: { links: { fussL: ballen(.66, .12, -34, { d: 24, e: [.42, 0, .9] }), pos: [.36, .40, -.02] }, rechts: { fussR: ballen(.66, .12, -34, { d: 24, e: [.42, 0, .9] }), pos: [-.36, .40, -.02] } }, zeig: [[1, 'ferseL', 'Ferse unten lassen']] }
};
const UARM = bo(.19, .30, { d: -6, e: [.15, -1, -1] }), OBEN = ['alles', 'schulter', .304];
const stuetz = (w, fuss, m) => Object.assign({ b: w, r: w, k: w - 4, a: [270, 0, 0, 0], hand: UARM, bein: [180 + w, 3, 180 + w, 3], fuss, anker: 'F', s: [0, 8], passe: [OBEN] }, m);
const ZEHEN = ballen(.09, -1.30, -80, { e: [0, -1, .3] }), PMATTE = [0, -.55, .42, 1.05];
B.plank = {
  ger: [], sicht: [66, 10], matte: PMATTE,
  h: { knie: stuetz(10, ZEHEN, { b: 14, r: 12, bein: [198, 3, 168, 3] }), halt: stuetz(9, ZEHEN) },
  ab: [['knie', 0, 1, 0], ['halt', 1.1, 3.2, 1], ['halt', .2, 1.2, 2], ['knie', 1, .4, 0]],
  zeig: [[0, 'ellbogenL', 'Ellbogen unter die Schultern'], [1, 'huefte', 'Gerade wie ein Brett'], [2, 'bauch', 'Bauch und Po fest'], [2, 'kopf', 'Blick zum Boden']],
  falsch: { text: 'Die Hüfte hängt durch.', h: { halt: { b: 24, r: 4, bein: [184, 3, 178, 3] } }, zeig: [[1, 'huefte', 'Hüfte hängt durch'], [2, 'huefte', 'Bauch und Po fest machen']], sicht: [84, 6] }
};
const GRIFF = [['griffe', { y: .16, x: .25, l: .12 }]], gf = m => ba(.25, .16, 0, Object.assign({ e: [.3, 0, -1] }, m));
const oben = (b, r, k, bein, m) => Object.assign({ b, r, k, a: [270, 6, 270, 5], bein, hand: gf(), s: [-10, 4], anker: 'H', passe: [['oberarme', 'arm', .997, 40], ['arme', 'lot', 0, 40]] }, m);
const SITZ = { b: 96, r: 94, k: 90, a: [250, 14, 290, 2], bein: [359, 2, 357, 2], hand: gf(), fuss: 'h', s: [4, 0], anker: 'B', ort: [0, .115, -.05] };
const HOCKSITZ = Object.assign({}, SITZ, { bein: [48, 4, 298, 2], fuss: steht(.11, .52, 4) });
B.stuetz = {
  ger: GRIFF, sicht: [58, 8], 
  h: { sitz: HOCKSITZ, hoch: oben(92, 88, 88, [30, 4, 290, 2], { fuss: steht(.11, .52, 4), passe: [['oberarme', 'arm', .997, 40]] }) },
  ab: [['sitz', 0, .9, 0], ['sitz', 0, .5, 1], ['hoch', 1, 1.2, 1], ['hoch', 0, 2, 2], ['sitz', 1.1, .5, 2]],
  zeig: [[0, 'handL', 'Fest greifen'], [1, 'ellbogenL', 'Arme strecken'], [1, 'schulterL', 'Schultern nach unten'], [2, 'fussL', 'Füße dürfen helfen']],
  falsch: { text: 'Die Schultern sinken zu den Ohren.', h: { hoch: { s: [26, 6], k: 78 } }, zeig: [[1, 'schulterL', 'Schultern nach unten'], [2, 'schulterL', 'Lang machen']] }
};
B.lsf = {
  ger: GRIFF, sicht: [62, 8], lehnt: 1,
  h: { sitz: SITZ, hoch: oben(96, 90, 88, [350, 2, 350, 2], { fuss: 'h', passe: [['oberarme', 'arm', .997, 40]] }) },
  ab: [['sitz', 0, 1, 0], ['hoch', 1, 1.2, 1], ['hoch', 0, 2, 2], ['sitz', 1.1, .5, 2]],
  zeig: [[0, 'knieL', 'Beine lang nach vorn'], [1, 'po', 'Po hochdrücken'], [1, 'ferseL', 'Nur die Fersen liegen'], [2, 'schulterL', 'Schultern unten']],
  falsch: { text: 'Die Arme beugen sich.', h: { hoch: { a: [222, 16, 300, 0], passe: 0, bein: [354, 2, 354, 2] } }, zeig: [[1, 'ellbogenL', 'Arme strecken'], [2, 'ellbogenL', 'Arme strecken']] }
};
const TUCK = [38, 3, 296, 2];
B.lst = {
  ger: GRIFF, sicht: [62, 6], 
  h: { sitz: HOCKSITZ, hoch: B.stuetz.h.hoch, frei: oben(98, 84, 86, [44, 3, 292, 2], { fuss: 'p' }) },
  ab: [['sitz', 0, .7, 0], ['hoch', .9, .3, 0], ['frei', .9, 1.2, 0], ['frei', 0, 1.2, 1], ['frei', 0, 1.4, 2], ['hoch', .8, .2, 2], ['sitz', .9, .4, 2]],
  zeig: [[0, 'knieL', 'Knie zur Brust'], [1, 'fussL', 'Füße weg vom Boden'], [1, 'schulterL', 'Schultern nach unten'], [2, 'brust', 'Ruhig weiteratmen']],
  falsch: { text: 'Die Schultern sinken ein, die Füße hängen.', h: { frei: { s: [26, 6], bein: [40, 3, 310, 2], k: 76 } }, zeig: [[1, 'schulterL', 'Schultern nach unten'], [2, 'knieL', 'Knie höher']] }
};
B.lse = {
  ger: GRIFF, sicht: [62, 6], 
  h: { sitz: HOCKSITZ, hoch: B.stuetz.h.hoch, frei: B.lst.h.frei, links: oben(98, 86, 87, [44, 3, 292, 2], { beinL: [2, 2, 2, 2], fuss: 'p' }), rechts: oben(98, 86, 87, [44, 3, 292, 2], { beinR: [2, 2, 2, 2], fuss: 'p' }) },
  ab: [['sitz', 0, .5, 0], ['hoch', .9, .1, 0], ['frei', .8, .7, 0], ['links', .9, 1.8, 1], ['frei', .7, .1, 2], ['rechts', .8, 1.8, 2], ['frei', .7, 0, 2], ['hoch', .7, .1, 2], ['sitz', .9, .4, 2]],
  zeig: [[0, 'knieL', 'Angehockt starten'], [1, 'knieL', 'Ein Bein ganz strecken'], [2, 'knieR', 'Nach der Hälfte wechseln']],
  falsch: { text: 'Das gestreckte Knie beugt sich.', h: { links: { beinL: [18, 3, 326, 3] }, rechts: { beinR: [18, 3, 326, 3] } }, zeig: [[1, 'knieL', 'Knie ganz strecken'], [2, 'knieR', 'Knie ganz strecken']] }
};
B.ls = {
  ger: GRIFF, sicht: [62, 6], lehnt: 1,
  h: { sitz: SITZ, frei: B.lst.h.frei, auf: oben(96, 90, 88, [352, 2, 352, 2], { fuss: 'l' }), lang: oben(98, 90, 88, [2, 2, 2, 2], { fuss: 'p' }) },
  ab: [['sitz', 0, .8, 0], ['auf', .8, .3, 0], ['lang', .8, 1.6, 1], ['lang', 0, 1.8, 2], ['auf', .8, 0, 2], ['sitz', .8, .5, 2]],
  zeig: [[0, 'schulterL', 'Schultern tief'], [1, 'knieL', 'Beine lang und waagerecht'], [2, 'zehenL', 'Zehen strecken'], [2, 'huefte', 'Hüfte leicht nach vorn']],
  falsch: { text: 'Die Beine sinken, der Rücken wird rund.', h: { lang: { b: 112, r: 66, k: 62, s: [10, 10], bein: [349, 3, 345, 3] } }, zeig: [[1, 'fussL', 'Beine höher'], [2, 'ruecken', 'Brust stolz']] }
};
const PH = bo(.28, 0, { d: 28, e: [.5, 0, -1] });
B.lean = {
  ger: [], sicht: [72, 8], matte: [0, -.62, .42, 1.05],
  h: {
    start: { b: 20, r: 16, k: 18, a: [274, 5, 272, 4], bein: [199, 3, 199, 3], hand: PH, fuss: ballen(.09, -1.27, -62, knieAb), anker: 'F', s: [0, 14], passe: [['alles', 'arm', .997]] },
    vor: { b: 17, r: 9, k: 14, a: [252, 5, 252, 4], bein: [196, 3, 196, 3], hand: PH, fuss: ballen(.09, -1.27, -108, knieAb), anker: 'F', s: [-4, 20], passe: [['alles', 'arm', .997]] }
  },
  ab: [['start', 0, 1.1, 0], ['vor', 1.5, 1, 1], ['vor', 0, 2, 2], ['start', 1.3, .5, 2]],
  zeig: [[0, 'fingerL', 'Finger leicht nach außen'], [1, 'schulterL', 'Schultern vor die Hände'], [1, 'ellbogenL', 'Arme gestreckt'], [2, 'ruecken', 'Oberer Rücken rund']],
  falsch: { text: 'Die Hüfte hängt.', h: { vor: { b: 34, r: 6, bein: [193, 3, 185, 3], s: [6, -10] } }, zeig: [[1, 'huefte', 'Bauch und Po fest'], [2, 'huefte', 'Hüfte höher']] }
};
const P0 = { hock: { b: 40, r: 20, k: 30, a: [262, 8, 284, 4], bein: [350, 2, 236, 2], hand: PH, fuss: ballen(.07, -.50, -46, { d: 6 }), anker: 'H', passe: [['rumpf', 'huefte', .44]] } };
const pl = (b, r, k, a, bein, m) => Object.assign({ b, r, k, a: [a, 5, a, 4], bein, hand: PH, fuss: 'p', anker: 'H', s: [-4, 22], passe: [['oberarme', 'arm', .997, 40], ['arme', 'lot', 0, 40]] }, m);
const PT = pl(34, -10, 12, 250, [322, 1, 184, 0]), PLEHN = pl(36, -6, 14, 258, [320, 1, 214, 1], { fuss: ballen(.07, -.50, -84, { d: 6 }), passe: [['oberarme', 'arm', .997, 40], ['arme', 'lot', -.09, 40]] });
const PM = pl(-8, -8, 10, 243, [248, 6, 132, 2]);
const pa = (k, w) => [['hock', 0, .7, 0], ['lehn', 1.1, .3, 0], ['klein', .8, w || .3, 0], ...k, ['klein', .8, 0, 2], ['lehn', .8, .1, 2], ['hock', 1, .4, 2]];
B.plt = {
  ger: [], eng: .55, sicht: [74, 6], 
  h: Object.assign({ lehn: PLEHN, klein: PT }, P0),
  ab: [['hock', 0, .9, 0], ['lehn', 1.2, .5, 1], ['klein', .8, .9, 1], ['klein', 0, 2.2, 2], ['lehn', .8, .1, 2], ['hock', 1, .4, 2]],
  zeig: [[0, 'handL', 'Arme gestreckt'], [1, 'schulterL', 'Vorlehnen'], [1, 'knieL', 'Knie zur Brust'], [2, 'po', 'Hüfte auf Schulterhöhe']],
  falsch: { text: 'Die Hüfte ist zu tief.', h: { klein: { b: 34, r: 20, k: 28, bein: [8, 1, 214, 0] } }, zeig: [[1, 'po', 'Hüfte höher'], [2, 'po', 'Hüfte auf Schulterhöhe']] }
};
B.pla = {
  ger: [], eng: .55, sicht: [74, 6], 
  h: Object.assign({ lehn: PLEHN, klein: PT, offen: pl(4, 0, 10, 243, [284, 2, 180, 1]) }, P0),
  ab: pa([['offen', 1, 1.2, 1], ['offen', 0, 2, 2]], .5),
  zeig: [[0, 'knieL', 'Knie weg von der Brust'], [1, 'unten', 'Unterer Rücken gerade'], [2, 'schulterL', 'Weiter vorlehnen'], [2, 'ellbogenL', 'Arme gestreckt']],
  falsch: { text: 'Die Hüfte sinkt, der Rücken bleibt rund.', h: { offen: { b: 32, r: 9, k: 21, bein: [314, 2, 172, 1] } }, zeig: [[1, 'po', 'Hüfte höher'], [2, 'schulterL', 'Schultern weiter vor']] }
};
B.ple = {
  ger: [], eng: .55, sicht: [58, 14], 
  h: Object.assign({ lehn: PLEHN, klein: PT, mittel: PM, weit: pl(0, 0, 10, 238, [181, 38, 181, 38]) }, P0),
  ab: pa([['mittel', .7, 0, 0], ['weit', .7, 1, 0], ['weit', 0, 1, 1], ['weit', 0, 1.4, 2], ['mittel', .7, 0, 2]]),
  zeig: [[0, 'fussL', 'Beine weit grätschen'], [1, 'huefte', 'Hüfte auf Schulterhöhe'], [2, 'po', 'Po und Bauch fest']],
  falsch: { text: 'Hohlkreuz.', h: { weit: { b: -14, r: 16, k: 28, bein: [172, 38, 162, 38] } }, zeig: [[1, 'unten', 'Kein Hohlkreuz'], [2, 'bauch', 'Bauch fest machen']], sicht: [80, 6] }
};
B.pl = {
  ger: [], eng: .55, sicht: [76, 6], 
  h: Object.assign({ lehn: PLEHN, klein: PT, mittel: PM, lang: pl(1, 1, 10, 232, [180, 1, 180, 1]) }, P0),
  ab: pa([['mittel', .7, 0, 0], ['lang', .7, 1, 0], ['lang', 0, 1, 1], ['lang', 0, 1.2, 2], ['mittel', .7, 0, 2]]),
  zeig: [[0, 'huefte', 'Waagerecht, Beine zusammen'], [1, 'schulterL', 'Schultern weit vor die Hände'], [1, 'ellbogenL', 'Arme gestreckt'], [2, 'po', 'Kurz und sauber']],
  falsch: { text: 'Die Hüfte knickt ein.', h: { lang: { b: 20, r: 9, k: 16, bein: [193, 1, 189, 1] } }, zeig: [[0, 'huefte', 'Bauch und Po fest'], [1, 'huefte', 'Gerade wie ein Brett']] }
};
const PU = pl(1, 1, 12, 168, [180, 1, 180, 1], { a: [168, 12, 290, 2], s: [-6, 2], passe: [['oberarme', 'schulter', .22, 40], ['unterarme', 'lot', 0, 40]] });
B.plr = {
  ger: [], eng: .55, sicht: [76, 6], 
  h: Object.assign({ lehn: PLEHN, klein: PT, mittel: PM, lang: B.pl.h.lang, unten: PU }, P0),
  ab: pa([['mittel', .7, 0, 0], ['lang', .7, .7, 0], ['lang', 0, .3, 1], ['unten', 1.5, .3, 1], ['lang', 1.2, .5, 2], ['mittel', .7, 0, 2]]),
  zeig: [[0, 'handL', 'Hände auf Höhe der Rippen'], [1, 'schulterL', 'Schultern bleiben vorn'], [2, 'ellbogenL', 'Hochdrücken, nicht zurück']],
  falsch: { text: 'Die Hüfte sinkt beim Hochdrücken.', h: { lang: { b: 20, r: 9, k: 16, bein: [193, 1, 189, 1] } }, zeig: [[2, 'schulterL', 'Schultern vor den Händen'], [2, 'huefte', 'Hüfte bleibt oben']] }
};
const HK = [WAND_R, ['kissen', { z: .25, y: .07 }]], HO = Object.assign({}, LEHNT, { hand: bo(.23, 0, { e: [.6, 0, 1] }) });
const HU = { von: 'oben', b: 262, r: 256, k: 286, a: [322, 34, 262, -4], bein: [81, 1, 81, 1], s: [0, 0], passe: [['oberarme', 'schulter', .33, 60]] };
const HM = { von: 'oben', b: 263, r: 261, k: 293, a: [296, 20, 266, -2], passe: [['oberarme', 'schulter', .47, 60]] };
B.hp = {
  ger: HK, sicht: [62, 6], lehnt: 1,
  h: rueck({ oben: HO, mitte: HM, unten: HU }),
  ab: [['oben', 0, 1.2, 0], ['mitte', .9, 0, 1], ['unten', .9, .25, 1], ['mitte', .7, 0, 2], ['oben', .7, .6, 2], ['mitte', .9, 0, 1], ['unten', .9, .25, 1], ['mitte', .7, 0, 2], ['oben', .7, .4, 2]],
  zeig: [[0, 'handR', 'Hände schulterbreit'], [1, 'ellbogenR', 'Ellbogen schräg nach hinten'], [2, 'kopf', 'Kopf tippt nur an'], [2, 'ellbogenR', 'Ganz hochdrücken']],
  falsch: { text: 'Hohlkreuz.', h: rueck({ oben: Object.assign({}, HO, { b: 248, r: 283, k: 316, bein: [84, 1, 76, 1] }) }), zeig: [[0, 'huefte', 'Rippen rein, Po fest'], [2, 'bauch', 'Bauch fest machen']] }
};
B.hpn = {
  ger: HK, sicht: [62, 6], lehnt: 1, tempo: 7, ruck: 2.6,
  h: rueck(Object.assign({}, SCHWUNG, { oben: HO, mitte: HM, unten: HU })),
  ab: [['ansatz', 0, .7, 0], ...hoch(0, 1), ['mitte', 2, 0, 1], ['unten', 2, .5, 1], ['mitte', .8, 0, 2], ['oben', .8, .3, 2], ...herab(2, .5)],
  zeig: [[0, 'handR', 'Kissen unter den Kopf'], [1, 'ellbogenR', '4 Sekunden ablassen'], [1, 'kopf', 'Nur leicht berühren'], [2, 'fussR', 'Füße abstellen']],
  falsch: { text: 'Du lässt dich auf den Kopf fallen.', ab: [['ansatz', 0, .5, 0], ...hoch(0, .6), ['unten', .45, 1.2, 1], ['mitte', .8, 0, 2], ['oben', .8, .2, 2], ...herab(2, .4)], zeig: [[1, 'kopf', 'Langsam, nicht fallen lassen']] }
};
const TY = 1.8, TZ = zugUp(TY), tg = (i, a, e) => zugSt(.28 + i * .0004, a, TY, { e });
const TIEFSTEH = { b: 84, r: 88, k: 92, a: [58, 10, 78, 4], bein: [300, 5, 246, 3], hand: tg(0, 84, [.6, -.8, .3]), fuss: steht(.12, -.10, 8), anker: 'F', s: [4, 2] };
const TKNIE = Object.assign({}, TIEFSTEH, { b: 74, r: 80, k: 96, a: [68, 10, 84, 4], bein: [318, 6, 242, 4], passe: 0 });
const TH = Object.assign({}, TZ, { steh: TIEFSTEH, knie: TKNIE, zug: Object.assign({}, TZ.zug, { bein: [312, 2, 222, 2] }) });
B.mus = {
  ger: [['stange', { y: TY }]], sicht: [70, 5], tempo: 7, ruck: 5, weit: 2.2,
  h: TH,
  ab: [['steh', 0, 1, 0], ['knie', .6, .1, 0], ['zug', .3, 0, 1], ['brust', .2, 0, 1], ['bauch', .16, 0, 1], ['drueber', .24, 0, 1], ['dip', .16, .06, 1], ['stuetz', .7, .9, 2], ['dip', 1.1, 0, 2], ['drueber', .45, 0, 2], ['bauch', .6, 0, 2], ['brust', .5, 0, 2], ['zug', .5, 0, 2], ['knie', .45, .1, 2], ['steh', .7, .5, 2]],
  zeig: [[0, 'handL', 'Stange auf Kopfhöhe'], [1, 'knieL', 'Kräftig abspringen'], [1, 'handL', 'Stange zum Bauch'], [2, 'ellbogenL', 'In den Stütz drücken']],
  falsch: { text: 'Ein Ellbogen kommt vor dem anderen hoch.', h: { bauch: { aR: [205, 34, 20, -8], aL: [262, 30, 50, -8], sn: 12 }, drueber: { aR: [176, 22, 326, -6], aL: [236, 30, 30, -6], sn: 14 } }, zeig: [[1, 'ellbogenL', 'Beide Ellbogen zusammen']], sicht: [165, 6] }
};
B.mun = {
  ger: [['stange', { y: TY }]], sicht: [70, 5], tempo: 7, ruck: 5, weit: 2.2,
  h: Object.assign({ haeng: Object.assign({}, TZ.hang, { b: 96, r: 92, bein: [318, 3, 208, 2] }) }, TH),
  ab: [['stuetz', 0, 1.2, 0], ['dip', 1.8, .1, 1], ['drueber', .9, 0, 1], ['bauch', 1.2, 0, 1], ['brust', 1, 0, 1], ['zug', 1, 0, 2], ['haeng', 1.2, .6, 2], ['knie', .7, .3, 0], ['zug', .3, 0, 0], ['brust', .2, 0, 0], ['bauch', .16, 0, 0], ['drueber', .24, 0, 0], ['dip', .16, .06, 0], ['stuetz', .7, .6, 0]],
  zeig: [[0, 'handL', 'Oben im Stütz starten'], [1, 'ellbogenL', 'Langsam in den Dip'], [1, 'brust', 'Stange nah am Körper'], [2, 'ellbogenL', 'Bis die Arme lang sind']],
  falsch: { text: 'Du fällst beim Übergang durch.', ab: [['stuetz', 0, 1, 0], ['dip', .8, 0, 1], ['drueber', .3, 0, 1], ['bauch', .16, 0, 1], ['brust', .16, 0, 1], ['zug', .16, 0, 2], ['haeng', .3, 1.2, 2], ['knie', .7, .3, 0], ['zug', .3, 0, 0], ['brust', .2, 0, 0], ['bauch', .16, 0, 0], ['drueber', .24, 0, 0], ['dip', .16, .06, 0], ['stuetz', .7, .6, 0]], zeig: [[1, 'brust', 'Langsam über die Stange'], [2, 'handL', 'Nicht durchfallen']] }
};
for (const k of ['klimm', 'unterg', 'klimmeng', 'untereng', 'klimmbreit', 'klimml', 'rudern', 'rudknie', 'neg', 'fuss', 'mu', 'mus', 'mun']) B[k].bild = 2;
{ // eigener Bereich, damit sich Namen nicht mit den anderen Dateien beißen
const STEH = steht(.12, 0, 8, { e: [.12, 0, 1] }), ZU = { typ: 'frei', f: 'stange' }, HMATTE = [0, -.62, .42, 1.05];
const wdh = (a, b, rein, raus, h = .3) => [[a, 0, .8, 0], [b, rein, h, 1], [a, raus, .4, 2], [b, rein, h, 1], [a, raus, .4, 2]];
const packen = (x, y, z) => ({ typ: 'pfosten', p: [x, y, z], a: 0, um: 1, r: .004, f: 'flach', e: [1, -.6, -.4] }); // Hände flach links und rechts am Rucksack
const drueck = ger => ({
  ger, sicht: [30, 6], 
  h: { unten: { a: [296, 34, 86, 6], hand: ZU, fuss: STEH, pos: [0, .968, 0] }, oben: { a: [86, 14, 91, 2], hand: ZU, fuss: STEH, pos: [0, .968, 0], s: [6, 0] } },
  ab: wdh('unten', 'oben', 1.1, 1.6), zeig: [[0, 'handL', 'Hände auf Schulterhöhe'], [1, 'ellbogenL', 'Arme ganz strecken'], [2, 'bauch', 'Bauch fest, kein Hohlkreuz']]
});
B.kzdrueck = drueck([['hantel', {}]]);
B.banddrueck = drueck([['band', {}]]);
B.sackdrueck = { ger: [['sack', {}]], sicht: [36, 6], 
  h: { unten: { a: [300, 20, 60, -6], hand: packen(.16, 1.42, .27), fuss: STEH, pos: [0, .968, 0], k: 92 }, oben: { a: [86, 10, 90, 0], hand: packen(.16, 1.97, .07), fuss: STEH, pos: [0, .968, 0], s: [6, 0] } },
  ab: wdh('unten', 'oben', 1.1, 1.6), zeig: [[0, 'handL', 'Rucksack vor der Brust'], [1, 'ellbogenL', 'Arme ganz strecken'], [2, 'bauch', 'Bauch fest, kein Hohlkreuz']] };
const BRETT = { b: 19, r: 19, k: 14, a: [274, 6, 270, 4], bein: [199, 3, 199, 3], hand: bo(.22, 0, { e: [.77, .15, -.63] }), fuss: ballen(.09, -1.335, -78, knieAb), anker: 'F', s: [0, 10], passe: [['alles', 'arm', .997]] };
const HEB = x => bo(x, .02, { p: [x, .15, .02], e: [.5, -.3, -1] }); // Hand flach vom Boden gehoben
const BREIT = Object.assign({}, BRETT, { hand: bo(.16, 0, { e: [.77, .15, -.63] }), fuss: ballen(.24, -1.32, -78, knieAb), bein: [199, 10, 199, 10] });
B.hoheplank = { ger: [], sicht: [62, 12], matte: HMATTE, h: { halt: BRETT, fest: Object.assign({}, BRETT, { s: [0, 14] }) }, ab: [['halt', 0, 1.4, 0], ['fest', .5, 2.4, 1], ['halt', .5, 1.2, 2]], zeig: [[0, 'handL', 'Hände unter die Schultern'], [1, 'huefte', 'Gerade wie ein Brett'], [2, 'bauch', 'Bauch und Po fest']] };
B.klopf = { ger: [], sicht: [40, 14], matte: HMATTE, eng: .5, tempo: 7,
  h: { halt: BREIT, hebR: Object.assign({}, BREIT, { handR: HEB(.16), passe: [['alles', 'schulter', .533]] }), hebL: Object.assign({}, BREIT, { handL: HEB(.16), passe: [['alles', 'schulter', .533]] }), rechts: Object.assign({}, BREIT, { handR: null, aR: [272, -12, 84, -62], anker: 'F', hand: undefined, handL: BREIT.hand }), links: Object.assign({}, BREIT, { handL: null, aL: [272, -12, 84, -62], hand: undefined, handR: BREIT.hand }) },
  ab: [['halt', 0, .5, 0], ['hebR', .3, 0, 1], ['rechts', .35, .4, 1], ['hebR', .35, 0, 1], ['halt', .3, .2, 1], ['hebL', .3, 0, 2], ['links', .35, .4, 2], ['hebL', .35, 0, 2], ['halt', .3, .3, 2]], zeig: [[0, 'fussL', 'Füße breit'], [1, 'handR', 'Hand zur anderen Schulter'], [2, 'huefte', 'Hüfte bleibt ruhig']] };
B.hindu = { ger: [], sicht: [74, 8], matte: [0, -.5, .42, 1.05],
  h: { hoch: { b: 316, r: 316, k: 306, a: [292, 6, 292, 4], bein: [233, 6, 233, 6], hand: bo(.25, 0, { d: 6, e: [.45, 0, -1] }), fuss: ballen(.16, -1.12, -62, knieAb), anker: 'F', s: [10, 0], passe: [['rumpf', 'arm', .997]] },
    tief: { b: 10, r: 8, k: 16, a: [240, 12, 290, 4], bein: [192, 6, 192, 6], hand: bo(.25, 0, { d: 6, e: [.45, 0, -1] }), fuss: ballen(.16, -1.12, -72, knieAb), anker: 'F', passe: [['rumpf', 'schulter', .24]] },
    vorn: { b: 62, r: 84, k: 92, a: [270, 6, 270, 4], bein: [186, 6, 186, 6], hand: bo(.25, 0, { d: 6, e: [.45, 0, -1] }), fuss: ballen(.16, -1.12, -80, knieAb), anker: 'F', s: [-8, 0], passe: [['rumpf', 'arm', .997]] } },
  ab: [['hoch', 0, .8, 0], ['tief', 1.4, .1, 1], ['vorn', .9, .6, 2], ['hoch', 1.4, .4, 0], ['tief', 1.4, .1, 1], ['vorn', .9, .6, 2], ['hoch', 1.4, .3, 0]], bild: 1, zeig: [[0, 'po', 'Hüfte hoch'], [1, 'brust', 'Brust knapp über den Boden'], [2, 'kopf', 'Vorn hochkommen']] };
const HFUSS = steht(.13, 0, 6, { e: [.1, 0, 1] }), beuge = m => Object.assign({ b: 34, r: 32, k: 42, a: [268, 6, 272, 4], fuss: HFUSS, pos: [0, .84, -.20], passe: [['rumpf', 'lot', .05, 25]] }, m);
B.sackrud = { ger: [['sack', {}]], sicht: [62, 8], lehnt: 1, h: { lang: beuge({ passe: 0, hand: packen(.16, .60, .24) }), zug: beuge({ passe: 0, hand: packen(.16, .90, .10), s: [0, -10] }) }, ab: wdh('lang', 'zug', 1, 1.5), zeig: [[0, 'ruecken', 'Rücken gerade, vorgebeugt'], [1, 'ellbogenL', 'Ellbogen eng nach hinten'], [2, 'handL', 'Langsam ablassen']] };
B.kzrud = { ger: [['stuhl', { y: .45, z: .50, r: 1 }], ['hantel', { s: 'R' }]], sicht: [292, 8], lehnt: 1,
  h: { lang: { b: 22, r: 20, k: 30, handL: bo(.12, .40, { p: [.12, .45, .40], d: 0, e: [.6, 0, -1] }), aL: [285, 4, 285, 2], aR: [270, 4, 270, 2], handR: ZU, fussL: steht(.12, .02, 6, { e: [.1, 0, 1] }), fussR: steht(.14, -.42, 6, { e: [.1, 0, 1] }), pos: [0, .80, -.20] }, zug: { von: 'lang', aR: [172, 8, 268, 2], sR: [0, -12], dr: 6 } },
  ab: wdh('lang', 'zug', 1, 1.5), zeig: [[0, 'handL', 'Eine Hand stützt'], [1, 'ellbogenR', 'Ellbogen eng nach hinten'], [2, 'ruecken', 'Rücken bleibt gerade']] };
const SITZ = { b: 92, r: 92, k: 90, bein: [2, 5, -7, 4], fuss: 'h', anker: 'B', ort: [0, .10, 0], hand: ZU };
B.bandrud = { ger: [['band', {}]], sicht: [58, 10], matte: [0, .35, .42, .9], h: { lang: Object.assign({}, SITZ, { a: [336, 4, 338, 0] }), zug: Object.assign({}, SITZ, { r: 95, a: [232, 8, 342, 0], s: [0, -12] }) }, ab: wdh('lang', 'zug', 1, 1.5), zeig: [[0, 'fussL', 'Band um die Füße'], [1, 'ellbogenL', 'Ellbogen eng nach hinten'], [2, 'ruecken', 'Rücken bleibt aufrecht']] };
const BAUCH = (r, k, bein, m) => Object.assign({ b: 0, r, k, bein, fuss: 'p', anker: 'B', ort: [0, .125, 0] }, m), BM = [0, -.05, .46, 1.12];
B.snow = { ger: [], sicht: [66, 24], matte: BM,
  h: { vorn: BAUCH(13, 6, [182, 3, 182, 3], { a: [8, 14, 6, 8] }), seite: BAUCH(15, 8, [182, 3, 182, 3], { a: [10, 86, 8, 88] }), hinten: BAUCH(17, 10, [182, 3, 182, 3], { a: [184, 12, 186, 8] }) },
  ab: [['vorn', 0, .5, 0], ['seite', .9, 0, 1], ['hinten', .9, .4, 1], ['seite', .9, 0, 2], ['vorn', .9, .4, 2]], zeig: [[0, 'brust', 'Brust leicht anheben'], [1, 'handL', 'Arme im Bogen nach hinten'], [2, 'kopf', 'Blick zum Boden']] };
B.super = { ger: [], sicht: [70, 14], matte: BM, h: { flach: BAUCH(2, 4, [180, 4, 180, 4], { a: [0, 10, 2, 6] }), hoch: BAUCH(24, 16, [168, 5, 168, 5], { b: 4, a: [22, 10, 20, 6] }) }, ab: [['flach', 0, .7, 0], ['hoch', 1, 1.4, 1], ['flach', 1.2, .4, 2]], zeig: [[0, 'handL', 'Arme lang nach vorn'], [1, 'brust', 'Brust und Beine anheben'], [2, 'kopf', 'Blick zum Boden']] };
B.schwimm = { ger: [], sicht: [64, 18], matte: BM, tempo: 7,
  h: { links: BAUCH(17, 12, [180, 4, 180, 4], { beinR: [164, 5, 164, 5], aL: [28, 10, 26, 6], aR: [2, 10, 4, 6] }), rechts: BAUCH(17, 12, [180, 4, 180, 4], { beinL: [164, 5, 164, 5], aR: [28, 10, 26, 6], aL: [2, 10, 4, 6] }) },
  ab: [['links', 0, .25, 1], ['rechts', .45, .15, 1], ['links', .45, .15, 2], ['rechts', .45, .15, 2], ['links', .45, .1, 1]], zeig: [[1, 'handL', 'Arm und Bein über Kreuz'], [2, 'brust', 'Brust bleibt oben']] };
const VIER = { b: 2, r: 2, k: -2, a: [270, 2, 270, 2], bein: [270, 3, 182, 3], hand: bo(.17, .0, { d: 4, e: [.5, 0, -1] }), fuss: 'p', anker: 'H' };
B.bird = { ger: [], sicht: [66, 12], matte: [0, -.42, .42, .95], lehnt: 1,
  h: { vier: VIER, hebL: Object.assign({}, VIER, { handL: HEB(.17), anker: 'HR', beinR: [250, 2, 178, 2] }), hebR: Object.assign({}, VIER, { handR: HEB(.17), anker: 'HL', beinL: [250, 2, 178, 2] }), links: Object.assign({}, VIER, { handL: { typ: 'frei' }, handR: VIER.hand, hand: undefined, aL: [6, 4, 4, 2], beinR: [180, 2, 180, 2] }), rechts: Object.assign({}, VIER, { handR: { typ: 'frei' }, handL: VIER.hand, hand: undefined, aR: [6, 4, 4, 2], beinL: [180, 2, 180, 2] }) },
  ab: [['vier', 0, .6, 0], ['hebL', .5, 0, 1], ['links', .8, 1, 1], ['hebL', .8, 0, 2], ['vier', .5, .2, 2], ['hebR', .5, 0, 1], ['rechts', .8, 1, 1], ['hebR', .8, 0, 2], ['vier', .5, .3, 2]], zeig: [[0, 'handL', 'Hände unter die Schultern'], [1, 'handL', 'Arm und Bein über Kreuz'], [2, 'unten', 'Rücken bleibt gerade']] };
const HOCKE = { b: 56, r: 54, k: 82, a: [2, 5, 4, 2], bein: [12, 24, 246, 3], fuss: steht(.17, 0, 16), anker: 'F' }, AUF = { b: 90, r: 90, k: 90, a: [300, 10, 312, 6], bein: [270, 7, 270, 5], fuss: steht(.17, 0, 16), anker: 'F' };
B.hocke = { ger: [], sicht: [58, 6], h: { steh: AUF, tief: HOCKE, halt: Object.assign({}, HOCKE, { k: 83 }) }, ab: [['steh', 0, .6, 0], ['tief', 1.4, 2.6, 1], ['halt', .4, .8, 2], ['steh', 1.2, .4, 2]], zeig: [[0, 'fussL', 'Füße schulterbreit'], [1, 'knieL', 'Oberschenkel waagerecht'], [2, 'ferseL', 'Fersen bleiben am Boden']] };
B.kzknie = { ger: [['hantel', {}]], sicht: [52, 6], h: { steh: Object.assign({}, AUF, { fuss: steht(.12, 0, 8), bein: [270, 4, 270, 3], a: [270, 16, 272, 8], hand: ZU }), tief: Object.assign({}, HOCKE, { fuss: steht(.12, 0, 8), bein: [10, 7, 246, 1], a: [272, 24, 272, 14], hand: ZU }) }, ab: wdh('steh', 'tief', 1.6, 1.2), zeig: [[0, 'handL', 'Hanteln neben dem Körper'], [1, 'po', 'Hüfte nach hinten'], [2, 'ferseL', 'Über die Fersen hoch']] };
const GURT = { typ: 'pfosten', a: 100, r: .01, e: [.6, -1, -.2] }, trag = { a: [270, 14, 66, -16], hand: { typ: 'frei', f: 'faust' } };
B.sackknie = { ger: [['sack', { wo: 'ruecken' }]], sicht: [70, 8], eng: .4, h: { steh: Object.assign({}, AUF, trag), tief: Object.assign({}, HOCKE, trag, { a: [235, 14, 31, -16] }) }, ab: wdh('steh', 'tief', 1.6, 1.2), zeig: [[0, 'ruecken', 'Rucksack eng am Rücken'], [1, 'po', 'Hüfte nach hinten'], [2, 'ferseL', 'Über die Fersen hoch']] };
const AV = steht(.10, .42, 2, { e: [.05, 0, 1], hub: .05 }), AH = ballen(.12, -.46, -58, { e: [0, -1, .5], hub: .05 }), NEBEN = z => steht(.11, z, 6, { e: [.1, 0, 1], hub: .05 }), HUEFT = [282, 26, 330, -52];
const schritt = (s, m) => Object.assign({ b: 86, r: 87, k: 88, a: [276, 10, 288, 2], ['fuss' + (s > 0 ? 'L' : 'R')]: AV, ['fuss' + (s > 0 ? 'R' : 'L')]: AH, pos: [0, .53, -.02] }, m);
B.ausfall = { ger: [], sicht: [66, 6], h: { steh: { fuss: NEBEN(0), pos: [0, .968, 0], a: [274, 10, 284, 2] }, links: schritt(1), rechts: schritt(-1) }, ab: [['steh', 0, .7, 0], ['links', 1.6, .4, 1], ['steh', 1.4, .3, 2], ['rechts', 1.6, .4, 1], ['steh', 1.4, .3, 2]], zeig: [[0, 'huefte', 'Aufrecht stehen'], [1, 'knieR', 'Hinteres Knie Richtung Boden'], [2, 'ferseL', 'Über die Ferse zurück']] };
B.ausrueck = { ger: [], sicht: [66, 6], h: { steh: { fuss: NEBEN(.42), pos: [0, .968, .42], a: [274, 10, 284, 2] }, links: schritt(1), rechts: schritt(-1) }, ab: [['steh', 0, .7, 0], ['links', 1.6, .4, 1], ['steh', 1.4, .3, 2], ['rechts', 1.6, .4, 1], ['steh', 1.4, .3, 2]], zeig: [[0, 'huefte', 'Aufrecht stehen'], [1, 'fussR', 'Schritt nach hinten'], [2, 'ferseL', 'Über die vordere Ferse hoch']] };
B.stepup = { ger: [['kiste', { y: .40, z: .42, t: .42, b: .8 }]], sicht: [64, 6], lehnt: 1,
  h: { unten: { fuss: NEBEN(0), pos: [0, .968, 0], a: [274, 10, 284, 2] }, fuss: { b: 78, r: 80, k: 86, aL: [250, 10, 270, 2], aR: [300, 10, 330, 2], fussL: steht(.11, 0, 4, { p: [.11, .40, .36], e: [.1, 0, 1], hub: .12 }), fussR: NEBEN(0), pos: [0, .945, .08] },
    oben: { a: [274, 10, 284, 2], fussL: steht(.11, 0, 4, { p: [.11, .40, .36], e: [.1, 0, 1] }), fussR: steht(.11, 0, 4, { p: [.11, .40, .36], e: [.1, 0, 1], hub: .06 }), pos: [0, 1.368, .36] } },
  ab: [['unten', 0, .6, 0], ['fuss', 1.1, .2, 1], ['oben', 1.3, .6, 2], ['fuss', 1.3, .1, 1], ['unten', 1.1, .3, 0]], zeig: [[0, 'fussL', 'Ganzer Fuß auf die Kiste'], [1, 'knieL', 'Mit dem oberen Bein drücken'], [2, 'huefte', 'Oben ganz aufrichten']] };
B.sprung = { ger: [], sicht: [58, 6], tempo: 11, lehnt: 1, bild: 1,
  h: { steh: AUF, tief: Object.assign({}, HOCKE, { a: [222, 10, 232, 4] }), hoch: { b: 88, r: 88, k: 92, a: [84, 10, 88, 4], bein: [272, 7, 266, 6], fuss: 'p', anker: 'B', ort: [0, 1.30, 0] }, sanft: Object.assign({}, HOCKE), zeh: { b: 86, r: 86, k: 90, a: [40, 10, 60, 4], fuss: ballen(.17, .14, -52, { d: 14, e: [.3, 0, 1] }), pos: [0, 1.06, .04] } },
  ab: [['steh', 0, .4, 0], ['tief', .8, .15, 0], ['zeh', .34, 0, 1], ['hoch', .2, .06, 1], ['zeh', .2, 0, 2], ['sanft', .4, .3, 2], ['steh', .8, .3, 0]], zeig: [[0, 'po', 'Tief in die Hocke'], [1, 'fussL', 'Explosiv abspringen'], [2, 'knieL', 'Weich landen']] };
B.waden = { ger: [], sicht: [66, 5], lehnt: 1, h: { steh: { fuss: ballen(.11, .15, 0, { d: 6, e: [.1, 0, 1] }), a: [276, 10, 288, 2], pos: [0, .968, .0] }, hoch: { fuss: ballen(.11, .15, -46, { d: 6, e: [.1, 0, 1] }), a: [276, 10, 288, 2], pos: [0, 1.055, .06] } }, ab: wdh('steh', 'hoch', .9, 1.4, .6), zeig: [[0, 'fussL', 'Füße hüftbreit'], [1, 'ferseL', 'Fersen so hoch wie möglich'], [2, 'ferseL', 'Langsam absenken']] };
B.einwaden = { ger: [['wand', { z: .43 }]], sicht: [116, 5], lehnt: 1, h: { steh: { fussL: ballen(.05, .10, 0, { d: 4, e: [.1, 0, 1] }), fussR: 'l', beinR: [282, 0, 214, 0], hand: handAuf(.20, 1.24, .43, { a: 90, e: [.6, -.8, -.2] }), pos: [0, .985, -.03] }, hoch: { fussL: ballen(.05, .10, -46, { d: 4, e: [.1, 0, 1] }), fussR: 'l', beinR: [282, 0, 214, 0], hand: handAuf(.20, 1.24, .43, { a: 90, e: [.6, -.8, -.2] }), pos: [0, 1.075, .02] } }, ab: wdh('steh', 'hoch', .9, 1.4, .6), zeig: [[0, 'handL', 'Leicht an der Wand halten'], [1, 'ferseL', 'Ferse so hoch wie möglich'], [2, 'ferseL', 'Langsam absenken']] };
const RUECK = (b, r, m) => Object.assign({ b, r, k: 182, a: [356, 14, 2, 6], anker: 'S', ort: [0, .116, -.46], fuss: steht(.13, .36, 4, { e: [.1, 1, .4] }), handL: undefined }, m), BRM = [0, -.12, .42, .95];
B.brueck = { ger: [], sicht: [70, 8], matte: BRM, lehnt: 1, h: { tief: RUECK(180, 180), hoch: RUECK(214, 206, { k: 178 }) }, ab: wdh('tief', 'hoch', 1.1, 1.5, .8), zeig: [[0, 'fussL', 'Füße nah am Po'], [1, 'po', 'Po fest, Hüfte hoch'], [2, 'huefte', 'Langsam absenken']] };
B.einbrueck = { ger: [], sicht: [70, 8], matte: BRM, lehnt: 1, h: { tief: RUECK(180, 180, { fussL: steht(.07, .36, 2, { e: [.1, 1, .4] }), fussR: 'h', beinR: [36, 0, 36, 0] }), hoch: RUECK(214, 206, { k: 178, fussL: steht(.07, .36, 2, { e: [.1, 1, .4] }), fussR: 'h', beinR: [34, 0, 34, 0] }) }, ab: wdh('tief', 'hoch', 1.1, 1.5, .8), zeig: [[0, 'fussR', 'Ein Bein bleibt gestreckt'], [1, 'po', 'Po fest, Hüfte hoch'], [2, 'huefte', 'Hüfte bleibt waagerecht']] };
const AUFST = { fuss: { typ: 'flach', p: [.12, .47, .42], d: 2, a: -20, e: [.1, 1, .4] } };
B.brueckhoch = { ger: [['stuhl', { y: .45, z: .56, r: 1 }]], sicht: [70, 8], matte: [0, -.30, .42, .75], lehnt: 1, h: { tief: RUECK(180, 180, AUFST), hoch: RUECK(215, 207, Object.assign({ k: 176 }, AUFST)) }, ab: wdh('tief', 'hoch', 1.1, 1.5, .8), zeig: [[0, 'ferseL', 'Fersen auf den Stuhl'], [1, 'po', 'Po fest, Hüfte hoch'], [2, 'huefte', 'Langsam absenken']] };
const hinge = m => Object.assign({ b: 14, r: 12, k: 24, fuss: HFUSS, pos: [0, .885, -.27] }, m), GERADE = m => Object.assign({ b: 90, r: 90, k: 90, fuss: HFUSS, pos: [0, .968, 0] }, m);
B.morgen = { ger: [], sicht: [70, 6], lehnt: 1, eng: .5, h: { steh: GERADE({ a: [73, 30, 229, -56] }), vor: hinge({ a: [355, 30, 151, -56] }) }, ab: wdh('steh', 'vor', 1.6, 1.2), zeig: [[0, 'handL', 'Hände an den Kopf'], [1, 'po', 'Po weit nach hinten'], [2, 'ruecken', 'Rücken bleibt gerade']] };
B.kzheben = { ger: [['hantel', {}]], sicht: [62, 6], lehnt: 1, h: { steh: GERADE({ a: [282, 6, 282, 2], hand: ZU, d: 80 }), vor: hinge({ b: 22, r: 20, a: [270, 4, 270, 2], hand: ZU, d: 80 }) }, ab: wdh('steh', 'vor', 1.6, 1.2), zeig: [[0, 'handL', 'Hanteln vor den Beinen'], [1, 'po', 'Po weit nach hinten'], [2, 'ruecken', 'Rücken bleibt gerade']] };
B.sackheben = { ger: [['sack', {}]], sicht: [62, 6], lehnt: 1, h: { steh: GERADE({ a: [286, 6, 292, 0], hand: packen(.16, .93, .22) }), vor: hinge({ b: 26, r: 24, a: [270, 4, 270, 2], hand: packen(.16, .60, .22) }) }, ab: wdh('steh', 'vor', 1.6, 1.2), zeig: [[0, 'handL', 'Rucksack mit beiden Händen'], [1, 'po', 'Po weit nach hinten'], [2, 'ruecken', 'Rücken bleibt gerade']] };
B.einkreuz = { ger: [], sicht: [70, 6], lehnt: 1, h: { steh: { fussL: steht(.03, 0, 4, { e: [.1, 0, 1] }), fussR: 'l', beinR: [274, 2, 222, 2], a: [276, 12, 284, 4], pos: [-.05, .968, 0] }, vor: { b: 6, r: 6, k: 14, fussL: steht(.03, 0, 4, { e: [.1, 0, 1] }), fussR: 'h', beinR: [184, 2, 184, 2], a: [270, 6, 270, 2], pos: [-.05, .925, -.14] } }, ab: wdh('steh', 'vor', 1.6, 1.3, .5), zeig: [[0, 'fussL', 'Auf einem Bein stehen'], [1, 'fussR', 'Bein und Rücken eine Linie'], [2, 'huefte', 'Hüfte bleibt gerade']] };
B.deadbug = { ger: [], sicht: [66, 14], matte: MATTE, h: { start: rl(182, 180, 182, [88, 3, -4, 3], { a: [92, 4, 92, 2] }), links: rl(182, 180, 182, [88, 3, -4, 3], { aL: [168, 5, 170, 3], aR: [92, 4, 92, 2], beinR: [10, 2, 8, 2] }), rechts: rl(182, 180, 182, [88, 3, -4, 3], { aR: [168, 5, 170, 3], aL: [92, 4, 92, 2], beinL: [10, 2, 8, 2] }) }, ab: [['start', 0, .6, 0], ['links', 1.3, .4, 1], ['start', 1, .2, 2], ['rechts', 1.3, .4, 1], ['start', 1, .3, 2]], zeig: [[0, 'knieL', 'Knie über der Hüfte'], [1, 'handL', 'Arm und Bein über Kreuz'], [2, 'unten', 'Rücken bleibt am Boden']] };
B.rcrunch = { ger: [], sicht: [72, 10], matte: MATTE, lehnt: 1, h: { tief: rl(182, 180, 182, [88, 2, -10, 2], { a: [354, 10, 2, 4] }), hoch: rl(214, 182, 182, [142, 2, 22, 2], { a: [354, 10, 2, 4], ort: [0, .22, -.05] }) }, ab: wdh('tief', 'hoch', 1, 1.5, .4), zeig: [[0, 'handL', 'Arme liegen am Boden'], [1, 'po', 'Po vom Boden rollen'], [2, 'knieL', 'Langsam zurück']] };
const RAD_ = (s, m) => rl(186, 156, 140, [40, 3, 0, 3], Object.assign({ dr: s * 30, kd: s * 14, ['bein' + (s > 0 ? 'L' : 'R')]: [118, 0, 2, 0], ['bein' + (s > 0 ? 'R' : 'L')]: [22, 2, 18, 2], a: [139, 30, 295, -56] }, m));
B.fahrrad = { ger: [], sicht: [58, 14], matte: MATTE, eng: .6, tempo: 7, h: { links: RAD_(1), rechts: RAD_(-1) }, ab: [['links', 0, .4, 1], ['rechts', .8, .35, 2], ['links', .8, .35, 1], ['rechts', .8, .35, 2], ['links', .8, .3, 1]], zeig: [[1, 'ellbogenL', 'Ellbogen zum anderen Knie'], [2, 'schulterL', 'Schultern bleiben oben']] };
B.haengbein = { ger: STANGE, sicht: [62, 4], h: { hang: he(91, 92, [268, 2, 264, 2], { k: 88, s: [2, 0] }), hoch: he(108, 98, [366, 2, 364, 2], { k: 90, s: [-6, 0] }) }, ab: wdh('hang', 'hoch', 1.3, 1.9, .4), zeig: [[0, 'handL', 'Schulterbreit hängen'], [1, 'fussL', 'Beine bis zur Waagerechten'], [2, 'fussL', 'Ohne Schwung ablassen']] };
B.flutter = { ger: [], sicht: [72, 10], matte: MATTE, tempo: 7, h: { links: rl(184, 164, 150, [30, 2, 30, 2], { beinR: [10, 2, 10, 2], a: [354, 10, 2, 4] }), rechts: rl(184, 164, 150, [10, 2, 10, 2], { beinR: [30, 2, 30, 2], a: [354, 10, 2, 4] }) }, ab: [['links', 0, .2, 1], ['rechts', .4, .1, 2], ['links', .4, .1, 1], ['rechts', .4, .1, 2], ['links', .4, .1, 1]], zeig: [[1, 'fussL', 'Beine kurz über dem Boden'], [2, 'unten', 'Rücken bleibt am Boden']] };
B.vup = { ger: [], sicht: [74, 8], matte: MATTE, lehnt: 1, tempo: 6, h: { flach: rl(182, 178, 176, [4, 2, 4, 2], { a: [174, 6, 174, 4] }), hoch: rl(146, 118, 112, [48, 2, 48, 2], { a: [38, 6, 38, 4] }) }, ab: wdh('flach', 'hoch', .9, 1.4, .3), zeig: [[0, 'handL', 'Ganz lang machen'], [1, 'handL', 'Hände zu den Füßen'], [2, 'fussL', 'Langsam absenken']] };
B.situp = { ger: [], sicht: [70, 8], matte: [0, .0, .42, 1.0], lehnt: 1, eng: .5, h: { tief: { b: 180, r: 178, k: 172, a: [161, 30, 317, -56], fuss: steht(.13, .42, 4, { e: [.1, 1, .4] }), pos: [0, .115, 0] }, hoch: { b: 104, r: 76, k: 74, a: [59, 30, 215, -56], fuss: steht(.13, .42, 4, { e: [.1, 1, .4] }), pos: [0, .115, 0] } }, ab: wdh('tief', 'hoch', 1.1, 1.6), zeig: [[0, 'fussL', 'Füße bleiben am Boden'], [1, 'brust', 'Brust zu den Knien'], [2, 'ruecken', 'Wirbel für Wirbel ab']] };
B.crunch = { ger: [], sicht: [70, 8], matte: [0, .0, .42, 1.0], lehnt: 1, eng: .5, h: { tief: { b: 182, r: 180, k: 178, a: [163, 30, 319, -56], fuss: steht(.13, .42, 4, { e: [.1, 1, .4] }), pos: [0, .115, 0] }, hoch: { b: 184, r: 150, k: 132, a: [133, 30, 289, -56], fuss: steht(.13, .42, 4, { e: [.1, 1, .4] }), pos: [0, .115, 0] } }, ab: wdh('tief', 'hoch', .9, 1.3), zeig: [[0, 'unten', 'Unterer Rücken am Boden'], [1, 'schulterL', 'Nur die Schultern heben'], [2, 'hals', 'Nicht am Kopf ziehen']] };
B.seit = { ger: [], sicht: [14, 8], matte: [-.12, .08, 1.08, .40], lehnt: 1, h: { halt: { b: 90, r: 90, k: 90, g: [0, 0, -74], aL: [270, 74, 0, 0], aR: [256, 40, 296, -50], bein: [270, 0, 270, 0], fuss: 'h', pos: [0, .393, 0] } }, ab: [['halt', 0, 3, 1]], rund: 1, zeig: [[1, 'ellbogenL', 'Ellbogen unter die Schulter'], [1, 'huefte', 'Hüfte bleibt oben']] };
const lauf_ = (s, m) => Object.assign({ b: 88, r: 88, k: 90, ['bein' + (s > 0 ? 'L' : 'R')]: [0, 2, 262, 2], ['bein' + (s > 0 ? 'R' : 'L')]: [270, 2, 268, 2], ['fuss' + (s > 0 ? 'L' : 'R')]: 'h', ['fuss' + (s > 0 ? 'R' : 'L')]: ballen(.09, .10, -16, { d: 4, e: [.1, 0, 1] }), ['a' + (s > 0 ? 'R' : 'L')]: [300, 6, 40, -4], ['a' + (s > 0 ? 'L' : 'R')]: [236, 10, 320, 0], hand: { typ: 'frei', f: 'faust' }, pos: [0, 1.015, .05] }, m);
B.kniehebe = { ger: [], sicht: [66, 5], tempo: 10, lehnt: 1, h: { links: lauf_(1), rechts: lauf_(-1) }, ab: [['links', 0, .12, 1], ['rechts', .34, .06, 2], ['links', .34, .06, 1], ['rechts', .34, .06, 2], ['links', .34, .06, 1]], zeig: [[1, 'knieL', 'Knie bis Hüfthöhe'], [2, 'fussR', 'Auf den Fußballen bleiben']] };
B.hampel = { ger: [], sicht: [8, 5], tempo: 10, lehnt: 1, h: { zu: { a: [270, 12, 270, 8], bein: [270, 2, 268, 2], fuss: ballen(.08, .12, -14, { d: 8, e: [.1, 0, 1] }), pos: [0, 1.005, 0] }, auf: { a: [90, 38, 90, 14], bein: [270, 22, 268, 22], fuss: ballen(.46, .12, -14, { d: 18, e: [.35, 0, 1] }), pos: [0, .905, 0], s: [8, 0] } }, ab: [['zu', 0, .25, 0], ['auf', .5, .15, 1], ['zu', .5, .12, 2], ['auf', .5, .15, 1], ['zu', .5, .1, 2]], zeig: [[0, 'fussL', 'Füße zusammen'], [1, 'handL', 'Arme über den Kopf'], [2, 'knieL', 'Weich landen']] };
const KLET = (s, m) => Object.assign({}, BRETT, { b: 17, ['bein' + (s > 0 ? 'L' : 'R')]: [334, 5, 198, 3], ['fuss' + (s > 0 ? 'L' : 'R')]: 'l', ['fuss' + (s > 0 ? 'R' : 'L')]: BRETT.fuss, fuss: undefined, anker: 'F' }, m);
B.kletter = { ger: [], sicht: [66, 10], matte: HMATTE, tempo: 9, lehnt: 1, eng: .4, h: { links: KLET(1), mitte: Object.assign({}, BRETT, { b: 2, r: 12, k: 12, a: [272, 6, 270, 4], fuss: 'l', bein: [276, 4, 172, 3], anker: 'H', passe: 0 }), rechts: KLET(-1) }, ab: [['links', 0, .2, 1], ...['rechts', 'links', 'rechts', 'links'].flatMap((k, i) => [['mitte', .26, 0, i % 2 ? 1 : 2], [k, .26, .12, i % 2 ? 1 : 2]])], zeig: [[1, 'knieL', 'Knie zur Brust'], [2, 'po', 'Hüfte bleibt unten']] };
B.burpee = { ger: [], sicht: [66, 6], tempo: 11, lehnt: 1, bild: 1, eng: .5,
  h: { steh: { fuss: steht(.13, -.42, 6, { e: [.1, 0, 1] }), pos: [0, .968, -.42] }, hock: { b: 24, r: 6, k: 26, a: [272, 4, 270, 4], hand: bo(.13, 0, { e: [.3, 0, -1] }), fuss: ballen(.24, -.20, -36, { d: 24, e: [.9, 0, 1] }), pos: [0, .45, -.37] }, flug: { b: 4, r: 8, k: 20, a: [272, 4, 270, 4], hand: bo(.13, 0, { e: [.3, 0, -1] }), bein: [300, 32, 190, 4], fuss: 'l', anker: 'H' }, lang: { b: 14, r: 16, k: 18, a: [273, 4, 270, 4], hand: bo(.13, 0, { e: [.3, 0, -1] }), bein: [238, 4, 184, 4], fuss: 'h', anker: 'H' }, zeh: { b: 86, r: 86, k: 90, a: [30, 10, 50, 4], fuss: ballen(.13, -.28, -52, { d: 8, e: [.2, 0, 1] }), pos: [0, 1.06, -.38] }, brett: Object.assign({}, BRETT, { hand: bo(.13, 0, { e: [.3, 0, -1] }) }), hoch: { b: 88, r: 88, k: 92, a: [86, 10, 88, 4], bein: [272, 5, 266, 5], fuss: 'p', anker: 'B', ort: [0, 1.28, -.42] } },
  ab: [['steh', 0, .4, 0], ['hock', 1, .1, 0], ['flug', .28, 0, 1], ['lang', .22, 0, 1], ['brett', .2, .5, 1], ['lang', .22, 0, 2], ['flug', .22, 0, 2], ['hock', .3, .1, 2], ['zeh', .55, 0, 2], ['hoch', .2, .06, 2], ['zeh', .2, 0, 2], ['steh', .3, .3, 0]], zeig: [[0, 'handL', 'Hände auf den Boden'], [1, 'huefte', 'Gerade wie ein Brett'], [2, 'fussL', 'Mit Schwung hochspringen']] };
const SKAT = (s, m) => Object.assign({ b: 52, r: 50, k: 74, sn: 0, ['fuss' + (s > 0 ? 'L' : 'R')]: steht(.42, 0, 4, { e: [.1, 0, 1] }), ['fuss' + (s > 0 ? 'R' : 'L')]: 'l', ['bein' + (s > 0 ? 'R' : 'L')]: [236, -34, 196, -26], ['a' + (s > 0 ? 'R' : 'L')]: [300, -22, 318, -14], ['a' + (s > 0 ? 'L' : 'R')]: [220, 26, 232, 14], pos: [s * .36, .70, -.14] }, m);
B.skater = { ger: [], sicht: [18, 8], tempo: 10, lehnt: 1, h: { links: SKAT(1), luft: { b: 72, r: 72, k: 82, a: [270, 26, 290, 10], bein: [300, 12, 226, 8], fuss: 'l', pos: [0, 1.03, -.06] }, rechts: SKAT(-1) }, ab: [['links', 0, .4, 1], ['luft', .34, 0, 1], ['rechts', .34, .4, 2], ['luft', .34, 0, 2], ['links', .34, .35, 1]], zeig: [[1, 'knieL', 'Weit zur Seite springen'], [2, 'fussR', 'Weich auf einem Bein landen']] };
B.wandsitz = { ger: [['wand', { z: -.20, r: -1 }]], sicht: [62, 6], lehnt: 1, h: { halt: { b: 90, r: 90, k: 90, a: [284, 8, 320, 0], fuss: steht(.13, .36, 4, { e: [.1, 0, 1] }), pos: [0, .47, -.07] } }, ab: [['halt', 0, 3, 1]], rund: 1, zeig: [[1, 'knieL', 'Knie im rechten Winkel'], [1, 'ruecken', 'Rücken an die Wand']] };
}
const MU = {"haeng":[["unterarm",1.0],["lat",0.6],["trapez.mitte",0.5],["trapez.unten",0.5],["blatt",0.5]],"schub":[["trapez.mitte",1.0],["trapez.unten",1.0],["blatt",1.0],["lat",0.7],["unterarm",0.5]],"klimm":[["lat",1.0],["bizeps",0.8],["trapez.mitte",0.7],["trapez.unten",0.7],["blatt",0.7],["unterarm",0.6]],"neg":[["lat",1.0],["bizeps",0.8],["trapez.mitte",0.7],["trapez.unten",0.7],["blatt",0.7],["unterarm",0.6]],"fuss":[["lat",1.0],["bizeps",0.8],["trapez.mitte",0.7],["trapez.unten",0.7],["blatt",0.7],["unterarm",0.6]],"unterg":[["lat",1.0],["bizeps",1.0],["trapez.mitte",0.5],["trapez.unten",0.5],["blatt",0.5],["unterarm",0.6]],"untereng":[["lat",1.0],["bizeps",1.0],["trapez.mitte",0.5],["trapez.unten",0.5],["blatt",0.5],["unterarm",0.6]],"klimmeng":[["lat",1.0],["bizeps",0.9],["trapez.mitte",0.6],["trapez.unten",0.6],["blatt",0.6],["unterarm",0.6]],"klimmbreit":[["lat",1.0],["trapez.mitte",0.8],["trapez.unten",0.8],["blatt",0.8],["bizeps",0.6],["unterarm",0.5]],"klimmbogen":[["lat",1.0],["bizeps",0.9],["trapez.mitte",0.8],["trapez.unten",0.8],["blatt",0.8],["unterarm",0.6]],"hoch":[["lat",1.0],["bizeps",0.9],["trapez.mitte",0.8],["trapez.unten",0.8],["blatt",0.8],["unterarm",0.6]],"klimml":[["lat",1.0],["bauch",1.0],["bizeps",0.7],["quad.rf",0.7],["huefte",0.7],["trapez.mitte",0.6],["trapez.unten",0.6],["blatt",0.6],["unterarm",0.5]],"rudern":[["lat",1.0],["trapez.mitte",1.0],["trapez.unten",1.0],["blatt",1.0],["bizeps",0.8],["schulter.hinten",0.6],["unterarm",0.5]],"rudknie":[["lat",1.0],["trapez.mitte",1.0],["trapez.unten",1.0],["blatt",1.0],["bizeps",0.8],["schulter.hinten",0.6],["unterarm",0.5]],"mu":[["lat",1.0],["trizeps",0.9],["brust",0.7],["trapez.mitte",0.6],["trapez.unten",0.6],["blatt",0.6],["bizeps",0.6],["unterarm",0.5]],"mus":[["lat",1.0],["trizeps",0.9],["brust",0.7],["trapez.mitte",0.6],["trapez.unten",0.6],["blatt",0.6],["bizeps",0.6],["unterarm",0.5]],"mun":[["lat",1.0],["trizeps",0.9],["brust",0.7],["trapez.mitte",0.6],["trapez.unten",0.6],["blatt",0.6],["bizeps",0.6],["unterarm",0.5]],"lieg":[["brust",1.0],["trizeps",0.8],["schulter.vorn",0.7]],"knieli":[["brust",1.0],["trizeps",0.8],["schulter.vorn",0.7]],"lhoch":[["brust.unten",1.0],["brust",0.8],["trizeps",0.7],["schulter.vorn",0.6]],"wandli":[["brust.unten",1.0],["brust",0.8],["trizeps",0.7],["schulter.vorn",0.6]],"fusshoch":[["brust.oben",1.0],["brust",0.8],["schulter.vorn",0.9],["trizeps",0.8]],"leng":[["trizeps",1.0],["brust",0.8],["schulter.vorn",0.6]],"diamant":[["trizeps",1.0],["brust",0.8],["schulter.vorn",0.6]],"breit":[["brust",1.0],["schulter.vorn",0.7],["trizeps",0.5]],"bogen":[["brust",1.0],["trizeps",0.8],["schulter.vorn",0.7]],"ein":[["brust",1.0],["trizeps",1.0],["schulter.vorn",0.7],["bauch",0.6],["seite.schraeg",0.6]],"einh":[["brust",1.0],["trizeps",1.0],["schulter.vorn",0.7],["bauch",0.6],["seite.schraeg",0.6]],"einn":[["brust",1.0],["trizeps",1.0],["schulter.vorn",0.7],["bauch",0.6],["seite.schraeg",0.6]],"pike":[["schulter.vorn",1.0],["schulter.mitte",0.9],["trizeps",0.9],["trapez.oben",0.5]],"pikeh":[["schulter.vorn",1.0],["schulter.mitte",0.9],["trizeps",0.9],["trapez.oben",0.5]],"hp":[["schulter.vorn",1.0],["schulter.mitte",0.9],["trizeps",0.9],["trapez.oben",0.5]],"hpn":[["schulter.vorn",1.0],["schulter.mitte",0.9],["trizeps",0.9],["trapez.oben",0.5]],"dips":[["trizeps",1.0],["brust.unten",1.0],["brust",0.7],["schulter.vorn",0.7]],"sdips":[["trizeps",1.0],["brust.unten",1.0],["brust",0.7],["schulter.vorn",0.7]],"stuhldips":[["trizeps",1.0],["schulter.vorn",0.6],["brust.unten",0.5]],"kr":[["schulter.vorn",1.0],["schulter.mitte",0.6],["trizeps",0.7],["unterarm",0.6],["bauch",0.5]],"krz":[["schulter.vorn",1.0],["schulter.mitte",0.6],["trizeps",0.7],["unterarm",0.6],["bauch",0.5]],"wand":[["schulter",1.0],["trizeps",0.6],["trapez.oben",0.6],["unterarm",0.5],["bauch",0.5]],"hsb":[["schulter",1.0],["trizeps",0.6],["trapez.oben",0.6],["unterarm",0.5],["bauch",0.5]],"zeh":[["schulter",1.0],["unterarm",1.0],["trizeps",0.6],["trapez.oben",0.6],["bauch",0.5]],"hs":[["schulter",1.0],["unterarm",1.0],["trizeps",0.6],["trapez.oben",0.6],["bauch",0.5]],"kick":[["schulter",1.0],["trizeps",0.6],["trapez.oben",0.5],["bauch",0.5]],"knie":[["quad",1.0],["po",1.0],["adduktor",0.5],["beinhinten",0.4]],"kzknie":[["quad",1.0],["po",1.0],["adduktor",0.5],["beinhinten",0.4]],"sackknie":[["quad",1.0],["po",1.0],["adduktor",0.5],["beinhinten",0.4]],"sumo":[["adduktor",1.0],["po",1.0],["quad",0.9]],"bulg":[["quad",1.0],["po",1.0],["beinhinten",0.5],["adduktor",0.4]],"kosak":[["quad",1.0],["adduktor",1.0],["po",0.9]],"pi":[["quad",1.0],["po",1.0],["wade",0.5],["bauch",0.4]],"pin":[["quad",1.0],["po",1.0],["wade",0.5]],"pih":[["quad",1.0],["po",1.0],["wade",0.5]],"pis":[["quad",1.0],["po",1.0]],"flt":[["lat",1.0],["bauch",1.0],["trapez.mitte",0.7],["trapez.unten",0.7],["blatt",0.7],["schulter.hinten",0.7],["unterarm",0.5]],"fla":[["lat",1.0],["bauch",1.0],["trapez.mitte",0.7],["trapez.unten",0.7],["blatt",0.7],["schulter.hinten",0.7],["unterarm",0.5]],"fle":[["lat",1.0],["bauch",1.0],["trapez.mitte",0.7],["trapez.unten",0.7],["blatt",0.7],["schulter.hinten",0.7],["unterarm",0.5]],"fl":[["lat",1.0],["bauch",1.0],["trapez.mitte",0.7],["trapez.unten",0.7],["blatt",0.7],["schulter.hinten",0.7],["unterarm",0.5]],"flr":[["lat",1.0],["bauch",1.0],["trapez.mitte",0.6],["trapez.unten",0.6],["blatt",0.6],["schulter.hinten",0.6],["unterarm",0.5]],"ghang":[["schulter.vorn",1.0],["unterarm",0.7],["brust",0.6],["bizeps",0.5]],"skin":[["bauch",1.0],["lat",0.8],["schulter.vorn",0.8],["unterarm",0.6]],"blt":[["schulter.vorn",1.0],["brust",0.9],["bizeps",0.7],["ruecken",0.6],["unterarm",0.5]],"bla":[["schulter.vorn",1.0],["brust",0.9],["bizeps",0.7],["ruecken",0.6],["unterarm",0.5]],"ble":[["schulter.vorn",1.0],["brust",0.9],["bizeps",0.7],["ruecken",0.6],["unterarm",0.5]],"bl":[["schulter.vorn",1.0],["brust",0.9],["ruecken",0.9],["bizeps",0.7],["po",0.6],["unterarm",0.5]],"hollow":[["bauch",1.0],["quad.rf",0.5],["huefte",0.5]],"beinh":[["bauch",1.0],["quad.rf",0.8],["huefte",0.8]],"flutter":[["bauch",1.0],["quad.rf",0.8],["huefte",0.8]],"vup":[["bauch",1.0],["quad.rf",0.8],["huefte",0.8]],"haengbein":[["bauch",1.0],["quad.rf",0.8],["huefte",0.8],["unterarm",0.6]],"situp":[["bauch",1.0],["quad.rf",0.6],["huefte",0.6]],"deadbug":[["bauch",1.0],["quad.rf",0.4],["huefte",0.4]],"rcrunch":[["bauch",1.0]],"crunch":[["bauch",1.0]],"fahrrad":[["bauch",1.0],["seite.schraeg",1.0],["quad.rf",0.4],["huefte",0.4]],"dft":[["bauch",1.0],["lat",0.6],["seite.schraeg",0.5],["quad.rf",0.5],["huefte",0.5]],"dfn":[["bauch",1.0],["lat",0.6],["seite.schraeg",0.5],["quad.rf",0.5],["huefte",0.5]],"df":[["bauch",1.0],["lat",0.6],["seite.schraeg",0.5],["quad.rf",0.5],["huefte",0.5]],"plank":[["bauch",1.0],["seite.schraeg",0.6],["schulter.vorn",0.5]],"hoheplank":[["bauch",1.0],["seite.schraeg",0.6],["schulter.vorn",0.5]],"klopf":[["bauch",1.0],["seite.schraeg",0.8],["schulter.vorn",0.7]],"seit":[["seite.schraeg",1.0],["po.mittel",0.6],["huefte",0.6],["bauch",0.6],["schulter.mitte",0.5]],"stuetz":[["trizeps",1.0],["schulter.vorn",0.6],["trapez.mitte",0.5],["trapez.unten",0.5],["blatt",0.5]],"lsf":[["bauch",1.0],["trizeps",1.0],["quad.rf",0.7],["huefte",0.7],["schulter.vorn",0.5]],"lst":[["bauch",1.0],["trizeps",1.0],["quad.rf",0.7],["huefte",0.7],["schulter.vorn",0.5]],"lse":[["bauch",1.0],["trizeps",1.0],["quad",0.8],["quad.rf",0.9],["huefte",0.9],["schulter.vorn",0.5]],"ls":[["bauch",1.0],["trizeps",1.0],["quad",0.8],["quad.rf",0.9],["huefte",0.9],["schulter.vorn",0.5]],"lean":[["schulter.vorn",1.0],["schulter.mitte",0.6],["brust",0.7],["seite.saege",0.7],["bauch",0.6],["bizeps",0.5]],"plt":[["schulter.vorn",1.0],["schulter.mitte",0.7],["bauch",0.8],["brust",0.7],["seite.saege",0.7],["bizeps",0.5]],"pla":[["schulter.vorn",1.0],["schulter.mitte",0.7],["bauch",0.8],["brust",0.8],["seite.saege",0.7],["ruecken",0.5]],"ple":[["schulter.vorn",1.0],["schulter.mitte",0.7],["bauch",0.8],["brust",0.8],["seite.saege",0.7],["ruecken",0.6],["po",0.4]],"pl":[["schulter.vorn",1.0],["schulter.mitte",0.7],["bauch",0.8],["brust",0.8],["seite.saege",0.7],["ruecken",0.6],["po",0.4]],"plr":[["schulter.vorn",1.0],["schulter.mitte",0.6],["brust",1.0],["trizeps",1.0],["seite.saege",0.6],["bauch",0.6]],"kzdrueck":[["schulter.vorn",1.0],["schulter.mitte",1.0],["trizeps",0.8],["trapez.oben",0.5]],"banddrueck":[["schulter.vorn",1.0],["schulter.mitte",1.0],["trizeps",0.8],["trapez.oben",0.5]],"sackdrueck":[["schulter.vorn",1.0],["schulter.mitte",1.0],["trizeps",0.8],["trapez.oben",0.5]],"hindu":[["schulter.vorn",1.0],["brust",0.9],["brust.oben",1.0],["trizeps",0.8]],"kzrud":[["lat",1.0],["trapez.mitte",0.9],["trapez.unten",0.9],["blatt",0.9],["bizeps",0.7],["schulter.hinten",0.6],["unterarm",0.4]],"bandrud":[["lat",1.0],["trapez.mitte",0.9],["trapez.unten",0.9],["blatt",0.9],["bizeps",0.7],["schulter.hinten",0.6],["unterarm",0.4]],"sackrud":[["lat",1.0],["trapez.mitte",0.9],["trapez.unten",0.9],["blatt",0.9],["bizeps",0.7],["schulter.hinten",0.6],["ruecken",0.5]],"snow":[["trapez.mitte",1.0],["trapez.unten",1.0],["blatt",1.0],["schulter.hinten",0.8],["ruecken",0.7]],"super":[["ruecken",1.0],["po",0.8],["beinhinten",0.5]],"schwimm":[["ruecken",1.0],["po",0.8],["trapez.mitte",0.5],["trapez.unten",0.5],["blatt",0.5],["schulter.hinten",0.5]],"bird":[["ruecken",1.0],["po",0.8],["bauch",0.6]],"hocke":[["quad",1.0],["po",0.8],["adduktor",0.4]],"wandsitz":[["quad",1.0],["po",0.5]],"ausfall":[["quad",1.0],["po",1.0],["beinhinten",0.5],["adduktor",0.4]],"ausrueck":[["quad",1.0],["po",1.0],["beinhinten",0.5],["adduktor",0.4]],"stepup":[["quad",1.0],["po",1.0],["beinhinten",0.5],["wade",0.4]],"sprung":[["quad",1.0],["po",1.0],["wade",0.8]],"waden":[["wade",1.0]],"einwaden":[["wade",1.0]],"brueck":[["po",1.0],["beinhinten",0.7]],"einbrueck":[["po",1.0],["beinhinten",0.7]],"brueckhoch":[["po",1.0],["beinhinten",1.0]],"morgen":[["beinhinten",1.0],["po",0.9],["ruecken",0.8]],"kzheben":[["beinhinten",1.0],["po",1.0],["ruecken",0.8],["unterarm",0.5]],"sackheben":[["beinhinten",1.0],["po",1.0],["ruecken",0.8],["unterarm",0.5]],"einkreuz":[["beinhinten",1.0],["po",1.0],["ruecken",0.5]],"kniehebe":[["quad.rf",1.0],["huefte",1.0],["quad",0.8],["wade",0.7],["bauch",0.5]],"hampel":[["wade",1.0],["schulter.mitte",0.8],["po.mittel",0.6],["huefte",0.6],["quad",0.5]],"kletter":[["bauch",1.0],["quad.rf",0.8],["huefte",0.8],["schulter.vorn",0.6]],"burpee":[["quad",1.0],["brust",0.8],["po",0.7],["trizeps",0.6],["schulter.vorn",0.6],["wade",0.6]],"skater":[["po",1.0],["quad",1.0],["adduktor",0.6],["wade",0.6]]};
for (const k in B) B[k].mu = MU[k] || [];
return B;
})();
