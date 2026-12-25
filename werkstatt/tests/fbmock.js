(() => {
  const store = JSON.parse(localStorage.getItem('__fbstore') || '{}'); for (const k in store) if (/\/cfg$/.test(k) && store[k] && !store[k].ok) store[k].ok = { v: 1, t: 1 }; // Testkonten mit Daten haben schon zugestimmt
  const save = () => localStorage.setItem('__fbstore', JSON.stringify(store));
  const U = JSON.parse(localStorage.getItem('__fbuser') || 'null'), ADMIN = localStorage.getItem('__fbadmin') === '1';
  const user = U && { uid: U.uid, email: U.email, emailVerified: true, metadata: { creationTime: new Date(Date.now() - (U.age || 0) * 864e5).toUTCString() }, getIdToken: async () => localStorage.getItem('__fbtok') || 'tok', reload: async () => {}, reauthenticateWithCredential: async c => { if (c.pw !== 'richtig1') throw { code: 'auth/invalid-credential' }; }, delete: async () => { localStorage.removeItem('__fbuser'); localStorage.setItem('__fbweg', '1'); } };
  const listeners = {};
  // Wie das Original: Listen in Listen und undefined lehnt Firestore sofort ab
  const pruef = (v, inL) => { if (v === undefined || (inL && Array.isArray(v))) throw Object.assign(new Error('Function DocumentReference.set() called with invalid data. ' + (v === undefined ? 'Unsupported field value: undefined' : 'Nested arrays are not supported')), { code: 'invalid-argument' }); if (Array.isArray(v)) v.forEach(x => pruef(x, true)); else if (v && typeof v === 'object') for (const k in v) pruef(v[k]); };
  // Regeln für Freunde, nur wenn ein Test sie einschaltet (neu33/freunde.py): __regeln = 'neu' wie firestore.rules.vorlage, 'alt' wie Version 30 (kennt zugang und namen nicht).
  // Dazu __netz = '0': Lesen scheitert, Schreiben antwortet nie. Alle Anfragen stehen in window.__anfragen
  const REG = localStorage.getItem('__regeln'), ICH = U && U.uid;
  const kern = d => String(d.name || '').toLowerCase().replace(/[ \t\n\f\r]+/g, '');
  function erlaubt(op, path, d) {
    const t = path.startsWith('test_') ? 'test_' : '', [n, a, , g] = path.slice(t.length).split('/'), da = store[path], neu = REG === 'neu', pub = store[t + 'pub/' + a] || {}, namen = store[t + 'namen/' + ICH];
    if (n === 'pub') return op === 'get' ? a === ICH || ADMIN || !neu || !!(da && (z => z && !z.sperr && z.code === da.code)(store[`${t}zugang/${a}/von/${ICH}`])) : a === ICH ? op === 'delete' || !(neu && namen && kern(namen) === kern(d)) : ADMIN;
    if (n === 'zugang') return neu && (op === 'list' || op === 'get' ? a === ICH : op === 'delete' ? a === ICH || (g === ICH && !(da && da.sperr)) : a !== g && (a === ICH ? Object.keys(d).sort().join() === 'at,sperr' && d.sperr === true : g === ICH && !(da && da.sperr) && !!pub.code && d.code === pub.code && Object.keys(d).every(k => ['code', 'name', 'at'].includes(k)) && !(namen && kern(namen) === kern(d))));
    if (n === 'namen') return neu && (ADMIN || (a === ICH && op !== 'set')); if (n === 'meldungen') return op === 'set' ? neu || d.art === 'ki' : ADMIN; return true;
  }
  async function frage(op, path, d) { if (!REG) return; (window.__anfragen = window.__anfragen || []).push(op + ' ' + path); if (localStorage.getItem('__netz') === '0') { if (op === 'get' || op === 'list') throw { code: 'unavailable' }; await new Promise(() => {}); } if (!erlaubt(op, path, d)) throw { code: 'permission-denied' }; }
  const fire = path => (listeners[path] || []).forEach(f => f());
  function docRef(path) {
    const parent = path.split('/').slice(0, -1).join('/'), id = path.split('/').pop();
    const snap = () => ({ id, exists: path in store, data: () => store[path] ? JSON.parse(JSON.stringify(store[path])) : undefined, ref: docRef(path), metadata: { hasPendingWrites: false, fromCache: false } });
    return { id, path,
      async get() { if (path.endsWith('config/admin') && !ADMIN) throw { code: 'permission-denied' }; await frage('get', path); return snap(); },
      async set(d, o) { pruef(d); await frage('set', path, d); const inc = v => v && v.__inc; const cur = o && o.merge ? (store[path] || {}) : {}; const tief = (a, b) => { const z = Object.assign({}, a); for (const k in b) z[k] = o && o.merge && b[k] && a && a[k] && typeof b[k] === 'object' && typeof a[k] === 'object' && !Array.isArray(b[k]) && !Array.isArray(a[k]) && !b[k].__inc ? tief(a[k], b[k]) : b[k]; return z; }; store[path] = tief(cur, JSON.parse(JSON.stringify(d))); save(); fire(path); fire(parent); },
      async update(d) { if (!(path in store)) throw { code: 'not-found' }; for (const k in d) store[path][k] = d[k] && d[k].__inc ? (store[path][k] || 0) + d[k].__inc : d[k]; save(); fire(path); },
      async delete() { await frage('delete', path); delete store[path]; save(); fire(path); fire(parent); },
      onSnapshot(cb, err) { const f = () => cb(snap()); (listeners[path] = listeners[path] || []).push(f); setTimeout(f, 10); return () => {}; },
      collection: n => colRef(path + '/' + n) };
  }
  function colRef(path) {
    const docs = () => Object.keys(store).filter(k => k.startsWith(path + '/') && k.split('/').length === path.split('/').length + 1).map(k => docRef(k));
    return { doc: id => docRef(path + '/' + id),
      where: (f, op, v) => ({ async get() { const d = await Promise.all(docs().map(r => r.get())); return { docs: d.filter(x => (x.data() || {})[f] === v) }; } }),
      limit: () => colRef(path),
      async get() { await frage('list', path); const d = await Promise.all(docs().map(r => r.get())); return { docs: d }; },
      onSnapshot(a, b, c) { const cb = typeof a === 'function' ? a : b; const f = async () => { const d = await Promise.all(docs().map(r => r.get())); cb({ metadata: { hasPendingWrites: false, fromCache: false }, docs: d }); }; (listeners[path] = listeners[path] || []).push(f); setTimeout(f, 10); return () => {}; } };
  }
  const batch = () => { const L = [], b = { set(r, d, o) { pruef(d); L.push(() => r.set(d, o)); return b; }, delete(r) { L.push(() => r.delete()); return b; }, async commit() { for (const f of L) await f(); } }; return b; };
  const fs = { collection: p => colRef(p), batch, async runTransaction(f) { const W = []; const r = await f({ get: ref => ref.get(), set(ref, d, o) { pruef(d); W.push(() => ref.set(d, o)); }, delete(ref) { W.push(() => ref.delete()); } }); for (const w of W) await w(); return r; } };
  const fsFn = () => fs; fsFn.FieldValue = { increment: n => ({ __inc: n }) };
  const authFn = () => ({ languageCode: 'de', currentUser: user, onAuthStateChanged(cb) { setTimeout(() => cb(user), 20); }, async signOut() {} }); authFn.EmailAuthProvider = { credential: (mail, pw) => ({ mail, pw }) }; window.firebase = { initializeApp() {}, auth: authFn, firestore: fsFn };
  window.__fbstore = store;
})();
