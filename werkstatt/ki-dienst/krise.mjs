// Prüfliste für die Krisenhilfe:  node werkstatt/ki-dienst/krise.mjs
// Prüft auch, ob App (index.html) und Dienst (server/ki) dieselbe Liste benutzen.
import fs from 'node:fs';
const hier = new URL('.', import.meta.url), lies = p => fs.readFileSync(new URL(p, hier), 'utf8'), block = s => (/\/\* KRISE ANFANG \*\/[\s\S]*?\/\* KRISE ENDE \*\//.exec(s) || [''])[0];
const D = block(lies('../../server/ki/src/krise.js')), A = block(lies('../../index.html')), L = JSON.parse(lies('krise.json')); let f = 0, n = 0;
const { krise } = new Function(D + '\nreturn { krise, NOTHILFE };')();
if (!D || D !== A) { f++; console.log('FEHLER App und Dienst haben verschiedene Listen'); }
if (/\(\?<[=!]/.test(D)) { f++; console.log('FEHLER Rückblick im Muster, das kennen ältere iPhones nicht'); }
for (const art of ['not', 'ess', 'harmlos']) for (const s of L[art]) for (const [wie, t] of [['', s], ['klein ', s.toLowerCase()], ['ohne Umlaute ', s.replace(/ä/g, 'ae').replace(/ö/g, 'oe').replace(/ü/g, 'ue').replace(/ß/g, 'ss')], ['mit Punkt ', s + '...']]) { n++; const k = krise(t) || 'harmlos'; if (k !== art) { f++; console.log(`FEHLER ${wie}"${t}": ${k} statt ${art}`); } }
console.log(`${f ? 'FEHLER' : 'ok    '} Krisenhilfe: ${L.not.length + L.ess.length} Sätze in Not, ${L.harmlos.length} harmlose, ${n} Prüfungen, ${f} Fehler`); process.exit(f ? 1 : 0);
