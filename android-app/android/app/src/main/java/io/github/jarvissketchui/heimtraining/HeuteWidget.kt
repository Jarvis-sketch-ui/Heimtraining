package io.github.jarvissketchui.heimtraining

import android.app.PendingIntent
import android.appwidget.AppWidgetManager
import android.appwidget.AppWidgetProvider
import android.content.ComponentName
import android.content.Context
import android.content.Intent
import android.view.View
import android.widget.RemoteViews
import java.time.LocalDate

/** Widget für den Startbildschirm: heutige Sätze, Fortschritt und Serie. */
class HeuteWidget : AppWidgetProvider() {
    override fun onUpdate(c: Context, m: AppWidgetManager, ids: IntArray) { for (i in ids) m.updateAppWidget(i, bild(c)) }

    companion object {
        private fun p(c: Context) = c.getSharedPreferences("widget", Context.MODE_PRIVATE)

        fun speichere(c: Context, tag: String, fertig: Int, geplant: Int, serie: Int, text: String) {
            p(c).edit().putString("tag", tag).putInt("fertig", fertig).putInt("geplant", geplant).putInt("serie", serie).putString("text", text.take(60)).apply()
            val m = AppWidgetManager.getInstance(c); val ids = m.getAppWidgetIds(ComponentName(c, HeuteWidget::class.java)); if (ids.isNotEmpty()) m.updateAppWidget(ids, bild(c))
        }

        private fun bild(c: Context): RemoteViews {
            val q = p(c); val v = RemoteViews(c.packageName, R.layout.widget_heute); val heute = q.getString("tag", "") == LocalDate.now().toString()
            val g = if (heute) q.getInt("geplant", 0) else 0; val f = if (heute) q.getInt("fertig", 0) else 0; val s = q.getInt("serie", 0)
            v.setTextViewText(R.id.w_zahl, if (!heute) c.getString(R.string.widget_auf) else if (g == 0) (if (f > 0) "$f" else c.getString(R.string.widget_pause)) else "$f / $g")
            v.setTextViewText(R.id.w_text, if (!heute) c.getString(R.string.widget_neu) else if (g == 0) (if (f > 0) c.getString(R.string.widget_saetze) else q.getString("text", "")) else if (f >= g) c.getString(R.string.widget_fertig) else c.getString(R.string.widget_saetze))
            v.setProgressBar(R.id.w_balken, 100, if (g > 0) (f * 100 / g).coerceIn(0, 100) else 0, false); v.setViewVisibility(R.id.w_balken, if (g > 0) View.VISIBLE else View.GONE)
            v.setTextViewText(R.id.w_serie, if (s > 0) c.resources.getQuantityString(R.plurals.widget_serie, s, s) else "")
            v.setOnClickPendingIntent(R.id.w_alles, PendingIntent.getActivity(c, 7, Intent(c, MainActivity::class.java).setFlags(Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_CLEAR_TOP), PendingIntent.FLAG_IMMUTABLE or PendingIntent.FLAG_UPDATE_CURRENT))
            return v
        }
    }
}
