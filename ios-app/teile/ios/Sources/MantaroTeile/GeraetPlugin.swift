import Capacitor
import UIKit
import WidgetKit

/// Kleine Helfer: Bildschirm anlassen, vorlesen, Dateien speichern, Einstellungen öffnen, Schnellstart, hell oder dunkel
@objc(GeraetPlugin)
public class GeraetPlugin: CAPPlugin, CAPBridgedPlugin {
    public let identifier = "GeraetPlugin"
    public let jsName = "Geraet"
    public let pluginMethods: [CAPPluginMethod] = ["wach", "sag", "speichern", "einstellungen", "widget", "wunsch"].map { CAPPluginMethod(name: $0, returnType: CAPPluginReturnPromise) }

    /// Womit wurde die App geöffnet? Bleibt liegen, bis die Seite fragt.
    private static var wunsch = ""
    /// Ab der ersten Frage bekommt die Seite neue Wünsche als Meldung
    private var gefragt = false
    private var dunkel = false
    private var ablage: Ablage?

    override public func load() {
        let n = NotificationCenter.default
        n.addObserver(self, selector: #selector(link), name: .capacitorOpenURL, object: nil)
        n.addObserver(self, selector: #selector(gewuenscht), name: Self.neuerWunsch, object: nil)
        n.addObserver(self, selector: #selector(hinten), name: UIApplication.didEnterBackgroundNotification, object: nil)
        n.addObserver(self, selector: #selector(farbe), name: UIApplication.didBecomeActiveNotification, object: nil)
        DispatchQueue.main.async { [self] in
            dunkel = istDunkel
            let f = Farbmelder { [weak self] in self?.farbe() }
            bridge?.viewController?.view.addSubview(f)
        }
    }

    // MARK: Bildschirm und Ton

    @objc func wach(_ call: CAPPluginCall) {
        let an = call.getBool("an", true)
        DispatchQueue.main.async { UIApplication.shared.isIdleTimerDisabled = an; call.resolve() }
    }

    /// Wie im Browser gilt „Bildschirm anlassen“ nur, solange die App vorn ist
    @objc private func hinten() { UIApplication.shared.isIdleTimerDisabled = false }

    /// Kurze Ansage. Die Webseite in der App kann selbst nicht gut sprechen.
    @objc func sag(_ call: CAPPluginCall) {
        let s = String(call.getString("t", "").prefix(300))
        call.resolve()
        DispatchQueue.main.async { Sprecher.da.sag(s, sofort: true) }
    }

    // MARK: Datei speichern

    /// Der Nutzer sucht sich selbst aus, wohin
    @objc func speichern(_ call: CAPPluginCall) {
        guard let daten = Data(base64Encoded: call.getString("daten", ""), options: .ignoreUnknownCharacters) else { return call.reject("Die Datei konnte nicht gespeichert werden.") }
        let name = String(call.getString("name", "Mantaro").split(separator: "/").last ?? "Mantaro")
        DispatchQueue.main.async { [self] in
            guard ablage == nil, let vc = bridge?.viewController, vc.presentedViewController == nil else { return call.reject("Auf diesem Gerät lässt sich gerade keine Datei speichern.") }
            do {
                let a = try Ablage(daten, name: name) { [weak self] ok in
                    self?.ablage = nil
                    if ok { call.resolve() } else { call.reject("Abgebrochen.", "abbruch") }
                }
                ablage = a
                vc.present(a.auswahl, animated: true)
            } catch { call.reject("Die Datei konnte nicht gespeichert werden.", nil, error) }
        }
    }

    // MARK: Einstellungen

    /// iOS lässt nur die Seite der App selbst öffnen, nicht die für alle Ortungsdienste. Mitteilungen haben eine eigene Seite.
    @objc func einstellungen(_ call: CAPPluginCall) {
        let meldung = call.getString("wo", "app") == "meldung"
        DispatchQueue.main.async {
            guard let u = URL(string: meldung ? UIApplication.openNotificationSettingsURLString : UIApplication.openSettingsURLString) else { return call.reject("Das lässt sich hier nicht öffnen.") }
            UIApplication.shared.open(u) { if $0 { call.resolve() } else { call.reject("Das lässt sich hier nicht öffnen.") } }
        }
    }

    // MARK: Widget

    /// Der Stand von heute für die Widgets. Er liegt nur auf dem iPhone, im gemeinsamen Ordner von App und Widget.
    @objc func widget(_ call: CAPPluginCall) {
        var o: [String: Any] = [:]
        for k in ["tag", "fertig", "geplant", "serie", "woche", "essen"] { if let w = call.options[k], !(w is NSNull) { o[k] = w } }
        guard JSONSerialization.isValidJSONObject(o), let g = Bundle.main.object(forInfoDictionaryKey: "MantaroGruppe") as? String,
              let ordner = FileManager.default.containerURL(forSecurityApplicationGroupIdentifier: g) else { return call.reject("Der gemeinsame Ordner für die Widgets fehlt.", "fehlt") }
        do {
            let neu = try JSONSerialization.data(withJSONObject: o, options: .sortedKeys), u = ordner.appendingPathComponent("widget.json")
            if (try? Data(contentsOf: u)) != neu { // nur neu malen, wenn sich etwas geändert hat: iOS zählt mit
                try neu.write(to: u, options: [.atomic, .completeFileProtectionUntilFirstUserAuthentication])
                WidgetCenter.shared.reloadAllTimelines()
            }
            call.resolve()
        } catch { call.reject("Der Stand für das Widget konnte nicht gespeichert werden.", nil, error) }
    }

    // MARK: Schnellstart

    static let neuerWunsch = Notification.Name("MantaroWunsch")

    /// Für die App selbst, zum Beispiel bei langem Drücken auf das App-Symbol: "laufen", "essen", "coach", "training"
    @MainActor public static func melde(_ w: String) {
        wunsch = String(w.prefix(20))
        NotificationCenter.default.post(name: neuerWunsch, object: nil)
    }

    /// heimtraining://laufen öffnet die Lauf-Seite. mantaro:// geht genauso.
    static func wunsch(aus u: URL?) -> String? {
        guard let u, let s = u.scheme?.lowercased(), s == "heimtraining" || s == "mantaro", let h = u.host, !h.isEmpty else { return nil }
        return h
    }

    @objc private func link(_ n: Notification) {
        let u = (n.object as? [String: Any])?["url"] as? URL
        DispatchQueue.main.async { if let w = Self.wunsch(aus: u) { Self.melde(w) } }
    }

    @objc private func gewuenscht() {
        guard gefragt, !Self.wunsch.isEmpty else { return }
        notifyListeners("wunsch", data: ["w": Self.wunsch], retainUntilConsumed: true)
        Self.wunsch = ""
    }

    @objc func wunsch(_ call: CAPPluginCall) {
        DispatchQueue.main.async { [self] in
            gefragt = true
            dunkel = istDunkel
            call.resolve(["w": Self.wunsch, "dunkel": dunkel])
            Self.wunsch = ""
        }
    }

    // MARK: hell oder dunkel

    /// Was am iPhone eingestellt ist, auch wenn die App selbst fest auf hell oder dunkel steht
    private var istDunkel: Bool {
        let v = bridge?.viewController?.view
        return (v?.window?.windowScene?.traitCollection ?? v?.traitCollection ?? .current).userInterfaceStyle == .dark
    }

    /// Im Hintergrund stellt iOS kurz um, weil es für die App-Übersicht beide Ansichten fotografiert. Das zählt nicht.
    @objc private func farbe() {
        guard UIApplication.shared.applicationState != .background, istDunkel != dunkel else { return }
        dunkel.toggle()
        notifyListeners("dunkel", data: ["an": dunkel])
    }
}

/// Unsichtbar. Merkt, wenn am iPhone zwischen hell und dunkel umgestellt wird.
private final class Farbmelder: UIView {
    private let f: () -> Void
    init(_ f: @escaping () -> Void) { self.f = f; super.init(frame: .zero); isHidden = true }
    @available(*, unavailable) required init?(coder: NSCoder) { fatalError("nicht benutzt") }

    override func didMoveToWindow() {
        super.didMoveToWindow()
        if #available(iOS 17.0, *) { window?.windowScene?.registerForTraitChanges([UITraitUserInterfaceStyle.self]) { [weak self] (_: UIWindowScene, _) in self?.f() } }
    }

    override func traitCollectionDidChange(_ p: UITraitCollection?) {
        super.traitCollectionDidChange(p)
        f()
    }
}

/// Zeigt die Auswahl „In Dateien sichern“ und räumt danach auf
private final class Ablage: NSObject, UIDocumentPickerDelegate, UIAdaptivePresentationControllerDelegate {
    let auswahl: UIDocumentPickerViewController
    private let ordner: URL
    private var fertig: ((Bool) -> Void)?

    init(_ daten: Data, name: String, _ fertig: @escaping (Bool) -> Void) throws {
        ordner = FileManager.default.temporaryDirectory.appendingPathComponent(UUID().uuidString, isDirectory: true)
        try FileManager.default.createDirectory(at: ordner, withIntermediateDirectories: true)
        let datei = ordner.appendingPathComponent(name)
        try daten.write(to: datei, options: .completeFileProtection)
        auswahl = UIDocumentPickerViewController(forExporting: [datei], asCopy: true)
        self.fertig = fertig
        super.init()
        auswahl.delegate = self
        auswahl.presentationController?.delegate = self
    }

    private func ende(_ ok: Bool) {
        try? FileManager.default.removeItem(at: ordner)
        let f = fertig
        fertig = nil
        f?(ok)
    }

    func documentPicker(_ c: UIDocumentPickerViewController, didPickDocumentsAt u: [URL]) { ende(!u.isEmpty) }
    func documentPickerWasCancelled(_ c: UIDocumentPickerViewController) { ende(false) }
    func presentationControllerDidDismiss(_ c: UIPresentationController) { ende(false) }
}
