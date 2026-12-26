import Capacitor
import MantaroKern
import UIKit

/// Verbindet die Lauf-Seite der App mit dem Dienst, der im Hintergrund aufzeichnet
@objc(LaufPlugin)
public class LaufPlugin: CAPPlugin, CAPBridgedPlugin {
    public let identifier = "LaufPlugin"
    public let jsName = "Lauf"
    public let pluginMethods: [CAPPluginMethod] = ["bereit", "start", "pause", "ton", "stopp", "stand", "rest", "vergiss", "punkte"].map { CAPPluginMethod(name: $0, returnType: CAPPluginReturnPromise) }

    override public func load() {
        DispatchQueue.main.async { [self] in
            LaufDienst.da.punkt = { [weak self] in self?.notifyListeners("punkt", data: ["p": Self.alsJs($0)]) }
            // Im Hintergrund schläft die Webseite. Dort würden sich Tausende Meldungen stauen, darum holt sie nach dem Aufwachen alles auf einmal.
            LaufDienst.da.aufnahme.neu = { [weak self] in if UIApplication.shared.applicationState != .background { self?.neue() } }
            NotificationCenter.default.addObserver(self, selector: #selector(neue), name: UIApplication.didBecomeActiveNotification, object: nil)
        }
    }

    @objc private func neue() {
        let a = LaufDienst.da.aufnahme
        if a.laeuft { notifyListeners("neu", data: ["n": a.punkte.count]) }
    }

    private func haupt(_ f: @escaping (LaufDienst) -> Void) { DispatchQueue.main.async { f(LaufDienst.da) } }

    /// Fragt nach dem Standort und sucht schon einmal das GPS-Signal
    @objc func bereit(_ call: CAPPluginCall) {
        haupt { d in
            let stopps = d.stopps
            self.mitRecht(call) { if $0.stopps == stopps { $0.waerme() }; call.resolve(Self.stand($0)) }
        }
    }

    @objc func start(_ call: CAPPluginCall) {
        mitRecht(call) {
            $0.start(auto: call.getBool("auto", true), ton: call.getBool("ton", true), ziel: call.getString("ziel", ""), fort: call.getBool("fort", false), pause: call.getBool("pause", false))
            call.resolve()
        }
    }

    private func mitRecht(_ call: CAPPluginCall, _ f: @escaping (LaufDienst) -> Void) {
        haupt { d in
            d.frage { fehler in
                switch fehler {
                case .none: f(d)
                case .verboten: call.reject("Der genaue Standort ist nicht erlaubt.", "verboten")
                case .aus: call.reject("Der Standort ist am iPhone ausgeschaltet.", "aus")
                }
            }
        }
    }

    @objc func pause(_ call: CAPPluginCall) { let an = call.getBool("an", true); haupt { $0.aufnahme.stelle(pause: an); call.resolve() } }
    @objc func ton(_ call: CAPPluginCall) { let an = call.getBool("an", true); haupt { $0.aufnahme.ton = an; call.resolve() } }
    @objc func stopp(_ call: CAPPluginCall) { haupt { $0.stopp(); call.resolve() } }
    @objc func stand(_ call: CAPPluginCall) { haupt { call.resolve(Self.stand($0)) } }

    /// Ein Lauf, der unterbrochen wurde: alle Punkte aus der Datei
    @objc func rest(_ call: CAPPluginCall) {
        haupt {
            guard let r = $0.aufnahme.rest() else { return call.resolve(["da": false]) }
            call.resolve(["da": true, "start": r.start, "auto": r.auto, "ziel": r.ziel, "p": r.punkte.map(Self.alsJs)])
        }
    }

    @objc func vergiss(_ call: CAPPluginCall) { let alles = call.getBool("alles", false); haupt { $0.aufnahme.vergiss(alles: alles); call.resolve() } }

    /// Punkte ab Nummer „ab“. So holt die App nach dem Aufwachen alles nach.
    @objc func punkte(_ call: CAPPluginCall) {
        let ab = max(0, call.getInt("ab", 0))
        haupt { call.resolve(Self.stand($0).merging(["p": $0.aufnahme.punkte.dropFirst(ab).prefix(4000).map(Self.alsJs)]) { $1 }) }
    }

    private static func stand(_ d: LaufDienst) -> [String: Any] {
        let a = d.aufnahme
        return ["laeuft": a.laeuft, "pausiert": a.pausiert, "start": a.start, "auto": a.auto, "ziel": a.ziel, "n": a.punkte.count]
    }

    /// NaN gibt es in JSON nicht, dort heißt es null
    static func alsJs(_ p: LaufPunkt) -> [Any] { p.werte.map { $0.isNaN ? NSNull() as Any : $0 } }
}
