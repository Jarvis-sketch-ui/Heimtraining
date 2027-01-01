#if DEBUG
import SwiftUI
import UIKit
import WebKit
import WidgetKit

/// Nur beim Ausprobieren im Simulator, nie in der echten App. Mit der Startangabe „-HTProbe wert“ zeigt www/probe.js die Leiste mit Beispieldaten.
/// „umkehr“ misst dazu, ob sich die Leiste mitten in der Bewegung ohne Sprung umkehren lässt.
enum Probe {
    private static var wert: String? { UserDefaults.standard.string(forKey: "HTProbe") }

    static func los(_ seite: WKWebView?) {
        guard let wert, let daten = try? JSONEncoder().encode([wert]), let text = String(data: daten, encoding: .utf8) else { return }
        seite?.configuration.userContentController.addUserScript(WKUserScript(source: "window.HT_PROBE = \(text)[0];", injectionTime: .atDocumentStart, forMainFrameOnly: true))
        if wert == "widget" { DispatchQueue.main.asyncAfter(deadline: .now() + 6) { widgets(seite) } }
        if wert == "umkehr" { DispatchQueue.main.asyncAfter(deadline: .now() + 14) { messen(seite) } }
    }

    /// Alle Widgets in ihrer echten Größe auf einer Seite, dazu der Stand, den die Seite hingelegt hat
    private static func widgets(_ seite: WKWebView?) {
        let da = Stand.lies(); print("PROBE widget Stand", da.tag, da.fertig, da.geplant, da.serie, da.woche.count, da.essen.map { "\($0.k)/\($0.kz) \($0.w)/\($0.wz)" } ?? "kein Essen")
        let morgen = Calendar.current.date(byAdding: .day, value: 1, to: Date()) ?? Date(), dann = da.fuer(morgen)
        print("PROBE widget morgen", dann.tag, dann.fertig, dann.geplant, dann.serie)
        var ruhe = Stand.muster; ruhe.geplant = 0; ruhe.fertig = 0; ruhe.woche = [Stand.Tag(d: Stand.name(morgen), s: 9, u: [])]
        let v = UIHostingController(rootView: Tafel(s: .muster, ruhe: ruhe, echt: da)); v.modalPresentationStyle = .fullScreen
        seite?.window?.rootViewController?.present(v, animated: false)
    }

    private struct Tafel: View {
        @Environment(\.colorScheme) private var schema
        let s: Stand, ruhe: Stand, echt: Stand
        private func karte<V: View>(_ b: CGFloat, _ v: V) -> some View { v.padding(16).frame(width: b, height: 164).background(Farbe.grund(schema)).clipShape(RoundedRectangle(cornerRadius: 24, style: .continuous)) }
        var body: some View {
            VStack(spacing: 12) {
                HStack(spacing: 12) { karte(164, HeuteAnsicht(s: s, art: .systemSmall)); karte(164, EssenAnsicht(s: s, art: .systemSmall)) }
                karte(340, HeuteAnsicht(s: s, art: .systemMedium)); karte(340, EssenAnsicht(s: s, art: .systemMedium))
                HStack(spacing: 12) { karte(164, HeuteAnsicht(s: ruhe, art: .systemSmall)); karte(164, HeuteAnsicht(s: echt, art: .systemSmall)) }
            }.frame(maxWidth: .infinity, maxHeight: .infinity).background(Color.gray.opacity(0.45))
        }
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
