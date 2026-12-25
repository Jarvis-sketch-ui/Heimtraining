package io.github.jarvissketchui.heimtraining

import androidx.credentials.ClearCredentialStateRequest
import androidx.credentials.CredentialManager
import androidx.credentials.CustomCredential
import androidx.credentials.GetCredentialRequest
import androidx.credentials.exceptions.ClearCredentialException
import androidx.credentials.exceptions.GetCredentialCancellationException
import androidx.credentials.exceptions.GetCredentialException
import androidx.credentials.exceptions.GetCredentialInterruptedException
import androidx.credentials.exceptions.GetCredentialProviderConfigurationException
import androidx.credentials.exceptions.GetCredentialUnsupportedException
import androidx.credentials.exceptions.NoCredentialException
import com.getcapacitor.JSObject
import com.getcapacitor.Plugin
import com.getcapacitor.PluginCall
import com.getcapacitor.PluginMethod
import com.getcapacitor.annotation.CapacitorPlugin
import com.google.android.libraries.identity.googleid.GetSignInWithGoogleOption
import com.google.android.libraries.identity.googleid.GoogleIdTokenCredential
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.cancel
import kotlinx.coroutines.launch

/**
 * Anmelden mit Google. In der eingebauten Web-Ansicht erlaubt Google das nicht, darum fragt Android selbst.
 * Zurück geht nur der Ausweis (idToken). Name und Bild, die Android mitliefert, werden nicht benutzt.
 */
@CapacitorPlugin(name = "Google")
class GooglePlugin : Plugin() {
    private val bereich = CoroutineScope(SupervisorJob() + Dispatchers.Main.immediate)
    private var laeuft = false

    @PluginMethod
    fun anmelden(call: PluginCall) {
        val id = call.getString("id").orEmpty(); val nonce = call.getString("nonce").orEmpty()
        if (!ID.matches(id) || nonce.length != 64) return call.reject(NICHT_DA, "einrichten")
        bereich.launch {
            if (laeuft) return@launch call.reject("Google ist schon geöffnet.", "laeuft")
            laeuft = true
            try {
                val frage = GetCredentialRequest.Builder().addCredentialOption(GetSignInWithGoogleOption.Builder(id).setNonce(nonce).build()).build()
                val c = CredentialManager.create(activity).getCredential(activity, frage).credential
                if (c is CustomCredential && c.type == GoogleIdTokenCredential.TYPE_GOOGLE_ID_TOKEN_CREDENTIAL) call.resolve(JSObject().put("idToken", GoogleIdTokenCredential.createFrom(c.data).idToken))
                else call.reject(GEHT_NICHT, "fehler")
            } catch (e: GetCredentialException) { val (code, text) = fehler(e); call.reject(text, code) } catch (e: Exception) { call.reject(GEHT_NICHT, "fehler") } finally { laeuft = false }
        }
    }

    /** Beim Abmelden: Android merkt sich das Konto dann nicht mehr für diese App */
    @PluginMethod
    fun ab(call: PluginCall) { bereich.launch { try { CredentialManager.create(context).clearCredentialState(ClearCredentialStateRequest()) } catch (_: ClearCredentialException) {} catch (_: Exception) {}; call.resolve() } }

    override fun handleOnDestroy() { bereich.cancel(); super.handleOnDestroy() }

    companion object {
        private val ID = Regex("[0-9]+-[a-z0-9]+\\.apps\\.googleusercontent\\.com")
        const val NICHT_DA = "Die Anmeldung mit Google ist in der App noch nicht eingerichtet. Nimm solange E-Mail und Passwort."
        const val GEHT_NICHT = "Google hat nicht geklappt. Versuch es noch einmal."

        /** Kennung und Text zu einem Fehler von Android. Google meldet eine falsche Einrichtung oft als „kein Konto“ (28444) oder als Abbruch (16) */
        fun fehler(e: GetCredentialException): Pair<String, String> {
            val m = e.message.orEmpty()
            return when {
                m.contains("28444") || m.contains("Developer console", true) || m.contains("not set up correctly", true) -> "einrichten" to NICHT_DA
                e is GetCredentialCancellationException && m.contains("reauth failed", true) -> "einrichten" to NICHT_DA
                e is GetCredentialCancellationException -> "abbruch" to "Abgebrochen."
                e is NoCredentialException -> "konto" to "Auf diesem Handy ist kein Google-Konto. Füge eins in den Android-Einstellungen unter „Passwörter & Konten“ hinzu, oder nimm E-Mail und Passwort."
                e is GetCredentialProviderConfigurationException || e is GetCredentialUnsupportedException -> "fehlt" to "Auf diesem Handy fehlen die Google-Play-Dienste oder sie sind zu alt. Nimm E-Mail und Passwort."
                e is GetCredentialInterruptedException -> "fehler" to "Die Anmeldung wurde unterbrochen. Versuch es noch einmal."
                else -> "fehler" to GEHT_NICHT
            }
        }
    }
}
