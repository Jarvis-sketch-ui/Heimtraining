/* Mantaro: wie die Person die Übungen vormacht. Erzeugt aus werkstatt/mensch/b/, nicht von Hand ändern. */
window.BEWEGUNG = (() => {
const B = {};
const st = (x, a, m) => Object.assign({ typ: 'stange', p: [x, 2.45, 0], a }, m), bo = (x, z, m) => Object.assign({ typ: 'boden', p: [x, 0, z] }, m), ba = (x, y, z, m) => Object.assign({ typ: 'barren', p: [x, y, z], a: 0 }, m);
const steht = (x, z, d, m) => Object.assign({ typ: 'flach', p: [x, 0, z], d }, m), ballen = (x, z, a, m) => Object.assign({ typ: 'ballen', p: [x, 0, z], a }, m);
B.klimm = {
  ger: [['stange', { y: 2.45 }]], sicht: [142, 4], mu: [['lat', 1], ['bizeps', .8], ['trapez', .5]],
  h: {
    hang: { b: 90, r: 90, k: 84, a: [90, 14, 90, 6], bein: [266, 3, 258, 3], hand: st(.29, 90), s: [6, 0], passe: [['alles', 'lot', 0]] },
    schulter: { von: 'hang', a: [92, 17, 90, 4], r: 92, k: 82, s: [-16, 0] },
    mitte: { b: 95, r: 99, k: 88, a: [20, 58, 88, -2], bein: [266, 3, 254, 3], hand: st(.29, 90), s: [-14, -4], passe: [['arme', 'lot', 0, 30]] },
    oben: { b: 98, r: 104, k: 84, a: [284, 34, 86, -12], bein: [268, 3, 252, 3], hand: st(.29, 90), s: [-10, -8], passe: [['arme', 'lot', 0, 30]] }
  },
  ab: [['hang', 0, 1.2, 0], ['schulter', .7, .35, 1], ['mitte', .6, 0, 1], ['oben', .7, .7, 2], ['mitte', 1.1, 0, 2], ['hang', 1.1, .5, 2]],
  zeig: [[0, 'handL', 'Schulterbreit greifen'], [1, 'schulterL', 'Erst Schultern runter'], [1, 'ellbogenR', 'Ellbogen zu den Rippen'], [2, 'kinn', 'Kinn über die Stange']],
  falsch: { text: 'Du schwingst mit den Beinen.', h: { mitte: { bein: [310, 3, 270, 3], b: 112, r: 104 }, oben: { bein: [330, 3, 290, 3], b: 118, r: 108, a: [310, 40, 80, -8] }, hang: { bein: [240, 3, 230, 3], b: 82, r: 86 } }, zeig: [[1, 'knieL', 'Kein Schwung'], [2, 'fussL', 'Beine still halten']] }
};
B.lieg = {
  ger: [], sicht: [62, 12], mu: [['brust', 1], ['trizeps', .8], ['schulter', .5]], matte: [0, -.62, .42, 1.05],
  h: {
    oben: { b: 19, r: 19, k: 14, a: [274, 6, 270, 4], bein: [199, 3, 199, 3], hand: bo(.27, 0), fuss: ballen(.09, -1.335, -78), anker: 'F', s: [0, 10], passe: [['alles', 'arm', .997]] },
    unten: { von: 'oben', k: 2, a: [170, 50, 268, 4], s: [-4, -8], passe: [['alles', 'schulter', .17]] }
  },
  ab: [['oben', 0, 1.1, 0], ['unten', 1.5, .3, 1], ['oben', 1.0, .5, 2], ['unten', 1.5, .3, 1], ['oben', 1.0, .4, 2]],
  zeig: [[0, 'handL', 'Etwas breiter als die Schultern'], [0, 'huefte', 'Gerade wie ein Brett'], [1, 'ellbogenL', 'Ellbogen schräg nach hinten'], [2, 'ruecken', 'Schulterblätter auseinander']],
  falsch: { text: 'Die Hüfte hängt durch.', h: { oben: { b: 34, r: 8, bein: [203, 3, 192, 3] }, unten: { b: 26, r: -4, bein: [196, 3, 178, 3] } }, zeig: [[0, 'huefte', 'Hüfte hängt durch'], [1, 'huefte', 'Bauch und Po fest machen']] }
};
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
return B;
})();
