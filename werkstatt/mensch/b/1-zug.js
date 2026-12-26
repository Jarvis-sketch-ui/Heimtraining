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
  ger: zugStange, sicht: [40, 4], mu: [['lat', 1], ['bizeps', .9], ['unterarm', .6]], h: zugKlimm(.075, [.35, -.5, 1], { zurueck: -.05, aussen: -8 }), ab: zugAb,
  zeig: [[0, 'handL', 'Hände fast zusammen'], [1, 'schulterL', 'Erst Schultern runter'], [1, 'ellbogenL', 'Ellbogen nach vorn unten'], [2, 'kinn', 'Kinn über die Stange']],
  falsch: { text: 'Unten bleiben die Arme gebeugt.', h: zugFalschHalb(.075, [.35, -.5, 1]), zeig: [[0, 'ellbogenL', 'Arme ganz strecken'], [2, 'ellbogenL', 'Arme ganz strecken']] }
};
B.untereng = {
  ger: zugStange, sicht: [36, 4], mu: [['bizeps', 1], ['lat', .9], ['unterarm', .6]], h: zugKlimm(.075, [.3, -.5, 1], { um: 1, zurueck: -.02, aussen: -8 }), ab: zugAb,
  zeig: [[0, 'handL', 'Handflächen zum Gesicht'], [0, 'handR', 'Hände fast zusammen'], [1, 'ellbogenL', 'Ellbogen vor dem Körper'], [2, 'kinn', 'Kinn über die Stange']],
  falsch: { text: 'Unten bleiben die Arme gebeugt.', h: zugFalschHalb(.075, [.3, -.5, 1], { um: 1 }), zeig: [[0, 'ellbogenL', 'Arme ganz strecken'], [2, 'ellbogenL', 'Arme ganz strecken']] }
};
B.klimmbreit = {
  ger: zugStange, sicht: [152, 4], mu: [['lat', 1], ['trapez', .7], ['bizeps', .6]], h: zugKlimm(.46, [1, -.45, .12], { aussen: 27 }), ab: zugAb,
  zeig: [[0, 'handL', 'Weiter als die Schultern'], [1, 'schulterL', 'Erst Schultern runter'], [1, 'ellbogenR', 'Ellbogen seitlich nach unten'], [2, 'kinn', 'Kinn über die Stange']],
  falsch: { text: 'Unten bleiben die Arme gebeugt.', h: zugFalschHalb(.46, [1, -.45, .12]), zeig: [[0, 'ellbogenL', 'Arme ganz strecken'], [2, 'ellbogenL', 'Arme ganz strecken']] }
};
