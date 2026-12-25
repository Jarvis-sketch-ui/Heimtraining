package io.github.jarvissketchui.heimtraining

import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test

/** Der Android-Dienst und die Web-App müssen aus denselben Punkten dasselbe Ergebnis machen. */
class LaufMotorTest {
    private fun datei(n: String) = javaClass.getResourceAsStream("/lauf/$n")!!.bufferedReader().readLines().filter { it.isNotBlank() }

    @Test fun rechnetWieDieWebApp() {
        for (z in datei("soll.txt")) {
            val (name, m, ms, km) = z.split(";"); val l = LaufMotor(true)
            for (r in datei("$name.csv")) { val p = r.split(",").map { it.toDoubleOrNull() ?: Double.NaN }; if (p[1].isNaN()) l.setzePause(p[2] == 1.0) else l.punkt(p[0], p[1], p[2], p[3], p[5].takeIf { !it.isNaN() }) }
            assertEquals("$name Strecke", m.toDouble(), l.m, .01); assertEquals("$name Zeit", ms.toDouble(), l.ms, 1.0); assertEquals("$name Kilometer", km, l.km.joinToString(" "))
        }
    }

    @Test fun unterbrocheneLaeufe() {
        val d = java.nio.file.Files.createTempDirectory("lauf").toFile(); val t = 1_800_000_000_000L; val tag = 86_400_000L; val f = LaufDatei.jetzt(d)
        f.writeText("S,$t,true,true,k5\n1\n"); LaufDatei.weglegen(d); assertTrue(!f.exists())
        f.writeText("S,${t + tag},true,true,\n2\n"); LaufDatei.vorholen(d, t + 2 * tag); assertTrue(f.readText().contains("\n2\n"))
        assertTrue(f.delete()); LaufDatei.vorholen(d, t + 2 * tag); assertTrue(f.readText().contains("\n1\n")) // danach kommt der ältere dran
        LaufDatei.vorholen(d, t + 8 * tag); assertEquals(0, d.listFiles()!!.size); LaufDatei.weglegen(d); f.writeText("kaputt"); LaufDatei.vorholen(d, t); assertTrue(!f.exists()); d.deleteRecursively()
    }

    @Test fun texte() {
        assertEquals("16:36", LaufMotor.zeit(996.0)); assertEquals("1:01:05", LaufMotor.zeit(3665.2)); assertEquals("3,42", LaufMotor.kmText(3426.0)); assertEquals("–", LaufMotor.tempo(20.0, 50.0)); assertEquals("5:00", LaufMotor.tempo(600.0, 2000.0))
        assertEquals("5 Minuten 31", LaufMotor.sag(331)); assertEquals("1 Minute", LaufMotor.sag(60)); assertEquals("1 Stunde 2 Minuten", LaufMotor.sag(3725)); assertEquals("45 Sekunden", LaufMotor.sag(45)); assertEquals("10 Minuten 5", LaufMotor.sag(605))
    }

    @Test fun schlechteWerte() {
        val l = LaufMotor(true); assertTrue(!l.punkt(1e12, Double.NaN, 9.0, 5.0, null)); assertTrue(!l.punkt(1e12, 48.0, 9.0, 90.0, null)); assertTrue(l.punkt(1e12, 48.0, 9.0, null, -1.0)); assertTrue(!l.punkt(1e12 + 100, 48.0, 9.0, 5.0, 3.0)); assertEquals(0.0, l.m, 0.0)
    }
}
