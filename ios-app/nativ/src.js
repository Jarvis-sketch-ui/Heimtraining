// Brücke zwischen der Web-App und dem iPhone. Wird vor dem Hauptprogramm geladen und legt window.HTNativ an.
// Vorbild ist android-app/nativ/src.js: gleiche Namen, gleiche Antworten. Neu sind symbol, leiste und apple.
import { registerPlugin, SystemBars } from '@capacitor/core';
import { App } from '@capacitor/app';
import { Filesystem, Directory } from '@capacitor/filesystem';
import { Haptics } from '@capacitor/haptics';
import { Share } from '@capacitor/share';
import { LocalNotifications as LN } from '@capacitor/local-notifications';

const Lauf = registerPlugin('Lauf'), Gesundheit = registerPlugin('Gesundheit'), Geraet = registerPlugin('Geraet'), Abo = registerPlugin('Abo'); // kommen aus ios-app/teile
const Zeichen = registerPlugin('Symbol'), Leiste = registerPlugin('Leiste'), Start = registerPlugin('Start'), Anmelden = registerPlugin('Anmelden'), Karte = registerPlugin('Karte'); // aus ios/App/App. Symbol heißt hier Zeichen, weil JavaScript selbst schon ein Symbol kennt
const still = p => Promise.resolve(p).catch(() => {});
let app = null; const offen = []; // Wünsche, die ankommen, bevor die App bereit ist
const wunsch = w => { if (!w) return; if (app) app.wunsch(w); else offen.push(w); };

/* ---------- Was die Webansicht am iPhone nicht oder nicht sicher kann, reichen wir nach ---------- */
// Bildschirm anlassen. Wie im Browser gilt es nur, solange die App vorn ist.
const sperren = new Set(), wach = () => still(Geraet.wach({ an: sperren.size > 0 }));
class Sperre extends EventTarget { constructor() { super(); this.released = false; sperren.add(this); wach(); } async release() { if (this.released) return; this.released = true; sperren.delete(this); wach(); this.dispatchEvent(new Event('release')); } }
Object.defineProperty(navigator, 'wakeLock', { configurable: true, value: { request: async () => new Sperre() } });
document.addEventListener('visibilitychange', () => { if (document.hidden) for (const s of [...sperren]) s.release(); });

// Vibrieren: kurze Töne als leichter Tipp, längere als Brummen. Muster wie im Browser: an, aus, an
const brummen = d => still(d <= 40 ? Haptics.impact({ style: 'LIGHT' }) : d <= 60 ? Haptics.impact({ style: 'MEDIUM' }) : Haptics.vibrate({ duration: d }));
Object.defineProperty(navigator, 'vibrate', { configurable: true, value: m => { let t = 0; [].concat(m).forEach((d, i) => { if (i % 2 === 0 && d > 0) t ? setTimeout(brummen, t, d) : brummen(d); t += d; }); return true; } });

const b64 = b => new Promise((ok, no) => { const r = new FileReader(); r.onload = () => ok(String(r.result).split(',')[1] || ''); r.onerror = () => no(new Error('lesen')); r.readAsDataURL(b); });
const nameOk = n => String(n || 'Datei').replace(/[^\w.\- ]+/g, '_').slice(0, 80);
async function teilen(o = {}) {
  const d = {}; if (o.title) d.title = o.title; if (o.text) d.text = o.text; if (o.url) d.url = o.url;
  if (o.files && o.files.length) { d.files = []; for (const f of o.files) d.files.push((await Filesystem.writeFile({ path: 'teilen/' + nameOk(f.name), data: await b64(f), directory: Directory.Cache, recursive: true })).uri); }
  try { await Share.share(d); } catch (e) { if (/cancel|abbr/i.test(e && e.message || '')) throw new DOMException('Abgebrochen', 'AbortError'); throw e; }
}
Object.defineProperty(navigator, 'share', { configurable: true, value: teilen }); Object.defineProperty(navigator, 'canShare', { configurable: true, value: () => true });
still(Filesystem.rmdir({ path: 'teilen', directory: Directory.Cache, recursive: true })); // geteilte Bilder vom letzten Mal aufräumen

/* ---------- Läufe: das iPhone zeichnet im Hintergrund auf, die App holt die Punkte ab ---------- */
let ab = 0, hin = null, holt = null, soll = false, nurBereit = false; // soll: ein Lauf müsste gerade laufen. nurBereit: Lauf-Seite offen, aber noch nichts gestartet
const alsP = p => p[1] == null ? { pause: p[2] === 1, t: p[0] } : { t: p[0], lat: p[1], lon: p[2], acc: p[3], alt: p[4], spd: p[5] };
const holen = () => holt || (holt = (async () => { try { for (;;) { const r = await Lauf.punkte({ ab }); for (const p of r.p) { ab++; if (hin) hin(alsP(p)); } if (!r.p.length || ab >= r.n) return r; } } finally { holt = null; } })());
Lauf.addListener('neu', () => { if (!document.hidden) still(holen()); });
Lauf.addListener('punkt', e => { if (hin) hin(alsP(e.p)); });
document.addEventListener('visibilitychange', () => { if (!document.hidden) wacht(); if (!document.hidden && hin) still(Lauf.stand().then(s => s.laeuft ? holen() : 0)); });
// Durfte die Aufzeichnung nicht starten oder hat das iPhone sie beendet, merkt es die App, sobald sie vorn ist
const wacht = async () => { try { for (let i = 0; i < 2; i++) { if (i) await new Promise(r => setTimeout(r, 1500)); if (!soll || document.hidden || (await Lauf.stand()).laeuft) return; } if (soll && !document.hidden && app && app.laufWeg) { soll = false; app.laufWeg(); } } catch (e) {} };
setInterval(() => { if (soll) wacht(); }, 10000);
const lauf = {
  async bereit(cb, fehler) { hin = cb; ab = 0; nurBereit = true; try { await Lauf.bereit(); } catch (e) { fehler(e && e.message || 'Der Standort geht gerade nicht.', e && e.code); } },
  async start(o) { if (!o.fort) ab = 0; await Lauf.start(o); nurBereit = false; soll = true; },
  pause: an => still(Lauf.pause({ an })), ton: an => still(Lauf.ton({ an })), holen: async () => { await holen(); return holen(); },
  async stopp() { hin = null; soll = false; await still(Lauf.stopp()); ab = 0; },
  stand: () => Lauf.stand(),
  // ein Lauf läuft schon (App war geschlossen): von vorn alle Punkte abholen
  async anschliessen(cb) { hin = cb; ab = 0; soll = true; return holen(); },
  async rest(cb) { const r = await Lauf.rest(); if (!r.da) return null; nurBereit = false; for (const p of r.p) cb(alsP(p)); ab = r.p.length; return r; },
  setz(cb) { hin = cb; }, vergiss: alles => nurBereit && !alles ? Promise.resolve() : still(Lauf.vergiss({ alles: !!alles })) /* Lauf-Seite nur geöffnet und geschlossen: ein unterbrochener Lauf von früher bleibt */, ort: () => still(Geraet.einstellungen({ wo: 'ort' })), rechte: () => still(Geraet.einstellungen({ wo: 'app' }))
};

/* ---------- Mitteilungen ---------- */
LN.addListener('localNotificationActionPerformed', e => wunsch(e.notification && e.notification.extra && e.notification.extra.w));
const PAUSE = 9001, TON = 'default'; let plant = Promise.resolve(); // ohne sound bleibt eine Mitteilung am iPhone stumm. Eine Tondatei mit diesem Namen gibt es nicht, dann nimmt iOS den normalen Ton
const meldung = {
  darf: async () => (await LN.checkPermissions()).display === 'granted',
  frag: async () => (await LN.requestPermissions()).display === 'granted',
  einstellungen: () => still(Geraet.einstellungen({ wo: 'meldung' })),
  // l: [{ id, t, titel, text, w }], ersetzt alle bisherigen
  plane(l) { return plant = plant.catch(() => {}).then(async () => {
    const p = (await LN.getPending()).notifications.filter(n => n.id !== PAUSE); if (p.length) await LN.cancel({ notifications: p.map(n => ({ id: n.id })) });
    if (l.length) await LN.schedule({ notifications: l.map(n => ({ id: n.id, title: n.titel, body: n.text, sound: TON, schedule: { at: new Date(n.t) }, extra: { w: n.w || '' } })) });
  }); },
  pause: (t, text) => still(LN.schedule({ notifications: [{ id: PAUSE, title: 'Pause vorbei', body: text, sound: TON, schedule: { at: new Date(t) }, extra: { w: 'weiter' } }] })),
  pauseWeg: () => still(LN.cancel({ notifications: [{ id: PAUSE }] }))
};

/* ---------- Aussehen und Schnellstart. Eine Zurück-Taste hat das iPhone nicht ---------- */
const stil = () => still(SystemBars.setStyle({ style: document.documentElement.dataset.mode === 'light' ? 'LIGHT' : 'DARK' }));
new MutationObserver(stil).observe(document.documentElement, { attributes: true, attributeFilter: ['data-mode'] }); stil();
const hell = an => { document.documentElement.setAttribute('data-theme', an ? 'dark' : 'light'); if (app) app.thema(); };
Geraet.addListener('dunkel', e => hell(e.an)); Geraet.addListener('wunsch', e => wunsch(e.w)); still(Geraet.wunsch().then(r => { hell(r.dunkel); wunsch(r.w); }));
Start.addListener('wunsch', e => wunsch(e.w)); still(Start.wunsch().then(r => wunsch(r.w))); // langer Druck auf das App-Symbol

/* ---------- Start: das iPhone lässt sein Startbild stehen, bis die Seite ihr Logo gemalt hat ---------- */
// start(true): das Logo steht, jetzt läuft die Animation. Uhrzeit oben bleibt weiß, Leiste und Zahnrad warten noch.
// start(): die Animation ist vorbei oder es gibt keine. Ohne Ruf geht das Startbild nach 4 Sekunden von selbst, nach start(true) kommt die Leiste spätestens nach 4 Sekunden.
let malt = null; // erst nach zwei Bildern steht das Logo wirklich auf dem Bildschirm
const gemalt = () => malt || (malt = new Promise(ok => { requestAnimationFrame(() => requestAnimationFrame(ok)); setTimeout(ok, 300); }));
const start = bewegt => still(gemalt().then(() => Start.bereit({ bewegt: bewegt === true })));

/* ---------- Leiste unten und Zahnrad oben: beides zeichnet das iPhone selbst über der Seite ---------- */
let aufTipp = null, aufWahl = null;
Leiste.addListener('tipp', e => { if (aufTipp) aufTipp(e.k); }); Leiste.addListener('wahl', e => { if (aufWahl) aufWahl(e.k); });
// Wie viel Platz beide brauchen, steht immer aktuell in der Seite, auch nach dem Drehen: var(--leiste-unten) und var(--leiste-oben)
const platz = h => { const s = document.documentElement.style; s.setProperty('--leiste-unten', h.unten + 'px'); s.setProperty('--leiste-oben', h.oben + 'px'); return h; };
Leiste.addListener('platz', platz);
still(Leiste.leer()); // Seite neu geladen: Leiste und Zahnrad kommen erst wieder, wenn die App sie zeigt
const leiste = {
  // o: { tabs: [{ k, n, s }], an, dunkel, akzent, weg }
  zeig: o => still(Leiste.zeig(o)),
  // o: { punkte: [{ k, n, s, rot }], titel }. Ein Punkt darf auch an: true (Haken) und eigene punkte (Untermenü) haben, reihe: true zeigt diese ohne Untermenü als Gruppe
  menue: o => still(Leiste.menue(o)),
  hoehe: () => Leiste.hoehe().then(platz),
  tipp(fn) { aufTipp = fn; }, wahl(fn) { aufWahl = fn; }
};

Gesundheit.addListener('neu', () => { if (app && app.gesundheit) app.gesundheit(); }); // Apple Health hat neue Werte

window.HTNativ = {
  art: 'ios', lauf, meldung, leiste, start,
  verbinde(a) { app = a; while (offen.length) app.wunsch(offen.shift()); },
  // Ob die Knöpfe erscheinen, entscheiden APPLE_ID und GOOGLE_IOS in index.html
  apple: { anmelden: (id, nonce) => Anmelden.apple({ nonce }) }, google: { anmelden: (id, nonce) => Anmelden.google({ id, nonce }), ab() {} },
  // Apples Karte. ort und frei: { x, y, b, h } auf dem Bildschirm, frei sind Knöpfe der Seite über der Karte. weg: { teile: [{ c: '#rrggbb', p: [Breite, Länge, …] }], start, ende, live }
  karte: { zeig: o => Karte.zeig(o), weg: o => still(Karte.weg(o)), hier: p => still(Karte.hier({ p })), aus: () => still(Karte.aus()), bild: async o => (await Karte.bild(o)).url, gross: o => still(Karte.gross(o)) },
  // k: '' (Manta), 'meer', 'sonne' oder 'mensch'. iOS sagt dem Nutzer selbst Bescheid, dass sich das Symbol geändert hat
  symbol: k => Zeichen.setz({ k: k || '' }),
  hc: { stand: () => Gesundheit.stand(), erlauben: schreiben => Gesundheit.erlauben({ schreiben: !!schreiben }), oeffnen: () => Gesundheit.oeffnen(), lesen: (tage, ab) => Gesundheit.lesen({ tage, ab: ab || 0 }), schreiben: (eintraege, weg) => Gesundheit.schreiben({ eintraege, weg: weg || [] }) },
  abo: { produkte: async () => (await Abo.produkte()).l, kaufen: (id, token, konto) => Abo.kaufen({ id, token, konto }), kaeufe: async () => (await Abo.kaeufe()).kaeufe, verwalten: () => still(Abo.verwalten()) },
  sag: t => still(Geraet.sag({ t })), widget: o => still(Geraet.widget(o)),
  speichern: async (name, blob) => Geraet.speichern({ name: nameOk(name), typ: (blob.type || 'application/octet-stream').split(';')[0], daten: await b64(blob) }),
  version: async () => { const i = await App.getInfo(); return i.version + ' (' + i.build + ')'; }
};
