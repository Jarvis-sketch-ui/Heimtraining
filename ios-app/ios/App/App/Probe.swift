#if DEBUG
import UIKit
import WebKit

/// Nur beim Ausprobieren im Simulator, nie in der echten App. Mit der Startangabe „-HTProbe wert“ zeigt www/probe.js die Leiste mit Beispieldaten.
/// „umkehr“ misst dazu, ob sich die Leiste mitten in der Bewegung ohne Sprung umkehren lässt.
enum Probe {
    private static var wert: String? { UserDefaults.standard.string(forKey: "HTProbe") }

    static func los(_ seite: WKWebView?) {
        guard let wert, let daten = try? JSONEncoder().encode([wert]), let text = String(data: daten, encoding: .utf8) else { return }
        seite?.configuration.userContentController.addUserScript(WKUserScript(source: "window.HT_PROBE = \(text)[0];", injectionTime: .atDocumentStart, forMainFrameOnly: true))
        if wert == "umkehr" { DispatchQueue.main.asyncAfter(deadline: .now() + 14) { messen(seite) } }
    }

    private static var messer: Messer?

    private static func messen(_ seite: WKWebView?) {
        guard let leisten = (seite?.window?.rootViewController as? HauptAnsicht)?.leisten else { return print("PROBE umkehr keine Leiste") }
        func setz(_ weg: Bool, nach: Double) {
            DispatchQueue.main.asyncAfter(deadline: .now() + nach) { leisten.zeig(tabs: nil, an: nil, dunkel: nil, akzent: nil, weg: weg); messer?.marke(weg ? "weg" : "da") }
        }
        messer = Messer(leisten.probeTeil)
        // erst weg und nach 0,12 Sekunden zurück, später weg, zurück und wieder weg
        setz(true, nach: 0.1); setz(false, nach: 0.22)
        setz(true, nach: 1.5); setz(false, nach: 1.6); setz(true, nach: 1.7)
        DispatchQueue.main.asyncAfter(deadline: .now() + 2.8) { messer?.ende(); messer = nil }
    }

    /// Schreibt bei jedem Bild mit, wo die Ansicht wirklich steht
    private final class Messer: NSObject {
        private let teil: UIView, start = CACurrentMediaTime()
        private var takt: CADisplayLink?, werte: [String] = []
        init(_ teil: UIView) {
            self.teil = teil
            super.init()
            takt = CADisplayLink(target: self, selector: #selector(bild))
            takt?.add(to: .main, forMode: .common)
        }
        func marke(_ text: String) { werte.append(text) }
        @objc private func bild() {
            let y = teil.isHidden ? -1 : Double(teil.layer.presentation()?.affineTransform().ty ?? 0)
            werte.append(String(format: "%.0f:%.1f", (CACurrentMediaTime() - start) * 1000, y))
        }
        func ende() { takt?.invalidate(); print("PROBE umkehr " + werte.joined(separator: " ")) }
    }
}
#endif
