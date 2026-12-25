package io.github.jarvissketchui.heimtraining

import android.content.Intent
import android.net.Uri
import androidx.activity.result.ActivityResultLauncher
import androidx.health.connect.client.HealthConnectClient
import androidx.health.connect.client.PermissionController
import androidx.health.connect.client.permission.HealthPermission
import androidx.health.connect.client.records.ActiveCaloriesBurnedRecord
import androidx.health.connect.client.records.DistanceRecord
import androidx.health.connect.client.records.ExerciseSessionRecord
import androidx.health.connect.client.records.HeartRateRecord
import androidx.health.connect.client.records.HeartRateVariabilityRmssdRecord
import androidx.health.connect.client.records.OxygenSaturationRecord
import androidx.health.connect.client.records.Record
import androidx.health.connect.client.records.RespiratoryRateRecord
import androidx.health.connect.client.records.RestingHeartRateRecord
import androidx.health.connect.client.records.SleepSessionRecord
import androidx.health.connect.client.records.StepsRecord
import androidx.health.connect.client.records.Vo2MaxRecord
import androidx.health.connect.client.records.WeightRecord
import androidx.health.connect.client.records.metadata.Device
import androidx.health.connect.client.records.metadata.Metadata
import androidx.health.connect.client.request.AggregateGroupByPeriodRequest
import androidx.health.connect.client.request.AggregateRequest
import androidx.health.connect.client.request.ReadRecordsRequest
import androidx.health.connect.client.time.TimeRangeFilter
import androidx.health.connect.client.units.Energy
import androidx.health.connect.client.units.Length
import androidx.health.connect.client.units.Mass
import com.getcapacitor.JSArray
import com.getcapacitor.JSObject
import com.getcapacitor.Plugin
import com.getcapacitor.PluginCall
import com.getcapacitor.PluginMethod
import com.getcapacitor.annotation.CapacitorPlugin
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.cancel
import kotlinx.coroutines.launch
import java.time.Instant
import java.time.LocalDate
import java.time.LocalDateTime
import java.time.LocalTime
import java.time.Period
import java.time.ZoneId
import kotlin.reflect.KClass

/** Liest Schlaf, Puls und Trainings aus Health Connect und schreibt eigene Trainings hinein. */
@CapacitorPlugin(name = "Gesundheit")
class GesundheitPlugin : Plugin() {
    private val lauf = CoroutineScope(SupervisorJob() + Dispatchers.Main)
    private var frage: ActivityResultLauncher<Set<String>>? = null
    private var wartet: PluginCall? = null

    override fun load() {
        frage = activity.registerForActivityResult(PermissionController.createRequestPermissionResultContract()) { ok ->
            val c = wartet; wartet = null; c?.resolve(JSObject().put("lesen", LESEN.count { it in ok }).put("schreiben", SCHREIBEN.count { it in ok }))
        }
    }

    override fun handleOnDestroy() { lauf.cancel(); super.handleOnDestroy() }

    private fun klient(): HealthConnectClient? = if (HealthConnectClient.getSdkStatus(context) == HealthConnectClient.SDK_AVAILABLE) HealthConnectClient.getOrCreate(context) else null

    @PluginMethod
    fun stand(call: PluginCall) {
        val s = HealthConnectClient.getSdkStatus(context)
        if (s != HealthConnectClient.SDK_AVAILABLE) return call.resolve(JSObject().put("da", false).put("laden", s == HealthConnectClient.SDK_UNAVAILABLE_PROVIDER_UPDATE_REQUIRED).put("lesen", 0).put("schreiben", 0))
        lauf.launch { try { val ok = HealthConnectClient.getOrCreate(context).permissionController.getGrantedPermissions(); call.resolve(JSObject().put("da", true).put("lesen", LESEN.count { it in ok }).put("schreiben", SCHREIBEN.count { it in ok })) } catch (e: Exception) { call.reject("Health Connect antwortet nicht.", e) } }
    }

    @PluginMethod
    fun erlauben(call: PluginCall) {
        if (klient() == null) return call.reject("Health Connect fehlt auf diesem Gerät.", "fehlt")
        if (wartet != null) return call.reject("Es läuft schon eine Anfrage.")
        wartet = call; val f = frage; if (f == null) { wartet = null; return call.reject("Bitte starte die App neu.") }
        f.launch(if (call.getBoolean("schreiben", false) == true) LESEN + SCHREIBEN else LESEN)
    }

    /** Health Connect im Play Store oder in den Einstellungen öffnen */
    @PluginMethod
    fun oeffnen(call: PluginCall) {
        val s = HealthConnectClient.getSdkStatus(context)
        val i = if (s == HealthConnectClient.SDK_AVAILABLE) Intent(HealthConnectClient.ACTION_HEALTH_CONNECT_SETTINGS) else Intent(Intent.ACTION_VIEW, Uri.parse("market://details?id=com.google.android.apps.healthdata"))
        try { activity.startActivity(i.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)); call.resolve() } catch (e: Exception) { call.reject("Das lässt sich hier nicht öffnen.", e) }
    }

    private suspend fun <T : Record> alle(k: HealthConnectClient, t: KClass<T>, von: Instant, bis: Instant): List<T> {
        val o = ArrayList<T>(); var s: String? = null
        do { val r = k.readRecords(ReadRecordsRequest(t, TimeRangeFilter.between(von, bis), pageSize = 1000, pageToken = s)); o += r.records; s = r.pageToken } while (s != null && o.size < 40000)
        return o
    }

    /** Fehlt eine einzelne Erlaubnis, kommen die übrigen Werte trotzdem */
    private suspend fun <T> wennErlaubt(leer: T, f: suspend () -> T): T = try { f() } catch (e: SecurityException) { leer }

    @PluginMethod
    fun lesen(call: PluginCall) {
        val k = klient() ?: return call.reject("Health Connect fehlt auf diesem Gerät.", "fehlt"); val tage = (call.getInt("tage", 3) ?: 3).coerceIn(1, 200)
        lauf.launch {
            try {
                val z = ZoneId.systemDefault(); val heute = LocalDate.now(); val vonT = heute.minusDays(tage.toLong() - 1); val von = vonT.atStartOfDay(z).toInstant(); val bis = Instant.now(); val eigen = context.packageName
                val d = HashMap<LocalDate, JSObject>()
                fun tag(x: LocalDate): JSObject = d.getOrPut(x) { JSObject() }
                fun datum(i: Instant): LocalDate = i.atZone(z).toLocalDate()
                // Schlaf: zählt für den Tag, an dem man aufwacht. Melden mehrere Apps dieselbe Nacht, gewinnt die mit den meisten Einzelheiten
                val naechte = HashMap<LocalDate, SchlafRechner.Nacht>()
                val schlaf = wennErlaubt(emptyList()) { alle(k, SleepSessionRecord::class, von.minusSeconds(86400), bis) }
                for ((t, l) in schlaf.filter { !datum(it.endTime).isBefore(vonT) }.groupBy { datum(it.endTime) }) SchlafRechner.nacht(l.map { s -> SchlafRechner.Sitzung(s.metadata.dataOrigin.packageName, s.startTime, s.endTime, s.stages.map { Triple(it.startTime, it.endTime, it.stage) }) }, t, z)?.let { n ->
                    naechte[t] = n; val o = tag(t); o.put("sl", n.stunden).put("sb", n.eingeschlafen).put("sw", n.aufgewacht); if (n.phasen) o.put("wa", n.wach).put("re", n.rem).put("ti", n.tief).put("ke", n.leicht)
                }
                // Werte, die in der Nacht am aussagekräftigsten sind: zuerst die aus dem Schlaf, sonst der Tagesschnitt
                fun nachts(l: List<Pair<Instant, Double>>, feld: String) { for ((t, w) in l.groupBy { datum(it.first) }) { if (t.isBefore(vonT)) continue; val n = naechte[t]; val im = if (n == null) emptyList() else l.filter { it.first >= n.von && it.first <= n.bis }; val q = im.ifEmpty { w }.map { it.second }; if (q.isNotEmpty()) tag(t).put(feld, Math.round(q.average() * 10) / 10.0) } }
                nachts(wennErlaubt(emptyList()) { alle(k, HeartRateVariabilityRmssdRecord::class, von.minusSeconds(43200), bis).map { it.time to it.heartRateVariabilityMillis } }, "hv")
                nachts(wennErlaubt(emptyList()) { alle(k, RespiratoryRateRecord::class, von.minusSeconds(43200), bis).map { it.time to it.rate } }, "at")
                nachts(wennErlaubt(emptyList()) { alle(k, OxygenSaturationRecord::class, von.minusSeconds(43200), bis).map { it.time to it.percentage.value } }, "sa")
                for ((t, w) in wennErlaubt(emptyList()) { alle(k, RestingHeartRateRecord::class, von, bis) }.groupBy { datum(it.time) }) tag(t).put("rp", Math.round(w.map { it.beatsPerMinute }.average()))
                for ((t, w) in wennErlaubt(emptyList()) { alle(k, Vo2MaxRecord::class, von, bis) }.groupBy { datum(it.time) }) tag(t).put("vo", Math.round(w.last().vo2MillilitersPerMinuteKilogram * 10) / 10.0)
                // Schritte und Energie zählt Health Connect selbst zusammen, damit nichts doppelt zählt
                wennErlaubt(Unit) { for (g in k.aggregateGroupByPeriod(AggregateGroupByPeriodRequest(setOf(StepsRecord.COUNT_TOTAL), TimeRangeFilter.between(LocalDateTime.of(vonT, LocalTime.MIN), LocalDateTime.now()), Period.ofDays(1)))) g.result[StepsRecord.COUNT_TOTAL]?.let { tag(g.startTime.toLocalDate()).put("st", it) } }
                wennErlaubt(Unit) { for (g in k.aggregateGroupByPeriod(AggregateGroupByPeriodRequest(setOf(ActiveCaloriesBurnedRecord.ACTIVE_CALORIES_TOTAL), TimeRangeFilter.between(LocalDateTime.of(vonT, LocalTime.MIN), LocalDateTime.now()), Period.ofDays(1)))) g.result[ActiveCaloriesBurnedRecord.ACTIVE_CALORIES_TOTAL]?.let { tag(g.startTime.toLocalDate()).put("ka", Math.round(it.inKilocalories)) } }
                // Trainings anderer Apps
                val w = JSObject()
                for (s in wennErlaubt(emptyList()) { alle(k, ExerciseSessionRecord::class, von, bis) }) {
                    if (s.metadata.dataOrigin.packageName == eigen) continue; val min = (s.endTime.epochSecond - s.startTime.epochSecond) / 60.0; if (min < 3) continue; val ms = s.startTime.toEpochMilli()
                    val o = JSObject().put("d", datum(s.startTime).toString()).put("t", ms).put("k", SPORT[s.exerciseType] ?: "Other").put("m", Math.round(min))
                    wennErlaubt(Unit) { val a = k.aggregate(AggregateRequest(setOf(HeartRateRecord.BPM_AVG), TimeRangeFilter.between(s.startTime, s.endTime))); a[HeartRateRecord.BPM_AVG]?.let { o.put("hr", it) } }
                    wennErlaubt(Unit) { val a = k.aggregate(AggregateRequest(setOf(DistanceRecord.DISTANCE_TOTAL), TimeRangeFilter.between(s.startTime, s.endTime))); a[DistanceRecord.DISTANCE_TOTAL]?.let { if (it.inKilometers > .05) o.put("km", Math.round(it.inKilometers * 100) / 100.0) } }
                    wennErlaubt(Unit) { val a = k.aggregate(AggregateRequest(setOf(ActiveCaloriesBurnedRecord.ACTIVE_CALORIES_TOTAL), TimeRangeFilter.between(s.startTime, s.endTime))); a[ActiveCaloriesBurnedRecord.ACTIVE_CALORIES_TOTAL]?.let { o.put("kc", Math.round(it.inKilocalories)) } }
                    w.put((ms / 60000).toString(), o)
                }
                val kg = JSArray(); for ((t, l) in wennErlaubt(emptyList()) { alle(k, WeightRecord::class, von, bis) }.filter { it.metadata.dataOrigin.packageName != eigen }.groupBy { datum(it.time) }.toSortedMap()) kg.put(JSObject().put("d", t.toString()).put("kg", Math.round(l.last().weight.inKilograms * 10) / 10.0))
                val dj = JSObject(); for ((t, o) in d) if (!t.isBefore(vonT) && o.length() > 0) dj.put(t.toString(), o)
                call.resolve(JSObject().put("d", dj).put("w", w).put("kg", kg))
            } catch (e: Exception) { call.reject("Die Werte konnten nicht gelesen werden.", e) }
        }
    }

    /** Eigene Trainings, Läufe und Gewicht eintragen. Dieselbe Kennung überschreibt, statt doppelt zu speichern. */
    @PluginMethod
    fun schreiben(call: PluginCall) {
        val k = klient() ?: return call.reject("Health Connect fehlt auf diesem Gerät.", "fehlt"); val l = call.getArray("eintraege") ?: JSArray()
        lauf.launch {
            try {
                val o = ArrayList<Record>(); val z = ZoneId.systemDefault(); val handy = Device(type = Device.TYPE_PHONE); val jetzt = Instant.now()
                for (i in 0 until minOf(l.length(), 200)) {
                    val e = l.getJSONObject(i); val id = "ht-" + e.getString("id"); val v = e.optLong("v", 1)
                    if (e.getString("art") == "kg") { val t = Instant.ofEpochMilli(e.getLong("t")); if (t <= jetzt) o += WeightRecord(time = t, zoneOffset = z.rules.getOffset(t), weight = Mass.kilograms(e.getDouble("kg")), metadata = Metadata.manualEntry(clientRecordId = id, clientRecordVersion = v)); continue }
                    val a = Instant.ofEpochMilli(e.getLong("t")); val b = a.plusSeconds(e.getLong("s").coerceIn(60, 43200)); if (b > jetzt) continue; val za = z.rules.getOffset(a); val zb = z.rules.getOffset(b); val lf = e.getString("art") == "lauf"
                    o += ExerciseSessionRecord(startTime = a, startZoneOffset = za, endTime = b, endZoneOffset = zb, exerciseType = if (lf) ExerciseSessionRecord.EXERCISE_TYPE_RUNNING else ExerciseSessionRecord.EXERCISE_TYPE_CALISTHENICS, title = e.optString("n", "Heimtraining"), metadata = Metadata.activelyRecorded(device = handy, clientRecordId = id, clientRecordVersion = v))
                    if (lf) o += DistanceRecord(startTime = a, startZoneOffset = za, endTime = b, endZoneOffset = zb, distance = Length.kilometers(e.getDouble("km")), metadata = Metadata.activelyRecorded(device = handy, clientRecordId = "$id-d", clientRecordVersion = v))
                    if (e.optDouble("kc", 0.0) > 0) o += ActiveCaloriesBurnedRecord(startTime = a, startZoneOffset = za, endTime = b, endZoneOffset = zb, energy = Energy.kilocalories(e.getDouble("kc")), metadata = Metadata.activelyRecorded(device = handy, clientRecordId = "$id-k", clientRecordVersion = v))
                }
                // Im Training Gelöschtes auch dort entfernen
                val weg = call.getArray("weg")?.toList<String>().orEmpty().take(50).map { "ht-$it" }; if (weg.isNotEmpty()) { k.deleteRecords(ExerciseSessionRecord::class, emptyList(), weg); wennErlaubt(Unit) { k.deleteRecords(DistanceRecord::class, emptyList(), weg.map { "$it-d" }) }; wennErlaubt(Unit) { k.deleteRecords(ActiveCaloriesBurnedRecord::class, emptyList(), weg.map { "$it-k" }) }; wennErlaubt(Unit) { k.deleteRecords(WeightRecord::class, emptyList(), weg) } }
                if (o.isNotEmpty()) k.insertRecords(o); call.resolve(JSObject().put("n", o.size))
            } catch (e: Exception) { call.reject("Das Eintragen in Health Connect hat nicht geklappt.", e) }
        }
    }

    companion object {
        val LESEN = setOf(SleepSessionRecord::class, HeartRateVariabilityRmssdRecord::class, RestingHeartRateRecord::class, RespiratoryRateRecord::class, OxygenSaturationRecord::class, HeartRateRecord::class, StepsRecord::class, ActiveCaloriesBurnedRecord::class, ExerciseSessionRecord::class, DistanceRecord::class, Vo2MaxRecord::class, WeightRecord::class).map { HealthPermission.getReadPermission(it) }.toSet()
        val SCHREIBEN = setOf(ExerciseSessionRecord::class, DistanceRecord::class, ActiveCaloriesBurnedRecord::class, WeightRecord::class).map { HealthPermission.getWritePermission(it) }.toSet()
        /** Namen wie bei der Apple Watch, damit der Coach beide gleich behandelt */
        val SPORT = with(ExerciseSessionRecord) { mapOf(EXERCISE_TYPE_RUNNING to "Running", EXERCISE_TYPE_RUNNING_TREADMILL to "Running", EXERCISE_TYPE_WALKING to "Walking", EXERCISE_TYPE_HIKING to "Hiking", EXERCISE_TYPE_BIKING to "Cycling", EXERCISE_TYPE_BIKING_STATIONARY to "Cycling", EXERCISE_TYPE_SWIMMING_POOL to "Swimming", EXERCISE_TYPE_SWIMMING_OPEN_WATER to "Swimming", EXERCISE_TYPE_SOCCER to "Soccer", EXERCISE_TYPE_BASKETBALL to "Basketball", EXERCISE_TYPE_HANDBALL to "Handball", EXERCISE_TYPE_VOLLEYBALL to "Volleyball", EXERCISE_TYPE_ICE_HOCKEY to "Hockey", EXERCISE_TYPE_ROLLER_HOCKEY to "Hockey", EXERCISE_TYPE_FOOTBALL_AMERICAN to "AmericanFootball", EXERCISE_TYPE_RUGBY to "Rugby", EXERCISE_TYPE_TENNIS to "Tennis", EXERCISE_TYPE_BADMINTON to "Badminton", EXERCISE_TYPE_TABLE_TENNIS to "TableTennis", EXERCISE_TYPE_ROCK_CLIMBING to "Climbing", EXERCISE_TYPE_ROWING to "Rowing", EXERCISE_TYPE_ROWING_MACHINE to "Rowing", EXERCISE_TYPE_MARTIAL_ARTS to "MartialArts", EXERCISE_TYPE_BOXING to "Boxing", EXERCISE_TYPE_GYMNASTICS to "Gymnastics", EXERCISE_TYPE_DANCING to "Dance", EXERCISE_TYPE_YOGA to "Yoga", EXERCISE_TYPE_PILATES to "Pilates", EXERCISE_TYPE_ELLIPTICAL to "Elliptical", EXERCISE_TYPE_STAIR_CLIMBING to "StairClimbing", EXERCISE_TYPE_STAIR_CLIMBING_MACHINE to "StairClimbing", EXERCISE_TYPE_SKIING to "DownhillSkiing", EXERCISE_TYPE_SNOWBOARDING to "Snowboarding", EXERCISE_TYPE_SKATING to "SkatingSports", EXERCISE_TYPE_ICE_SKATING to "SkatingSports", EXERCISE_TYPE_STRENGTH_TRAINING to "TraditionalStrengthTraining", EXERCISE_TYPE_WEIGHTLIFTING to "TraditionalStrengthTraining", EXERCISE_TYPE_CALISTHENICS to "FunctionalStrengthTraining", EXERCISE_TYPE_HIGH_INTENSITY_INTERVAL_TRAINING to "HighIntensityIntervalTraining", EXERCISE_TYPE_BOOT_CAMP to "HighIntensityIntervalTraining", EXERCISE_TYPE_STRETCHING to "Flexibility") }
    }
}
