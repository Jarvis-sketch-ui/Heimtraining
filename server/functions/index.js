// Heimtraining server: photo recognition and (later) Stripe payments.
// Deploy: see ../README.md. Secrets are set with `firebase functions:secrets:set`, never written here.
const { onRequest } = require('firebase-functions/v2/https');
const { defineSecret } = require('firebase-functions/params');
const admin = require('firebase-admin');
admin.initializeApp();
const db = admin.firestore();
const ANTHROPIC_KEY = defineSecret('ANTHROPIC_API_KEY');
const STRIPE_KEY = defineSecret('STRIPE_SECRET_KEY');
const STRIPE_WEBHOOK = defineSecret('STRIPE_WEBHOOK_SECRET');
const ADMIN_EMAIL = (process.env.ADMIN_EMAIL || '').toLowerCase();
const ORIGINS = ['https://jarvis-sketch-ui.github.io'];
const PROMPT = 'Du bist eine Ernährungs-App. Auf dem Foto ist Essen oder ein Getränk. Erkenne jedes Lebensmittel einzeln, schätze sein Gewicht in Gramm (bei Getränken ml) und die Nährwerte pro 100 g. Antworte nur mit JSON in diesem Format: {"items":[{"n":"Name auf Deutsch","g":150,"k":130,"p":2.7,"c":28,"f":0.3}],"note":"ein kurzer Satz, wie sicher die Schätzung ist"}. Wenn kein Essen zu sehen ist: {"items":[],"note":"Kein Essen erkannt"}.';

async function userFrom(req) {
  const tok = (req.get('Authorization') || '').replace(/^Bearer /, '');
  if (!tok) return null;
  try { return await admin.auth().verifyIdToken(tok); } catch (e) { return null; }
}
const tierOf = async (uid, test) => {
  const d = await db.collection((test ? 'test_' : '') + 'subs').doc(uid).get(); const s = d.exists ? d.data() : null;
  return s && s.tier && (!s.until || s.until > Date.now()) ? s.tier : 'free';
};

exports.photo = onRequest({ region: 'europe-west3', cors: ORIGINS, secrets: [ANTHROPIC_KEY], memory: '512MiB', timeoutSeconds: 90 }, async (req, res) => {
  if (req.method !== 'POST') return res.status(405).end();
  const u = await userFrom(req); if (!u) return res.status(401).json({ error: 'login' });
  const test = !!req.body.test, isAdmin = u.email && u.email.toLowerCase() === ADMIN_EMAIL && u.email_verified;
  if (!isAdmin && (await tierOf(u.uid, test)) !== 'pro') return res.status(403).json({ error: 'pro' });
  const cfg = (await db.collection((test ? 'test_' : '') + 'config').doc('app').get()).data() || {};
  const day = new Date().toISOString().slice(0, 10), ref = db.collection((test ? 'test_' : '') + 'meta').doc(u.uid);
  const used = await db.runTransaction(async t => { const d = (await t.get(ref)).data() || {}; const n = d.photoDay === day ? (d.photoN || 0) : 0; if (!isAdmin && n >= (cfg.photoMax || 20)) return -1; t.set(ref, { photoDay: day, photoN: n + 1 }, { merge: true }); return n + 1; });
  if (used < 0) return res.status(429).json({ error: 'limit' });
  const img = String(req.body.image || ''); if (!img || img.length > 6e6) return res.status(400).json({ error: 'image' });
  const r = await fetch('https://api.anthropic.com/v1/messages', {
    method: 'POST', headers: { 'content-type': 'application/json', 'x-api-key': ANTHROPIC_KEY.value(), 'anthropic-version': '2023-06-01' },
    body: JSON.stringify({ model: process.env.PHOTO_MODEL || 'claude-sonnet-5-5', max_tokens: 1200, messages: [{ role: 'user', content: [{ type: 'image', source: { type: 'base64', media_type: 'image/jpeg', data: img } }, { type: 'text', text: PROMPT }] }] })
  });
  if (!r.ok) return res.status(502).json({ error: 'ai' });
  const j = await r.json(), txt = (j.content || []).map(c => c.text || '').join(''), m = txt.match(/\{[\s\S]*\}/);
  try { return res.json(JSON.parse(m ? m[0] : txt)); } catch (e) { return res.json({ items: [], note: 'Die Auswertung war nicht lesbar.' }); }
});

// ---- Stripe (only when real payments are switched on) ----
// Price IDs come from the Stripe dashboard. The app sends {tier, per}; the server answers with a checkout URL.
const PRICES = { plus: { m: process.env.PRICE_PLUS_M, y: process.env.PRICE_PLUS_Y }, pro: { m: process.env.PRICE_PRO_M, y: process.env.PRICE_PRO_Y } };
exports.checkout = onRequest({ region: 'europe-west3', cors: ORIGINS, secrets: [STRIPE_KEY] }, async (req, res) => {
  const u = await userFrom(req); if (!u) return res.status(401).end();
  const stripe = require('stripe')(STRIPE_KEY.value()), { tier, per, promo } = req.body || {};
  const price = PRICES[tier] && PRICES[tier][per === 'y' ? 'y' : 'm']; if (!price) return res.status(400).end();
  const s = await stripe.checkout.sessions.create({ mode: 'subscription', line_items: [{ price, quantity: 1 }], client_reference_id: u.uid, customer_email: u.email,
    allow_promotion_codes: !promo, success_url: ORIGINS[0] + '/Heimtraining/?abo=ok', cancel_url: ORIGINS[0] + '/Heimtraining/?abo=abbruch', locale: 'de' });
  res.json({ url: s.url });
});
exports.stripeHook = onRequest({ region: 'europe-west3', secrets: [STRIPE_KEY, STRIPE_WEBHOOK] }, async (req, res) => {
  const stripe = require('stripe')(STRIPE_KEY.value()); let ev;
  try { ev = stripe.webhooks.constructEvent(req.rawBody, req.get('stripe-signature'), STRIPE_WEBHOOK.value()); } catch (e) { return res.status(400).end(); }
  const sub = ev.data.object;
  if (ev.type === 'checkout.session.completed') await db.collection('subs').doc(sub.client_reference_id).set({ stripeCustomer: sub.customer, stripeSub: sub.subscription }, { merge: true });
  if (ev.type.startsWith('customer.subscription.')) {
    const q = await db.collection('subs').where('stripeSub', '==', sub.id).limit(1).get(); if (q.empty) return res.json({ ok: 1 });
    const price = sub.items.data[0].price.id, tier = Object.keys(PRICES).find(t => Object.values(PRICES[t]).includes(price)) || 'plus';
    await q.docs[0].ref.set({ tier: sub.status === 'active' || sub.status === 'trialing' ? tier : 'free', until: sub.current_period_end * 1000, renew: !sub.cancel_at_period_end, trial: sub.status === 'trialing', test: false, u: Date.now() }, { merge: true });
  }
  res.json({ ok: 1 });
});
