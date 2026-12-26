/* Start der App. START.weg() spielt den letzten Flügelschlag, öffnet die App und räumt auf. Mehrfach rufen schadet nicht.
   START.nach(f) führt f erst aus, wenn der Manta wirklich auf dem Bildschirm steht. */
(() => {
  const el = document.getElementById('start'), N = window.HTNativ, t0 = performance.now(), DAUER = 880, MIN = 160;
  const nativ = b => { try { if (N && N.start) N.start(b); } catch (e) {} };
  let los = false;
  const fertig = () => { if (el.parentNode) { el.remove(); nativ(); } };
  // Ablauf eines Teils: [Zeitpunkt 0 bis 1, Wert, Kurve bis zum nächsten Punkt]. Keine Verzögerungen, sonst wartet das iPhone auf das Hauptprogramm
  const lauf = (e, was, punkte, dauer = DAUER) => e.animate(punkte.map(([offset, wert, easing = 'linear']) => ({ offset, [was]: wert, easing })), { duration: dauer, fill: 'both' });
  const WEICH = 'cubic-bezier(.37,0,.63,1)', HOLT = 'cubic-bezier(.3,.1,.5,1)', SCHLAG = 'cubic-bezier(.4,0,.35,1)';

  function ruhig() { const a = lauf(el, 'opacity', [[0, 1, 'ease-in-out'], [1, 0]], 250); a.onfinish = fertig; setTimeout(fertig, 600); }

  function schlag() {
    const $ = s => el.querySelector(s), alle = s => [...el.querySelectorAll(s)], w = el.clientWidth, h = el.clientHeight;
    // Erst alles ablesen, dann erst etwas ändern: So geht jedes Gelenk genau von da weiter, wo es gerade steht
    const teile = alle('.g').map(e => { const n = +e.className.slice(-1), m = new DOMMatrixReadOnly(getComputedStyle(e).transform); return { e, n, m, s: e.className.includes('s') }; });
    const hebt = $('.hebt'), y = new DOMMatrixReadOnly(getComputedStyle(hebt).transform).f, licht = $('.licht'), hell = getComputedStyle(licht).opacity;
    const G = 180 / Math.PI, r = v => +v.toFixed(3);
    for (const { e, n, m, s } of teile) {
      e.style.animation = 'none';
      if (s) { const q = (a, k) => `scaleY(${r(k)}) skewX(${r(a)}deg)`, v = .05 * n; lauf(e, 'transform', [[0, q(Math.atan(m.c) * G, m.d), HOLT], [.2 + v, q([-1, -3, -4][n], 1), SCHLAG], [.46 + v, q([2, 5, 7][n], 1.04), WEICH], [.88, q([-1, -2, -3][n], 1.02)], [1, q(0, 1)]]); }
      else { const q = (a, k) => `scaleX(${r(k)}) skewY(${r(a)}deg)`, v = .11 * n / 7; lauf(e, 'transform', [[0, q(Math.atan(m.b) * G, m.a), HOLT], [.2 + v, q([-7, -6, -5.4, -5, -4.8, -4.6, -4.4, -4][n], .985), SCHLAG], [.45 + v, q([13, 9.5, 8, 7, 6, 5, 4.4, 3.6][n], .965), WEICH], [.86 + v, q([-3, -2.6, -2.2, -2, -1.8, -1.6, -1.4, -1.2][n], .995), WEICH], [1, q([-2.4, -2.2, -2, -1.9, -1.8, -1.6, -1.4, -1.2][n], .995)]]); }
    }
    hebt.style.animation = 'none'; lauf(hebt, 'transform', [[0, `translateY(${r(y)}px)`, WEICH], [.3, 'translateY(0px)'], [1, 'translateY(0px)']]);
    // Der Manta duckt sich kurz, dann trägt ihn der Schlag nach oben und auf uns zu
    const hoch = h / 2 + 125;
    lauf($('.flug'), 'transform', [[0, 'translateY(0px) scale(1)', WEICH], [.24, 'translateY(9px) scale(.955)', 'cubic-bezier(.5,0,.72,.72)'], [1, `translateY(${-hoch}px) scale(2.1)`]]);
    // Die Welle geht unter seinem Bauch auf. Kasten und Flächen haben dieselbe Kurve, deshalb bleiben sie immer Kante an Kante
    const A = .34, KURVE = 'cubic-bezier(.33,.12,.55,1)', k = Math.hypot(w, h) / 2 / (.56 * 160) * 1.03, F = alle('.blende b'), R = alle('.ring b');
    const auf = (e, f) => lauf(e, 'transform', [[0, f(.004)], [A, f(.004), KURVE], [1, f(k)]]);
    const p = (v, z) => r(z * (v * 160 - 1)) + 'px', lage = (e, l, t, b, c) => Object.assign(e.style, { left: l + 'px', top: t + 'px', width: b + 'px', height: c + 'px' });
    lage(F[1], -w, -h, 2 * w, h); lage(F[2], -w, 0, 2 * w, h); lage(F[3], -w, -h, w, 2 * h); lage(F[4], 0, -h, w, 2 * h);
    auf(F[0], v => `scale(${r(v)})`); auf(F[1], v => `translateY(${p(v, -1)})`); auf(F[2], v => `translateY(${p(v, 1)})`); auf(F[3], v => `translateX(${p(v, -1)})`); auf(F[4], v => `translateX(${p(v, 1)})`);
    auf(R[0], v => `scale(${r(v)})`); lauf(R[0], 'opacity', [[0, 0], [A, 0], [A + .08, 1], [.7, .8, 'ease-in'], [1, 0]]);
    lauf(R[1], 'transform', [[0, 'scale(.004)'], [A + .12, 'scale(.004)', KURVE], [1, `scale(${r(k * .62)})`]]); lauf(R[1], 'opacity', [[0, 0], [A + .12, 0], [A + .24, .8, 'ease-in-out'], [1, 0]]);
    lauf(licht, 'opacity', [[0, hell], [A, hell, 'ease-in-out'], [.85, 0], [1, 0]]);
    const ende = lauf($('.nacht'), 'opacity', [[0, 1], [A, 1], [A + .02, 0], [1, 0]]);
    el.classList.add('auf'); ende.onfinish = fertig; setTimeout(fertig, DAUER + 900);
  }

  function weg() {
    if (los || !el) return; los = true;
    setTimeout(() => { let still = document.hidden || !el.animate; try { still = still || matchMedia('(prefers-reduced-motion:reduce)').matches; } catch (e) {} if (!el.animate) return fertig(); try { still ? ruhig() : schlag(); } catch (e) { fertig(); } }, Math.max(0, MIN - (performance.now() - t0)));
  }
  // Sicherung: nach 8 Sekunden geht es ohne Ruf weiter, sobald die Seite ganz gelesen ist
  const wache = () => { if (!los) document.readyState === 'loading' ? setTimeout(wache, 400) : weg(); };
  setTimeout(wache, 8000);
  const nach = f => { let da = false; const ab = () => { if (!da) { da = true; f(); } }; requestAnimationFrame(() => requestAnimationFrame(() => setTimeout(ab))); setTimeout(ab, 300); };
  if (el) nativ(true);
  window.START = { weg, nach };
})();
