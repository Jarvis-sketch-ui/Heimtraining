// Drücken: Liegestütze, Dips, Stütz, L-Sit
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
