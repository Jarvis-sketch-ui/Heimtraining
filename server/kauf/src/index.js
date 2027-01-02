// Kauf-Dienst für Mantaro. Läuft als Cloudflare Worker.
// Prüft Käufe aus der Android-App bei Google Play und trägt das Abo in subs/{uid} ein. Die App kann sich selbst nichts freischalten.
//
//   POST /          Kauf prüfen, angemeldet:  { kaeufe: [{ ids, token }] }  ->  { ok: true } oder ein Fehler mit { text }
//   POST /test      dasselbe für die Testversion der App (Sammlungen mit test_ davor)
//   POST /google    Meldungen von Google Play über Pub/Sub, nur mit gültigem Ausweis von Google
//   POST /pruefen   Selbsttest für die Admin-App, nur für den Admin
//   alle 10 Minuten: neue Abstürze aus der App melden (Nachricht aufs Handy, einschalten in der Admin-App), Abos kurz vor dem Ende und einmal am Tag alle laufenden Abos neu bei Google abfragen
//
// Eigene Sammlungen, die keine App lesen kann (die Regeln erlauben sie niemandem):
//   kaeufe/{Prüfsumme des Kauf-Tokens} = { uid }    so gehört ein Kauf zu genau einem Konto
//   kaufkonto/{uid} = { k: Käufe, basis: geschenktes oder altes Abo, wir: zuletzt eingetragener Stand, naechst: nächste Prüfung }
// Ins Protokoll kommen nie Token, Mailadressen oder Nutzer-Kennungen.
import { DurableObject } from 'cloudflare:workers';

const PROJEKT = 'heimtraining-d3218', SEITE = 'https://jarvis-sketch-ui.github.io', APP = 'https://localhost', PAKET = 'io.github.jarvissketchui.heimtraining';
const PRO_MINUTE = 6, PRO_TAG = 60, ALLE_TAG = 3000, KAEUFE = 4, MIN = 6e4, STD = 36e5, TAG = 864e5;
const RANG = { free: 0, plus: 1, pro: 2 };
const T = {
  anmelden: 'Bitte melde dich neu an und versuch es noch einmal.',
  mail: 'Bitte bestätige zuerst deine E-Mail-Adresse. Dein Kauf ist nicht verloren.',
  format: 'Mit den Kaufdaten stimmt etwas nicht. Tippe auf „Käufe wiederherstellen“.',
  schnell: 'Das waren viele Versuche. Warte eine Minute und versuch es noch einmal.',
  tag: 'Das waren heute sehr viele Versuche. Versuch es morgen noch einmal.',
  stoerung: 'Google antwortet gerade nicht. Dein Kauf ist nicht verloren, versuch es in ein paar Minuten noch einmal.',
  fremd: 'Dieser Kauf gehört zu einem anderen Mantaro-Konto. Melde dich mit dem Konto an, mit dem du gekauft hast.',
  unbekannt: 'Google kennt diesen Kauf nicht. Schau in Google Play unter „Abos“ nach.',
  wartet: 'Die Zahlung ist noch nicht durch. Sobald Google sie bestätigt, wird dein Abo freigeschaltet.',
  abgebrochen: 'Die Zahlung wurde abgebrochen. Du hast kein Abo.',
  verzug: 'Google konnte das Geld nicht abbuchen. Prüf deine Zahlungsart in Google Play, dann geht dein Abo weiter.',
  pause: 'Dein Abo macht gerade Pause. In Google Play kannst du es fortsetzen.',
  test: 'Das war ein Testkauf. Er zählt nur, solange der Testmodus an ist.',
  echt: 'Das ist ein echter Kauf. Öffne dafür die normale App, nicht die Testversion.',
  konto: 'Dein Konto ist noch nicht ganz gespeichert. Prüf dein Internet und versuch es gleich noch einmal. Dein Kauf ist nicht verloren.',
  weg: 'Das Abo ist abgelaufen.'
};
class Fehler extends Error { constructor(status, art) { super(art); this.status = status; this.art = art; } }

const enc = new TextEncoder(), dec = new TextDecoder();
const b64 = s => Uint8Array.from(atob(s.replace(/-/g, '+').replace(/_/g, '/')), c => c.charCodeAt(0));
const u64 = b => btoa(String.fromCharCode(...new Uint8Array(b))).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
const summe = async s => [...new Uint8Array(await crypto.subtle.digest('SHA-256', enc.encode(s)))].map(x => x.toString(16).padStart(2, '0')).join('');
const kontoCode = uid => summe('ht:' + uid); // gleiche Rechnung wie AboPlugin.kontoCode in der Android-App
const hol = (url, o) => fetch(url, { ...o, signal: AbortSignal.timeout(9000) });

// ---- Ausweise prüfen: Firebase-Anmeldung der App und Ausweis von Google Pub/Sub. Beide sind mit RS256 unterschrieben
const KEYS = {};
async function schluessel(url, kid) {
  const da = KEYS[url]; if (da && Date.now() < da.bis && da.k[kid]) return da.k[kid]; if (da && Date.now() < da.neu) return null; // erfundene Kennungen lösen nicht jedes Mal eine Abfrage aus
  const r = await hol(url); if (!r.ok) throw new Fehler(503, 'stoerung');
  const alt = +((r.headers.get('cache-control') || '').match(/max-age=(\d+)/) || [])[1] || 3600, k = {};
  for (const j of (await r.json()).keys) k[j.kid] = await crypto.subtle.importKey('jwk', j, { name: 'RSASSA-PKCS1-v1_5', hash: 'SHA-256' }, false, ['verify']);
  KEYS[url] = { k, bis: Date.now() + alt * 1000, neu: Date.now() + MIN }; return k[kid] || null;
}
async function ausweis(req, url, aud, iss) {
  const t = (req.headers.get('authorization') || '').replace(/^Bearer /, '').split('.'); if (t.length !== 3) return null;
  let kopf, p; try { kopf = JSON.parse(dec.decode(b64(t[0]))); p = JSON.parse(dec.decode(b64(t[1]))); } catch { return null; }
  const jetzt = Date.now() / 1000; if (kopf.alg !== 'RS256' || !kopf.kid || p.aud !== aud || !iss.includes(p.iss) || !p.sub || !(p.exp > jetzt) || !(p.iat <= jetzt + 60)) return null;
  const key = await schluessel(url, kopf.kid); if (!key) return null;
  try { return await crypto.subtle.verify('RSASSA-PKCS1-v1_5', key, b64(t[2]), enc.encode(t[0] + '.' + t[1])) ? p : null; } catch { return null; }
}
const wer = (req, env) => ausweis(req, env.JWK_URL || 'https://www.googleapis.com/service_accounts/v1/jwk/securetoken@system.gserviceaccount.com', PROJEKT, ['https://securetoken.google.com/' + PROJEKT]);
async function vonGoogle(req, env) { // der Ausweis muss für genau diese Adresse und von unserem Dienstkonto ausgestellt sein
  const u = new URL(req.url), p = await ausweis(req, env.GOOGLE_JWK_URL || 'https://www.googleapis.com/oauth2/v3/certs', u.origin + u.pathname, ['https://accounts.google.com', 'accounts.google.com']);
  return !!p && p.email_verified === true && p.email === (env.MELDE_KONTO || dienstkonto(env).client_email);
}

// ---- Dienstkonto: holt einen Zugang für Google Play und Firestore, der eine Stunde gilt
function dienstkonto(env) { let k; try { k = JSON.parse(env.GOOGLE_KONTO); } catch {} if (!k || !k.client_email || !k.private_key) { console.log('Einrichtung: GOOGLE_KONTO fehlt oder ist unvollständig'); throw new Fehler(503, 'stoerung'); } return k; }
let ZUGANG = null;
async function zugang(env) {
  if (ZUGANG && ZUGANG.bis > Date.now()) return ZUGANG.t;
  const k = dienstkonto(env), jetzt = Math.floor(Date.now() / 1000), url = env.TOKEN_URL || 'https://oauth2.googleapis.com/token';
  const key = await crypto.subtle.importKey('pkcs8', b64(k.private_key.replace(/-----[^-]+-----|\s/g, '')), { name: 'RSASSA-PKCS1-v1_5', hash: 'SHA-256' }, false, ['sign']);
  const m = u64(enc.encode(JSON.stringify({ alg: 'RS256', typ: 'JWT', kid: k.private_key_id }))) + '.' + u64(enc.encode(JSON.stringify({ iss: k.client_email, scope: 'https://www.googleapis.com/auth/androidpublisher https://www.googleapis.com/auth/datastore', aud: 'https://oauth2.googleapis.com/token', iat: jetzt, exp: jetzt + 3600 })));
  const r = await hol(url, { method: 'POST', body: new URLSearchParams({ grant_type: 'urn:ietf:params:oauth:grant-type:jwt-bearer', assertion: m + '.' + u64(await crypto.subtle.sign('RSASSA-PKCS1-v1_5', key, enc.encode(m))) }) });
  if (!r.ok) { console.log('Google-Zugang abgelehnt: ' + r.status); throw new Fehler(503, 'stoerung'); }
  const j = await r.json(); ZUGANG = { t: j.access_token, bis: Date.now() + (j.expires_in - 120) * 1000 }; return ZUGANG.t;
}
async function frag(env, url, body, mehr) {
  let r; try { r = await hol(url, { method: body ? 'POST' : 'GET', headers: { authorization: 'Bearer ' + await zugang(env), 'content-type': 'application/json' }, body: body ? JSON.stringify(body) : undefined, ...mehr }); } catch (e) { if (e instanceof Fehler) throw e; throw new Fehler(503, 'stoerung'); }
  if (r.status === 401) ZUGANG = null; return r;
}

// ---- Google Play
const play = env => (env.PLAY_URL || 'https://androidpublisher.googleapis.com') + '/androidpublisher/v3/applications/' + PAKET + '/purchases/';
// null heißt: Google kennt den Kauf nicht (mehr). Bei Störungen gibt es einen Fehler, damit nie aus Versehen ein Abo endet
async function kaufHolen(env, token) {
  const gelesen = Date.now(), r = await frag(env, play(env) + 'subscriptionsv2/tokens/' + encodeURIComponent(token));
  if ([400, 404, 410].includes(r.status)) return null;
  if (!r.ok) { console.log('Google Play antwortet mit ' + r.status); throw new Fehler(503, 'stoerung'); }
  let j; try { j = await r.json(); } catch { throw new Fehler(503, 'stoerung'); }
  const zeit = s => Date.parse(s || '') || 0, status = String(j.subscriptionState || '').replace('SUBSCRIPTION_STATE_', '');
  if (!['PENDING', 'ACTIVE', 'PAUSED', 'IN_GRACE_PERIOD', 'ON_HOLD', 'CANCELED', 'EXPIRED', 'PENDING_PURCHASE_CANCELED'].includes(status)) { console.log('Unbekannter Kaufzustand'); throw new Fehler(503, 'stoerung'); }
  const L = (j.lineItems || []).filter(x => RANG[x.productId]).sort((a, b) => (zeit(b.expiryTime) > gelesen) - (zeit(a.expiryTime) > gelesen) || RANG[b.productId] - RANG[a.productId] || zeit(b.expiryTime) - zeit(a.expiryTime)), i = L[0]; if (!i) return null;
  const ende = zeit(i.expiryTime), auto = i.autoRenewingPlan || {}, plan = (i.offerDetails || {}).basePlanId || '', konto = j.externalAccountIdentifiers || (j.outOfAppPurchaseContext || {}).expiredExternalAccountIdentifiers || {}, x = j.canceledStateContext || {};
  const e = { token, tier: i.productId, status, ende: lebt(status) ? ende : Math.min(ende, gelesen), renew: auto.autoRenewEnabled === true && status !== 'CANCELED' && lebt(status), seit: zeit(j.startTime) || gelesen, per: /ja?hr|jaehr|year|annual|12m|1y/i.test(plan) ? 'y' : 'm', trial: !!(i.offerPhase || {}).freeTrial, test: !!j.testPurchase, gelesen, offen: j.acknowledgementState === 'ACKNOWLEDGEMENT_STATE_PENDING' && (status === 'ACTIVE' || status === 'IN_GRACE_PERIOD' || status === 'CANCELED') && ende > gelesen };
  if (status === 'CANCELED') e.weg = zeit((x.userInitiatedCancellation || {}).cancelTime) || gelesen;
  return { e, code: konto.obfuscatedExternalAccountId || '', alt: j.linkedPurchaseToken || '', vorher: (j.outOfAppPurchaseContext || {}).expiredPurchaseToken || '' };
}
// Ohne Bestätigung innerhalb von drei Tagen erstattet Google den Kauf von selbst
async function bestaetigen(env, e) {
  try { const r = await frag(env, play(env) + 'subscriptions/' + e.tier + '/tokens/' + encodeURIComponent(e.token) + ':acknowledge', {}); if (r.ok) return true; console.log('Bestätigen klappt nicht: ' + r.status); } catch { console.log('Bestätigen klappt nicht: keine Antwort'); }
  return false; // die Runde alle 10 Minuten versucht es wieder
}

// ---- Firestore über die Web-Schnittstelle, angemeldet mit dem Dienstkonto
const DB = 'projects/' + PROJEKT + '/databases/(default)/documents', fsUrl = env => (env.FS_URL || 'https://firestore.googleapis.com') + '/v1/' + DB;
const rein = v => v === null ? { nullValue: null } : typeof v === 'string' ? { stringValue: v } : typeof v === 'boolean' ? { booleanValue: v } : typeof v === 'number' ? (Number.isInteger(v) ? { integerValue: String(v) } : { doubleValue: v }) : Array.isArray(v) ? { arrayValue: { values: v.map(rein) } } : { mapValue: { fields: felder(v) } };
const felder = o => Object.fromEntries(Object.entries(o).filter(([, v]) => v !== undefined).map(([k, v]) => [k, rein(v)]));
const raus = v => 'integerValue' in v ? +v.integerValue : 'doubleValue' in v ? +v.doubleValue : 'stringValue' in v ? v.stringValue : 'booleanValue' in v ? v.booleanValue : 'mapValue' in v ? daten(v.mapValue.fields) : 'arrayValue' in v ? (v.arrayValue.values || []).map(raus) : 'timestampValue' in v ? Date.parse(v.timestampValue) : null;
const daten = f => Object.fromEntries(Object.entries(f || {}).map(([k, v]) => [k, raus(v)]));
async function fs(env, was, body) {
  const r = await frag(env, fsUrl(env) + was, body); if (r.status === 404 && !body) return null;
  if (r.status === 409) throw new Fehler(409, 'gleichzeitig'); if (!r.ok) { console.log('Firestore antwortet mit ' + r.status); throw new Fehler(503, 'stoerung'); } return r.json();
}
const lies = async (env, pfad) => { const d = await fs(env, '/' + pfad.split('/').map(encodeURIComponent).join('/')); return d && daten(d.fields); };
const setzen = (pfad, o, nur) => ({ update: { name: DB + '/' + pfad, fields: felder(o) }, ...(nur ? { updateMask: { fieldPaths: nur } } : {}) });
// Alles in einem Rutsch: lesen, rechnen, schreiben. Kommt jemand dazwischen, wird neu gerechnet
async function amStueck(env, f) {
  for (let n = 0; ; n++) { let tx = ''; try {
    tx = (await fs(env, ':beginTransaction', { options: { readWrite: {} } })).transaction; const W = [];
    const lesen = async (P, nurDa) => { const M = {}, r = await fs(env, ':batchGet', { documents: P.map(p => DB + '/' + p), transaction: tx, ...(nurDa ? { mask: { fieldPaths: ['u'] } } : {}) }); for (const x of r) if (x.found) M[x.found.name.slice(DB.length + 1)] = daten(x.found.fields); return M; };
    const erg = await f(lesen, W); await fs(env, ':commit', { writes: W, transaction: tx }); return erg;
  } catch (e) {
    if (tx) try { await fs(env, ':rollback', { transaction: tx }); } catch {} // sonst bleiben die Einträge eine Weile gesperrt
    if (!(e instanceof Fehler) || e.art !== 'gleichzeitig') throw e; if (n >= 5) throw new Fehler(503, 'stoerung'); await new Promise(z => setTimeout(z, 60 * 2 ** n + Math.random() * 80));
  } }
}

// ---- Abo ausrechnen
const lebt = s => s === 'ACTIVE' || s === 'IN_GRACE_PERIOD' || s === 'CANCELED', tot = s => s === 'EXPIRED' || s === 'ERSETZT' || s === 'PENDING_PURCHASE_CANCELED';
// Google bucht oft erst rund um das Ende ab und versucht es bis zu 48 Stunden lang, in der Zeit soll das Abo weiterlaufen.
// Dieselbe Frist hilft, wenn Google gerade nicht antwortet. Meldet Google ein Ende, gilt das sofort
const bis = (e, t) => e.renew && lebt(e.status) && t > e.ende - 15 * MIN ? e.ende + (e.test ? 10 * MIN : 48 * STD) : e.ende;
const laeuft = (e, t) => lebt(e.status) && bis(e, t) > t;
// Diese Felder gehören zum eigentlichen Abo, nur sie werden geschrieben. Geschenk vom Admin (gTier, gBis) und Einladungs-Monat (refBis, refVon, refEin)
// stehen in subs daneben und gelten für sich, siehe aboGilt() in index.html. Der Dienst liest sie, schreibt sie aber nie
const BASIS = ['tier', 'per', 'price', 'since', 'until', 'renew', 'trial', 'gift', 'test', 'promo', 'cancelled', 'ref'];
const nurTest = (b, gBis) => !!b.test && !(b.gift && !gBis); // Test-Abo. Ältere Geschenke haben nur gift und gelten trotzdem
const basisZaehlt = (b, gBis, testAn, t) => !!(b && RANG[b.tier] && (!b.until || b.until > t) && (testAn || !nurTest(b, gBis))); // gleiche Rechnung wie aboGilt() für tier

// Bekommt den Stand (K = kaufkonto, s = subs) und sagt, was in subs geschrieben wird. Ein geschenktes oder von Hand eingetragenes Abo
// bleibt stehen, solange es besser ist, und kommt zurück, wenn der Kauf endet
function rechne(uid, K, s, E, t) {
  const w = K.wir, unser = !!(s && w && s.play === true && s.gift !== true && s.tier === w.tier && s.until === w.until);
  if (!unser) K.basis = s ? Object.fromEntries(BASIS.filter(f => s[f] !== undefined).map(f => [f, s[f]])) : null; if (K.basis && !(RANG[K.basis.tier] && (!K.basis.until || K.basis.until > t))) K.basis = null;
  const L = Object.values(K.k), an = L.filter(e => laeuft(e, t) && (!e.test || E.test || E.testAn)).sort((a, b) => RANG[b.tier] - RANG[a.tier] || bis(b, t) - bis(a, t)), B = K.basis, gBis = (s && s.gBis) || 0;
  let e = an[0]; // ein im Testmodus selbst eingetragenes Abo verdrängt nie einen Kauf
  const basis = basisZaehlt(B, gBis, E.testAn, e ? t + 15 * MIN : t) && (!e || !nurTest(B, gBis) && (RANG[B.tier] > RANG[e.tier] || (B.tier === e.tier && (!B.until || B.until >= bis(e, t)))));
  K.naechst = pruefZeit(K, t); if (s) K.da = true; if (basis && e) K.naechst = Math.min(K.naechst, t + STD); // beendet der Admin das Geschenk, ist der Kauf spätestens nach einer Stunde wieder eingetragen
  if (basis) { K.wir = null; if (!s) return null; if (unser) return { set: { ...B, uid, u: t }, nur: [...BASIS, 'uid', 'u', 'play'] }; return s.play ? { set: {}, nur: ['play'] } : null; }
  if (!e && s && !unser) return null; // nichts läuft, und der Eintrag ist nicht von hier
  e ||= L.filter(x => x.status !== 'PENDING' && x.status !== 'PENDING_PURCHASE_CANCELED').sort((a, b) => b.ende - a.ende)[0]; if (!e && !s) return null;
  const preis = e && !e.test ? ((E.preis || {})[e.tier] || [])[e.per === 'y' ? 1 : 0] || 0 : 0;
  const o = e ? { uid, tier: e.tier, per: e.per, price: preis, since: e.seit, until: laeuft(e, t) ? bis(e, t) : Math.min(e.ende, t), renew: e.renew, trial: e.trial, gift: false, test: e.test && !E.test, promo: '', play: true } : { until: Math.min(s.until || t, t), renew: false };
  const nur = Object.keys(o); if (e) { nur.push('cancelled', 'ref'); if (e.weg) o.cancelled = e.weg; } if (e && e.trial) { o.trialUsed = true; nur.push('trialUsed'); }
  K.wir = { tier: o.tier || s.tier, until: o.until }; K.da = true;
  return s && nur.every(f => s[f] === o[f]) ? null : { set: { ...o, u: t }, nur: [...nur, 'u'] };
}
function pruefZeit(K, t) {
  let n = t + 30 * TAG; const auf = x => { n = Math.min(n, Math.max(x, t + 5 * MIN)); };
  for (const e of Object.values(K.k)) { if (e.offen) auf(0); if (tot(e.status)) auf(e.ende + 61 * TAG); else { auf(t + TAG); if (lebt(e.status)) auf(e.ende - 10 * MIN); if (laeuft(e, t) && t > e.ende - 15 * MIN) auf(t + STD); } }
  if (K.basis && K.basis.until) auf(K.basis.until - 14 * MIN); return n;
}

// Trägt Käufe für ein Konto ein. P = Liste aus { hash, kauf } (kauf aus kaufHolen). selbst = die Person hat den Kauf gerade geschickt
async function eintragen(env, E, uid, P, selbst) {
  const v = E.v, A = await Promise.all(P.map(async p => p.kauf.alt && !['PENDING', 'PENDING_PURCHASE_CANCELED'].includes(p.kauf.e.status) ? summe(p.kauf.alt) : '')), code = await kontoCode(uid);
  return amStueck(env, async (lesen, W) => {
    const t = Date.now(), kp = u => v + 'kaufkonto/' + u, sp = u => v + 'subs/' + u, M = await lesen([kp(uid), sp(uid), ...new Set([...P.map(p => p.hash), ...A.filter(Boolean)].map(h => v + 'kaeufe/' + h))]);
    const K = M[kp(uid)] || { k: {} }; K.k ||= {}; K.code = code; K.uid = uid; const da = !!M[kp(uid)];
    const lebtKonto = await lesen([v + 'users/' + uid + '/docs/cfg'], true); // Gibt es das Konto noch? Beim Löschen verschwindet cfg zuletzt. Geholt wird davon nur der Zeitstempel, nie der Inhalt
    if (selbst && !Object.keys(lebtKonto).length) throw new Fehler(409, 'konto');
    if (!selbst && (!Object.keys(lebtKonto).length || K.da && !M[sp(uid)])) { // Konto wurde gelöscht: hier auch alles löschen und nichts neu anlegen
      if (da) W.push({ delete: DB + '/' + kp(uid) }); for (const h of new Set([...Object.keys(K.k), ...P.filter(p => (M[v + 'kaeufe/' + p.hash] || {}).uid === uid).map(p => p.hash)])) W.push({ delete: DB + '/' + v + 'kaeufe/' + h });
      if (!Object.keys(lebtKonto).length && (M[sp(uid)] || {}).play === true) W.push({ delete: DB + '/' + sp(uid) }); return { weg: true };
    }
    const andere = {};
    for (const [n, p] of P.entries()) {
      const wem = (M[v + 'kaeufe/' + p.hash] || {}).uid; if (wem && wem !== uid) throw new Fehler(403, 'fremd');
      const alt = K.k[p.hash]; if (alt && (alt.status === 'ERSETZT' || alt.gelesen > p.kauf.e.gelesen)) continue;
      K.k[p.hash] = { ...p.kauf.e }; if (!wem) W.push(setzen(v + 'kaeufe/' + p.hash, { uid, u: t }));
      const a = A[n]; if (!a) continue; const von = (M[v + 'kaeufe/' + a] || {}).uid; // Wechsel, zum Beispiel von Plus zu Pro: der alte Kauf zählt ab jetzt nicht mehr
      if (von && von !== uid) { if (!p.kauf.code) throw new Fehler(403, 'fremd'); (andere[von] ||= []).push(a); }
      else { K.k[a] = { ...(K.k[a] || { tier: p.kauf.e.tier, per: 'm', seit: t, trial: false, test: p.kauf.e.test }), status: 'ERSETZT', ende: Math.min((K.k[a] || {}).ende || t, t), renew: false, offen: false, gelesen: t }; if (!von) W.push(setzen(v + 'kaeufe/' + a, { uid, u: t })); }
    }
    for (const h of Object.keys(K.k)) { const e = K.k[h]; if (tot(e.status)) delete e.token; if (tot(e.status) && e.ende < t - 60 * TAG && !P.some(p => p.hash === h)) { delete K.k[h]; W.push({ delete: DB + '/' + v + 'kaeufe/' + h }); } }
    const S = rechne(uid, K, M[sp(uid)] || null, E, t); if (S) W.push(setzen(sp(uid), S.set, S.nur));
    if (Object.keys(K.k).length) W.push(setzen(kp(uid), K)); else if (da) W.push({ delete: DB + '/' + kp(uid) });
    for (const [u, H] of Object.entries(andere)) { // der alte Kauf lief über ein anderes Mantaro-Konto derselben Person
      const N = await lesen([kp(u), sp(u)]), k = N[kp(u)]; if (!k) continue; for (const h of H) if (k.k[h]) { k.k[h] = { ...k.k[h], status: 'ERSETZT', ende: Math.min(k.k[h].ende, t), renew: false, offen: false, gelesen: t }; delete k.k[h].token; }
      const z = N[sp(u)] && rechne(u, k, N[sp(u)], E, t); if (z) W.push(setzen(sp(u), z.set, z.nur)); W.push(setzen(kp(u), k));
    }
    return { an: Object.values(K.k).some(e => laeuft(e, t)), offen: Object.entries(K.k).filter(([, e]) => e.offen && e.token && laeuft(e, t)) };
  });
}
async function eintragenUndBestaetigen(env, E, uid, P, selbst) {
  const r = await eintragen(env, E, uid, P, selbst); if (!r.offen || !r.offen.length) return r; const fertig = [];
  for (const [h, e] of r.offen) if (await bestaetigen(env, e)) fertig.push(h);
  if (fertig.length) try { await fs(env, ':commit', { writes: [{ update: { name: DB + '/' + E.v + 'kaufkonto/' + uid, fields: felder({ k: Object.fromEntries(fertig.map(h => [h, { offen: false }])) }) }, updateMask: { fieldPaths: fertig.map(h => 'k.`' + h + '`.offen') }, currentDocument: { exists: true } }] }); } catch {} // sonst fragt die nächste Runde Google noch einmal
  return r;
}
// Einstellungen aus config/app: zählt der Testmodus, und was kosten die Abos (nur für die Übersicht in der Admin-App)
async function umgebung(env, test) { const v = test ? 'test_' : '', c = await lies(env, v + 'config/app') || {}; return { test, v, testAn: c.test !== false, preis: c.price || { plus: [2.99, 24.99], pro: [5.99, 49.99] } }; }

// ---- Käufe aus der App
async function kaeufePruefen(env, test, uid, L) {
  const E = await umgebung(env, test), code = await kontoCode(uid), P = []; let nein = null;
  for (const token of L) {
    const kauf = await kaufHolen(env, token), s = kauf && kauf.e.status;
    const x = !kauf ? new Fehler(404, 'unbekannt') : kauf.code && kauf.code !== code ? new Fehler(403, 'fremd') : test && !kauf.e.test ? new Fehler(409, 'echt') : kauf.e.test && !test && !E.testAn ? new Fehler(409, 'test') : s === 'PENDING' ? new Fehler(409, 'wartet') : s === 'PENDING_PURCHASE_CANCELED' ? new Fehler(409, 'abgebrochen') : s === 'ON_HOLD' ? new Fehler(409, 'verzug') : s === 'PAUSED' ? new Fehler(409, 'pause') : null;
    if (x && (!nein || nein.art === 'unbekannt')) nein = x; if (!x || ['wartet', 'verzug', 'pause'].includes(x.art)) P.push({ hash: await summe(token), kauf });
  }
  let an = false; // einzeln eintragen, damit ein fremder Kauf in der Liste die eigenen nicht aufhält
  for (const p of P) { if (tot(p.kauf.e.status) && !await lies(env, E.v + 'kaeufe/' + p.hash)) continue; try { if ((await eintragenUndBestaetigen(env, E, uid, [p], true)).an) an = true; } catch (e) { if (!(e instanceof Fehler) || e.art !== 'fremd') throw e; nein = e; } }
  if (an) return true; if (nein) throw nein; return false;
}

// ---- Meldungen von Google und die Runde alle 10 Minuten
// Eine Meldung sagt nur, DASS sich etwas geändert hat. Der Stand kommt immer frisch von Google
async function meldung(env, token) {
  const hash = await summe(token); let kauf, geholt = false; const frisch = async () => { if (!geholt) { kauf = await kaufHolen(env, token); geholt = true; } return kauf; };
  for (const test of [false, true]) {
    const v = test ? 'test_' : ''; let uid = ((await lies(env, v + 'kaeufe/' + hash)) || {}).uid;
    if (!uid) { // neuer Kauf, zum Beispiel in Google Play erneut abonniert oder gewechselt: über den alten Kauf oder den Konto-Code zuordnen
      const k = await frisch(); if (!k || tot(k.e.status) || (test && !k.e.test)) continue;
      for (const a of [k.alt, k.vorher]) if (a && !uid) uid = ((await lies(env, v + 'kaeufe/' + await summe(a))) || {}).uid;
      if (uid && k.code && k.code !== await kontoCode(uid)) uid = ''; if (!uid && k.code) uid = (await suche(env, v, 'code', 'EQUAL', k.code, 1))[0]?.uid; if (!uid) continue;
    }
    const k = await frisch(); if (k) { const E = await umgebung(env, test); if (k.e.test && !test && !E.testAn && !tot(k.e.status)) continue; await eintragenUndBestaetigen(env, E, uid, [{ hash, kauf: k }], false); }
  }
}
async function suche(env, v, feld, op, wert, limit) { const r = await fs(env, ':runQuery', { structuredQuery: { from: [{ collectionId: v + 'kaufkonto' }], where: { fieldFilter: { field: { fieldPath: feld }, op, value: rein(wert) } }, ...(op === 'EQUAL' ? {} : { orderBy: [{ field: { fieldPath: feld } }] }), limit } }); return r.filter(x => x.document).map(x => daten(x.document.fields)); }
async function runde(env) {
  for (const test of [false, true]) {
    const v = test ? 'test_' : '', L = await suche(env, v, 'naechst', 'LESS_THAN_OR_EQUAL', Date.now(), test ? 2 : 6); if (!L.length) continue; const E = await umgebung(env, test);
    for (const K of L) try {
      const P = []; let stoerung = false;
      for (const [hash, e] of Object.entries(K.k || {}).filter(([, e]) => e.token).slice(0, 3)) try { const kauf = await kaufHolen(env, e.token); if (kauf) P.push({ hash, kauf }); else if (e.ende < Date.now()) P.push({ hash, kauf: { e: { ...e, status: 'EXPIRED', renew: false, offen: false, gelesen: Date.now() } } }); } catch { stoerung = true; }
      await eintragenUndBestaetigen(env, E, K.uid, P, false); // auch bei einer Störung: dann rechnet es mit dem letzten bekannten Stand
      if (stoerung) console.log('Runde: Google war nicht erreichbar, nächster Versuch folgt');
    } catch (e) {
      console.log('Runde: ein Konto übersprungen, ' + (e instanceof Fehler ? e.art : 'Programmfehler')); if (e instanceof Fehler && e.status === 503) continue;
      try { await fs(env, ':commit', { writes: [{ ...setzen(v + 'kaufkonto/' + K.uid, { naechst: Date.now() + TAG }, ['naechst']), currentDocument: { exists: true } }] }); } catch {} // hält sonst die anderen auf
    }
  }
}

// ---- Nachricht bei Abstürzen. meta/absturz legt die Admin-App an: { pub, d: Schlüssel, ziele: Adressen der Handys, ab: seit wann }. Die Nachricht selbst enthält nichts, nur das Signal
const ZIEL = /^https:\/\/([a-z0-9-]+\.)*(push\.apple\.com|fcm\.googleapis\.com|push\.services\.mozilla\.com|notify\.windows\.com)\//;
async function pushAusweis(k, ziel) {
  const p = b64(k.pub), key = await crypto.subtle.importKey('jwk', { kty: 'EC', crv: 'P-256', x: u64(p.slice(1, 33)), y: u64(p.slice(33, 65)), d: k.d }, { name: 'ECDSA', namedCurve: 'P-256' }, false, ['sign']);
  const s = u64(enc.encode(JSON.stringify({ typ: 'JWT', alg: 'ES256' }))) + '.' + u64(enc.encode(JSON.stringify({ aud: new URL(ziel).origin, exp: Math.floor(Date.now() / 1000) + 43200, sub: SEITE })));
  return s + '.' + u64(await crypto.subtle.sign({ name: 'ECDSA', hash: 'SHA-256' }, key, enc.encode(s)));
}
async function absturzRunde(env) {
  const k = await lies(env, 'meta/absturz'); if (!k || !k.pub || !k.d || !Array.isArray(k.ziele) || !k.ziele.length) return;
  const ab = Math.max(+k.ab || 0, Date.now() - 2 * TAG), kennt = new Set(Array.isArray(k.kennt) ? k.kennt : []), neu = []; // at ist auf die Stunde gerundet, darum zwei Stunden zurück und schon gemeldete merken
  for (const v of ['', 'test_']) {
    const r = await fs(env, ':runQuery', { structuredQuery: { from: [{ collectionId: v + 'meldungen' }], where: { fieldFilter: { field: { fieldPath: 'at' }, op: 'GREATER_THAN_OR_EQUAL', value: rein(Math.floor(ab - 2 * STD)) } }, orderBy: [{ field: { fieldPath: 'at' }, direction: 'DESCENDING' }], limit: 40 } });
    for (const x of r) if (x.document && daten(x.document.fields).art === 'absturz') { const id = v + x.document.name.split('/').pop(); if (!kennt.has(id)) neu.push(id); }
  }
  if (!neu.length) return; let da = 0; const ziele = [];
  for (const z of k.ziele.slice(0, 5)) { if (typeof z !== 'string' || !(ZIEL.test(z) || (env.PUSH_TEST && z.startsWith(env.PUSH_TEST)))) continue; try { const r = await hol(z, { method: 'POST', headers: { authorization: `vapid t=${await pushAusweis(k, z)}, k=${k.pub}`, ttl: '86400', urgency: 'high', 'content-length': '0' } }); if (r.status !== 404 && r.status !== 410) ziele.push(z); if (r.ok) da++; else console.log('Nachricht: Antwort ' + r.status); } catch { ziele.push(z); } }
  if (da || !ziele.length) await fs(env, ':commit', { writes: [setzen('meta/absturz', { ab: Date.now(), kennt: [...neu, ...kennt].slice(0, 100), ziele }, ['ab', 'kennt', 'ziele'])] });
}

// ---- Zähler gegen Missbrauch, dazu schon erledigte Meldungen. Nur Kennung und Anzahl, alte Tage werden gelöscht
export class Zaehler extends DurableObject {
  constructor(ctx, env) { super(ctx, env); this.sql = ctx.storage.sql; this.sql.exec('CREATE TABLE IF NOT EXISTS z (tag TEXT, wer TEXT, n INTEGER, PRIMARY KEY (tag, wer))'); this.sql.exec('CREATE TABLE IF NOT EXISTS m (id TEXT PRIMARY KEY, t INTEGER)'); this.min = new Map(); }
  nimm(uid) {
    const t = Date.now(), tag = new Date(t).toISOString().slice(0, 10), lies = w => (this.sql.exec('SELECT n FROM z WHERE tag = ? AND wer = ?', tag, w).toArray()[0] || {}).n || 0, m = (this.min.get(uid) || []).filter(x => t - x < MIN);
    this.sql.exec('DELETE FROM z WHERE tag <> ?', tag); if (lies(uid) >= PRO_TAG || lies('*') >= ALLE_TAG) return 'tag'; if (m.length >= PRO_MINUTE) return 'schnell';
    if (this.min.size > 500) this.min.clear(); m.push(t); this.min.set(uid, m); for (const w of [uid, '*']) this.sql.exec('INSERT INTO z VALUES (?, ?, 1) ON CONFLICT (tag, wer) DO UPDATE SET n = n + 1', tag, w); return '';
  }
  kennt(id) { return this.sql.exec('SELECT 1 FROM m WHERE id = ?', id).toArray().length > 0; }
  merke(id) { const t = Date.now(); this.sql.exec('DELETE FROM m WHERE t < ?', t - 8 * TAG); this.sql.exec('INSERT OR REPLACE INTO m VALUES (?, ?)', id, t); }
  letzte() { return (this.sql.exec('SELECT MAX(t) AS t FROM m').toArray()[0] || {}).t || 0; }
}
const zaehler = env => env.ZAEHLER.get(env.ZAEHLER.idFromName('alle'));

// ---- Selbsttest für die Admin-App: kommt der Dienst an alles heran, was er braucht?
async function selbsttest(env) {
  const p = { zugang: false, datenbank: false, play: false, meldung: await zaehler(env).letzte() };
  try { await zugang(env); p.zugang = true; } catch { return { ok: false, ...p }; }
  try { await fs(env, ':commit', { writes: [{ delete: DB + '/kaeufe/selbsttest' }] }); p.datenbank = true; } catch {}
  try { const r = await frag(env, play(env) + 'subscriptionsv2/tokens/selbsttest'); p.play = [400, 404, 410].includes(r.status); } catch {} // ein erfundener Kauf: „unbekannt“ heißt, der Zugriff klappt
  return { ok: p.zugang && p.datenbank && p.play, ...p };
}
async function istAdmin(req, env) { const r = await hol(fsUrl(env) + '/config/admin', { headers: { authorization: req.headers.get('authorization') } }); if (r.status === 403) return false; if (r.ok || r.status === 404) return true; throw new Fehler(503, 'stoerung'); } // wer Admin ist, entscheidet nur die Regel in Firestore

async function rumpf(req, max) { if (+req.headers.get('content-length') > max) throw new Fehler(413, 'format'); const t = await req.text(); if (t.length > max) throw new Fehler(413, 'format'); try { return JSON.parse(t); } catch { throw new Fehler(400, 'format'); } }
const TOKEN = /^[\w.~-]{20,1500}$/;

export default {
  async fetch(req, env) {
    const o = req.headers.get('origin') || '', ok = o === SEITE || o === APP || (env.TEST_SEITE && o === env.TEST_SEITE), weg = new URL(req.url).pathname.replace(/\/+$/, '');
    const H = { 'access-control-allow-origin': ok ? o : SEITE, vary: 'origin', 'access-control-allow-headers': 'authorization, content-type', 'access-control-allow-methods': 'GET, POST, OPTIONS', 'access-control-max-age': '86400', 'cache-control': 'no-store', 'x-content-type-options': 'nosniff' };
    const gib = (status, j) => new Response(JSON.stringify(j), { status, headers: { ...H, 'content-type': 'application/json; charset=utf-8' } });
    try {
      if (weg === '/google') { // Meldungen von Google. Alles außer 2xx schickt Pub/Sub später noch einmal
        if (req.method !== 'POST') return new Response(null, { status: 405 }); if (!await vonGoogle(req, env)) return new Response(null, { status: 401 });
        const d = await rumpf(req, 40000), m = d.message || {}, id = String(m.messageId || m.message_id || '').slice(0, 100); let n; try { n = JSON.parse(dec.decode(b64(m.data || ''))); } catch { return new Response(null, { status: 204 }); }
        if (!n || n.packageName !== PAKET) return new Response(null, { status: 204 }); if (id && await zaehler(env).kennt(id)) return new Response(null, { status: 204 });
        const v = n.voidedPurchaseNotification, token = (n.subscriptionNotification || {}).purchaseToken || (v && v.productType === 1 ? v.purchaseToken : '');
        if (typeof token === 'string' && TOKEN.test(token)) await meldung(env, token); if (id) await zaehler(env).merke(id); return new Response(null, { status: 204 });
      }
      if (req.method === 'OPTIONS') return new Response(null, { status: 204, headers: H });
      if (req.method === 'GET') return gib(200, { dienst: 'heimtraining-kauf', text: 'Der Kauf-Dienst von Mantaro läuft. Trag diese Adresse in der Admin-App unter „Bezahlen in der Android-App“ ein.' });
      if (req.method !== 'POST' || !['', '/test', '/pruefen'].includes(weg)) return gib(404, { fehler: 'adresse', text: T.format }); if (!ok) return gib(403, { fehler: 'seite', text: T.format });
      const p = await wer(req, env); if (!p) throw new Fehler(401, 'anmelden'); if (p.email_verified !== true) throw new Fehler(403, 'mail');
      if (!/^[\w-]{1,128}$/.test(p.sub)) throw new Fehler(401, 'anmelden');
      if (weg === '/pruefen') { const z = await zaehler(env).nimm(p.sub); if (z) throw new Fehler(429, z); } // auch das kostet Abfragen
      if (weg === '/pruefen') return await istAdmin(req, env) ? gib(200, await selbsttest(env)) : gib(403, { fehler: 'admin', text: 'Das darf nur der Admin.' });
      const d = await rumpf(req, 20000), L = [...new Set((Array.isArray(d && d.kaeufe) ? d.kaeufe : []).map(k => k && k.token))]; if (!L.length || L.length > KAEUFE || !L.every(x => typeof x === 'string' && TOKEN.test(x))) throw new Fehler(400, 'format');
      const z = await zaehler(env).nimm(p.sub); if (z) throw new Fehler(429, z);
      return await kaeufePruefen(env, weg === '/test', p.sub, L) ? gib(200, { ok: true }) : gib(200, { ok: false, text: T.weg });
    } catch (e) {
      const f = e instanceof Fehler ? e : new Fehler(503, 'stoerung'); if (f !== e) console.log('Programmfehler: ' + (e && e.name)); if (weg === '/google') return new Response(null, { status: f.status });
      return gib(f.status, { fehler: f.art, text: T[f.art] || T.stoerung });
    }
  },
  async scheduled(_, env) { try { await absturzRunde(env); } catch (e) { console.log('Abstürze: ' + (e instanceof Fehler ? e.art : 'Programmfehler')); } await runde(env); }
};
