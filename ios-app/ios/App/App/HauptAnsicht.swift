import Capacitor
import UIKit

/// Ganz unten die Seite (Web-App), darüber Apples Leiste und das Zahnrad, beim Öffnen ganz oben noch das Startbild.
final class HauptAnsicht: UIViewController {
    enum Start { case bild, bewegt, fertig }

    let seite = SeitenAnsicht()
    let leisten = LeistenAnsicht()
    /// Dieselbe Vorlage, die iOS beim Öffnen zeigt. So sitzt der Rochen auf den Punkt genau gleich
    private let startbild = UIStoryboard(name: "LaunchScreen", bundle: nil).instantiateInitialViewController()?.view
    private var stand = Start.bild
    private var ablauf: DispatchWorkItem?

    override func viewDidLoad() {
        super.viewDidLoad()
        view.backgroundColor = UIColor(named: "Grund")
        addChild(seite)
        for teil in [seite.view!, leisten, startbild].compactMap({ $0 }) {
            teil.translatesAutoresizingMaskIntoConstraints = false
            view.addSubview(teil)
            NSLayoutConstraint.activate([
                teil.topAnchor.constraint(equalTo: view.topAnchor), teil.bottomAnchor.constraint(equalTo: view.bottomAnchor),
                teil.leadingAnchor.constraint(equalTo: view.leadingAnchor), teil.trailingAnchor.constraint(equalTo: view.trailingAnchor)
            ])
        }
        seite.didMove(toParent: self)
        leisten.wartet = true
        startbild?.accessibilityElementsHidden = true
        spaetestens(4)
    }

    // MARK: Start

    /// Die Seite hat ihr Logo gemalt. bewegt: jetzt läuft dort die Animation, Leiste und Zahnrad warten so lange. Sonst ist der Start vorbei
    func start(bewegt: Bool) {
        setz(bewegt ? .bewegt : .fertig)
        if bewegt { spaetestens(4) }
    }

    /// Meldet sich die Seite nicht, geht es trotzdem weiter. Niemand soll vor einem stehenden Bild sitzen
    private func spaetestens(_ sekunden: Double) {
        ablauf?.cancel()
        let ende = DispatchWorkItem { [weak self] in self?.setz(.fertig, weich: true) }
        ablauf = ende
        DispatchQueue.main.asyncAfter(deadline: .now() + sekunden, execute: ende)
    }

    private func setz(_ neu: Start, weich: Bool = false) {
        ablauf?.cancel()
        stand = neu
        if let bild = startbild, bild.superview != nil {
            // Hat die Seite dasselbe Bild schon gemalt, reicht Wegnehmen. Sonst weich, damit nichts springt
            if weich {
                bild.isUserInteractionEnabled = false
                UIView.animate(withDuration: 0.25) { bild.alpha = 0 } completion: { _ in bild.removeFromSuperview() }
            } else { bild.removeFromSuperview() }
        }
        leisten.wartet = neu != .fertig
        setNeedsStatusBarAppearanceUpdate()
    }

    // Uhrzeit und Akku oben: hell oder dunkel bestimmt die Seite. Beim Start ist der Grund immer dunkel
    override var preferredStatusBarStyle: UIStatusBarStyle { .lightContent }
    override var childForStatusBarStyle: UIViewController? { stand == .fertig ? seite : nil }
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
        bridge?.registerPluginInstance(AnmeldePlugin())
        #if DEBUG
        Probe.los(webView)
        #endif
    }
}
