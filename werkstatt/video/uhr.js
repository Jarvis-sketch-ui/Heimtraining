// Eigene Uhr für die App-Aufnahme: Zeit läuft nur, wenn __uhr.schritt() gerufen wird. So wird jedes Bild genau berechnet und nichts ruckelt.
(() => {
  const START = __START__, D = Date, warte = window.setTimeout.bind(window);
  let jetzt = 0, nr = 1, zeit = new Map(), bild = new Map();
  class Datum extends D { constructor(...a) { if (a.length) super(...a); else super(START + jetzt); } static now() { return Math.floor(START + jetzt); } }
  window.Date = Datum; performance.now = () => jetzt;
  const neu = (f, ms, a, wdh) => { const id = nr++; zeit.set(id, { t: jetzt + Math.max(1, +ms || 0), f, a, wdh: wdh ? Math.max(4, +ms || 0) : 0 }); return id; };
  window.setTimeout = (f, ms, ...a) => neu(f, ms, a, false); window.setInterval = (f, ms, ...a) => neu(f, ms, a, true);
  window.clearTimeout = window.clearInterval = id => { zeit.delete(id); };
  window.requestAnimationFrame = f => { const id = nr++; bild.set(id, f); return id; }; window.cancelAnimationFrame = id => { bild.delete(id); };
  window.requestIdleCallback = f => neu(() => f({ didTimeout: false, timeRemaining: () => 9 }), 1, [], false); window.cancelIdleCallback = id => { zeit.delete(id); };
  const ruf = (f, a) => { try { typeof f === 'function' ? f(...a) : 0; } catch (e) { console.error('Uhr:', e && e.message); } };
  // Übergänge und Animationen aus dem CSS laufen mit derselben Uhr
  const gesehen = new WeakSet();
  const css = ms => {
    for (const a of document.getAnimations()) {
      try {
        if (!gesehen.has(a)) { gesehen.add(a); a.pause(); if (a.currentTime == null) a.currentTime = 0; }
        const e = a.effect.getComputedTiming().endTime, t = (+a.currentTime || 0) + ms;
        if (isFinite(e) && t >= e) a.finish(); else a.currentTime = t;
      } catch (e) {}
    }
    document.querySelectorAll('svg').forEach(s => { if (!s.querySelector('animateTransform,animate')) return; s.__t = (s.__t || 0) + ms / 1000; s.pauseAnimations(); s.setCurrentTime(s.__t); });
  };
  window.__uhr = {
    async schritt(ms) {
      const ziel = jetzt + ms;
      for (let n = 0; n < 500; n++) { let id = 0, b = null; for (const [i, z] of zeit) if (z.t <= ziel && (!b || z.t < b.t)) { id = i; b = z; } if (!b) break; jetzt = Math.max(jetzt, b.t); if (b.wdh) b.t = jetzt + b.wdh; else zeit.delete(id); ruf(b.f, b.a); await null; }
      jetzt = ziel; const l = [...bild.values()]; bild.clear(); l.forEach(f => ruf(f, [jetzt])); await null; css(ms); return jetzt;
    },
    async vor(ms) { for (let i = 0; i < ms; i += 50) { await this.schritt(50); await new Promise(r => warte(r, 4)); } }
  };
})();
// Zufall ist jedes Mal gleich: gleiche Beispieldaten in jedem Video
(() => { let a = 20; Math.random = () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; })();
try { localStorage.setItem('ht-onb', '1'); localStorage.setItem('heimtraining-seen', '999'); } catch (e) {}
