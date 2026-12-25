package io.github.jarvissketchui.heimtraining

import android.Manifest
import android.app.Notification
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.app.Service
import android.content.Context
import android.content.Intent
import android.content.pm.PackageManager
import android.content.pm.ServiceInfo
import android.location.Location
import android.location.LocationListener
import android.location.LocationManager
import android.media.AudioAttributes
import android.media.AudioFocusRequest
import android.media.AudioManager
import android.os.Build
import android.os.Bundle
import android.os.Handler
import android.os.IBinder
import android.os.Looper
import android.os.PowerManager
import android.os.VibrationEffect
import android.os.Vibrator
import android.speech.tts.TextToSpeech
import android.speech.tts.UtteranceProgressListener
import android.util.Log
import androidx.core.app.NotificationCompat
import androidx.core.app.ServiceCompat
import androidx.core.content.ContextCompat
import java.io.File
import java.util.Locale

/**
 * Zeichnet einen Lauf auf, auch wenn der Bildschirm aus ist.
 * Alle Punkte landen zusätzlich in einer Datei, damit nichts verloren geht, wenn Android die App beendet.
 */
class LaufService : Service(), LocationListener, TextToSpeech.OnInitListener {
    private var motor = LaufMotor()
    private var tts: TextToSpeech? = null
    private var ttsDa = false
    private var wach: PowerManager.WakeLock? = null
    private var ton = true
    private var zielSchritt = 0
    private var gesagt = 0
    private var gps = false
    private var fokus: AudioFocusRequest? = null
    private val uhr = Handler(Looper.getMainLooper())
    private val takt = object : Runnable { override fun run() { zeige(); uhr.postDelayed(this, 5000) } }

    override fun onBind(i: Intent?): IBinder? = null

    override fun onStartCommand(i: Intent?, flags: Int, id: Int): Int {
        when (i?.action) {
            START -> if (i.getBooleanExtra("fort", false) && lade(HALTBAR)) { stelle(i.getBooleanExtra("pause", false), true); los() } else {
                synchronized(punkte) { punkte.clear() }; verwerfen = false; auto = i.getBooleanExtra("auto", true); ton = i.getBooleanExtra("ton", true); ziel = i.getStringExtra("ziel") ?: ""
                start = System.currentTimeMillis(); motor = LaufMotor(auto); gesagt = 0; zielSchritt = 0; pausiert = false
                LaufDatei.weglegen(noBackupFilesDir) // ein unterbrochener Lauf, über den noch nicht entschieden ist, bleibt liegen
                runCatching { datei(this).writeText("S,$start,$auto,$ton,$ziel\n") }
                los()
            }
            PAUSE -> { stelle(true); if (ton) sag("Pause.") }
            WEITER -> { stelle(false); if (ton) sag("Weiter geht's.") }
            TON -> ton = i.getBooleanExtra("an", true)
            // Die Datei bleibt liegen, bis der Lauf gespeichert oder verworfen ist (vergiss)
            STOPP -> { ende(behalten = true); return START_NOT_STICKY }
            // Android hat den Dienst neu gestartet: aus der Datei weitermachen. Darf er das nicht, bleibt die Datei liegen und die App bietet den Lauf später an.
            else -> if (!lade(14 * 3600_000L)) { ende(behalten = true); return START_NOT_STICKY } else los()
        }
        return START_STICKY
    }

    private fun los() {
        kanal(this)
        val art = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) ServiceInfo.FOREGROUND_SERVICE_TYPE_LOCATION else 0
        try { ServiceCompat.startForeground(this, NR, meldung(), art) } catch (e: Exception) { Log.w(TAG, "Dienst darf nicht starten", e); ende(behalten = true); return }
        laeuft = true
        if (wach == null) wach = (getSystemService(Context.POWER_SERVICE) as PowerManager).newWakeLock(PowerManager.PARTIAL_WAKE_LOCK, "heimtraining:lauf").apply { setReferenceCounted(false); acquire(12 * 60 * 60 * 1000L) }
        if (tts == null) tts = TextToSpeech(applicationContext, this)
        if (!gps) gps = horche(this, this)
        uhr.removeCallbacks(takt); uhr.post(takt)
    }

    private fun stelle(an: Boolean, immer: Boolean = false) {
        if ((!laeuft && !immer) || pausiert == an) return
        pausiert = an; motor.setzePause(an); val t = System.currentTimeMillis().toDouble(); merk(doubleArrayOf(t, Double.NaN, if (an) 1.0 else 0.0, 0.0, Double.NaN, Double.NaN)); zeige()
    }

    private fun merk(p: DoubleArray) {
        synchronized(punkte) { punkte.add(p) }
        runCatching { datei(this).appendText(p.joinToString(",") { if (it.isNaN()) "" else it.toString() } + "\n") }
        hoerer?.invoke()
    }

    override fun onLocationChanged(l: Location) {
        val p = alsPunkt(l); if (p[3] > 200) return
        merk(p); motor.punkt(p[0], p[1], p[2], p[3], p[5].takeIf { !it.isNaN() }); ansagen()
    }

    private fun ansagen() {
        val n = motor.km.size
        if (n > gesagt) {
            gesagt = n; val k = motor.km[n - 1] - (if (n > 1) motor.km[n - 2] else 0)
            if (ton) { sag("$n Kilometer. Zeit ${LaufMotor.sag(motor.km[n - 1])}. Letzter Kilometer ${LaufMotor.sag(k)}."); brumm() }
            zeige()
        }
        if (ziel.isNotEmpty()) {
            val a = anteil() ?: return
            if (a >= .5 && zielSchritt < 1) { zielSchritt = 1; if (ton && a < .98) sag("Halbzeit. Weiter so.") }
            if (a >= 1 && zielSchritt < 2) { zielSchritt = 2; if (ton) { sag("Ziel geschafft. Stark!"); brumm() } }
        }
    }

    /** Wie viel vom Ziel geschafft ist, 1 heißt ganz */
    private fun anteil(): Double? { val z = ziel.drop(1).toDoubleOrNull() ?: return null; return if (ziel[0] == 'k') motor.m / (z * 1000) else motor.ms / 60000 / z }

    private fun brumm() { runCatching { @Suppress("DEPRECATION") (getSystemService(Context.VIBRATOR_SERVICE) as Vibrator).vibrate(VibrationEffect.createWaveform(longArrayOf(0, 90, 60, 90), -1)) } }

    // Ansagen: Musik wird kurz leiser
    override fun onInit(status: Int) {
        if (status != TextToSpeech.SUCCESS) return
        val t = tts ?: return
        if (t.setLanguage(Locale.GERMANY) < TextToSpeech.LANG_AVAILABLE) return
        val attr = AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_ASSISTANCE_NAVIGATION_GUIDANCE).setContentType(AudioAttributes.CONTENT_TYPE_SPEECH).build()
        t.setAudioAttributes(attr)
        fokus = AudioFocusRequest.Builder(AudioManager.AUDIOFOCUS_GAIN_TRANSIENT_MAY_DUCK).setAudioAttributes(attr).build()
        t.setOnUtteranceProgressListener(object : UtteranceProgressListener() {
            override fun onStart(id: String?) {}
            override fun onDone(id: String?) = fertig()
            @Deprecated("alte Schnittstelle") override fun onError(id: String?) = fertig()
        })
        ttsDa = true
        if (ton && punkte.size < 3) sag("Los geht's.")
    }

    private fun leise(an: Boolean) { val f = fokus ?: return; val a = getSystemService(Context.AUDIO_SERVICE) as AudioManager; if (an) a.requestAudioFocus(f) else a.abandonAudioFocusRequest(f) }

    // Zwei Ansagen hintereinander: die Musik wird erst nach der letzten wieder laut
    private val offen = java.util.concurrent.atomic.AtomicInteger()
    private fun fertig() { if (offen.decrementAndGet() <= 0) { offen.set(0); leise(false) } }
    private fun sag(s: String) { if (!ttsDa) return; leise(true); offen.incrementAndGet(); if (tts?.speak(s, TextToSpeech.QUEUE_ADD, null, "ansage") != TextToSpeech.SUCCESS) fertig() }

    private fun meldung(): Notification {
        val auf = PendingIntent.getActivity(this, 1, Intent(this, MainActivity::class.java).setFlags(Intent.FLAG_ACTIVITY_SINGLE_TOP or Intent.FLAG_ACTIVITY_CLEAR_TOP).setAction(MainActivity.LAUF_AUF), PendingIntent.FLAG_IMMUTABLE or PendingIntent.FLAG_UPDATE_CURRENT)
        val knopf = PendingIntent.getService(this, 2, Intent(this, LaufService::class.java).setAction(if (pausiert) WEITER else PAUSE), PendingIntent.FLAG_IMMUTABLE or PendingIntent.FLAG_UPDATE_CURRENT)
        val km = LaufMotor.kmText(motor.m); val s = motor.ms / 1000
        val text = when { pausiert -> "Pausiert bei ${LaufMotor.zeit(s)}"; motor.autoPause -> "Automatische Pause bei ${LaufMotor.zeit(s)}"; else -> "${LaufMotor.zeit(s)}  ·  ${LaufMotor.tempo(s, motor.m)} pro km" }
        return NotificationCompat.Builder(this, KANAL).setSmallIcon(R.drawable.ic_lauf).setContentTitle("$km km").setContentText(text).setContentIntent(auf).setOngoing(true).setOnlyAlertOnce(true).setSilent(true)
            .setCategory(NotificationCompat.CATEGORY_WORKOUT).setVisibility(NotificationCompat.VISIBILITY_PUBLIC).setForegroundServiceBehavior(NotificationCompat.FOREGROUND_SERVICE_IMMEDIATE).setColor(0xFF0A84FF.toInt())
            .addAction(0, if (pausiert) "Weiter" else "Pause", knopf).addAction(0, "Öffnen", auf).build()
    }

    private fun zeige() { if (laeuft) (getSystemService(Context.NOTIFICATION_SERVICE) as NotificationManager).notify(NR, meldung()) }

    /** Stand aus der Datei wiederherstellen, wenn der letzte Eintrag nicht älter ist als max */
    private fun lade(max: Long): Boolean {
        val z = runCatching { datei(this).readLines() }.getOrNull() ?: return false; val k = z.firstOrNull()?.split(",") ?: return false
        if (k.size < 5 || k[0] != "S") return false
        start = k[1].toLongOrNull() ?: return false; if (alter(datei(this), start) > max) return false
        auto = k[2].toBoolean(); ton = k[3].toBoolean(); ziel = k[4]; motor = LaufMotor(auto); pausiert = false; synchronized(punkte) { punkte.clear() }
        for (r in z.drop(1)) { val p = r.split(",").map { it.toDoubleOrNull() ?: Double.NaN }.toDoubleArray(); if (p.size < 6) continue; synchronized(punkte) { punkte.add(p) }; if (p[1].isNaN()) { pausiert = p[2] == 1.0; motor.setzePause(pausiert) } else motor.punkt(p[0], p[1], p[2], p[3], p[5].takeIf { !it.isNaN() }) }
        gesagt = motor.km.size; zielSchritt = (anteil() ?: 0.0).let { if (it >= 1) 2 else if (it >= .5) 1 else 0 }; return true
    }

    private fun ende(behalten: Boolean = false) {
        laeuft = false; pausiert = false; uhr.removeCallbacksAndMessages(null)
        if (gps) { (getSystemService(Context.LOCATION_SERVICE) as LocationManager).removeUpdates(this); gps = false }
        wach?.let { if (it.isHeld) it.release() }; wach = null
        tts?.let { it.stop(); it.shutdown() }; tts = null; ttsDa = false; leise(false)
        if (!behalten || verwerfen) { verwerfen = false; runCatching { datei(this).delete() }; synchronized(punkte) { punkte.clear() } }
        ServiceCompat.stopForeground(this, ServiceCompat.STOP_FOREGROUND_REMOVE); stopSelf()
    }

    override fun onDestroy() {
        uhr.removeCallbacksAndMessages(null); if (gps) (getSystemService(Context.LOCATION_SERVICE) as LocationManager).removeUpdates(this)
        wach?.let { if (it.isHeld) it.release() }; tts?.shutdown(); laeuft = false; super.onDestroy()
    }

    override fun onProviderDisabled(p: String) {}
    override fun onProviderEnabled(p: String) {}
    @Deprecated("alte Schnittstelle") override fun onStatusChanged(p: String?, s: Int, e: Bundle?) {}

    companion object {
        const val START = "lauf.start"; const val PAUSE = "lauf.pause"; const val WEITER = "lauf.weiter"; const val STOPP = "lauf.stopp"; const val TON = "lauf.ton"
        private const val KANAL = "lauf"; private const val NR = 4711; private const val TAG = "Lauf"
        /** Alle Punkte des laufenden Laufs: Zeit, Breite, Länge, Genauigkeit, Höhe, Tempo. Ohne Breite: Pause an (1) oder aus (0) */
        val punkte = ArrayList<DoubleArray>()
        @Volatile var laeuft = false; private set
        @Volatile var pausiert = false; private set
        @Volatile var start = 0L; private set
        @Volatile var auto = true; private set
        @Volatile var ziel = ""; private set
        @Volatile var hoerer: (() -> Unit)? = null
        @Volatile private var verwerfen = false

        /** So lange bietet die App einen unterbrochenen Lauf noch an */
        const val HALTBAR = LaufDatei.TAGE * 86_400_000L

        /** Lauf ist gespeichert oder verworfen: Datei löschen, notfalls erst, wenn der Dienst fertig ist */
        fun vergiss(c: Context) { if (laeuft) verwerfen = true else { datei(c).delete(); synchronized(punkte) { punkte.clear() } } }

        fun datei(c: Context) = LaufDatei.jetzt(c.noBackupFilesDir)

        private fun alter(f: File, start: Long) = LaufDatei.alter(f, start, System.currentTimeMillis())

        /** Punkte eines Laufs, den Android unterbrochen hat. Leer, wenn es keinen gibt oder er zu alt ist. */
        fun rest(c: Context): Pair<List<String>, List<DoubleArray>>? {
            if (laeuft) return null; LaufDatei.vorholen(c.noBackupFilesDir, System.currentTimeMillis()); val z = runCatching { datei(c).readLines() }.getOrNull() ?: return null; val k = z.firstOrNull()?.split(",") ?: return null
            if (k.size < 5) return null
            return k to z.drop(1).map { r -> r.split(",").map { it.toDoubleOrNull() ?: Double.NaN }.toDoubleArray() }.filter { it.size >= 6 }
        }

        fun alsPunkt(l: Location): DoubleArray = doubleArrayOf(l.time.toDouble(), l.latitude, l.longitude, if (l.hasAccuracy()) l.accuracy.toDouble() else 20.0, if (l.hasAltitude()) l.altitude else Double.NaN, if (l.hasSpeed()) l.speed.toDouble() else Double.NaN)

        fun darf(c: Context) = ContextCompat.checkSelfPermission(c, Manifest.permission.ACCESS_FINE_LOCATION) == PackageManager.PERMISSION_GRANTED

        /** Standort jede Sekunde, so genau wie möglich */
        @Suppress("MissingPermission")
        fun horche(c: Context, h: LocationListener): Boolean {
            if (!darf(c)) return false
            val m = c.getSystemService(Context.LOCATION_SERVICE) as LocationManager
            val quelle = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.S && m.allProviders.contains(LocationManager.FUSED_PROVIDER)) LocationManager.FUSED_PROVIDER else LocationManager.GPS_PROVIDER
            return try {
                if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.S) m.requestLocationUpdates(quelle, android.location.LocationRequest.Builder(1000).setQuality(android.location.LocationRequest.QUALITY_HIGH_ACCURACY).setMinUpdateIntervalMillis(800).build(), c.mainExecutor, h)
                else m.requestLocationUpdates(quelle, 1000L, 0f, h, Looper.getMainLooper())
                true
            } catch (e: Exception) { Log.w(TAG, "Standort geht nicht", e); false }
        }

        fun kanal(c: Context) {
            val n = NotificationChannel(KANAL, "Laufaufzeichnung", NotificationManager.IMPORTANCE_LOW).apply { description = "Zeigt Strecke und Zeit, solange ein Lauf aufgezeichnet wird"; setShowBadge(false) }
            (c.getSystemService(Context.NOTIFICATION_SERVICE) as NotificationManager).createNotificationChannel(n)
        }
    }
}

/** Unterbrochene Läufe: der neueste liegt als lauf.csv bereit, ältere daneben. Nach sieben Tagen verschwinden sie. */
object LaufDatei {
    const val TAGE = 7L
    fun jetzt(ordner: File) = File(ordner, "lauf.csv")
    /** Alter ab dem letzten Eintrag, denn die Datei wächst während des Laufs */
    fun alter(f: File, start: Long, zeit: Long) = zeit - maxOf(start, f.lastModified())
    fun alleWeg(ordner: File) { ordner.listFiles()?.filter { Regex("lauf(-\\d+)?\\.csv").matches(it.name) }?.forEach { it.delete() } }
    private fun beginn(f: File): Long = runCatching { f.useLines { it.firstOrNull() } }.getOrNull()?.split(",")?.takeIf { it.size >= 5 && it[0] == "S" }?.get(1)?.toLongOrNull() ?: 0L

    /** Vor einem neuen Lauf: den alten beiseitelegen */
    fun weglegen(ordner: File) { val f = jetzt(ordner); if (f.exists()) f.renameTo(File(ordner, "lauf-${beginn(f)}.csv")) }

    /** Zu alte oder kaputte Dateien löschen. Liegt kein Lauf bereit, den neuesten beiseitegelegten nehmen. */
    fun vorholen(ordner: File, zeit: Long) {
        val f = jetzt(ordner); val alle = (ordner.listFiles() ?: return).filter { it.name == f.name || Regex("lauf-\\d+\\.csv").matches(it.name) }
        val gut = alle.filter { val s = beginn(it); if (s == 0L || alter(it, s, zeit) > TAGE * 86_400_000L) { it.delete(); false } else true }
        if (gut.none { it.name == f.name }) gut.maxByOrNull { beginn(it) }?.renameTo(f)
    }
}
