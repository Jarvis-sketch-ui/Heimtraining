package io.github.jarvissketchui.heimtraining

import android.content.Intent
import android.os.Bundle
import android.os.SystemClock
import android.webkit.RenderProcessGoneDetail
import android.webkit.WebView
import androidx.activity.enableEdgeToEdge
import androidx.lifecycle.Lifecycle
import com.getcapacitor.BridgeActivity
import com.getcapacitor.WebViewListener

class MainActivity : BridgeActivity() {
    private var ansichtWeg = false

    override fun onStart() { super.onStart(); if (ansichtWeg) { ansichtWeg = false; recreate() } }

    override fun onCreate(savedInstanceState: Bundle?) {
        setTheme(R.style.AppTheme_NoActionBar) // vor enableEdgeToEdge: sonst baut Android ab 12 das Fenster im Stil des Startbilds und zeigt oben eine Titelleiste
        registerPlugin(LaufPlugin::class.java)
        registerPlugin(GesundheitPlugin::class.java)
        registerPlugin(GeraetPlugin::class.java)
        registerPlugin(AboPlugin::class.java)
        registerPlugin(GooglePlugin::class.java)
        enableEdgeToEdge()
        super.onCreate(savedInstanceState)
        if (BuildConfig.DEBUG) WebView.setWebContentsDebuggingEnabled(true)
        if (savedInstanceState == null) merke(intent) // sonst käme ein alter Wunsch noch einmal
        // Nimmt Android der Ansicht den Speicher weg oder stürzt sie ab, startet nur sie neu und nicht die ganze App stürzt ab. Ein laufendes Joggen zeichnet der Dienst weiter auf
        bridge?.addWebViewListener(object : WebViewListener() {
            override fun onRenderProcessGone(webView: WebView, detail: RenderProcessGoneDetail): Boolean {
                val t = SystemClock.elapsedRealtime(); abstuerze.removeAll { t - it > 600_000 }
                if (detail.didCrash()) { if (abstuerze.size >= 3) return false; abstuerze.add(t) } // immer wieder abgestürzt: normal beenden
                if (lifecycle.currentState.isAtLeast(Lifecycle.State.STARTED)) recreate() else ansichtWeg = true // im Hintergrund erst beim nächsten Öffnen
                return true
            }
        })
    }

    override fun onNewIntent(intent: Intent) {
        super.onNewIntent(intent); merke(intent)
        if (wunsch.isNotEmpty()) (bridge?.getPlugin("Geraet")?.instance as? GeraetPlugin)?.let { it.melde(wunsch); wunsch = "" }
    }

    private fun merke(i: Intent?) {
        if (i != null && i.flags and Intent.FLAG_ACTIVITY_LAUNCHED_FROM_HISTORY != 0) return // aus „Zuletzt“ geöffnet: der Wunsch ist schon erledigt
        wunsch = when { i?.action == LAUF_AUF -> "lauf-offen"; i?.data?.scheme == "heimtraining" -> i.data?.host.orEmpty().take(20); else -> wunsch }
    }

    companion object { const val LAUF_AUF = "lauf.auf"; var wunsch = ""; private val abstuerze = ArrayList<Long>() }
}
