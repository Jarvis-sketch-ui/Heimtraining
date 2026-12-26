import Capacitor
import UIKit

/// Verbindet die Seite mit der Leiste. Was die Felder bedeuten, steht in nativ/src.js.
@objc(LeistePlugin)
final class LeistePlugin: CAPPlugin, CAPBridgedPlugin {
    let identifier = "LeistePlugin"
    let jsName = "Leiste"
    let pluginMethods: [CAPPluginMethod] = [
        CAPPluginMethod(name: "zeig", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "menue", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "hoehe", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "leer", returnType: CAPPluginReturnPromise)
    ]

    /// Holt die Ansicht erst beim Rufen: beim Anmelden des Plugins gibt es sie noch nicht
    private func mit(_ call: CAPPluginCall, _ tu: @escaping (LeistenAnsicht) -> Void) {
        DispatchQueue.main.async { [weak self] in
            guard let self, let ansicht = (bridge?.viewController?.parent as? HauptAnsicht)?.leisten else { return call.reject("Die Leiste ist nicht da.", "weg") }
            if ansicht.tipp == nil {
                ansicht.tipp = { [weak self] k in self?.notifyListeners("tipp", data: ["k": k]) }
                ansicht.wahl = { [weak self] k in self?.notifyListeners("wahl", data: ["k": k]) }
                ansicht.platzNeu = { [weak self] p in self?.notifyListeners("platz", data: ["unten": p.unten, "oben": p.oben]) }
            }
            tu(ansicht)
        }
    }

    @objc func zeig(_ call: CAPPluginCall) {
        let tabs = call.getArray("tabs")?.compactMap { ($0 as? JSObject).flatMap(LeistenAnsicht.Tab.init) }
        let an = call.getString("an"), dunkel = call.getBool("dunkel"), akzent = call.getString("akzent"), weg = call.getBool("weg", false)
        mit(call) { $0.zeig(tabs: tabs, an: an, dunkel: dunkel, akzent: akzent, weg: weg); call.resolve() }
    }

    @objc func menue(_ call: CAPPluginCall) {
        let punkte = call.getArray("punkte", []).compactMap { ($0 as? JSObject).flatMap(LeistenAnsicht.Punkt.init) }
        let titel = call.getString("titel")
        mit(call) { $0.menue(punkte, titel: titel); call.resolve() }
    }

    @objc func hoehe(_ call: CAPPluginCall) {
        mit(call) { let p = $0.platz(); call.resolve(["unten": p.unten, "oben": p.oben]) }
    }

    @objc func leer(_ call: CAPPluginCall) {
        mit(call) { $0.leer(); call.resolve() }
    }
}
