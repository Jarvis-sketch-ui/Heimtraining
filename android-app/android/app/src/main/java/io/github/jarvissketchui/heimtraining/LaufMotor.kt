package io.github.jarvissketchui.heimtraining

import kotlin.math.PI
import kotlin.math.abs
import kotlin.math.cos
import kotlin.math.floor
import kotlin.math.hypot
import kotlin.math.max
import kotlin.math.min
import kotlin.math.roundToInt

/**
 * Macht aus GPS-Punkten Strecke, Zeit und Kilometerzeiten.
 * Rechnet genau wie der Lauf-Motor in der Web-App (LM). Ein Test vergleicht beide mit denselben Punkten.
 */
class LaufMotor(private val auto: Boolean = true) {
    var m = 0.0; private set
    var ms = 0.0; private set
    var autoPause = false; private set
    var pause = false; private set
    val km = ArrayList<Int>()

    private var tl = 0.0
    private var o: DoubleArray? = null
    private var ax: DoubleArray? = null
    private var ay: DoubleArray? = null
    private var anker: DoubleArray? = null
    private var ruhe = doubleArrayOf(0.0, 0.0)
    private var aus = 0
    private var zur = 0
    private val fen = ArrayDeque<DoubleArray>()
    private var letzt: Double? = null
    private var sv = 0.0
    private var lv = -1.0
    private var qv = 0.0
    private var qp = 0.0

    fun setzePause(an: Boolean) {
        pause = an
        if (!an) { anker = null; fen.clear(); autoPause = false }
    }

    private fun achse(a: DoubleArray, z: Double, r: Double, dt: Double) {
        if (dt != 0.0) {
            val q = .35; val d2 = dt * dt
            a[0] += a[1] * dt; a[2] += dt * (2 * a[3] + dt * a[4]) + q * d2 * d2 / 4; a[3] += dt * a[4] + q * d2 * dt / 2; a[4] += q * d2
        }
        val s = a[2] + r; val k0 = a[2] / s; val k1 = a[3] / s; val e = z - a[0]
        a[0] += k0 * e; a[1] += k1 * e
        val p2 = a[2]; val p3 = a[3]
        a[2] -= k0 * p2; a[3] -= k0 * p3; a[4] -= k1 * p3
    }

    /** @return false, wenn der Punkt zu ungenau war und nicht zählt */
    fun punkt(t: Double, lat: Double, lon: Double, acc0: Double?, spd: Double?): Boolean {
        val acc = acc0 ?: 20.0
        if (!lat.isFinite() || !lon.isFinite() || acc > ACC) return false
        // Uhr wurde zurückgestellt: ab dem dritten Punkt neu ansetzen, sonst zählt nichts mehr
        if (tl != 0.0 && t < tl - 10000) { if (++zur < 3) return false; tl = 0.0; ax = null; anker = null; fen.clear() }
        zur = 0
        if (tl != 0.0 && t - tl < 400) return false
        val n = o ?: doubleArrayOf(lat, lon, 111320 * cos(lat * PI / 180), 110574.0).also { o = it }
        val x0 = (lon - n[1]) * n[2]; val y0 = (lat - n[0]) * n[3]
        val dt = if (tl != 0.0) (t - tl) / 1000 else 0.0
        val r = max(9.0, acc * acc * .6)
        val a = ax; val b = ay
        if (a == null || b == null || dt > 25) {
            ax = doubleArrayOf(x0, 0.0, r, 0.0, 9.0); ay = doubleArrayOf(y0, 0.0, r, 0.0, 9.0); fen.clear(); if (dt > 25) anker = null
            if (autoPause) ruhe = doubleArrayOf(x0, y0) // Lücke in der automatischen Pause zählt nicht als Strecke
        } else if (hypot(x0 - a[0] - a[1] * dt, y0 - b[0] - b[1] * dt) > TEMPO * dt + 3 * acc + 10) {
            if (++aus < 5) return false
            ax = doubleArrayOf(x0, 0.0, r, 0.0, 9.0); ay = doubleArrayOf(y0, 0.0, r, 0.0, 9.0); anker = null; fen.clear(); aus = 0
            if (autoPause) ruhe = doubleArrayOf(x0, y0)
        } else { aus = 0; achse(a, x0, r, dt); achse(b, y0, r, dt) }
        val alt = tl; val x = ax!![0]; val y = ay!![0]; tl = t
        if (pause) { anker = null; fen.clear(); return true }
        fen.addLast(doubleArrayOf(t, x, y)); while (fen.size > 2 && t - fen.first()[0] > 12000) fen.removeFirst()
        val f0 = fen.first(); val fd = t - f0[0]; val weg = hypot(x - f0[1], y - f0[2])
        val hatV = spd != null && spd >= 0 && spd < 12; val v = spd ?: 0.0; val lahm = if (hatV) v < .6 else true
        if (auto && !autoPause && fd >= 9000 && weg < 6 && lahm) {
            autoPause = true; ruhe = doubleArrayOf(x, y); ms = max(0.0, ms - min(fd - (if (alt != 0.0) t - alt else 0.0), 9000.0))
        } else if (autoPause && hypot(x - ruhe[0], y - ruhe[1]) > (if (hatV && v < .8) 25.0 else max(9.0, acc * 1.3))) {
            autoPause = false; anker = ruhe; fen.clear(); fen.addLast(doubleArrayOf(t, x, y))
        }
        if (!autoPause && alt != 0.0) ms += min(t - alt, 25000.0)
        val an = anker
        if (an == null) { anker = doubleArrayOf(x, y); sv = 0.0; lv = if (hatV) v else -1.0; return true }
        if (hatV && lv >= 0 && sv >= 0) sv += (lv + v) / 2 * dt else sv = -1e9
        lv = if (hatV) v else -1.0
        if (autoPause) { sv = 0.0; return true }
        var d = hypot(x - an[0], y - an[1])
        if (d < max(5.0, min(14.0, acc * .9))) return true
        var hatD = false
        if (sv > 0) { qv = qv * .97 + sv; qp = qp * .97 + d; val q = qv / qp; if (q > .84 && q < 1.12) { d = sv; hatD = true } }
        sv = 0.0
        if (!hatD) d *= 1 - min(.045, acc * .0034)
        if (dt > 5) d = min(d, TEMPO * dt + 14) // kurze Lücke: höchstens so weit, wie ein Mensch laufen kann
        val m0 = m; anker = doubleArrayOf(x, y); m += d
        val s = ms / 1000; val s0 = letzt ?: 0.0
        while (floor(m / 1000) > km.size) km.add(jsRund(s0 + (s - s0) * ((km.size + 1) * 1000 - m0) / d))
        letzt = s
        return true
    }

    companion object {
        const val ACC = 35.0
        const val TEMPO = 9.0
        /** Rundet wie Math.round in JavaScript */
        fun jsRund(v: Double): Int = floor(v + .5).toInt()

        fun zeit(s0: Double): String {
            val s = s0.roundToInt(); val h = s / 3600; val m = s % 3600 / 60; val x = s % 60
            return if (h > 0) "%d:%02d:%02d".format(h, m, x) else "%d:%02d".format(m, x)
        }

        fun kmText(m: Double): String = "%.2f".format(java.util.Locale.GERMANY, floor(m / 10) / 100)

        fun tempo(s: Double, m: Double): String = if (m > 100) zeit(s / m * 1000) else "–"

        /** Zeit zum Vorlesen, zum Beispiel „5 Minuten 31“ */
        fun sag(s0: Int): String {
            val h = s0 / 3600; val m = s0 % 3600 / 60; val x = s0 % 60; val t = ArrayList<String>()
            if (h > 0) t.add("$h " + if (h == 1) "Stunde" else "Stunden")
            if (m > 0) t.add("$m " + if (m == 1) "Minute" else "Minuten")
            if (h == 0 && (x > 0 || m == 0)) t.add(if (m == 0) "$x Sekunden" else "$x")
            return t.joinToString(" ")
        }

        fun gleich(a: Double, b: Double, e: Double) = abs(a - b) <= e
    }
}
