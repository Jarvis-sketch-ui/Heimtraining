import Capacitor
import Foundation

/// Langer Druck auf das App-Symbol: „Training starten“, „Lauf starten“, „Essen eintragen“ (stehen in der Info.plist).
/// Die Seite holt den Wunsch beim Start mit wunsch() ab. Läuft sie schon, kommt er als Ereignis „wunsch“.
@objc(StartPlugin)
final class StartPlugin: CAPPlugin, CAPBridgedPlugin {
    let identifier = "StartPlugin"
    let jsName = "Start"
    let pluginMethods: [CAPPluginMethod] = [CAPPluginMethod(name: "wunsch", returnType: CAPPluginReturnPromise)]

    private static var offen = ""
    private static weak var seite: StartPlugin?

    /// Nur auf dem Hauptfaden rufen
    static func melde(_ wunsch: String) {
        if let seite, seite.hasListeners("wunsch") { seite.notifyListeners("wunsch", data: ["w": wunsch]) } else { offen = wunsch }
    }

    override func load() { Self.seite = self }

    @objc func wunsch(_ call: CAPPluginCall) {
        DispatchQueue.main.async {
            call.resolve(["w": Self.offen])
            Self.offen = ""
        }
    }
}
