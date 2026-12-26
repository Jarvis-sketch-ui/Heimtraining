/* Hier stehen die Bewegungen der Person, je Gruppe eine Datei. werkstatt/bauen.py fügt sie zu figur/bewegung.js zusammen.
   Aufbau, Winkel und Prüfung: werkstatt/mensch/README.md */
// Bausteine für alle Gruppen: Stange, Boden, Barren, Tischkante, Füße
const st = (x, a, m) => Object.assign({ typ: 'stange', p: [x, 2.45, 0], a }, m), bo = (x, z, m) => Object.assign({ typ: 'boden', p: [x, 0, z] }, m), ba = (x, y, z, m) => Object.assign({ typ: 'barren', p: [x, y, z], a: 0 }, m);
const steht = (x, z, d, m) => Object.assign({ typ: 'flach', p: [x, 0, z], d }, m), ballen = (x, z, a, m) => Object.assign({ typ: 'ballen', p: [x, 0, z], a }, m);
