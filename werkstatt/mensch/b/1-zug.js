// Ziehen an der Stange: Hängen, Klimmzüge, Muscle-up, Rudern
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
