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
  const TABS = [{ k: 'today', n: 'Heute', s: 'checkmark.circle.fill' }, { k: 'plan', n: 'Plan', s: 'calendar' }, { k: 'food', n: 'Essen', s: 'fork.knife' }, { k: 'coach', n: 'Coach', s: 'bubble.left.and.text.bubble.right.fill' }, { k: 'stats', n: 'Fortschritt', s: 'chart.bar.fill' }];
  const PUNKTE = [{ k: 'lauf', n: 'Lauf starten', s: 'figure.run' }, { k: 'gewicht', n: 'Gewicht eintragen', s: 'scalemass.fill' }, { k: 'hilfe', n: 'Hilfe', s: 'questionmark.circle' }, { n: 'Aussehen', s: 'circle.lefthalf.filled', punkte: [{ k: 'auto', n: 'Automatisch', an: true }, { k: 'hell', n: 'Hell' }, { k: 'dunkel', n: 'Dunkel' }] }, { k: 'mehr', n: 'Alle Einstellungen', s: 'gearshape' }, { k: 'aus', n: 'Abmelden', s: 'rectangle.portrait.and.arrow.right', rot: true }];
  addEventListener('load', async () => {
    const L = HTNativ.leiste, root = document.documentElement, css = document.createElement('style');
    css.textContent = '#nav,#gear,#qm{display:none!important}#view{padding-bottom:calc(var(--leiste-unten,83px) + 16px)!important}'; document.head.append(css);
    let an = 'today', weg = false;
    const zeig = () => L.zeig({ tabs: TABS, an, dunkel: root.dataset.mode === 'dark', akzent: getComputedStyle(root).getPropertyValue('--acc').trim() || '#0a84ff', weg });
    L.tipp(k => { sag('tipp', k); an = k; const b = document.querySelector('#nav [data-v="' + k + '"], #nav [data-tab="' + k + '"], #nav [data-t="' + k + '"]'); if (b) b.click(); zeig(); });
    L.wahl(k => { sag('wahl', k); if (k === 'hilfe') { weg = true; zeig(); setTimeout(() => { weg = false; zeig(); }, 2500); } if (['meer', 'sonne', 'mensch'].includes(k)) HTNativ.symbol(k).then(() => sag('symbol', k), e => sag('symbol-fehler', String(e && e.message))); });
    new MutationObserver(zeig).observe(root, { attributes: true, attributeFilter: ['data-mode'] });
    await zeig(); await L.menue({ punkte: window.HT_PROBE === 'symbol' ? ['meer', 'sonne', 'mensch'].map(k => ({ k, n: k })) : PUNKTE, titel: 'Schnellmenü' });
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
