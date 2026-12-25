// Wegwerf-Schlüssel nur für diesen Test: Firebase, Google und das erfundene Dienstkonto
import { generateKeyPairSync as neu } from 'node:crypto'; import fs from 'node:fs';
const K = {}; for (const n of ['firebase', 'google', 'dienst', 'falsch']) { const k = neu('rsa', { modulusLength: 2048 }); K[n] = { priv: k.privateKey.export({ type: 'pkcs8', format: 'pem' }), pub: k.publicKey.export({ format: 'jwk' }) }; }
fs.writeFileSync('schluessel.json', JSON.stringify(K)); fs.writeFileSync('.dev.vars', 'GOOGLE_KONTO=' + JSON.stringify(JSON.stringify({ type: 'service_account', client_email: 'kauf@probe.iam.gserviceaccount.com', private_key_id: 'd1', private_key: K.dienst.priv })).replace(/^"|"$/g, "'").replace(/\\"/g, '"').replace(/\\\\n/g, '\\n') + '\n');
