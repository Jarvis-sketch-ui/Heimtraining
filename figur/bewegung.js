/* Mantaro: wie die Person die Übungen vormacht. Aufbau und Winkel sind oben in figur.js und in werkstatt/mensch/README.md erklärt. */
window.BEWEGUNG = (() => {
  const st = (x, a, m) => Object.assign({ typ: 'stange', p: [x, 2.45, 0], a }, m), bo = (x, z, m) => Object.assign({ typ: 'boden', p: [x, 0, z] }, m), steht = (x, z, d) => ({ typ: 'flach', p: [x, 0, z], d }), ballen = (x, z, a, m) => Object.assign({ typ: 'ballen', p: [x, 0, z], a }, m);
  const B = {};
  B.klimm = {
    ger: [['stange', { y: 2.45 }]], sicht: [142, 4], mu: [['lat', 1], ['bizeps', .8], ['trapez', .5]],
    h: {
      hang: { b: 90, r: 90, k: 84, a: [90, 14, 90, 6], bein: [266, 3, 258, 3], hand: st(.29, 90), s: [6, 0] },
      schulter: { von: 'hang', a: [92, 17, 90, 4], r: 92, k: 82, s: [-16, 0] },
      mitte: { b: 95, r: 99, k: 88, a: [20, 58, 88, -2], bein: [266, 3, 254, 3], hand: st(.29, 90), s: [-14, -4] },
      oben: { b: 98, r: 104, k: 84, a: [284, 34, 86, -12], bein: [268, 3, 252, 3], hand: st(.29, 90), s: [-10, -8] }
    },
    ab: [['hang', 0, 1.2, 0], ['schulter', .7, .35, 1], ['mitte', .6, 0, 1], ['oben', .7, .7, 2], ['mitte', 1.1, 0, 2], ['hang', 1.1, .5, 2]],
    zeig: [[0, 'handL', 'Schulterbreit greifen'], [1, 'schulterL', 'Erst Schultern runter'], [1, 'ellbogenR', 'Ellbogen zu den Rippen'], [2, 'kinn', 'Kinn über die Stange']],
    falsch: { text: 'Du schwingst mit den Beinen.', h: { mitte: { bein: [310, 3, 270, 3], b: 112, r: 104 }, oben: { bein: [330, 3, 290, 3], b: 118, r: 108, a: [310, 40, 80, -8] }, hang: { bein: [240, 3, 230, 3], b: 82, r: 86 } }, zeig: [[1, 'knieL', 'Kein Schwung'], [2, 'fussL', 'Beine still halten']] }
  };
  B.lieg = {
    ger: [], sicht: [62, 12], mu: [['brust', 1], ['trizeps', .8], ['schulter', .5]], matte: [0, -.62, .42, 1.05],
    h: {
      oben: { b: 17, r: 17, k: 12, a: [276, 12, 270, 3], bein: [197, 3, 197, 3], hand: bo(.29, 0), fuss: ballen(.09, -1.34, -78), anker: 'F', s: [0, 10] },
      unten: { von: 'oben', b: 5, r: 5, k: 4, a: [172, 48, 268, 4], bein: [185, 3, 185, 3], s: [-4, -8] }
    },
    ab: [['oben', 0, 1.1, 0], ['unten', 1.5, .3, 1], ['oben', 1.0, .5, 2], ['unten', 1.5, .3, 1], ['oben', 1.0, .4, 2]],
    zeig: [[0, 'handL', 'Etwas breiter als die Schultern'], [0, 'huefte', 'Gerade wie ein Brett'], [1, 'ellbogenL', 'Ellbogen schräg nach hinten'], [2, 'ruecken', 'Schulterblätter auseinander']],
    falsch: { text: 'Die Hüfte hängt durch.', h: { oben: { b: 34, r: 8, bein: [203, 3, 192, 3] }, unten: { b: 26, r: -4, bein: [196, 3, 178, 3] } }, zeig: [[0, 'huefte', 'Hüfte hängt durch'], [1, 'huefte', 'Bauch und Po fest machen']] }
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
  B.kr = {
    ger: [], sicht: [58, 12], mu: [['schulter', 1], ['trizeps', .6], ['bauch', .5]],
    h: {
      hock: { b: 38, r: 22, k: 20, a: [262, 16, 288, 6], bein: [352, 38, 232, 22], hand: bo(.24, 0), fussL: ballen(.17, -.40, -52, { d: 24 }), fussR: ballen(.17, -.40, -52, { d: 24 }), anker: 'H' },
      vor: { b: 14, r: -4, k: 14, a: [222, 30, 284, -4], bein: [352, 40, 214, 6], hand: bo(.24, 0), fussL: ballen(.12, -.52, -66, { d: 20 }), fussR: ballen(.12, -.52, -66, { d: 20 }), anker: 'H' },
      eins: { von: 'vor', b: 10, r: -10, a: [216, 30, 288, -4], fussL: 'p', beinL: [350, 40, 196, 2] },
      frei: { von: 'vor', b: 8, r: -13, a: [212, 31, 290, -5], fussL: 'p', fussR: 'p', bein: [350, 40, 192, 2], k: 12 }
    },
    ab: [['hock', 0, .8, 0], ['vor', 1.4, .5, 0], ['eins', .9, .5, 1], ['frei', .8, 2.4, 2]],
    zeig: [[0, 'knieL', 'Knie an die Oberarme'], [1, 'fussL', 'Erst einen Fuß lösen'], [2, 'fingerL', 'Mit den Fingern bremsen'], [2, 'blick', 'Blick vor die Hände']],
    falsch: { text: 'Du springst hinein, statt dich vorzulehnen.', h: { frei: { b: 40, r: 26, a: [250, 26, 280, -2], pos: [0, .72, -.42] } }, zeig: [[2, 'schulterL', 'Schultern weiter nach vorn']] }
  };
  return B;
})();
