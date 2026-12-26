import Capacitor
import UIKit

/// Ganz unten die Seite (Web-App), darüber Apples Leiste und das Zahnrad.
final class HauptAnsicht: UIViewController {
    let seite = SeitenAnsicht()
    let leisten = LeistenAnsicht()

    override func viewDidLoad() {
        super.viewDidLoad()
        view.backgroundColor = UIColor(named: "Grund")
        addChild(seite)
        for teil in [seite.view!, leisten] {
            teil.translatesAutoresizingMaskIntoConstraints = false
            view.addSubview(teil)
            NSLayoutConstraint.activate([
                teil.topAnchor.constraint(equalTo: view.topAnchor), teil.bottomAnchor.constraint(equalTo: view.bottomAnchor),
                teil.leadingAnchor.constraint(equalTo: view.leadingAnchor), teil.trailingAnchor.constraint(equalTo: view.trailingAnchor)
            ])
        }
        seite.didMove(toParent: self)
    }

    // Uhrzeit und Akku oben: hell oder dunkel bestimmt die Seite
    override var childForStatusBarStyle: UIViewController? { seite }
    override var childForStatusBarHidden: UIViewController? { seite }
    override var childForHomeIndicatorAutoHidden: UIViewController? { seite }
    override var supportedInterfaceOrientations: UIInterfaceOrientationMask { seite.supportedInterfaceOrientations }
}

/// Die Web-App. Die Plugins aus node_modules meldet Capacitor selbst an, die der App hier.
final class SeitenAnsicht: CAPBridgeViewController {
    override func capacitorDidLoad() {
        bridge?.registerPluginInstance(StartPlugin())
        bridge?.registerPluginInstance(SymbolPlugin())
        bridge?.registerPluginInstance(LeistePlugin())
        #if DEBUG
        // Nur beim Ausprobieren: mit der Startangabe „-HTProbe wert“ zeigt www/probe.js die Leiste mit Beispieldaten
        if let wert = UserDefaults.standard.string(forKey: "HTProbe"), let daten = try? JSONEncoder().encode([wert]), let text = String(data: daten, encoding: .utf8) {
            webView?.configuration.userContentController.addUserScript(WKUserScript(source: "window.HT_PROBE = \(text)[0];", injectionTime: .atDocumentStart, forMainFrameOnly: true))
        }
        #endif
    }
}
