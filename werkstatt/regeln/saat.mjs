import { initializeTestEnvironment } from '@firebase/rules-unit-testing'; import { doc, setDoc } from 'firebase/firestore'; import fs from 'fs';
const env = await initializeTestEnvironment({ projectId: 'heimtraining-d3218', firestore: { host: '127.0.0.1', port: 8085, rules: fs.readFileSync('firestore.rules', 'utf8') } }); await env.clearFirestore(); const n = Date.now();
await env.withSecurityRulesDisabled(async c => { const d = c.firestore(), S = (p, x) => setDoc(doc(d, p), x);
  await S('config/app', { test: true }); await S('subs/u1', { tier: 'pro', until: n + 9e8, test: true }); await S('subs/u2', { tier: 'pro', until: n + 9e8, gift: true }); await S('subs/u4', { tier: 'plus', until: n + 9e8, test: true }); await S('subs/u5', { tier: 'pro', until: n - 1000, test: true }); });
if (process.argv[2] === 'aus') await env.withSecurityRulesDisabled(async c => { await setDoc(doc(c.firestore(), 'config/app'), { test: false }); });
if (process.argv[2] === 'plus') await env.withSecurityRulesDisabled(async c => { await setDoc(doc(c.firestore(), 'config/app'), { test: true, feat: { aiCoach: 'plus' } }); });
for (const [k, droid] of [['droid', { ki: true }], ['droidkauf', { ki: true, kauf: true }], ['droidaus', { ki: false }]]) if (process.argv[2] === k) await env.withSecurityRulesDisabled(async c => { await setDoc(doc(c.firestore(), 'config/app'), { test: true, droid }); });
console.log('Saat', process.argv[2] || 'an'); process.exit(0);
