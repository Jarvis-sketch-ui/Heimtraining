// Ziehen an der Stange: Hängen, Klimmzüge, Muscle-up, Rudern
// Gestreckte Arme passen bei jeder Armlänge: die Oberarme drehen sich, bis der Arm fast ganz lang ist, danach hängt der Schwerpunkt genau unter der Stange
const zugLang = [['oberarme', 'arm', .997, 30], ['arme', 'lot', 0, 25]], zugStange = [['stange', { y: 2.45 }]];
// Klimmzug, ein Bauplan für alle Griffarten: x = halbe Griffbreite, e = wohin die Ellbogen zeigen, m = was sonst anders ist.
// Der Kopf geht hinter der Stange vorbei: der Körper lehnt sich etwas zurück, die Beine gehen etwas vor, der Schwerpunkt bleibt unter der Stange
const zugKlimm = (x, e, m = {}) => {
  const g = Object.assign({ e }, m.um ? { um: 1 } : {}), an = m.aussen || 8, zu = m.zurueck || 0, lang = { hand: st(x, 90, g), passe: zugLang };
  const o = (y, z, p) => Object.assign({ hand: st(x, 90, g), anker: 'S', ort: [0, y, z + zu], passe: [['alles', 'lot', 0, 25]], bein: [276, -1, 268, -1] }, p);
  return {
    hang: Object.assign({ b: 90, r: 90, k: 86, a: [93, an, 89, an], bein: [270, -1, 266, -1], s: [6, 2] }, lang),
    schulter: Object.assign({ b: 91, r: 95, k: 90, a: [93, an, 89, an], bein: [271, -1, 267, -1], s: [-10, -2] }, lang),
    mitte: o(2.08, -.07, { b: 100, r: 104, k: 96, a: [20, 50, 88, 0], s: [-12, -4] }),
    vorbei: o(2.22, -.12, { b: 104, r: 110, k: 100, a: [320, 45, 88, -6], s: [-12, -6] }),
    oben: o(m.hoch || 2.32, -.095, { b: 104, r: 110, k: 92, a: [290, 34, 88, -10], s: [-10, -8] })
  };
};
// Erst die Schultern, dann hoch, oben kurz stehen, langsam ab
const zugAb = [['hang', 0, 1.1, 0], ['schulter', .7, .3, 1], ['mitte', .55, 0, 1], ['vorbei', .35, 0, 1], ['oben', .4, .7, 2], ['vorbei', .5, 0, 2], ['mitte', .6, 0, 2], ['hang', 1.1, .5, 2]];
const zugMu = [['lat', 1], ['bizeps', .8], ['trapez', .5]];
B.haeng = {
  ger: zugStange, sicht: [62, 3], mu: [['unterarm', 1], ['lat', .8], ['trapez', .5]],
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
  ger: zugStange, sicht: [152, 4], mu: [['trapez', 1], ['lat', .8], ['unterarm', .4]],
  h: {
    hang: { b: 90, r: 90, k: 86, a: [93, 7.5, 89, 7.5], bein: [270, -1, 266, -1], hand: st(.28, 90), s: [8, 2], passe: zugLang },
    oben: { von: 'hang', b: 91, r: 96, k: 90, bein: [271, -1, 267, -1], s: [-12, -6] }
  },
  ab: [['hang', 0, 1, 0], ['oben', .8, .4, 1], ['oben', 0, .7, 2], ['hang', 1.3, .4, 2], ['oben', .8, .4, 1], ['oben', 0, .7, 2], ['hang', 1.3, .3, 2]],
  zeig: [[0, 'ellbogenL', 'Arme bleiben gestreckt'], [1, 'ruecken', 'Nur die Schulterblätter runter'], [2, 'ruecken', '1 Sekunde halten']],
  falsch: { text: 'Die Arme beugen sich.', h: { oben: { a: [36, 50, 92, 4], s: [-6, 0], r: 97, k: 88, passe: [['arme', 'lot', 0, 30]] } }, ab: [['hang', 0, 1, 0], ['oben', 1.1, .3, 1], ['oben', 0, .4, 2], ['hang', 1.3, .4, 2]], zeig: [[1, 'ellbogenL', 'Ellbogen nicht beugen'], [2, 'ellbogenL', 'Ellbogen nicht beugen']] }
};
B.klimm = {
  ger: zugStange, sicht: [142, 4], mu: zugMu, h: zugKlimm(.29, [.8, -.6, .55]), ab: zugAb,
  zeig: [[0, 'handL', 'Schulterbreit greifen'], [1, 'schulterL', 'Erst Schultern runter'], [1, 'ellbogenR', 'Ellbogen zu den Rippen'], [2, 'kinn', 'Kinn über die Stange']],
  falsch: { text: 'Du schwingst mit den Beinen.', h: { hang: { bein: [244, -1, 232, -1], b: 84, r: 88, passe: [zugLang[0]] }, schulter: { bein: [252, -1, 238, -1], passe: [zugLang[0]] }, mitte: { bein: [306, -1, 276, -1], b: 112, r: 108, passe: null }, vorbei: { bein: [330, -1, 296, -1], b: 120, r: 114, passe: null }, oben: { bein: [326, -1, 288, -1], b: 116, r: 112, passe: null } }, zeig: [[1, 'knieL', 'Kein Schwung'], [2, 'fussL', 'Beine still halten']], sicht: [108, 5] }
};
const zugFalschHalb = (x, e, m) => ({ hang: Object.assign({}, zugKlimm(x, e, m).mitte, { a: [40, 40, 90, 4], ort: [0, 1.98, -.045], b: 95, r: 99, k: 88, bein: [272, -1, 266, -1] }) }); // unten bleiben die Arme gebeugt
B.unterg = {
  ger: zugStange, sicht: [38, 4], mu: [['bizeps', 1], ['lat', 1], ['trapez', .4]], h: zugKlimm(.215, [.12, -.5, 1], { um: 1 }), ab: zugAb,
  zeig: [[0, 'handL', 'Handflächen zum Gesicht'], [1, 'schulterL', 'Erst Schultern runter'], [1, 'ellbogenL', 'Ellbogen vor dem Körper'], [2, 'kinn', 'Kinn über die Stange']],
  falsch: { text: 'Unten bleiben die Arme gebeugt.', h: zugFalschHalb(.215, [.12, -.5, 1], { um: 1 }), zeig: [[0, 'ellbogenL', 'Arme ganz strecken'], [2, 'ellbogenL', 'Arme ganz strecken']] }
};
B.klimmeng = {
  ger: zugStange, sicht: [40, 4], mu: [['lat', 1], ['bizeps', .9], ['unterarm', .6]], h: zugKlimm(.075, [.35, -.5, 1], { zurueck: -.035, aussen: -8 }), ab: zugAb,
  zeig: [[0, 'handL', 'Hände fast zusammen'], [1, 'schulterL', 'Erst Schultern runter'], [1, 'ellbogenL', 'Ellbogen nach vorn unten'], [2, 'kinn', 'Kinn über die Stange']],
  falsch: { text: 'Unten bleiben die Arme gebeugt.', h: zugFalschHalb(.075, [.35, -.5, 1]), zeig: [[0, 'ellbogenL', 'Arme ganz strecken'], [2, 'ellbogenL', 'Arme ganz strecken']] }
};
B.untereng = {
  ger: zugStange, sicht: [36, 4], mu: [['bizeps', 1], ['lat', .9], ['unterarm', .6]], h: zugKlimm(.075, [.3, -.5, 1], { um: 1, zurueck: -.012, aussen: -8 }), ab: zugAb,
  zeig: [[0, 'handL', 'Handflächen zum Gesicht'], [0, 'handR', 'Hände fast zusammen'], [1, 'ellbogenL', 'Ellbogen vor dem Körper'], [2, 'kinn', 'Kinn über die Stange']],
  falsch: { text: 'Unten bleiben die Arme gebeugt.', h: zugFalschHalb(.075, [.3, -.5, 1], { um: 1 }), zeig: [[0, 'ellbogenL', 'Arme ganz strecken'], [2, 'ellbogenL', 'Arme ganz strecken']] }
};
B.klimmbreit = {
  ger: zugStange, sicht: [152, 4], mu: [['lat', 1], ['trapez', .7], ['bizeps', .6]], h: zugKlimm(.46, [1, -.45, .12], { aussen: 27 }), ab: zugAb,
  zeig: [[0, 'handL', 'Weiter als die Schultern'], [1, 'schulterL', 'Erst Schultern runter'], [1, 'ellbogenR', 'Ellbogen seitlich nach unten'], [2, 'kinn', 'Kinn über die Stange']],
  falsch: { text: 'Unten bleiben die Arme gebeugt.', h: zugFalschHalb(.46, [1, -.45, .12]), zeig: [[0, 'ellbogenL', 'Arme ganz strecken'], [2, 'ellbogenL', 'Arme ganz strecken']] }
};
// L-Sit-Klimmzug: die Beine bleiben waagerecht, darum hängt der Oberkörper hinter der Stange
const zugL = (y, p) => Object.assign({ hand: st(.29, 90, { e: [.8, -.6, .5] }), anker: 'S', ort: [0, y, -.165], b: 92, r: 96, k: 92, bein: [1, -1, 1, -1] }, p);
B.klimml = {
  ger: zugStange, sicht: [66, 5], mu: [['lat', 1], ['bauch', 1], ['quad', .7], ['bizeps', .7]],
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
// Bogen-Klimmzug: s = Seite, zu der es hochgeht. Die andere Hand gibt den Ort vor, ihr Arm bleibt fast gestreckt
const zugB = (s, seite, vor, beuge, p) => { const t = s === 'L' ? 'R' : 'L', g = e => st(.5, 90, { e }); return Object.assign({ ['hand' + s]: g([.55, -.7, .3]), ['hand' + t]: g([.1, -1, -.35]), ['a' + t]: [vor, seite - 5, vor, seite + 5], ['a' + s]: beuge, anker: 'H' + t, b: 100, r: 106, k: 96, bein: [276, -1, 268, -1], sn: s === 'L' ? 5 : -5, passe: [['alles', 'lot', 0, 25]] }, p); };
const zugBogen = s => ({
  ['mitte' + s]: zugB(s, 52, 80, [30, 45, 88, 4], { s: [-8, -2], kd: s === 'L' ? 8 : -8 }),
  ['vorbei' + s]: zugB(s, 66, 58, [330, 45, 88, -2], { s: [-10, -4], r: 108, k: 100, kd: s === 'L' ? 14 : -14 }),
  ['oben' + s]: zugB(s, 77, 30, [292, 34, 88, -8], { s: [-10, -6], b: 102, r: 108, k: 92, kd: s === 'L' ? 18 : -18 })
});
B.klimmbogen = {
  ger: [['stange', { y: 2.45, b: .86 }]], sicht: [18, 3], mu: [['lat', 1], ['bizeps', .8], ['trapez', .6]],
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
  ger: zugStange, sicht: [118, 4], mu: [['lat', 1], ['bizeps', .9], ['trapez', .7]], ruck: 3.2,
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
// Rudern unter dem Tisch: der Tisch steht über den Beinen, die Hände greifen die Kante von außen, Brust unter der Kante
const zugTisch = [['tisch', { y: .78, z: .375, l: .75 }]], zugKante = { typ: 'kante', p: [.27, .757, .016], a: 90, f: 'kante', e: [.75, -.7, .15] };
const zugFerse = z => ({ typ: 'flach', p: [.09, -.017, z], a: -74, d: 6 });
B.rudern = {
  ger: zugTisch, sicht: [113, 6], mu: [['lat', 1], ['trapez', .8], ['bizeps', .8]], weit: 2,
  h: {
    lang: { b: 174, r: 174, k: 170, a: [78, 6, 78, 6], bein: [354, 1, 354, 1], hand: zugKante, fuss: zugFerse(1.13), anker: 'F', s: [0, 8], passe: [['alles', 'arm', .995]] },
    oben: { von: 'lang', b: 162, r: 162, k: 158, a: [290, 40, 86, 0], bein: [342, 1, 342, 1], s: [-8, -14], passe: [['alles', 'schulter', .54]] }
  },
  ab: [['lang', 0, .8, 0], ['lang', 0, .7, 1], ['oben', 1, .5, 2], ['lang', 1.7, .3, 2], ['oben', 1, .5, 2], ['lang', 1.7, .3, 2]],
  zeig: [[0, 'handL', 'Kante fest greifen'], [1, 'huefte', 'Gerade wie ein Brett'], [1, 'ferseL', 'Fersen am Boden'], [2, 'brust', 'Brust zur Kante']],
  falsch: { text: 'Die Hüfte hängt durch.', h: { oben: { b: 146, r: 156, bein: [6, 1, 354, 1] } }, zeig: [[2, 'huefte', 'Hüfte hängt durch'], [2, 'bauch', 'Bauch und Po fest machen']] }
};
B.rudknie = {
  ger: zugTisch, sicht: [113, 6], mu: B.rudern.mu, weit: 2,
  h: {
    lang: { b: 200, r: 200, k: 164, a: [78, 6, 78, 6], bein: [20, 3, 270, 1], hand: zugKante, fuss: steht(.13, .69, 8), anker: 'F', s: [0, 8], passe: [['alles', 'arm', .995]] },
    oben: { von: 'lang', b: 180, r: 180, k: 168, a: [290, 40, 86, 0], bein: [0, 3, 272, 1], s: [-8, -14], passe: [['alles', 'schulter', .54]] }
  },
  ab: B.rudern.ab,
  zeig: [[0, 'handL', 'Kante fest greifen'], [1, 'knieL', 'Knie gebeugt, Füße flach'], [1, 'huefte', 'Hüfte oben lassen'], [2, 'brust', 'Brust zur Kante']],
  falsch: { text: 'Die Hüfte hängt durch.', h: { lang: { b: 188, r: 190, k: 160, bein: [36, 3, 264, 1] }, oben: { b: 156, r: 166, bein: [38, 3, 264, 1] } }, zeig: [[1, 'huefte', 'Hüfte hängt durch'], [2, 'huefte', 'Po fest machen']] }
};
