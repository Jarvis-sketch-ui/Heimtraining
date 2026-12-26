// Drücken: Liegestütze, Dips, Stütz, L-Sit
// Hand flach oder Zehen auf einer Fläche in Höhe y
const handAuf = (x, y, z, m) => bo(x, z, Object.assign({ p: [x, y, z] }, m)), zehenAuf = (x, y, z, a, m) => ballen(x, z, a, Object.assign({ p: [x, y, z] }, m));
// Ein Liegestütz: gerade wie ein Brett, dreht sich um die Zehen, unten sind die Schultern auf Höhe tief. Die Mitte sorgt dafür, dass die Beine auch unterwegs gerade bleiben
const brett = (oben, tief, m = {}) => ({
  oben: Object.assign({ b: 19, r: 19, k: 14, a: [274, 6, 270, 4], bein: [199, 3, 199, 3], anker: 'F', s: [0, 10], passe: [['alles', 'arm', .997]] }, oben),
  mitte: Object.assign({ von: 'oben', s: [-2, 0], passe: [['alles', 'schulter', (tief + (m.hoch || .54)) / 2]] }, m.mitte),
  unten: Object.assign({ von: 'oben', k: 14, s: [-4, -8], passe: [['alles', 'schulter', tief]] }, m.unten)
});
const einmal = (runter, hoch, warte) => [['mitte', runter / 2, 0, 1], ['unten', runter / 2, .3, 1], ['mitte', hoch / 2, 0, 2], ['oben', hoch / 2, warte, 2]];
const zweimal = (runter, hoch) => [['oben', 0, 1.1, 0], ...einmal(runter, hoch, .5), ...einmal(runter, hoch, .4)];
const knieAb = { e: [0, -1, .3] }; // Knie zeigen im Stütz zum Boden
B.lieg = {
  ger: [], sicht: [62, 12], mu: [['brust', 1], ['trizeps', .8], ['schulter', .5]], matte: [0, -.62, .42, 1.05],
  h: brett({ hand: bo(.27, 0, { e: [.77, .15, -.63] }), fuss: ballen(.09, -1.335, -78, knieAb) }, .185),
  ab: zweimal(1.5, 1.0),
  zeig: [[0, 'handL', 'Etwas breiter als die Schultern'], [0, 'huefte', 'Gerade wie ein Brett'], [1, 'ellbogenL', 'Ellbogen schräg nach hinten'], [2, 'ruecken', 'Schulterblätter auseinander']],
  falsch: { text: 'Die Hüfte hängt durch.', h: { oben: { b: 38, r: 16, bein: [194, 3, 186, 3] }, unten: { passe: [['alles', 'schulter', .24]] } }, zeig: [[0, 'huefte', 'Hüfte hängt durch'], [1, 'huefte', 'Bauch und Po fest machen']] }
};
B.lhoch = {
  ger: [['kiste', { y: .42, z: .16, t: .45, b: 1.0 }]], sicht: [66, 10], mu: [['brust', 1], ['trizeps', .8], ['schulter', .5]],
  h: brett({ b: 38, r: 38, k: 32, bein: [218, 3, 218, 3], hand: handAuf(.27, .42, 0, { e: [.7, .1, -.7] }), fuss: ballen(.09, -1.28, -64, knieAb) }, .62, { hoch: .98, unten: { k: 30 } }),
  ab: [['oben', 0, 1.2, 0], ['oben', .3, .9, 1], ['mitte', .9, 0, 1], ['unten', .9, .4, 2], ['mitte', .6, 0, 2], ['oben', .6, .5, 2], ['mitte', .8, 0, 2], ['unten', .8, .4, 2], ['mitte', .6, 0, 2], ['oben', .6, .4, 2]],
  zeig: [[0, 'handL', 'Feste Kante, breiter Griff'], [1, 'huefte', 'Gerade wie ein Brett'], [1, 'ellbogenL', 'Ellbogen schräg nach hinten'], [2, 'brust', 'Brust bis zur Kante']],
  falsch: { text: 'Die Hüfte hängt durch.', h: { oben: { b: 58, r: 38, bein: [213, 3, 204, 3] } }, zeig: [[1, 'huefte', 'Hüfte hängt durch'], [2, 'huefte', 'Bauch und Po fest machen']], sicht: [84, 8] }
};
B.leng = {
  ger: [], sicht: [48, 16], mu: [['trizeps', 1], ['brust', .7], ['schulter', .5]], matte: [0, -.62, .42, 1.05],
  h: brett({ hand: bo(.10, 0, { d: 0, e: [.2, .2, -1] }), fuss: ballen(.09, -1.28, -78, knieAb) }, .20),
  ab: zweimal(1.6, 1.0),
  zeig: [[0, 'handL', 'Daumen nah beieinander'], [1, 'ellbogenL', 'Ellbogen eng am Körper'], [2, 'huefte', 'Körper bleibt gerade']],
  falsch: { text: 'Die Ellbogen gehen nach außen.', h: { oben: { hand: bo(.10, 0, { d: 0, e: [1, 0, .1] }) } }, zeig: [[1, 'ellbogenL', 'Ellbogen an die Rippen']] }
};
B.breit = {
  ger: [], sicht: [40, 18], mu: [['brust', 1], ['schulter', .6], ['trizeps', .5]], matte: [0, -.62, .56, 1.05],
  h: brett({ hand: bo(.42, 0, { d: 22, e: [1, .5, -.45] }), fuss: ballen(.09, -1.335, -78, knieAb) }, .185, { hoch: .51 }),
  ab: zweimal(1.6, 1.0),
  zeig: [[0, 'handL', 'Hände weit auseinander'], [1, 'brust', 'Brust fast bis zum Boden'], [2, 'huefte', 'Körper bleibt gerade']],
  falsch: { text: 'Du gehst nur halb runter.', h: { mitte: { passe: [['alles', 'schulter', .44]] }, unten: { passe: [['alles', 'schulter', .36]] } }, zeig: [[1, 'brust', 'Brust viel tiefer']] }
};
B.diamant = {
  ger: [], sicht: [30, 26], mu: [['trizeps', 1], ['brust', .8], ['schulter', .5]], matte: [0, -.62, .42, 1.05],
  h: brett({ hand: bo(.09, 0, { d: -36, e: [.6, .2, -.8] }), fuss: ballen(.09, -1.27, -78, knieAb) }, .20),
  ab: zweimal(1.6, 1.0),
  zeig: [[0, 'fingerL', 'Finger bilden eine Raute'], [1, 'brust', 'Brust zu den Händen'], [2, 'huefte', 'Körper bleibt gerade']],
  falsch: { text: 'Der Po geht nach oben.', h: { oben: { b: -8, r: 30, bein: [214, 3, 214, 3] }, unten: { k: 20 } }, zeig: [[0, 'po', 'Po steht zu hoch'], [1, 'po', 'Gerade bleiben']], sicht: [66, 12] }
};
B.wandli = {
  ger: [['wand', { z: 0 }]], sicht: [112, 6], mu: [['brust', 1], ['trizeps', .7], ['schulter', .5]], lehnt: 1,
  h: {
    oben: { b: 82, r: 82, k: 82, a: [4, 8, 0, 4], bein: [262, 3, 262, 3], hand: handAuf(.26, 1.27, 0, { a: 90, e: [.6, -.8, -.2] }), fuss: steht(.12, -.80, 8), anker: 'F', s: [0, 10], passe: [['alles', 'arm', .997]] },
    unten: { von: 'oben', b: 68, r: 68, k: 80, bein: [248, 3, 248, 3], s: [-4, -6], passe: 0 }
  },
  ab: [['oben', 0, 1.1, 0], ['unten', 1.6, .3, 1], ['oben', 1.3, .5, 2], ['unten', 1.6, .3, 1], ['oben', 1.3, .4, 2]],
  zeig: [[0, 'handL', 'Hände auf Brusthöhe'], [1, 'huefte', 'Gerade wie ein Brett'], [1, 'brust', 'Brust zur Wand'], [2, 'ellbogenL', 'Arme ganz strecken']],
  falsch: { text: 'Die Hüfte fällt zur Wand.', h: { oben: { b: 104, r: 84, bein: [257, 3, 247, 3], passe: [['alles', 'arm', .99]] }, unten: { b: 92, r: 68, k: 82, bein: [246, 3, 237, 3] } }, zeig: [[0, 'huefte', 'Hüfte hängt durch'], [1, 'huefte', 'Bauch und Po fest machen']], sicht: [95, 4] }
};
B.knieli = {
  ger: [], sicht: [64, 12], mu: [['brust', 1], ['trizeps', .8], ['schulter', .5]], matte: [0, -.58, .42, .98],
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
  ger: [['stuhl', { y: .45, z: -1.45, r: -1 }]], sicht: [66, 10], mu: [['brust', 1], ['schulter', .8], ['trizeps', .8]],
  h: brett({ b: 1, r: 1, k: 2, bein: [181, 3, 181, 3], hand: bo(.27, 0, { e: [.77, .15, -.63] }), fuss: zehenAuf(.09, .45, -1.32, -84, knieAb) }, .20, { hoch: .56, unten: { k: 14 } }),
  ab: zweimal(1.6, 1.1),
  zeig: [[0, 'fussL', 'Zehen auf den Stuhl'], [0, 'huefte', 'Gerade wie ein Brett'], [1, 'brust', 'Brust fast bis zum Boden'], [2, 'ellbogenL', 'Arme ganz strecken']],
  falsch: { text: 'Die Hüfte hängt durch.', h: { oben: { b: 21, r: -3, bein: [173, 3, 162, 3] }, unten: { passe: [['alles', 'schulter', .26]] } }, zeig: [[0, 'huefte', 'Hüfte hängt durch'], [1, 'huefte', 'Bauch und Po fest machen']] }
};
// Pike: Hüfte bleibt hoch, der Kopf geht vor die Hände. Beine drehen um die Zehen, der Rumpf um die Hüfte
const spitz = (oben, mitte, unten, tief, hoch) => ({
  oben: Object.assign({ anker: 'F', s: [10, 0], passe: [['rumpf', 'arm', .997]] }, oben),
  mitte: Object.assign({ von: 'oben', s: [4, 0], passe: [['rumpf', 'schulter', (tief + hoch) / 2]] }, mitte),
  unten: Object.assign({ von: 'oben', s: [0, 0], passe: [['rumpf', 'schulter', tief]] }, unten)
});
B.pike = {
  ger: [], sicht: [70, 8], mu: [['schulter', 1], ['trizeps', .8]], matte: [0, -.42, .42, .85],
  h: spitz(
    { b: 316, r: 316, k: 306, a: [292, 6, 292, 4], bein: [241.5, 3, 241.5, 3], hand: bo(.25, 0, { d: 6, e: [.45, 0, -1] }), fuss: ballen(.10, -1.02, -62) },
    { b: 306, r: 306, k: 300, bein: [229, 3, 229, 3] },
    { b: 313, r: 313, k: 306, bein: [216, 3, 216, 3] }, .33, .5),
  ab: zweimal(1.7, 1.2),
  zeig: [[0, 'po', 'Hüfte hoch wie ein V'], [1, 'kopf', 'Kopf vor die Hände'], [2, 'ellbogenL', 'Ellbogen nach hinten']],
  falsch: { text: 'Die Hüfte sinkt ab. Der Kopf geht zwischen die Hände.', h: { oben: { b: 325, r: 325, k: 320, bein: [208, 3, 208, 3], fuss: ballen(.10, -1.18, -66), hand: bo(.25, .17, { d: 6, e: [.45, 0, -1] }) }, mitte: { b: 330, r: 330, k: 325, bein: [205, 3, 205, 3] }, unten: { b: 338, r: 338, k: 330, bein: [201, 3, 201, 3], passe: [['rumpf', 'schulter', .26]] } }, zeig: [[0, 'po', 'Hüfte ist zu tief'], [1, 'kopf', 'Kopf muss vor die Hände']] }
};
B.pikeh = {
  ger: [['stuhl', { y: .45, z: -1.01, r: -1 }]], sicht: [72, 8], mu: [['schulter', 1], ['trizeps', .9]],
  h: spitz(
    { b: 274, r: 274, k: 270, a: [274, 6, 274, 4], bein: [211.5, 3, 211.5, 3], hand: bo(.25, 0, { d: 6, e: [.45, 0, -1] }), fuss: zehenAuf(.10, .45, -.88, -72) },
    { b: 277, r: 277, k: 274, bein: [203.5, 3, 203.5, 3] },
    { b: 280, r: 280, k: 280, bein: [195.5, 3, 195.5, 3] }, .34, .54),
  ab: zweimal(1.8, 1.3),
  zeig: [[0, 'fussL', 'Zehen auf den Stuhl'], [0, 'po', 'Hüfte über die Hände'], [1, 'kopf', 'Kopf vor die Hände'], [2, 'ellbogenL', 'Arme ganz strecken']],
  falsch: { text: 'Die Hüfte ist zu tief, es wird ein Liegestütz.', h: { oben: { b: 345, r: 350, k: 350, bein: [186, 3, 186, 3], hand: bo(.25, .33, { d: 6, e: [.45, 0, -1] }) }, mitte: { b: 340, r: 345, k: 350, bein: [180, 3, 180, 3] }, unten: { b: 336, r: 344, k: 354, bein: [174, 3, 174, 3], passe: [['rumpf', 'schulter', .22]] } }, zeig: [[0, 'po', 'Hüfte ist zu tief'], [1, 'po', 'Hüfte über die Hände']] }
};
// Einarmig: eine Hand am Boden, die andere auf dem Rücken, Füße breit
const einarm = (b, hand, fuss, tief, m = {}) => brett(Object.assign({ b, r: b, k: b - 5, bein: [180 + b, 14.3, 180 + b, 14.3], aR: [160 + b, 26, 180 + b, -70], handL: hand, fuss }, m.oben), tief, Object.assign({}, m, { mitte: Object.assign({ sR: [0, 0] }, m.mitte), unten: Object.assign({ sR: [0, 0] }, m.unten) }));
const aufgedreht = b => ({ bd: -12, dr: -13, aR: [151 + b, 15, 229 + b, -58] }); // Fehler: die freie Schulter dreht nach oben
B.ein = {
  ger: [], sicht: [58, 14], mu: [['brust', 1], ['trizeps', 1], ['schulter', .6], ['bauch', .6]], matte: [0, -.62, .52, 1.05],
  h: einarm(19, bo(.14, 0, { d: 4, e: [.35, .2, -1] }), ballen(.33, -1.31, -78, knieAb), .20),
  ab: [['oben', 0, .7, 0], ['oben', .3, .9, 1], ['mitte', .9, 0, 1], ['unten', .9, .3, 2], ['mitte', .6, 0, 2], ['oben', .6, .6, 2], ['mitte', .9, 0, 2], ['unten', .9, .3, 2], ['mitte', .6, 0, 2], ['oben', .6, .5, 2]],
  zeig: [[0, 'handL', 'Hand unter die Schulter'], [0, 'fussR', 'Füße breit'], [1, 'ellbogenL', 'Ellbogen nah am Körper'], [1, 'bauch', 'Alles fest anspannen'], [2, 'brust', 'Tief runter, in einem Zug hoch']],
  falsch: { text: 'Die Schulter dreht weit auf.', h: { oben: aufgedreht(19) }, zeig: [[1, 'schulterR', 'Schulter dreht auf'], [2, 'schulterR', 'Schultern waagerecht halten']] }
};
B.einh = {
  ger: [['kiste', { y: .42, z: .16, t: .45, b: 1.0 }]], sicht: [62, 12], mu: [['brust', 1], ['trizeps', 1], ['schulter', .6], ['bauch', .6]],
  h: einarm(38, handAuf(.14, .42, 0, { d: 4, e: [.35, .1, -1] }), ballen(.33, -1.24, -64, knieAb), .64, { hoch: .98, unten: { k: 30 } }),
  ab: [['oben', 0, 1.1, 0], ['oben', .3, 1, 1], ['mitte', .9, 0, 2], ['unten', .9, .3, 2], ['mitte', .6, 0, 2], ['oben', .6, .6, 2], ['mitte', .9, 0, 2], ['unten', .9, .3, 2], ['mitte', .6, 0, 2], ['oben', .6, .5, 2]],
  zeig: [[0, 'handL', 'Eine Hand auf die Kante'], [0, 'fussR', 'Füße breit'], [1, 'handR', 'Andere Hand auf den Rücken'], [1, 'huefte', 'Gerade wie ein Brett'], [2, 'brust', 'Langsam runter, dann hoch']],
  falsch: { text: 'Der Körper dreht sich zur Seite auf.', h: { oben: aufgedreht(38) }, zeig: [[1, 'schulterR', 'Schulter dreht auf'], [2, 'schulterR', 'Schultern waagerecht halten']] }
};
