package io.github.jarvissketchui.heimtraining

import java.time.Duration
import java.time.Instant
import java.time.LocalDate
import java.time.ZoneId
import kotlin.math.roundToInt

/** Macht aus den Schlafdaten einer Nacht einen Tageswert. Ohne Android-Teile, damit es sich testen lässt. */
object SchlafRechner {
    /** phasen: Beginn, Ende, Art wie in Health Connect (1 wach, 2 schläft, 3 aufgestanden, 4 leicht, 5 tief, 6 REM, 7 wach im Bett) */
    data class Sitzung(val app: String, val von: Instant, val bis: Instant, val phasen: List<Triple<Instant, Instant, Int>>)
    data class Nacht(val von: Instant, val bis: Instant, val stunden: Double, val eingeschlafen: Int, val aufgewacht: Int, val phasen: Boolean, val wach: Int, val rem: Int, val tief: Int, val leicht: Int)

    private fun min(a: Instant, b: Instant) = Duration.between(a, b).toMinutes().toInt().coerceAtLeast(0)
    private fun schlaf(s: Sitzung): Int { val p = s.phasen.filter { it.third in SCHLAEFT }; return if (p.isEmpty()) (if (s.phasen.isEmpty()) min(s.von, s.bis) else 0) else p.sumOf { min(it.first, it.second) } }

    fun nacht(alle: List<Sitzung>, tag: LocalDate, z: ZoneId): Nacht? {
        // je App: Teile mit höchstens 90 Minuten Lücke gehören zusammen
        val kand = alle.groupBy { it.app }.values.mapNotNull { l ->
            val s = l.sortedBy { it.von }; val g = ArrayList<MutableList<Sitzung>>()
            for (x in s) { val q = g.lastOrNull(); val ende = q?.maxOf { it.bis }; if (q != null && ende != null && min(ende, x.von) <= 90 && x.von >= q.first().von) { if (x.von >= ende) q.add(x) } else g.add(mutableListOf(x)) }
            g.maxByOrNull { t -> t.sumOf(::schlaf) }
        }.filter { it.sumOf(::schlaf) >= 60 }
        if (kand.isEmpty()) return null
        // die Aufzeichnung mit echten Schlafphasen gewinnt, sonst die längste
        val b = kand.maxWith(compareBy({ t -> if (t.any { s -> s.phasen.any { it.third in 4..6 } }) 1 else 0 }, { t -> t.sumOf(::schlaf) }))
        val p = b.flatMap { it.phasen }; val von = p.filter { it.third in SCHLAEFT }.minOfOrNull { it.first } ?: b.minOf { it.von }; val bis = p.filter { it.third in SCHLAEFT }.maxOfOrNull { it.second } ?: b.maxOf { it.bis }
        fun art(vararg a: Int) = p.filter { it.third in a && it.second > von && it.first < bis }.sumOf { min(maxOf(it.first, von), minOf(it.second, bis)) }
        val null0 = tag.atStartOfDay(z).toInstant(); fun rel(i: Instant) = (Duration.between(null0, i).seconds / 60.0).roundToInt()
        val m = b.sumOf(::schlaf); val ph = p.any { it.third in 4..6 }
        return Nacht(von, bis, (m / 6.0).roundToInt() / 10.0, rel(von), rel(bis), ph, art(1, 3, 7), art(6), art(5), art(2, 4))
    }

    private val SCHLAEFT = setOf(2, 4, 5, 6)
}
