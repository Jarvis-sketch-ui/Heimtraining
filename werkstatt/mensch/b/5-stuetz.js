// Stütz, L-Sit, Planche, Handstand-Liegestütze und die leichteren Muscle-ups
const GRIFF = [['griffe', { y: .16, x: .25, l: .12 }]], gf = m => ba(.25, .16, 0, Object.assign({ e: [.3, 0, -1] }, m));
const oben = (b, r, k, bein, m) => Object.assign({ b, r, k, a: [270, 6, 270, 5], bein, hand: gf(), s: [-10, 4], anker: 'H', passe: [['oberarme', 'arm', .997, 40], ['arme', 'lot', 0, 40]] }, m);
const SITZ = { b: 96, r: 94, k: 90, a: [250, 14, 290, 2], bein: [359, 2, 357, 2], hand: gf(), fuss: 'h', s: [4, 0], anker: 'B', ort: [0, .115, -.05] };
const HOCKSITZ = Object.assign({}, SITZ, { bein: [48, 4, 298, 2], fuss: steht(.11, .52, 4) });
B.stuetz = {
  ger: GRIFF, sicht: [58, 8], mu: [['trizeps', 1], ['schulter', .5], ['bauch', .5]],
  h: { sitz: HOCKSITZ, hoch: oben(92, 88, 88, [30, 4, 290, 2], { fuss: steht(.11, .52, 4), passe: [['oberarme', 'arm', .997, 40]] }) },
  ab: [['sitz', 0, .9, 0], ['sitz', 0, .5, 1], ['hoch', 1, 1.2, 1], ['hoch', 0, 2, 2], ['sitz', 1.1, .5, 2]],
  zeig: [[0, 'handL', 'Fest greifen'], [1, 'ellbogenL', 'Arme strecken'], [1, 'schulterL', 'Schultern nach unten'], [2, 'fussL', 'Füße dürfen helfen']],
  falsch: { text: 'Die Schultern sinken zu den Ohren.', h: { hoch: { s: [26, 6], k: 78 } }, zeig: [[1, 'schulterL', 'Schultern nach unten'], [2, 'schulterL', 'Lang machen']] }
};
B.lsf = {
  ger: GRIFF, sicht: [62, 8], mu: [['bauch', 1], ['trizeps', 1], ['quad', .5]], lehnt: 1,
  h: { sitz: SITZ, hoch: oben(96, 90, 88, [350, 2, 350, 2], { fuss: 'h', passe: [['oberarme', 'arm', .997, 40]] }) },
  ab: [['sitz', 0, 1, 0], ['hoch', 1, 1.2, 1], ['hoch', 0, 2, 2], ['sitz', 1.1, .5, 2]],
  zeig: [[0, 'knieL', 'Beine lang nach vorn'], [1, 'po', 'Po hochdrücken'], [1, 'ferseL', 'Nur die Fersen liegen'], [2, 'schulterL', 'Schultern unten']],
  falsch: { text: 'Die Arme beugen sich.', h: { hoch: { a: [222, 16, 300, 0], passe: 0, bein: [354, 2, 354, 2] } }, zeig: [[1, 'ellbogenL', 'Arme strecken'], [2, 'ellbogenL', 'Arme strecken']] }
};
const TUCK = [38, 3, 296, 2];
B.lst = {
  ger: GRIFF, sicht: [62, 6], mu: [['bauch', 1], ['trizeps', 1], ['quad', .5]],
  h: { sitz: HOCKSITZ, hoch: B.stuetz.h.hoch, frei: oben(98, 84, 86, [44, 3, 292, 2], { fuss: 'p' }) },
  ab: [['sitz', 0, .7, 0], ['hoch', .9, .3, 0], ['frei', .9, 1.2, 0], ['frei', 0, 1.2, 1], ['frei', 0, 1.4, 2], ['hoch', .8, .2, 2], ['sitz', .9, .4, 2]],
  zeig: [[0, 'knieL', 'Knie zur Brust'], [1, 'fussL', 'Füße weg vom Boden'], [1, 'schulterL', 'Schultern nach unten'], [2, 'brust', 'Ruhig weiteratmen']],
  falsch: { text: 'Die Schultern sinken ein, die Füße hängen.', h: { frei: { s: [26, 6], bein: [40, 3, 310, 2], k: 76 } }, zeig: [[1, 'schulterL', 'Schultern nach unten'], [2, 'knieL', 'Knie höher']] }
};
B.lse = {
  ger: GRIFF, sicht: [62, 6], mu: [['bauch', 1], ['trizeps', 1], ['quad', 1]],
  h: { sitz: HOCKSITZ, hoch: B.stuetz.h.hoch, frei: B.lst.h.frei, links: oben(98, 86, 87, [44, 3, 292, 2], { beinL: [2, 2, 2, 2], fuss: 'p' }), rechts: oben(98, 86, 87, [44, 3, 292, 2], { beinR: [2, 2, 2, 2], fuss: 'p' }) },
  ab: [['sitz', 0, .5, 0], ['hoch', .9, .1, 0], ['frei', .8, .7, 0], ['links', .9, 1.8, 1], ['frei', .7, .1, 2], ['rechts', .8, 1.8, 2], ['frei', .7, 0, 2], ['hoch', .7, .1, 2], ['sitz', .9, .4, 2]],
  zeig: [[0, 'knieL', 'Angehockt starten'], [1, 'knieL', 'Ein Bein ganz strecken'], [2, 'knieR', 'Nach der Hälfte wechseln']],
  falsch: { text: 'Das gestreckte Knie beugt sich.', h: { links: { beinL: [18, 3, 326, 3] }, rechts: { beinR: [18, 3, 326, 3] } }, zeig: [[1, 'knieL', 'Knie ganz strecken'], [2, 'knieR', 'Knie ganz strecken']] }
};
B.ls = {
  ger: GRIFF, sicht: [62, 6], mu: [['bauch', 1], ['trizeps', 1], ['quad', 1]], lehnt: 1,
  h: { sitz: SITZ, frei: B.lst.h.frei, auf: oben(96, 90, 88, [352, 2, 352, 2], { fuss: 'l' }), lang: oben(98, 90, 88, [2, 2, 2, 2], { fuss: 'p' }) },
  ab: [['sitz', 0, .8, 0], ['auf', .8, .3, 0], ['lang', .8, 1.6, 1], ['lang', 0, 1.8, 2], ['auf', .8, 0, 2], ['sitz', .8, .5, 2]],
  zeig: [[0, 'schulterL', 'Schultern tief'], [1, 'knieL', 'Beine lang und waagerecht'], [2, 'zehenL', 'Zehen strecken'], [2, 'huefte', 'Hüfte leicht nach vorn']],
  falsch: { text: 'Die Beine sinken, der Rücken wird rund.', h: { lang: { b: 112, r: 66, k: 62, s: [10, 10], bein: [349, 3, 345, 3] } }, zeig: [[1, 'fussL', 'Beine höher'], [2, 'ruecken', 'Brust stolz']] }
};

// ---------- Planche: Schultern vor den Händen, Schwerpunkt genau darüber ----------
const PH = bo(.28, 0, { d: 28, e: [.5, 0, -1] });
B.lean = {
  ger: [], sicht: [72, 8], mu: [['schulter', 1], ['brust', .5], ['bauch', .5]], matte: [0, -.62, .42, 1.05],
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
  ger: [], eng: .55, sicht: [74, 6], mu: [['schulter', 1], ['bauch', 1], ['brust', .5]],
  h: Object.assign({ lehn: PLEHN, klein: PT }, P0),
  ab: [['hock', 0, .9, 0], ['lehn', 1.2, .5, 1], ['klein', .8, .9, 1], ['klein', 0, 2.2, 2], ['lehn', .8, .1, 2], ['hock', 1, .4, 2]],
  zeig: [[0, 'handL', 'Arme gestreckt'], [1, 'schulterL', 'Vorlehnen'], [1, 'knieL', 'Knie zur Brust'], [2, 'po', 'Hüfte auf Schulterhöhe']],
  falsch: { text: 'Die Hüfte ist zu tief.', h: { klein: { b: 34, r: 20, k: 28, bein: [8, 1, 214, 0] } }, zeig: [[1, 'po', 'Hüfte höher'], [2, 'po', 'Hüfte auf Schulterhöhe']] }
};
B.pla = {
  ger: [], eng: .55, sicht: [74, 6], mu: [['schulter', 1], ['bauch', 1], ['brust', .5]],
  h: Object.assign({ lehn: PLEHN, klein: PT, offen: pl(4, 0, 10, 243, [284, 2, 180, 1]) }, P0),
  ab: pa([['offen', 1, 1.2, 1], ['offen', 0, 2, 2]], .5),
  zeig: [[0, 'knieL', 'Knie weg von der Brust'], [1, 'unten', 'Unterer Rücken gerade'], [2, 'schulterL', 'Weiter vorlehnen'], [2, 'ellbogenL', 'Arme gestreckt']],
  falsch: { text: 'Die Hüfte sinkt, der Rücken bleibt rund.', h: { offen: { b: 32, r: 9, k: 21, bein: [314, 2, 172, 1] } }, zeig: [[1, 'po', 'Hüfte höher'], [2, 'schulterL', 'Schultern weiter vor']] }
};
B.ple = {
  ger: [], eng: .55, sicht: [58, 14], mu: [['schulter', 1], ['brust', 1], ['bauch', 1]],
  h: Object.assign({ lehn: PLEHN, klein: PT, mittel: PM, weit: pl(0, 0, 10, 238, [181, 38, 181, 38]) }, P0),
  ab: pa([['mittel', .7, 0, 0], ['weit', .7, 1, 0], ['weit', 0, 1, 1], ['weit', 0, 1.4, 2], ['mittel', .7, 0, 2]]),
  zeig: [[0, 'fussL', 'Beine weit grätschen'], [1, 'huefte', 'Hüfte auf Schulterhöhe'], [2, 'po', 'Po und Bauch fest']],
  falsch: { text: 'Hohlkreuz.', h: { weit: { b: -14, r: 16, k: 28, bein: [172, 38, 162, 38] } }, zeig: [[1, 'unten', 'Kein Hohlkreuz'], [2, 'bauch', 'Bauch fest machen']], sicht: [80, 6] }
};
B.pl = {
  ger: [], eng: .55, sicht: [76, 6], mu: [['schulter', 1], ['brust', 1], ['bauch', 1]],
  h: Object.assign({ lehn: PLEHN, klein: PT, mittel: PM, lang: pl(1, 1, 10, 232, [180, 1, 180, 1]) }, P0),
  ab: pa([['mittel', .7, 0, 0], ['lang', .7, 1, 0], ['lang', 0, 1, 1], ['lang', 0, 1.2, 2], ['mittel', .7, 0, 2]]),
  zeig: [[0, 'huefte', 'Waagerecht, Beine zusammen'], [1, 'schulterL', 'Schultern weit vor die Hände'], [1, 'ellbogenL', 'Arme gestreckt'], [2, 'po', 'Kurz und sauber']],
  falsch: { text: 'Die Hüfte knickt ein.', h: { lang: { b: 20, r: 9, k: 16, bein: [193, 1, 189, 1] } }, zeig: [[0, 'huefte', 'Bauch und Po fest'], [1, 'huefte', 'Gerade wie ein Brett']] }
};
const PU = pl(1, 1, 12, 168, [180, 1, 180, 1], { a: [168, 12, 290, 2], s: [-6, 2], passe: [['oberarme', 'schulter', .22, 40], ['unterarme', 'lot', 0, 40]] });
B.plr = {
  ger: [], eng: .55, sicht: [76, 6], mu: [['brust', 1], ['schulter', 1], ['trizeps', 1]],
  h: Object.assign({ lehn: PLEHN, klein: PT, mittel: PM, lang: B.pl.h.lang, unten: PU }, P0),
  ab: pa([['mittel', .7, 0, 0], ['lang', .7, .7, 0], ['lang', 0, .3, 1], ['unten', 1.5, .3, 1], ['lang', 1.2, .5, 2], ['mittel', .7, 0, 2]]),
  zeig: [[0, 'handL', 'Hände auf Höhe der Rippen'], [1, 'schulterL', 'Schultern bleiben vorn'], [2, 'ellbogenL', 'Hochdrücken, nicht zurück']],
  falsch: { text: 'Die Hüfte sinkt beim Hochdrücken.', h: { lang: { b: 20, r: 9, k: 16, bein: [193, 1, 189, 1] } }, zeig: [[2, 'schulterL', 'Schultern vor den Händen'], [2, 'huefte', 'Hüfte bleibt oben']] }
};

// ---------- Handstand-Liegestütze mit dem Rücken zur Wand, Kopf tippt das Kissen an ----------
const HK = [WAND_R, ['kissen', { z: .25, y: .07 }]], HO = Object.assign({}, LEHNT, { hand: bo(.23, 0, { e: [.6, 0, 1] }) });
const HU = { von: 'oben', b: 262, r: 256, k: 286, a: [322, 34, 262, -4], bein: [81, 1, 81, 1], s: [0, 0], passe: [['oberarme', 'schulter', .33, 60]] };
const HM = { von: 'oben', b: 263, r: 261, k: 293, a: [296, 20, 266, -2], passe: [['oberarme', 'schulter', .47, 60]] };
B.hp = {
  ger: HK, sicht: [62, 6], mu: [['schulter', 1], ['trizeps', 1]], lehnt: 1,
  h: rueck({ oben: HO, mitte: HM, unten: HU }),
  ab: [['oben', 0, 1.2, 0], ['mitte', .9, 0, 1], ['unten', .9, .25, 1], ['mitte', .7, 0, 2], ['oben', .7, .6, 2], ['mitte', .9, 0, 1], ['unten', .9, .25, 1], ['mitte', .7, 0, 2], ['oben', .7, .4, 2]],
  zeig: [[0, 'handR', 'Hände schulterbreit'], [1, 'ellbogenR', 'Ellbogen schräg nach hinten'], [2, 'kopf', 'Kopf tippt nur an'], [2, 'ellbogenR', 'Ganz hochdrücken']],
  falsch: { text: 'Hohlkreuz.', h: rueck({ oben: Object.assign({}, HO, { b: 248, r: 283, k: 316, bein: [84, 1, 76, 1] }) }), zeig: [[0, 'huefte', 'Rippen rein, Po fest'], [2, 'bauch', 'Bauch fest machen']] }
};
B.hpn = {
  ger: HK, sicht: [62, 6], mu: [['schulter', 1], ['trizeps', 1]], lehnt: 1, tempo: 7, ruck: 2.6,
  h: rueck(Object.assign({}, SCHWUNG, { oben: HO, mitte: HM, unten: HU })),
  ab: [['ansatz', 0, .7, 0], ...hoch(0, 1), ['mitte', 2, 0, 1], ['unten', 2, .5, 1], ['mitte', .8, 0, 2], ['oben', .8, .3, 2], ...herab(2, .5)],
  zeig: [[0, 'handR', 'Kissen unter den Kopf'], [1, 'ellbogenR', '4 Sekunden ablassen'], [1, 'kopf', 'Nur leicht berühren'], [2, 'fussR', 'Füße abstellen']],
  falsch: { text: 'Du lässt dich auf den Kopf fallen.', ab: [['ansatz', 0, .5, 0], ...hoch(0, .6), ['unten', .45, 1.2, 1], ['mitte', .8, 0, 2], ['oben', .8, .2, 2], ...herab(2, .4)], zeig: [[1, 'kopf', 'Langsam, nicht fallen lassen']] }
};

// ---------- Muscle-ups an einer tiefen Stange: abspringen hilft ----------
const TY = 1.8, TZ = zugUp(TY), tg = (i, a, e) => zugSt(.28 + i * .0004, a, TY, { e });
const TIEFSTEH = { b: 84, r: 88, k: 92, a: [58, 10, 78, 4], bein: [300, 5, 246, 3], hand: tg(0, 84, [.6, -.8, .3]), fuss: steht(.12, -.10, 8), anker: 'F', s: [4, 2] };
const TKNIE = Object.assign({}, TIEFSTEH, { b: 74, r: 80, k: 96, a: [68, 10, 84, 4], bein: [318, 6, 242, 4], passe: 0 });
const TH = Object.assign({}, TZ, { steh: TIEFSTEH, knie: TKNIE, zug: Object.assign({}, TZ.zug, { bein: [312, 2, 222, 2] }) });
B.mus = {
  ger: [['stange', { y: TY }]], sicht: [70, 5], mu: [['lat', 1], ['trizeps', .9], ['brust', .7]], tempo: 7, ruck: 5, weit: 2.2,
  h: TH,
  ab: [['steh', 0, 1, 0], ['knie', .6, .1, 0], ['zug', .3, 0, 1], ['brust', .2, 0, 1], ['bauch', .16, 0, 1], ['drueber', .24, 0, 1], ['dip', .16, .06, 1], ['stuetz', .7, .9, 2], ['dip', 1.1, 0, 2], ['drueber', .45, 0, 2], ['bauch', .6, 0, 2], ['brust', .5, 0, 2], ['zug', .5, 0, 2], ['knie', .45, .1, 2], ['steh', .7, .5, 2]],
  zeig: [[0, 'handL', 'Stange auf Kopfhöhe'], [1, 'knieL', 'Kräftig abspringen'], [1, 'handL', 'Stange zum Bauch'], [2, 'ellbogenL', 'In den Stütz drücken']],
  falsch: { text: 'Ein Ellbogen kommt vor dem anderen hoch.', h: { bauch: { aR: [205, 34, 20, -8], aL: [262, 30, 50, -8], sn: 12 }, drueber: { aR: [176, 22, 326, -6], aL: [236, 30, 30, -6], sn: 14 } }, zeig: [[1, 'ellbogenL', 'Beide Ellbogen zusammen']], sicht: [165, 6] }
};
B.mun = {
  ger: [['stange', { y: TY }]], sicht: [70, 5], mu: [['lat', 1], ['trizeps', 1], ['brust', .5]], tempo: 7, ruck: 5, weit: 2.2,
  h: Object.assign({ haeng: Object.assign({}, TZ.hang, { b: 96, r: 92, bein: [318, 3, 208, 2] }) }, TH),
  ab: [['stuetz', 0, 1.2, 0], ['dip', 1.8, .1, 1], ['drueber', .9, 0, 1], ['bauch', 1.2, 0, 1], ['brust', 1, 0, 1], ['zug', 1, 0, 2], ['haeng', 1.2, .6, 2], ['knie', .7, .3, 0], ['zug', .3, 0, 0], ['brust', .2, 0, 0], ['bauch', .16, 0, 0], ['drueber', .24, 0, 0], ['dip', .16, .06, 0], ['stuetz', .7, .6, 0]],
  zeig: [[0, 'handL', 'Oben im Stütz starten'], [1, 'ellbogenL', 'Langsam in den Dip'], [1, 'brust', 'Stange nah am Körper'], [2, 'ellbogenL', 'Bis die Arme lang sind']],
  falsch: { text: 'Du fällst beim Übergang durch.', ab: [['stuetz', 0, 1, 0], ['dip', .8, 0, 1], ['drueber', .3, 0, 1], ['bauch', .16, 0, 1], ['brust', .16, 0, 1], ['zug', .16, 0, 2], ['haeng', .3, 1.2, 2], ['knie', .7, .3, 0], ['zug', .3, 0, 0], ['brust', .2, 0, 0], ['bauch', .16, 0, 0], ['drueber', .24, 0, 0], ['dip', .16, .06, 0], ['stuetz', .7, .6, 0]], zeig: [[1, 'brust', 'Langsam über die Stange'], [2, 'handL', 'Nicht durchfallen']] }
};
// Standbild in Listen: hier die Haltung oben (Schritt 3), sonst sähen die Varianten gleich aus
for (const k of ['klimm', 'unterg', 'klimmeng', 'untereng', 'klimmbreit', 'klimml', 'rudern', 'rudknie', 'neg', 'fuss', 'mu', 'mus', 'mun']) B[k].bild = 2;
