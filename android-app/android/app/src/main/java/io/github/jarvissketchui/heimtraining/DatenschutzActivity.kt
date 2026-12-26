package io.github.jarvissketchui.heimtraining

import android.annotation.SuppressLint
import android.app.Activity
import android.content.Intent
import android.net.Uri
import android.os.Build
import android.os.Bundle
import android.webkit.WebResourceError
import android.webkit.WebResourceRequest
import android.webkit.WebResourceResponse
import android.webkit.WebView
import android.webkit.WebViewClient
import android.window.OnBackInvokedDispatcher

/**
 * Health Connect öffnet diese Seite, wenn jemand wissen will, wofür die App Gesundheitsdaten braucht.
 * Zuerst kommt die öffentliche Seite, darin stehen auch Name und Anschrift. Ohne Internet die Fassung aus der App.
 */
class DatenschutzActivity : Activity() {
    private lateinit var w: WebView
    private var neu = false

    @SuppressLint("SetJavaScriptEnabled")
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        w = WebView(this); w.fitsSystemWindows = true; setContentView(w)
        w.settings.javaScriptEnabled = true; w.settings.allowFileAccess = false; w.settings.allowContentAccess = false
        w.webViewClient = object : WebViewClient() {
            // Im Fenster bleiben nur unsere Rechtstexte, alles andere öffnet der Browser
            override fun shouldOverrideUrlLoading(v: WebView, r: WebResourceRequest): Boolean {
                val u = r.url.toString(); if (u.startsWith(NETZ) || u.startsWith(APP)) return false
                val ziel = if (r.url.scheme == "file") Uri.parse(NETZ.removeSuffix("recht/")) else r.url
                runCatching { startActivity(Intent(Intent.ACTION_VIEW, ziel)) }; return true
            }
            // Nach dem Ersatz den Verlauf leeren, sonst führt „Zurück“ wieder auf die unerreichbare Seite
            override fun onPageFinished(v: WebView, u: String) { if (neu && u.startsWith(APP)) { neu = false; v.clearHistory() } }
            override fun onReceivedError(v: WebView, r: WebResourceRequest, e: WebResourceError) = ersatz(r)
            override fun onReceivedHttpError(v: WebView, r: WebResourceRequest, a: WebResourceResponse) = ersatz(r)
        }
        w.loadUrl(NETZ + SEITE)
        if (Build.VERSION.SDK_INT >= 33) onBackInvokedDispatcher.registerOnBackInvokedCallback(OnBackInvokedDispatcher.PRIORITY_DEFAULT) { zurueck() }
    }

    // Seite aus dem Netz nicht erreichbar: dieselbe aus der App zeigen
    private fun ersatz(r: WebResourceRequest) {
        val u = r.url.toString(); if (r.isForMainFrame && u.startsWith(NETZ)) w.post { neu = true; w.loadUrl(APP + u.removePrefix(NETZ)) }
    }

    private fun zurueck() { if (w.canGoBack()) w.goBack() else finish() }

    @Deprecated("Bis Android 15 ruft das System diese Methode auf, danach den Rückruf oben")
    override fun onBackPressed() = zurueck()

    override fun onDestroy() { w.destroy(); super.onDestroy() }

    private companion object {
        const val NETZ = "https://jarvis-sketch-ui.github.io/Heimtraining/recht/"
        const val APP = "file:///android_asset/public/recht/"
        const val SEITE = "datenschutz.html#health-connect"
    }
}
