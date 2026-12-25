"""Macht die Musik selbst, nur mit Rechnen (numpy). Keine fremden Töne. Jeder Tag klingt etwas anders, weil Tonart, Akkorde,
Tempo und Muster aus Datum und Thema gewählt werden. Schnitte liegen immer auf einem Schlag."""
import hashlib, json, re, subprocess, wave
import numpy as np
SR = 48000
TEMPI = [(100, 18), (90, 20), (112.5, 16), (120, 15)]          # Schläge je Minute, Bilder je Schlag bei 30 Bildern je Sekunde
FOLGEN = [[0, 5, 3, 4], [0, 3, 5, 4], [5, 3, 0, 4], [0, 4, 5, 3], [3, 0, 4, 5]]   # Stufen in Dur, warm und positiv
DUR = [0, 2, 4, 5, 7, 9, 11]

def wahl(saat): return np.random.default_rng(int(hashlib.sha256(saat.encode()).hexdigest()[:12], 16))
def tempo(saat): return TEMPI[int(wahl(saat + '|tempo').integers(len(TEMPI)))]
def hz(n): return 440 * 2 ** ((n - 69) / 12)
def stufe(grund, k): return grund + 12 * (k // 7) + DUR[k % 7]
def tief(x, f):                                               # weicher Tiefpass über die Fourier-Reihe
    X = np.fft.rfft(x); q = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(X / (1 + (q / f) ** 4) ** .5, len(x))

def musik(dauer, schnitte, tipps, saat, bpm):
    r = wahl(saat); n = int(dauer * SR); L, R, hall = np.zeros(n + SR), np.zeros(n + SR), np.zeros(n + SR); schlag = 60 / bpm
    grund = int(r.integers(55, 62)); folge = FOLGEN[int(r.integers(len(FOLGEN)))]; art = int(r.integers(3)); muster = [[0, 2, 4, 2, 7, 4, 2, 4], [0, 4, 2, 4, 7, 4, 9, 7], [4, 2, 0, 2, 4, 7, 4, 2], [7, 4, 2, 0, 2, 4, 2, 4]][int(r.integers(4))]
    beat = schnitte[0] if schnitte else 0; ende = schnitte[-1] if schnitte else dauer    # Schlagzeug ab dem ersten Schnitt, am Schluss klingt es aus
    def rein(t, x, laut, pan=0., h=0.):
        i = int(t * SR); 
        if i < 0 or i >= n: return
        x = x[:len(L) - i] * laut; L[i:i + len(x)] += x * (1 - max(0, pan)); R[i:i + len(x)] += x * (1 + min(0, pan)); hall[i:i + len(x)] += x * h
    t4 = 4 * schlag; k = 0; t = 0.
    while t < dauer:
        akk = folge[k % 4]; d = min(t4, dauer - t) + .9; z = np.arange(int(d * SR)) / SR; an = np.minimum(1, z / .35) * np.minimum(1, np.maximum(0, (d - z) / .8))
        for m, q in enumerate((0, 2, 4, 6 if art == 1 else 7)):   # Fläche: leicht verstimmte weiche Töne
            f = hz(stufe(grund, akk + q)); x = sum(np.sin(2 * np.pi * f * v * z + p) + .28 * np.sin(4 * np.pi * f * v * z) + .1 * np.sin(6 * np.pi * f * v * z) for v, p in ((.9975, 0), (1.0025, 1.7)))
            rein(t, x * an * (1 + .12 * np.sin(2 * np.pi * z / t4 + m)), .05, (-.5, .3, -.2, .5)[m], .5)
        for b in range(4):                                       # Bass
            if t + b * schlag >= dauer - .1 or (b in (1, 3) and art == 2): continue
            z = np.arange(int(schlag * .95 * SR)) / SR; f = hz(stufe(grund, akk) - 24); hh = 1 if t + b * schlag >= beat and t < ende else .45
            rein(t + b * schlag, (np.sin(2 * np.pi * f * z) + .35 * np.sin(4 * np.pi * f * z) + .12 * np.sin(6 * np.pi * f * z)) * np.minimum(1, z / .012) * np.exp(-z * 2.6), .23 * hh)
        for a in range(8):                                       # gezupfte Töne
            u = t + a * schlag / 2
            if u >= ende - .02 or (u < beat and a % 2): continue
            z = np.arange(int(.9 * SR)) / SR; f = hz(stufe(grund + 12, akk + muster[a]) if muster[a] < 9 else stufe(grund + 12, akk + 7)); klang = [(1, .35, .12), (1, .1, .3), (1, .55, .25)][art]
            x = sum(g * np.sin(2 * np.pi * f * (i + 1) * z) * np.exp(-z * (6 + 5 * i)) for i, g in enumerate(klang)) * np.minimum(1, z / .004); rein(u, x, .085 * (1 if a % 2 == 0 else .7), .45 * (-1) ** a, .55)
        t += t4; k += 1
    z = np.arange(int(.32 * SR)) / SR; kick = np.sin(2 * np.pi * (46 * z + 95 * (1 - np.exp(-z * 34)) / 34)) * np.exp(-z * 11); rausch = r.standard_normal(SR); hoch = rausch - tief(rausch, 5200); mitte_r = tief(rausch - tief(rausch, 900), 4200)
    z = np.arange(int(.07 * SR)) / SR; hat = hoch[:len(z)] * np.exp(-z * 62); z = np.arange(int(.22 * SR)) / SR; klatsch = mitte_r[:len(z)] * np.exp(-z * 24)
    b = 0
    while b * schlag < dauer:
        u = b * schlag
        if beat - .01 <= u < ende - .01:
            rein(u, kick, .5) if (b % 2 == 0 or art == 0) else None
            if b % 2: rein(u, klatsch, .1, .1, .5)
            rein(u + schlag / 2, hat, .055, .35); rein(u + schlag / 4, hat, .02, -.4); rein(u + schlag * .75, hat, .024, -.3)
        b += 1
    for c in schnitte:                                           # leises Rauschen in jeden Schnitt hinein
        z = np.arange(int(.62 * SR)) / SR; w = mitte_r[:len(z)] * np.where(z < .5, (z / .5) ** 3, np.maximum(0, 1 - (z - .5) / .12)); rein(c - .5, w, .075, 0, .35)
    for c in tipps:                                              # Tippen in der App
        z = np.arange(int(.09 * SR)) / SR; rein(c, np.sin(2 * np.pi * (1250 * z - 2600 * z * z)) * np.exp(-z * 52) * np.minimum(1, z / .001), .16, .1, .3)
    for i, q in enumerate((0, 2, 4, 7)):                         # Schlussakkord perlt aus
        z = np.arange(int(2.6 * SR)) / SR; f = hz(stufe(grund + 12, q)); rein(ende + i * .09, (np.sin(2 * np.pi * f * z) + .22 * np.sin(4 * np.pi * f * z)) * np.exp(-z * 2) * np.minimum(1, z / .004), .13, (-.4, .2, -.1, .4)[i], .7)
    m = int(1.7 * SR); e = np.exp(-np.arange(m) / SR * 3.6); lang = len(hall) + m
    for ziel, s in ((L, 1), (R, 2)):
        ir = tief(np.random.default_rng(s).standard_normal(m), 4800) * e; ir /= np.sqrt((ir ** 2).sum()); ziel += np.fft.irfft(np.fft.rfft(hall, lang) * np.fft.rfft(ir, lang), lang)[:len(ziel)] * .5
    s = np.stack([L[:n], R[:n]], 1); s *= np.minimum(1, np.arange(n) / (.03 * SR))[:, None] * np.minimum(1, (n - np.arange(n)) / (.7 * SR))[:, None]
    s = np.tanh(s / (np.abs(s).max() * .62)); return s * .8

def schreibe(pfad, s):
    with wave.open(pfad, 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(s, -1, 1) * 32767).astype('<i2').tobytes())
def messen(pfad, ziel='I=-14:TP=-1.5:LRA=11'):
    o = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', pfad, '-vn', '-af', f'loudnorm={ziel}:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return json.loads(re.search(r'\{[^{}]*\}\s*$', o).group(0))
def mischen(roh, fertig):
    """Bringt die Musik auf −14 LUFS, ohne zu übersteuern (zweimal gemessen)."""
    m = messen(roh); f = f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true"
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', roh, '-af', f, '-ar', str(SR), fertig], check=True)
