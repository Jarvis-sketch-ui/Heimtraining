import Capacitor
import UIKit

/// Wechselt das App-Symbol. Die Namen sind die der .icon-Ordner: meer, sonne, mensch. Leer ist das Hauptsymbol (Manta).
/// iOS zeigt dabei selbst eine kurze Meldung, das lässt sich nicht abstellen.
@objc(SymbolPlugin)
final class SymbolPlugin: CAPPlugin, CAPBridgedPlugin {
    let identifier = "SymbolPlugin"
    let jsName = "Symbol"
    let pluginMethods: [CAPPluginMethod] = [
        CAPPluginMethod(name: "setz", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "stand", returnType: CAPPluginReturnPromise)
    ]
    private static let namen = ["", "meer", "sonne", "mensch"]

    @objc func setz(_ call: CAPPluginCall) {
        let k = call.getString("k", "")
        guard Self.namen.contains(k) else { return call.reject("Dieses Symbol gibt es nicht.", "unbekannt") }
        DispatchQueue.main.async {
            let app = UIApplication.shared
            guard app.supportsAlternateIcons else { return call.reject("Dieses iPhone kann das Symbol nicht ändern.", "geht-nicht") }
            guard (app.alternateIconName ?? "") != k else { return call.resolve() }
            app.setAlternateIconName(k.isEmpty ? nil : k) { fehler in
                if let fehler { call.reject("Das Symbol ließ sich nicht ändern.", "fehler", fehler) } else { call.resolve() }
            }
        }
    }

    @objc func stand(_ call: CAPPluginCall) {
        DispatchQueue.main.async { call.resolve(["k": UIApplication.shared.alternateIconName ?? ""]) }
    }
}
