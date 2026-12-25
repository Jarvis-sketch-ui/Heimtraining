package io.github.jarvissketchui.heimtraining

import android.content.Intent
import android.os.Bundle
import android.webkit.WebView
import androidx.activity.enableEdgeToEdge
import com.getcapacitor.BridgeActivity

class MainActivity : BridgeActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        registerPlugin(LaufPlugin::class.java)
        registerPlugin(GesundheitPlugin::class.java)
        registerPlugin(GeraetPlugin::class.java)
        registerPlugin(AboPlugin::class.java)
        registerPlugin(GooglePlugin::class.java)
        enableEdgeToEdge()
        super.onCreate(savedInstanceState)
        if (BuildConfig.DEBUG) WebView.setWebContentsDebuggingEnabled(true)
        if (savedInstanceState == null) merke(intent) // sonst käme ein alter Wunsch noch einmal
    }

    override fun onNewIntent(intent: Intent) {
        super.onNewIntent(intent); merke(intent)
        if (wunsch.isNotEmpty()) (bridge?.getPlugin("Geraet")?.instance as? GeraetPlugin)?.let { it.melde(wunsch); wunsch = "" }
    }

    private fun merke(i: Intent?) {
        if (i != null && i.flags and Intent.FLAG_ACTIVITY_LAUNCHED_FROM_HISTORY != 0) return // aus „Zuletzt“ geöffnet: der Wunsch ist schon erledigt
        wunsch = when { i?.action == LAUF_AUF -> "lauf-offen"; i?.data?.scheme == "heimtraining" -> i.data?.host.orEmpty().take(20); else -> wunsch }
    }

    companion object { const val LAUF_AUF = "lauf.auf"; var wunsch = "" }
}
