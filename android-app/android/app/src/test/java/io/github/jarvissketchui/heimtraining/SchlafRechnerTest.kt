package io.github.jarvissketchui.heimtraining

import io.github.jarvissketchui.heimtraining.SchlafRechner.Sitzung
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test
import java.time.Instant
import java.time.LocalDate
import java.time.LocalDateTime
import java.time.ZoneId

class SchlafRechnerTest {
    private val z = ZoneId.of("Europe/Berlin"); private val tag = LocalDate.of(2026, 12, 24)
    private fun i(s: String): Instant = LocalDateTime.parse(s).atZone(z).toInstant()
    private fun p(a: String, b: String, art: Int) = Triple(i(a), i(b), art)

    @Test fun nachtMitPhasen() {
        val n = SchlafRechner.nacht(listOf(Sitzung("uhr", i("2026-12-23T22:40"), i("2026-12-24T07:00"), listOf(p("2026-12-23T22:40", "2026-12-23T23:00", 1), p("2026-12-23T23:00", "2026-12-24T02:00", 4), p("2026-12-24T02:00", "2026-12-24T03:30", 5), p("2026-12-24T03:30", "2026-12-24T03:45", 1), p("2026-12-24T03:45", "2026-12-24T05:15", 6), p("2026-12-24T05:15", "2026-12-24T06:45", 4), p("2026-12-24T06:45", "2026-12-24T07:00", 1)))), tag, z)!!
        assertEquals(7.5, n.stunden, .01); assertEquals(-60, n.eingeschlafen); assertEquals(6 * 60 + 45, n.aufgewacht); assertEquals(15, n.wach); assertEquals(90, n.tief); assertEquals(90, n.rem); assertEquals(270, n.leicht); assertTrue(n.phasen)
    }

    @Test fun ohnePhasenZaehltDieGanzeZeit() { val n = SchlafRechner.nacht(listOf(Sitzung("a", i("2026-12-24T00:30"), i("2026-12-24T08:00"), emptyList())), tag, z)!!; assertEquals(7.5, n.stunden, .01); assertEquals(30, n.eingeschlafen); assertEquals(480, n.aufgewacht); assertTrue(!n.phasen) }

    @Test fun zweiAppsZaehlenNichtDoppelt() {
        val a = Sitzung("fit", i("2026-12-23T23:00"), i("2026-12-24T07:30"), emptyList()); val b = Sitzung("samsung", i("2026-12-23T23:10"), i("2026-12-24T07:10"), listOf(p("2026-12-23T23:10", "2026-12-24T07:10", 4)))
        val n = SchlafRechner.nacht(listOf(a, b), tag, z)!!; assertEquals(8.0, n.stunden, .01); assertTrue(n.phasen)
    }

    @Test fun geteilteNachtWirdVerbunden() {
        val n = SchlafRechner.nacht(listOf(Sitzung("a", i("2026-12-23T23:00"), i("2026-12-24T03:00"), emptyList()), Sitzung("a", i("2026-12-24T03:40"), i("2026-12-24T07:00"), emptyList())), tag, z)!!; assertEquals(7.3, n.stunden, .01); assertEquals(-60, n.eingeschlafen); assertEquals(420, n.aufgewacht)
    }

    @Test fun mittagsschlafVerfaelschtDieNachtNicht() {
        val n = SchlafRechner.nacht(listOf(Sitzung("a", i("2026-12-23T23:00"), i("2026-12-24T07:00"), emptyList()), Sitzung("a", i("2026-12-24T14:00"), i("2026-12-24T15:10"), emptyList())), tag, z)!!; assertEquals(8.0, n.stunden, .01); assertEquals(420, n.aufgewacht)
    }

    @Test fun zuKurzIstKeineNacht() = assertNull(SchlafRechner.nacht(listOf(Sitzung("a", i("2026-12-24T13:00"), i("2026-12-24T13:30"), emptyList())), tag, z))
}
