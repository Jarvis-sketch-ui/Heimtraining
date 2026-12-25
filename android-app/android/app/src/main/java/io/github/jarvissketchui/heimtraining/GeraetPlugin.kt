package io.github.jarvissketchui.heimtraining

import android.app.Activity
import android.content.Intent
import android.content.res.Configuration
import android.net.Uri
import android.provider.Settings
import android.speech.tts.TextToSpeech
import android.util.Base64
import android.view.WindowManager
import androidx.activity.result.ActivityResult
import com.getcapacitor.JSObject
import com.getcapacitor.Plugin
import com.getcapacitor.PluginCall
import com.getcapacitor.PluginMethod
import com.getcapacitor.annotation.ActivityCallback
import com.getcapacitor.annotation.CapacitorPlugin
import java.util.Locale

/** Kleine Helfer: Bildschirm anlassen, Einstellungen öffnen, Daten fürs Widget, Schnellstart. */
@CapacitorPlugin(name = "Geraet")
class GeraetPlugin : Plugin() {
    @PluginMethod
    fun wach(call: PluginCall) {
        val an = call.getBoolean("an", true) == true
        activity.runOnUiThread { if (an) activity.window.addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON) else activity.window.clearFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON) }
        call.resolve()
    }

    private var tts: TextToSpeech? = null
    private var ttsDa = false

    /** Kurze Ansage. Der Browser in der App kann selbst nicht sprechen. */
    @PluginMethod
    fun sag(call: PluginCall) {
        val s = (call.getString("t") ?: "").take(300); call.resolve(); if (s.isEmpty()) return
        val t = tts; if (t != null) { if (ttsDa) t.speak(s, TextToSpeech.QUEUE_FLUSH, null, "app"); return }
        tts = TextToSpeech(context.applicationContext) { ok -> tts?.let { if (ok == TextToSpeech.SUCCESS && it.setLanguage(Locale.GERMANY) >= TextToSpeech.LANG_AVAILABLE) { ttsDa = true; it.speak(s, TextToSpeech.QUEUE_FLUSH, null, "app") } } }
    }

    /** Datei speichern: der Nutzer sucht sich selbst aus, wohin */
    @PluginMethod
    fun speichern(call: PluginCall) {
        val i = Intent(Intent.ACTION_CREATE_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE).setType(call.getString("typ") ?: "application/octet-stream").putExtra(Intent.EXTRA_TITLE, call.getString("name") ?: "Heimtraining")
        try { startActivityForResult(call, i, "gespeichert") } catch (e: Exception) { call.reject("Auf diesem Gerät lässt sich keine Datei speichern.", e) }
    }

    @ActivityCallback
    private fun gespeichert(call: PluginCall?, r: ActivityResult) {
        if (call == null) return; val u = r.data?.data; if (r.resultCode != Activity.RESULT_OK || u == null) return call.reject("Abgebrochen.", "abbruch")
        try { context.contentResolver.openOutputStream(u, "wt")!!.use { it.write(Base64.decode(call.getString("daten") ?: "", Base64.DEFAULT)) }; call.resolve() } catch (e: Exception) { call.reject("Die Datei konnte nicht gespeichert werden.", e) }
    }

    override fun handleOnDestroy() { tts?.shutdown(); tts = null; super.handleOnDestroy() }

    @PluginMethod
    fun einstellungen(call: PluginCall) {
        val i = when (call.getString("wo", "app")) {
            "ort" -> Intent(Settings.ACTION_LOCATION_SOURCE_SETTINGS)
            "meldung" -> Intent(Settings.ACTION_APP_NOTIFICATION_SETTINGS).putExtra(Settings.EXTRA_APP_PACKAGE, context.packageName)
            else -> Intent(Settings.ACTION_APPLICATION_DETAILS_SETTINGS, Uri.fromParts("package", context.packageName, null))
        }
        try { activity.startActivity(i.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)); call.resolve() } catch (e: Exception) { call.reject("Das lässt sich hier nicht öffnen.", e) }
    }

    @PluginMethod
    fun widget(call: PluginCall) {
        HeuteWidget.speichere(context, call.getString("tag", "") ?: "", call.getInt("fertig", 0) ?: 0, call.getInt("geplant", 0) ?: 0, call.getInt("serie", 0) ?: 0, call.getString("text", "") ?: "")
        call.resolve()
    }

    /** Womit wurde die App geöffnet? (langes Drücken auf das Symbol, Widget, Meldung) */
    @PluginMethod
    fun wunsch(call: PluginCall) { val w = MainActivity.wunsch; MainActivity.wunsch = ""; call.resolve(JSObject().put("w", w).put("dunkel", dunkel(context.resources.configuration))) }

    private fun dunkel(c: Configuration) = c.uiMode and Configuration.UI_MODE_NIGHT_MASK == Configuration.UI_MODE_NIGHT_YES

    /** Hell oder dunkel am Handy umgestellt, während die App offen ist */
    override fun handleOnConfigurationChanged(c: Configuration) { super.handleOnConfigurationChanged(c); notifyListeners("dunkel", JSObject().put("an", dunkel(c))) }

    fun melde(w: String) = notifyListeners("wunsch", JSObject().put("w", w), true)
}
