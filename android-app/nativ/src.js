// Brücke zwischen der Web-App und Android. Wird vor dem Hauptprogramm geladen und legt window.HTNativ an.
import { registerPlugin, SystemBars } from '@capacitor/core';
import { App } from '@capacitor/app';
import { Filesystem, Directory } from '@capacitor/filesystem';
import { Share } from '@capacitor/share';
import { LocalNotifications as LN } from '@capacitor/local-notifications';

const Lauf = registerPlugin('Lauf'), Gesundheit = registerPlugin('Gesundheit'), Geraet = registerPlugin('Geraet'), Abo = registerPlugin('Abo'), Google = registerPlugin('Google');
const still = p => Promise.resolve(p).catch(() => {});
let app = null; const offen = []; // Wünsche, die ankommen, bevor die App bereit ist
const wunsch = w => { if (!w) return; if (app) app.wunsch(w); else offen.push(w); };

/* ---------- Was der Browser in einer Android-App nicht kann, reichen wir nach ---------- */
// Bildschirm anlassen. Wie im Browser gilt es nur, solange die App vorn ist.
const sperren = new Set(), wach = () => still(Geraet.wach({ an: sperren.size > 0 }));
class Sperre extends EventTarget { constructor() { super(); this.released = false; sperren.add(this); wach(); } async release() { if (this.released) return; this.released = true; sperren.delete(this); wach(); this.dispatchEvent(new Event('release')); } }
Object.defineProperty(navigator, 'wakeLock', { configurable: true, value: { request: async () => new Sperre() } });
document.addEventListener('visibilitychange', () => { if (document.hidden) for (const s of [...sperren]) s.release(); });

const b64 = b => new Promise((ok, no) => { const r = new FileReader(); r.onload = () => ok(String(r.result).split(',')[1] || ''); r.onerror = () => no(new Error('lesen')); r.readAsDataURL(b); });
const nameOk = n => String(n || 'Datei').replace(/[^\w.\- ]+/g, '_').slice(0, 80);
async function teilen(o = {}) {
  const d = { dialogTitle: 'Teilen' }; if (o.title) d.title = o.title; if (o.text) d.text = o.text; if (o.url) d.url = o.url;
  if (o.files && o.files.length) { d.files = []; for (const f of o.files) d.files.push((await Filesystem.writeFile({ path: 'teilen/' + nameOk(f.name), data: await b64(f), directory: Directory.Cache, recursive: true })).uri); }
  try { await Share.share(d); } catch (e) { if (/cancel|abbr/i.test(e && e.message || '')) throw new DOMException('Abgebrochen', 'AbortError'); throw e; }
}
Object.defineProperty(navigator, 'share', { configurable: true, value: teilen }); Object.defineProperty(navigator, 'canShare', { configurable: true, value: () => true });
still(Filesystem.rmdir({ path: 'teilen', directory: Directory.Cache, recursive: true })); // geteilte Bilder vom letzten Mal aufräumen

/* ---------- Läufe: der Dienst zeichnet auf, die App holt die Punkte ab ---------- */
let ab = 0, hin = null, holt = null, soll = false, nurBereit = false; // soll: ein Lauf müsste gerade laufen. nurBereit: Lauf-Seite offen, aber noch nichts gestartet
const alsP = p => p[1] == null ? { pause: p[2] === 1, t: p[0] } : { t: p[0], lat: p[1], lon: p[2], acc: p[3], alt: p[4], spd: p[5] };
const holen = () => holt || (holt = (async () => { try { for (;;) { const r = await Lauf.punkte({ ab }); for (const p of r.p) { ab++; if (hin) hin(alsP(p)); } if (!r.p.length || ab >= r.n) return r; } } finally { holt = null; } })());
Lauf.addListener('neu', () => { if (!document.hidden) still(holen()); });
Lauf.addListener('punkt', e => { if (hin) hin(alsP(e.p)); });
document.addEventListener('visibilitychange', () => { if (!document.hidden) wacht(); if (!document.hidden && hin) still(Lauf.stand().then(s => s.laeuft ? holen() : 0)); });
// Durfte der Dienst nicht starten oder hat Android ihn beendet, merkt es die App, sobald sie vorn ist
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
still(LN.createChannel({ id: 'erinnerung', name: 'Erinnerungen', description: 'Training, Serie und Schlafenszeit', importance: 3 })); still(LN.createChannel({ id: 'pause', name: 'Pausen-Timer', description: 'Sagt Bescheid, wenn die Satzpause vorbei ist und die App im Hintergrund ist', importance: 4 }));
LN.addListener('localNotificationActionPerformed', e => wunsch(e.notification && e.notification.extra && e.notification.extra.w));
const PAUSE = 9001; let plant = Promise.resolve();
const meldung = {
  darf: async () => (await LN.checkPermissions()).display === 'granted',
  frag: async () => (await LN.requestPermissions()).display === 'granted',
  einstellungen: () => still(Geraet.einstellungen({ wo: 'meldung' })),
  // isExactNotification false: sonst öffnet Android jedes Mal die Einstellungen für Wecker, denn dieses Recht hat die App nicht
  // l: [{ id, t, titel, text, w }], ersetzt alle bisherigen
  plane(l) { return plant = plant.catch(() => {}).then(async () => {
    const p = (await LN.getPending()).notifications.filter(n => n.id !== PAUSE); if (p.length) await LN.cancel({ notifications: p.map(n => ({ id: n.id })) });
    if (l.length) await LN.schedule({ notifications: l.map(n => ({ id: n.id, title: n.titel, body: n.text, channelId: 'erinnerung', isExactNotification: false, schedule: { at: new Date(n.t), allowWhileIdle: true }, extra: { w: n.w || '' } })) });
  }); },
  pause: (t, text) => still(LN.schedule({ notifications: [{ id: PAUSE, title: 'Pause vorbei', body: text, channelId: 'pause', isExactNotification: false, schedule: { at: new Date(t), allowWhileIdle: true }, extra: { w: 'weiter' } }] })),
  pauseWeg: () => still(LN.cancel({ notifications: [{ id: PAUSE }] }))
};

/* ---------- Aussehen, Zurück-Taste, Schnellstart ---------- */
const stil = () => still(SystemBars.setStyle({ style: document.documentElement.dataset.mode === 'light' ? 'LIGHT' : 'DARK' }));
new MutationObserver(stil).observe(document.documentElement, { attributes: true, attributeFilter: ['data-mode'] }); stil();
App.addListener('backButton', () => { let ok = false; try { ok = !!app && app.zurueck(); } catch (e) { console.warn(e); } if (!ok) still(App.minimizeApp()); });
const hell = an => { document.documentElement.setAttribute('data-theme', an ? 'dark' : 'light'); if (app) app.thema(); };
Geraet.addListener('dunkel', e => hell(e.an)); Geraet.addListener('wunsch', e => wunsch(e.w)); still(Geraet.wunsch().then(r => { hell(r.dunkel); wunsch(r.w); }));

window.HTNativ = {
  art: 'android', lauf, meldung,
  verbinde(a) { app = a; while (offen.length) app.wunsch(offen.shift()); },
  hc: { stand: () => Gesundheit.stand(), erlauben: schreiben => Gesundheit.erlauben({ schreiben: !!schreiben }), oeffnen: () => Gesundheit.oeffnen(), lesen: (tage, ab) => Gesundheit.lesen({ tage, ab: ab || 0 }), schreiben: (eintraege, weg) => Gesundheit.schreiben({ eintraege, weg: weg || [] }) },
  abo: { produkte: async () => (await Abo.produkte()).l, kaufen: (id, token, konto) => Abo.kaufen({ id, token, konto }), kaeufe: async () => (await Abo.kaeufe()).kaeufe, verwalten: () => still(Abo.verwalten()) },
  google: { anmelden: async (id, nonce) => (await Google.anmelden({ id, nonce })).idToken, ab: () => still(Google.ab()) },
  sag: t => still(Geraet.sag({ t })), widget: o => still(Geraet.widget(o)),
  speichern: async (name, blob) => Geraet.speichern({ name: nameOk(name), typ: (blob.type || 'application/octet-stream').split(';')[0], daten: await b64(blob) }),
  version: async () => { const i = await App.getInfo(); return i.version + ' (' + i.build + ')'; }
};
