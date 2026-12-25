package io.github.jarvissketchui.heimtraining

import android.app.Application
import android.content.Context
import android.content.Intent
import android.content.pm.PackageInfo
import android.content.pm.PackageManager
import android.location.Location
import android.net.Uri
import android.os.Bundle
import android.webkit.ServiceWorkerClient
import android.webkit.ServiceWorkerController
import android.webkit.ServiceWorkerWebSettings
import androidx.test.core.app.ApplicationProvider
import com.getcapacitor.JSObject
import com.getcapacitor.PluginCall
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Before
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.Robolectric
import org.robolectric.RobolectricTestRunner
import org.robolectric.Shadows.shadowOf
import org.robolectric.annotation.Config
import org.robolectric.annotation.Implementation
import org.robolectric.annotation.Implements
import org.robolectric.shadows.ShadowLooper
import org.robolectric.shadows.ShadowTextToSpeech
import org.robolectric.shadows.ShadowWebView
import java.util.Locale

/** Läuft mit nachgebautem Android (Robolectric), ohne Handy */
@RunWith(RobolectricTestRunner::class)
@Config(sdk = [34], shadows = [OhneServiceWorker::class])
class AppTest {
    private val c: Context = ApplicationProvider.getApplicationContext()
    private val std = 3600_000L

    @Before fun vorher() {
        ShadowWebView.setCurrentWebViewPackage(PackageInfo().apply { packageName = "com.google.android.webview"; versionName = "142.0.0.0" })
        shadowOf(c as Application).grantPermissions("android.permission.POST_NOTIFICATIONS", "android.permission.ACCESS_FINE_LOCATION", "android.permission.ACCESS_COARSE_LOCATION")
        LaufService.datei(c).delete(); LaufService.altdatei(c).delete(); LaufService.punkte.clear(); MainActivity.wunsch = ""
    }

    private fun warte(n: Int = 10) = repeat(n) { ShadowLooper.idleMainLooper(); Thread.sleep(20) }

    /** Ein unterbrochener Lauf mit etwa 3 Metern pro Sekunde */
    private fun leg(vorMs: Long, n: Int, ziel: String = ""): Long {
        val s = System.currentTimeMillis() - vorMs; val f = LaufService.datei(c); f.parentFile!!.mkdirs()
        f.writeText("S,$s,true,true,$ziel\n" + (0 until n).joinToString("\n") { "${s + it * 1000}.0,${48.77 + it * 2.7e-5},9.18,6.0,250.0,3.0" } + "\n"); f.setLastModified(s + n * 1000L); return s
    }

    @Test fun unterbrochenerLaufBleibtEineWoche() {
        for (t in listOf(1L, 15L, 7 * 24L)) { leg(t * std, 1800); assertEquals("nach $t Stunden", 1800, LaufService.rest(c)?.second?.size) }
        leg(20 * 24 * std, 1800); assertNull(LaufService.rest(c)); assertFalse(LaufService.datei(c).exists())
    }

    @Test fun altenLaufWeiterlaufen() {
        val s = leg(40 * std, 600, "k5"); val l = Robolectric.buildService(LaufService::class.java).create()
        l.get().onStartCommand(Intent(LaufService.START).putExtra("fort", true), 0, 1); warte(3)
        assertTrue(LaufService.laeuft); assertEquals(s, LaufService.start); assertEquals("k5", LaufService.ziel); assertEquals(600, LaufService.punkte.size); assertFalse(LaufService.pausiert); l.destroy()
    }

    @Test fun pausierterLaufBleibtPausiert() {
        leg(std, 600); val l = Robolectric.buildService(LaufService::class.java).create()
        l.get().onStartCommand(Intent(LaufService.START).putExtra("fort", true).putExtra("pause", true), 0, 1); warte(3); assertTrue(LaufService.laeuft); assertTrue(LaufService.pausiert); l.destroy()
    }

    @Test fun neuerLaufUeberschreibtDenAltenNicht() {
        val s = leg(15 * std, 1800); val l = Robolectric.buildService(LaufService::class.java).create()
        l.get().onStartCommand(Intent(LaufService.START).putExtra("ziel", "m20"), 0, 1); warte(3); assertEquals("m20", LaufService.ziel)
        l.get().onStartCommand(Intent(LaufService.STOPP), 0, 2); warte(3); LaufService.vergiss(c); l.destroy()
        val r = LaufService.rest(c); assertNotNull(r); assertEquals(s.toString(), r!!.first[1]); assertEquals(1800, r.second.size); LaufService.vergiss(c); assertNull(LaufService.rest(c))
    }

    @Test fun halbzeitNurEinmal() {
        val s = leg(1400_000, 1341, "k5"); val l = Robolectric.buildService(LaufService::class.java).create(); val d = l.get()
        d.onStartCommand(null, 0, 1); warte(); assertTrue(LaufService.laeuft); ShadowTextToSpeech.addLanguageAvailability(Locale.GERMANY)
        val t = shadowOf(ShadowTextToSpeech.getLastTextToSpeechInstance()); t.onInitListener.onInit(0); warte()
        for (i in 1341..1346) d.onLocationChanged(Location("gps").apply { time = s + i * 1000L; latitude = 48.77 + i * 2.7e-5; longitude = 9.18; accuracy = 6f; speed = 3f }); warte()
        val vorher = t.spokenTextList.toList(); assertFalse(vorher.toString(), vorher.any { "Halbzeit" in it })
        // Es wird also gesprochen, nur das Alte nicht noch einmal: Kilometer 4 und 5 kommen
        for (i in 1347..1720) d.onLocationChanged(Location("gps").apply { time = s + i * 1000L; latitude = 48.77 + i * 2.7e-5; longitude = 9.18; accuracy = 6f; speed = 3f }); warte()
        val x = t.spokenTextList; assertTrue(x.toString(), x.any { "Kilometer" in it } && x.count { "Ziel geschafft" in it } == 1 && x.none { "Halbzeit" in it }); l.destroy()
    }

    @Test fun alterWunschKommtNichtNocheinmal() {
        val i = Intent(Intent.ACTION_VIEW, Uri.parse("heimtraining://training")).setClass(c, MainActivity::class.java)
        val a = Robolectric.buildActivity(MainActivity::class.java, i).setup(); warte(); assertEquals("training", MainActivity.wunsch); MainActivity.wunsch = "" // die Seite hat ihn abgeholt
        val b = Bundle(); a.saveInstanceState(b).pause().stop().destroy()
        Robolectric.buildActivity(MainActivity::class.java, i).setup(b).also { warte(); assertEquals("", MainActivity.wunsch) }.pause().stop().destroy()
        Robolectric.buildActivity(MainActivity::class.java, Intent(i).addFlags(Intent.FLAG_ACTIVITY_LAUNCHED_FROM_HISTORY)).setup(); warte(); assertEquals("", MainActivity.wunsch)
    }

    /** Mit isExactNotification false (so ruft nativ/src.js auf) öffnet eine Mitteilung keine Einstellungen */
    @Test fun mitteilungOeffnetKeineEinstellungen() {
        val akt = Robolectric.buildActivity(MainActivity::class.java, Intent(Intent.ACTION_MAIN)).setup().get(); warte(); while (shadowOf(akt).nextStartedActivity != null) { /* leeren */ }
        fun plane(genau: String): Intent? { akt.bridge.callPluginMethod("LocalNotifications", "schedule", PluginCall(null, "LocalNotifications", "1", "schedule", JSObject("""{"notifications":[{"id":100,"title":"a","body":"b","channelId":"erinnerung"$genau,"schedule":{"at":"2099-01-01T17:00:00.000Z","allowWhileIdle":true}}]}"""))); warte(25); return shadowOf(akt).nextStartedActivity }
        assertNotNull("Nachbau erkennt den Fehler", plane("")); assertNull(plane(""","isExactNotification":false"""))
    }

    @Test fun nurBenutzteRechteImManifest() {
        val r = c.packageManager.getPackageInfo(c.packageName, PackageManager.GET_PERMISSIONS).requestedPermissions!!.toSet(); val g = r.filter { ".health." in it }.toSet()
        assertEquals(GesundheitPlugin.LESEN + GesundheitPlugin.SCHREIBEN, g); assertFalse("android.permission.SCHEDULE_EXACT_ALARM" in r)
    }
}

@Implements(ServiceWorkerController::class)
class OhneServiceWorker {
    companion object {
        @JvmStatic @Implementation fun getInstance(): ServiceWorkerController = object : ServiceWorkerController() {
            override fun getServiceWorkerWebSettings(): ServiceWorkerWebSettings = throw UnsupportedOperationException()
            override fun setServiceWorkerClient(c: ServiceWorkerClient?) {}
        }
    }
}
