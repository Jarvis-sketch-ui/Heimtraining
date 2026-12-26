// Nur in der Testfassung und nur mit der Startangabe -HTProbe: füllt die App mit Beispieldaten und zeigt Leiste und Zahnrad.
// So lässt sich beides im Simulator ansehen, solange index.html die Leiste noch nicht selbst ruft. In der echten App gibt es diese Datei nicht.
// Beispiel: xcrun simctl launch booted app.mantaro.test -HTProbe seite
(() => {
  if (!window.HT_PROBE) return;
  const sag = (was, wert) => console.log('PROBE ' + was + ' ' + (typeof wert === 'string' ? wert : JSON.stringify(wert)));
  addEventListener('error', e => sag('fehler', String(e.message) + ' ' + (e.filename || '') + ':' + e.lineno));
  addEventListener('unhandledrejection', e => sag('abgelehnt', String(e.reason && e.reason.message || e.reason)));
  try {
    const d = window.HT_PROBE_DATEN; d.cfg.ok = { v: 9, t: Date.now() };
    localStorage.setItem('heimtraining-v1', JSON.stringify(d)); localStorage.setItem('heimtraining-v1:guest', '1'); localStorage.setItem('ht-onb', '1'); localStorage.setItem('heimtraining-seen', '999');
  } catch (e) { sag('speicher', String(e)); }
  addEventListener('load', async () => {
    const L = HTNativ.leiste, root = document.documentElement;
    // Leiste und Zahnrad steuert die App selbst (natLeiste). Nur für die Symbole ein eigenes Menü, das die App dann nicht überschreiben darf
    if (window.HT_PROBE === 'symbol') {
      const menue = L.menue.bind(L); L.menue = () => {};
      L.wahl(k => { sag('wahl', k); HTNativ.symbol(k).then(() => sag('symbol', k), e => sag('symbol-fehler', String(e && e.message))); });
      await menue({ punkte: ['meer', 'sonne', 'mensch'].map(k => ({ k, n: k })), titel: 'Symbole' });
    }
    // Startbild: die Seite malt dasselbe Logo an dieselbe Stelle, danach muss der Wechsel unsichtbar sein. Der graue Punkt links unten verrät auf den Bildern, dass schon die Seite zu sehen ist
    if (window.HT_PROBE === 'start') {
      const d = document.createElement('div'); d.style.cssText = 'position:fixed;inset:0;z-index:99999;background:#05060b';
      d.innerHTML = window.HT_PROBE_LOGO + '<i style="position:absolute;left:4px;bottom:4px;width:4px;height:4px;background:#888"></i>'; d.firstChild.style.cssText = 'position:absolute;inset:0;margin:auto;width:150px;height:98px'; document.body.append(d);
      setTimeout(() => { sag('start', 'Seite malt'); HTNativ.start(true); setTimeout(() => { d.remove(); HTNativ.start(); }, 3600); }, 500);
    } else HTNativ.start();
    sag('hoehe', await L.hoehe());
    // Was die Seite an diesem iPhone kann
    const kann = async (n, f) => { try { sag(n, await f()); } catch (e) { sag(n, 'geht nicht: ' + String(e && e.message || e)); } };
    await kann('grund', () => ({ origin: location.origin, sicher: isSecureContext, version: typeof APP_VER === 'undefined' ? null : APP_VER, mode: root.dataset.mode, breite: innerWidth, hoehe: innerHeight, krypto: !!(window.crypto && crypto.subtle), kamera: !!(navigator.mediaDevices && navigator.mediaDevices.getUserMedia), caches: 'caches' in window, idb: 'indexedDB' in window }));
    await kann('rand', () => { const p = document.createElement('p'); p.style.cssText = 'position:fixed;padding:env(safe-area-inset-top) env(safe-area-inset-right) env(safe-area-inset-bottom) env(safe-area-inset-left)'; document.body.append(p); const c = getComputedStyle(p), r = [c.paddingTop, c.paddingRight, c.paddingBottom, c.paddingLeft]; p.remove(); return r; });
    await kann('version', () => HTNativ.version());
    await kann('netz', async () => { const r = await fetch('https://firestore.googleapis.com/v1/projects/x/databases/(default)/documents/x/y'); return r.status; });
    await kann('karte', async () => (await fetch('https://tiles.openfreemap.org/styles/liberty')).status);
    await kann('worker', () => new Promise((ok, no) => { const w = new Worker('ki/arbeiter2.js'); w.onerror = e => no(new Error(e.message || 'Fehler')); setTimeout(() => { w.terminate(); ok('startet'); }, 1500); }));
    await kann('wasm', async () => { const r = await fetch('ki/ort-wasm-simd-threaded.wasm'); const m = await WebAssembly.compile(await r.arrayBuffer()); return r.headers.get('content-type') + ', ' + WebAssembly.Module.exports(m).length + ' Teile'; });
    sag('fertig', 'ja');
  });
})();
