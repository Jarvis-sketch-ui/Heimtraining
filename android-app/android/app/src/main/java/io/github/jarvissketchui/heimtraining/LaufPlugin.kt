package io.github.jarvissketchui.heimtraining

import android.Manifest
import android.content.Context
import android.content.Intent
import android.location.Location
import android.location.LocationListener
import android.location.LocationManager
import android.os.Build
import android.os.Bundle
import androidx.core.content.ContextCompat
import com.getcapacitor.JSArray
import com.getcapacitor.JSObject
import com.getcapacitor.PermissionState
import com.getcapacitor.Plugin
import com.getcapacitor.PluginCall
import com.getcapacitor.PluginMethod
import com.getcapacitor.annotation.CapacitorPlugin
import com.getcapacitor.annotation.Permission
import com.getcapacitor.annotation.PermissionCallback

/** Verbindet die Lauf-Seite der App mit dem Dienst, der im Hintergrund aufzeichnet. */
@CapacitorPlugin(
    name = "Lauf",
    permissions = [
        Permission(alias = "ort", strings = [Manifest.permission.ACCESS_FINE_LOCATION, Manifest.permission.ACCESS_COARSE_LOCATION]),
        Permission(alias = "meldung", strings = ["android.permission.POST_NOTIFICATIONS"])
    ]
)
class LaufPlugin : Plugin(), LocationListener {
    private var warm = false
    private var gemeldet = 0

    /** Fragt nach dem Standort und sucht schon einmal das GPS-Signal */
    @PluginMethod
    fun bereit(call: PluginCall) {
        if (getPermissionState("ort") != PermissionState.GRANTED && !LaufService.darf(context)) return requestPermissionForAlias("ort", call, "ortAntwort")
        aufwaermen(call)
    }

    @PermissionCallback
    private fun ortAntwort(call: PluginCall) {
        if (!LaufService.darf(context)) return call.reject("Der genaue Standort ist nicht erlaubt.", "verboten")
        aufwaermen(call)
    }

    private fun aufwaermen(call: PluginCall) {
        val m = context.getSystemService(Context.LOCATION_SERVICE) as LocationManager
        if (!androidx.core.location.LocationManagerCompat.isLocationEnabled(m)) return call.reject("Der Standort ist am Handy ausgeschaltet.", "aus")
        if (!LaufService.laeuft && !warm) warm = LaufService.horche(context, this)
        LaufService.hoerer = { neue() }; gemeldet = 0
        call.resolve(stand())
    }

    override fun onLocationChanged(l: Location) { if (!LaufService.laeuft) notifyListeners("punkt", JSObject().put("p", alsJs(LaufService.alsPunkt(l)))) }

    private fun kalt() { if (warm) { (context.getSystemService(Context.LOCATION_SERVICE) as LocationManager).removeUpdates(this); warm = false } }

    @PluginMethod
    fun start(call: PluginCall) {
        if (!LaufService.darf(context)) return call.reject("Der genaue Standort ist nicht erlaubt.", "verboten")
        // Meldung in der Statusleiste: ohne Erlaubnis läuft die Aufzeichnung trotzdem
        if (Build.VERSION.SDK_INT >= 33 && getPermissionState("meldung") == PermissionState.PROMPT) return requestPermissionForAlias("meldung", call, "meldungAntwort")
        starte(call)
    }

    @PermissionCallback
    private fun meldungAntwort(call: PluginCall) = starte(call)

    private fun starte(call: PluginCall) {
        kalt(); gemeldet = 0; LaufService.hoerer = { neue() }
        val i = Intent(context, LaufService::class.java).setAction(LaufService.START).putExtra("auto", call.getBoolean("auto", true)).putExtra("ton", call.getBoolean("ton", true)).putExtra("ziel", call.getString("ziel", "")).putExtra("fort", call.getBoolean("fort", false)).putExtra("pause", call.getBoolean("pause", false))
        try { ContextCompat.startForegroundService(context, i); call.resolve() } catch (e: Exception) { call.reject("Die Aufzeichnung konnte nicht starten.", e) }
    }

    @PluginMethod fun pause(call: PluginCall) { schick(if (call.getBoolean("an", true) == true) LaufService.PAUSE else LaufService.WEITER); call.resolve() }
    @PluginMethod fun ton(call: PluginCall) { if (LaufService.laeuft) context.startService(Intent(context, LaufService::class.java).setAction(LaufService.TON).putExtra("an", call.getBoolean("an", true))); call.resolve() }
    @PluginMethod fun stopp(call: PluginCall) { kalt(); LaufService.hoerer = null; schick(LaufService.STOPP); call.resolve() }
    private fun schick(a: String) { if (LaufService.laeuft) context.startService(Intent(context, LaufService::class.java).setAction(a)) }

    @PluginMethod fun stand(call: PluginCall) = call.resolve(stand())

    /** Ein Lauf, den Android abgebrochen hat: alle Punkte aus der Datei */
    @PluginMethod
    fun rest(call: PluginCall) {
        val r = LaufService.rest(context) ?: return call.resolve(JSObject().put("da", false)); val a = JSArray(); for (p in r.second) a.put(alsJs(p))
        call.resolve(JSObject().put("da", true).put("start", r.first[1].toLong()).put("auto", r.first[2].toBoolean()).put("ziel", r.first[4]).put("p", a))
    }

    @PluginMethod fun vergiss(call: PluginCall) { LaufService.vergiss(context); if (call.getBoolean("alles", false) == true) LaufDatei.alleWeg(context.noBackupFilesDir); call.resolve() }
    private fun stand(): JSObject = JSObject().put("laeuft", LaufService.laeuft).put("pausiert", LaufService.pausiert).put("start", LaufService.start).put("auto", LaufService.auto).put("ziel", LaufService.ziel).put("n", LaufService.punkte.size)

    /** Punkte ab Nummer „ab“. So holt die App nach dem Aufwachen alles nach. */
    @PluginMethod
    fun punkte(call: PluginCall) {
        val ab = call.getInt("ab", 0) ?: 0; val a = JSArray(); val n: Int
        synchronized(LaufService.punkte) { n = LaufService.punkte.size; for (i in ab until minOf(n, ab + 4000)) a.put(alsJs(LaufService.punkte[i])) }
        gemeldet = n; LaufService.hoerer = { neue() }; call.resolve(stand().put("p", a))
    }

    private fun neue() { if (LaufService.laeuft) notifyListeners("neu", JSObject().put("n", LaufService.punkte.size)) }

    private fun alsJs(p: DoubleArray): JSArray { val a = JSArray(); for (v in p) if (v.isNaN()) a.put(org.json.JSONObject.NULL) else a.put(v); return a }

    override fun handleOnDestroy() { kalt(); LaufService.hoerer = null; super.handleOnDestroy() }
    override fun onProviderDisabled(p: String) {}
    override fun onProviderEnabled(p: String) {}
    @Deprecated("alte Schnittstelle") override fun onStatusChanged(p: String?, s: Int, e: Bundle?) {}
}
