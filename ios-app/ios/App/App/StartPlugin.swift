import Capacitor
import Foundation

/// Langer Druck auf das App-Symbol: „Training starten“, „Lauf starten“, „Essen eintragen“ (stehen in der Info.plist).
/// Die Seite holt den Wunsch beim Start mit wunsch() ab. Läuft sie schon, kommt er als Ereignis „wunsch“.
@objc(StartPlugin)
final class StartPlugin: CAPPlugin, CAPBridgedPlugin {
    let identifier = "StartPlugin"
    let jsName = "Start"
    let pluginMethods: [CAPPluginMethod] = [
        CAPPluginMethod(name: "wunsch", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "bereit", returnType: CAPPluginReturnPromise)
    ]

    private static var offen = ""
    private static weak var seite: StartPlugin?

    /// Nur auf dem Hauptfaden rufen
    static func melde(_ wunsch: String) {
        if let seite, seite.hasListeners("wunsch") { seite.notifyListeners("wunsch", data: ["w": wunsch]) } else { offen = wunsch }
    }

    override func load() { Self.seite = self }

    /// Die Seite ist gemalt: Startbild weg. Mehr dazu in nativ/src.js bei start
    @objc func bereit(_ call: CAPPluginCall) {
        let bewegt = call.getBool("bewegt", false)
        DispatchQueue.main.async { [weak self] in
            (self?.bridge?.viewController?.parent as? HauptAnsicht)?.start(bewegt: bewegt)
            call.resolve()
        }
    }

    @objc func wunsch(_ call: CAPPluginCall) {
        DispatchQueue.main.async {
            call.resolve(["w": Self.offen])
            Self.offen = ""
        }
    }
}
