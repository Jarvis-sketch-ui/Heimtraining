package io.github.jarvissketchui.heimtraining

import android.content.Intent
import android.net.Uri
import com.android.billingclient.api.BillingClient
import com.android.billingclient.api.BillingClient.BillingResponseCode
import com.android.billingclient.api.BillingClient.ProductType
import com.android.billingclient.api.BillingClientStateListener
import com.android.billingclient.api.BillingFlowParams
import com.android.billingclient.api.BillingResult
import com.android.billingclient.api.PendingPurchasesParams
import com.android.billingclient.api.ProductDetails
import com.android.billingclient.api.Purchase
import com.android.billingclient.api.PurchasesUpdatedListener
import com.android.billingclient.api.QueryProductDetailsParams
import com.android.billingclient.api.QueryPurchasesParams
import com.getcapacitor.JSArray
import com.getcapacitor.JSObject
import com.getcapacitor.Plugin
import com.getcapacitor.PluginCall
import com.getcapacitor.PluginMethod
import com.getcapacitor.annotation.CapacitorPlugin
import java.security.MessageDigest

/**
 * Abos über Google Play. Die App zeigt nur an und startet den Kauf.
 * Freigeschaltet wird erst, wenn der Server den Kauf bei Google geprüft hat.
 */
@CapacitorPlugin(name = "Abo")
class AboPlugin : Plugin(), PurchasesUpdatedListener {
    private var client: BillingClient? = null
    private var kauf: PluginCall? = null
    private val produkte = HashMap<String, ProductDetails>()

    private fun mit(call: PluginCall, f: (BillingClient) -> Unit) {
        val c = client ?: BillingClient.newBuilder(context).setListener(this).enablePendingPurchases(PendingPurchasesParams.newBuilder().enableOneTimeProducts().build()).enableAutoServiceReconnection().build().also { client = it }
        if (c.isReady) return f(c)
        c.startConnection(object : BillingClientStateListener {
            private var fertig = false
            override fun onBillingSetupFinished(r: BillingResult) { if (fertig) return; fertig = true; if (r.responseCode == BillingResponseCode.OK) f(c) else call.reject("Google Play ist gerade nicht erreichbar.", "play${r.responseCode}") }
            override fun onBillingServiceDisconnected() {}
        })
    }

    @PluginMethod
    fun produkte(call: PluginCall) = mit(call) { c ->
        val l = IDS.map { QueryProductDetailsParams.Product.newBuilder().setProductId(it).setProductType(ProductType.SUBS).build() }
        c.queryProductDetailsAsync(QueryProductDetailsParams.newBuilder().setProductList(l).build()) { r, erg ->
            if (r.responseCode != BillingResponseCode.OK) return@queryProductDetailsAsync call.reject("Die Preise konnten nicht geladen werden.", "play${r.responseCode}")
            val a = JSArray()
            for (p in erg.productDetailsList) {
                produkte[p.productId] = p
                for (o in p.subscriptionOfferDetails.orEmpty()) { val ph = o.pricingPhases.pricingPhaseList; val letzte = ph.last(); a.put(JSObject().put("id", p.productId).put("plan", o.basePlanId).put("angebot", o.offerId ?: "").put("preis", letzte.formattedPrice).put("mikro", letzte.priceAmountMicros).put("zeitraum", letzte.billingPeriod).put("probe", ph.firstOrNull { it.priceAmountMicros == 0L }?.billingPeriod ?: "").put("token", o.offerToken)) }
            }
            call.resolve(JSObject().put("l", a))
        }
    }

    @PluginMethod
    fun kaufen(call: PluginCall) {
        val p = produkte[call.getString("id") ?: ""] ?: return call.reject("Dieses Abo gibt es gerade nicht."); val t = call.getString("token") ?: return call.reject("Dieses Abo gibt es gerade nicht."); val konto = call.getString("konto") ?: return call.reject("Bitte melde dich zuerst an.")
        if (kauf != null) return call.reject("Es läuft schon ein Kauf.")
        mit(call) { c ->
            kauf = call
            val b = BillingFlowParams.newBuilder().setProductDetailsParamsList(listOf(BillingFlowParams.ProductDetailsParams.newBuilder().setProductDetails(p).setOfferToken(t).build())).setObfuscatedAccountId(kontoCode(konto))
            activity.runOnUiThread { val r = c.launchBillingFlow(activity, b.build()); if (r.responseCode != BillingResponseCode.OK) { kauf = null; call.reject("Der Kauf konnte nicht starten.", "play${r.responseCode}") } }
        }
    }

    override fun onPurchasesUpdated(r: BillingResult, l: List<Purchase>?) {
        val c = kauf ?: return; kauf = null
        when (r.responseCode) {
            BillingResponseCode.OK -> c.resolve(JSObject().put("kaeufe", liste(l.orEmpty())))
            BillingResponseCode.USER_CANCELED -> c.reject("Abgebrochen.", "abbruch")
            BillingResponseCode.ITEM_ALREADY_OWNED -> c.reject("Dieses Abo hast du schon.", "schon")
            else -> c.reject("Der Kauf hat nicht geklappt.", "play${r.responseCode}")
        }
    }

    private fun liste(l: List<Purchase>): JSArray { val a = JSArray(); for (k in l) a.put(JSObject().put("ids", JSArray(k.products)).put("token", k.purchaseToken).put("offen", k.purchaseState == Purchase.PurchaseState.PENDING).put("bestaetigt", k.isAcknowledged)); return a }

    /** Vorhandene Käufe, zum Beispiel nach einem Handywechsel */
    @PluginMethod
    fun kaeufe(call: PluginCall) = mit(call) { c -> c.queryPurchasesAsync(QueryPurchasesParams.newBuilder().setProductType(ProductType.SUBS).build()) { r, l -> if (r.responseCode == BillingResponseCode.OK) call.resolve(JSObject().put("kaeufe", liste(l))) else call.reject("Google Play ist gerade nicht erreichbar.") } }

    @PluginMethod
    fun verwalten(call: PluginCall) { try { activity.startActivity(Intent(Intent.ACTION_VIEW, Uri.parse("https://play.google.com/store/account/subscriptions?package=${context.packageName}"))); call.resolve() } catch (e: Exception) { call.reject("Öffne Google Play und dort „Abos“.", e) } }

    override fun handleOnDestroy() { client?.endConnection(); client = null; super.handleOnDestroy() }

    companion object {
        val IDS = listOf("plus", "pro")
        /** Google bekommt nie die echte Nutzer-Kennung, nur einen Code daraus */
        fun kontoCode(uid: String): String = MessageDigest.getInstance("SHA-256").digest("ht:$uid".toByteArray()).joinToString("") { "%02x".format(it) }.take(64)
    }
}
