package io.github.jarvissketchui.heimtraining

import android.app.Activity
import android.os.Bundle
import android.webkit.WebView

/** Health Connect öffnet diese Seite, wenn jemand wissen will, wofür die App Gesundheitsdaten braucht. */
class DatenschutzActivity : Activity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        val w = WebView(this); w.settings.javaScriptEnabled = false; setContentView(w); w.fitsSystemWindows = true
        w.loadUrl("file:///android_asset/public/recht/datenschutz.html")
    }
}
