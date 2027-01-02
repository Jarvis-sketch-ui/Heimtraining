import Capacitor
import MapKit
import UIKit

/// Verbindet die Seite mit Apples Karte. Was die Felder bedeuten, steht in nativ/src.js bei karte.
@objc(KartePlugin)
final class KartePlugin: CAPPlugin, CAPBridgedPlugin {
    let identifier = "KartePlugin"
    let jsName = "Karte"
    let pluginMethods: [CAPPluginMethod] = [
        CAPPluginMethod(name: "zeig", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "weg", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "hier", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "aus", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "bild", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "gross", returnType: CAPPluginReturnPromise)
    ]

    private func mit(_ call: CAPPluginCall, _ tu: @escaping (HauptAnsicht) -> Void) {
        DispatchQueue.main.async { [weak self] in
            guard let haupt = self?.bridge?.viewController?.parent as? HauptAnsicht else { return call.reject("Die Karte ist nicht da.", "weg") }
            tu(haupt)
        }
    }

    @objc func zeig(_ call: CAPPluginCall) {
        guard let ort = Self.feld(call.getObject("ort")) else { return call.reject("Ort fehlt.", "leer") }
        let frei = (call.getArray("frei") ?? []).compactMap { Self.feld($0 as? JSObject) }, dunkel = call.getBool("dunkel", false), unten = call.getDouble("unten") ?? 0
        mit(call) { $0.karteZeigen(ort, frei: frei, dunkel: dunkel, unten: unten); call.resolve() }
    }

    /// live: der Lauf läuft noch. Sonst passt die Karte den ganzen Weg ins Bild
    @objc func weg(_ call: CAPPluginCall) {
        let w = Self.lies(call), live = call.getBool("live", false), oben = call.getDouble("oben") ?? 40, unten = call.getDouble("unten") ?? 40
        mit(call) {
            $0.karte?.zeig(w, live: live)
            if !live { $0.karte?.passe(w, rand: UIEdgeInsets(top: oben, left: 40, bottom: unten, right: 40)) }
            call.resolve()
        }
    }

    @objc func hier(_ call: CAPPluginCall) {
        guard let o = Self.ort(call.getArray("p")) else { return call.reject("Ort fehlt.", "leer") }
        mit(call) { $0.karte?.laufe(nach: o); call.resolve() }
    }

    @objc func aus(_ call: CAPPluginCall) { mit(call) { $0.karteWeg(); call.resolve() } }

    @objc func bild(_ call: CAPPluginCall) {
        let w = Self.lies(call), g = CGSize(width: call.getDouble("b") ?? 0, height: call.getDouble("h") ?? 0), dunkel = call.getBool("dunkel", false)
        DispatchQueue.main.async {
            KartenAnsicht.bild(w, groesse: g, dunkel: dunkel) { d in
                guard let d else { return call.reject("Die Karte lädt gerade nicht.", "fehler") }
                call.resolve(["url": "data:image/jpeg;base64," + d.base64EncodedString()])
            }
        }
    }

    @objc func gross(_ call: CAPPluginCall) {
        let w = Self.lies(call), dunkel = call.getBool("dunkel", false)
        mit(call) { $0.present(GrosseKarte(w, dunkel: dunkel), animated: true) { call.resolve() } }
    }

    // MARK: Lesen

    private static func zahl(_ v: Any?) -> Double? { (v as? NSNumber)?.doubleValue }

    private static func feld(_ o: JSObject?) -> CGRect? {
        guard let o, let x = zahl(o["x"]), let y = zahl(o["y"]), let b = zahl(o["b"]), let h = zahl(o["h"]) else { return nil }
        return CGRect(x: x, y: y, width: b, height: h)
    }

    private static func ort(_ p: JSArray?) -> CLLocationCoordinate2D? {
        guard let p, p.count > 1, let a = zahl(p[0]), let b = zahl(p[1]) else { return nil }
        let o = CLLocationCoordinate2D(latitude: a, longitude: b)
        return CLLocationCoordinate2DIsValid(o) ? o : nil
    }

    /// teile: [{ c: '#rrggbb', p: [Breite, Länge, Breite, Länge, …] }]
    private static func lies(_ call: CAPPluginCall) -> Weg {
        let teile: [Weg.Teil] = (call.getArray("teile") ?? []).compactMap { t in
            guard let o = t as? JSObject, let p = o["p"] as? JSArray else { return nil }
            let z = p.compactMap { zahl($0) }
            guard z.count == p.count, z.count > 3 else { return nil }
            let n = UInt32((o["c"] as? String ?? "").dropFirst(), radix: 16) ?? 0x0A84FF
            let farbe = UIColor(red: CGFloat(n >> 16 & 255) / 255, green: CGFloat(n >> 8 & 255) / 255, blue: CGFloat(n & 255) / 255, alpha: 1)
            return Weg.Teil(farbe: farbe, punkte: stride(from: 0, to: z.count - 1, by: 2).map { CLLocationCoordinate2D(latitude: z[$0], longitude: z[$0 + 1]) }.filter(CLLocationCoordinate2DIsValid))
        }
        return Weg(teile: teile, start: ort(call.getArray("start")), ende: ort(call.getArray("ende")))
    }
}
