// Nur in der Testfassung und nur mit der Startangabe -HTProbe: füllt die App mit Beispieldaten und zeigt Leiste und Zahnrad.
// So lässt sich beides im Simulator ansehen, solange index.html die Leiste noch nicht selbst ruft. In der echten App gibt es diese Datei nicht.
// Beispiel: xcrun simctl launch booted app.mantaro.test -HTProbe seite
(() => {
  if (!window.HT_PROBE) return;
  const sag = (was, wert) => console.log('PROBE ' + was + ' ' + (typeof wert === 'string' ? wert : JSON.stringify(wert)));
  // Bilder für den App Store: laden.js und beispiel.js machen den Rest, hier nur das Beispiel-Konto einschalten
  if (/^laden\d/.test(window.HT_PROBE)) { window.HT_DEMO = true; window.HT_ART = () => {}; try { localStorage.clear(); localStorage.setItem('ht-onb', '1'); } catch (e) {} addEventListener('load', () => HTNativ.start()); return; }
  addEventListener('error', e => sag('fehler', String(e.message) + ' ' + (e.filename || '') + ':' + e.lineno));
  addEventListener('unhandledrejection', e => sag('abgelehnt', String(e.reason && e.reason.message || e.reason)));
  try {
    const d = window.HT_PROBE_DATEN; d.cfg.ok = { v: 9, t: Date.now() };
    localStorage.setItem('heimtraining-v1', JSON.stringify(d)); localStorage.setItem('heimtraining-v1:guest', '1'); localStorage.setItem('ht-onb', '1'); localStorage.setItem('heimtraining-seen', '999');
  } catch (e) { sag('speicher', String(e)); }
  // Mitschreiben, was von Apples Leiste ankommt und auf welcher Seite die App danach steht. Der Tipptest liest die Zeile mit
  const zeile = []; let letzte = '';
  for (const n of ['tipp', 'wahl']) { const L = HTNativ.leiste, alt = L[n].bind(L); L[n] = f => alt(k => { zeile.push(n + ' ' + k); sag(n, k); try { f(k); } catch (e) { zeile.push('Fehler ' + e.message); sag('fehler', String(e.stack || e)); } }); }
  addEventListener('load', async () => {
    if (window.HT_PROBE === 'seite') {
      const z = document.createElement('p'); z.style.cssText = 'position:fixed;left:8px;top:2px;z-index:99999;font:9px sans-serif;color:#888;pointer-events:none;max-width:120px'; document.body.append(z);
      setInterval(() => { const h = document.querySelector('#view h1'), t = 'Seite ' + (h ? h.textContent.trim() : ''); if (t !== letzte) { letzte = t; z.textContent = t; } z.dataset.l = zeile.join(', '); const g = zeile.slice(-2).join(', '); if (z.nextSibling && z.nextSibling.textContent !== g) z.nextSibling.textContent = g; }, 300);
      const y = z.cloneNode(); y.style.top = '14px'; z.after(y);
    }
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
    await kann('karte', async () => (await HTNativ.karte.bild({ teile: [{ c: '#0a84ff', p: [52.47, 13.40, 52.48, 13.41] }], start: [52.47, 13.40], ende: [52.48, 13.41], b: 300, h: 200, dunkel: false })).length);
    await kann('worker', () => new Promise((ok, no) => { const w = new Worker('ki/arbeiter2.js'); w.onerror = e => no(new Error(e.message || 'Fehler')); setTimeout(() => { w.terminate(); ok('startet'); }, 1500); }));
    await kann('wasm', async () => { const r = await fetch('ki/ort-wasm-simd-threaded.wasm'); const m = await WebAssembly.compile(await r.arrayBuffer()); return r.headers.get('content-type') + ', ' + WebAssembly.Module.exports(m).length + ' Teile'; });
    sag('fertig', 'ja');
  });
})();
