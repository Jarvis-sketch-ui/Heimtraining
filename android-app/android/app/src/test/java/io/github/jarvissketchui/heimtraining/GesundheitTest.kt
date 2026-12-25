package io.github.jarvissketchui.heimtraining

import androidx.health.connect.client.HealthConnectClient
import androidx.health.connect.client.records.HeartRateVariabilityRmssdRecord
import androidx.health.connect.client.records.metadata.Metadata
import androidx.health.connect.client.response.ReadRecordsResponse
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.runBlocking
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test
import java.lang.reflect.Proxy
import java.time.Instant
import java.time.LocalDate
import java.time.ZoneId

class GesundheitTest {
    /** Antwortet auf jede Anfrage mit einem Wert und dem nächsten Eintrag aus zeichen */
    private fun lies(vararg zeichen: String?): Pair<Int, Int> {
        var n = 0; val r = HeartRateVariabilityRmssdRecord(Instant.EPOCH, null, 40.0, Metadata.manualEntry())
        val k = Proxy.newProxyInstance(javaClass.classLoader, arrayOf(HealthConnectClient::class.java)) { _, m, _ ->
            if (m.name != "readRecords") null else { if (n >= 50) throw CancellationException("hört nicht auf"); ReadRecordsResponse(listOf(r), zeichen.getOrElse(n++) { zeichen.last() }) }
        } as HealthConnectClient
        val l = runBlocking { GesundheitPlugin().alle(k, HeartRateVariabilityRmssdRecord::class, Instant.EPOCH, Instant.now()) }
        return n to l.size
    }

    // Android 14 und neuer nennt das Ende null, Android 13 und älter ""
    @Test fun hoertNachDerLetztenSeiteAuf() { assertEquals(1 to 1, lies("")); assertEquals(1 to 1, lies(null)); assertEquals(3 to 3, lies("a", "b", "")) }

    @Test fun liestNichtsVorDenDreissigTagen() {
        val z = ZoneId.of("Europe/Berlin"); val jetzt = Instant.parse("2026-12-24T15:30:00Z"); val heute = LocalDate.of(2026, 12, 24); val tag = 86400L
        // gerade erst erlaubt oder unbekannt: 30 Tage, der angeschnittene erste Tag fällt weg
        for (ab in listOf(0L, jetzt.minusSeconds(30 * tag).toEpochMilli())) {
            val f = GesundheitPlugin.frueh(ab, jetzt); assertEquals(jetzt.minusSeconds(30 * tag), f)
            for (t in listOf(1, 3, 30, 200)) assertFalse("$t Tage", GesundheitPlugin.vonTag(t, heute, f, z).atStartOfDay(z).toInstant().isBefore(f))
            assertEquals(LocalDate.of(2026, 11, 25), GesundheitPlugin.vonTag(200, heute, f, z)); assertEquals(LocalDate.of(2026, 12, 22), GesundheitPlugin.vonTag(3, heute, f, z))
        }
        // vor 60 Tagen erlaubt: dann darf die App bis 30 Tage vor diesen Tag zurück
        val f = GesundheitPlugin.frueh(jetzt.minusSeconds(90 * tag).toEpochMilli(), jetzt); assertEquals(jetzt.minusSeconds(90 * tag), f); assertEquals(heute.minusDays(69), GesundheitPlugin.vonTag(70, heute, f, z))
    }

    @Test fun fragtNurNachBenutztenRechten() {
        assertEquals(10, GesundheitPlugin.LESEN.size); assertEquals(4, GesundheitPlugin.SCHREIBEN.size)
        assertFalse(GesundheitPlugin.LESEN.any { "VO2" in it || "CALORIES" in it }); assertTrue(GesundheitPlugin.SCHREIBEN.any { "CALORIES" in it })
    }
}
