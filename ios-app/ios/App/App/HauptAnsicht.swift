import Capacitor
import UIKit

/// Ganz unten die Seite (Web-App), darüber Apples Leiste und das Zahnrad, beim Öffnen ganz oben noch das Startbild.
final class HauptAnsicht: UIViewController {
    enum Start { case bild, bewegt, fertig }

    let seite = SeitenAnsicht()
    let leisten = LeistenAnsicht()
    private(set) var karte: KartenAnsicht?
    private var grund: (UIColor?, UIColor?)
    /// Dieselbe Vorlage, die iOS beim Öffnen zeigt. So sitzt der Rochen auf den Punkt genau gleich
    private let startbild = UIStoryboard(name: "LaunchScreen", bundle: nil).instantiateInitialViewController()?.view
    private var stand = Start.bild
    private var ablauf: DispatchWorkItem?

    override func loadView() { view = Grund(self) }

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

    // MARK: Karte

    /// Legt Apples Karte hinter die Seite und macht die Seite durchsichtig. Was sie davon wirklich durchlässt, bestimmt die Seite selbst (Klasse akarte)
    func karteZeigen(_ ort: CGRect, frei: [CGRect], dunkel: Bool, unten: CGFloat) {
        let k = karte ?? KartenAnsicht(frame: ort)
        if karte == nil {
            karte = k
            k.accessibilityElementsHidden = true
            view.insertSubview(k, belowSubview: seite.view)
            durchsichtig(true)
        }
        k.frame = ort
        k.frei = frei
        k.overrideUserInterfaceStyle = dunkel ? .dark : .light
        k.rand(UIEdgeInsets(top: 8, left: 16, bottom: unten + 6, right: 16))
    }

    func karteWeg() {
        guard let k = karte else { return }
        karte = nil
        durchsichtig(false)
        k.removeFromSuperview()
    }

    private func durchsichtig(_ an: Bool) {
        guard let w = seite.webView else { return }
        if an { grund = (w.backgroundColor, w.scrollView.backgroundColor) }
        w.isOpaque = !an
        w.backgroundColor = an ? .clear : grund.0
        w.scrollView.backgroundColor = an ? .clear : grund.1
    }

    // Uhrzeit und Akku oben: hell oder dunkel bestimmt die Seite. Beim Start ist der Grund immer dunkel
    override var preferredStatusBarStyle: UIStatusBarStyle { .lightContent }
    override var childForStatusBarStyle: UIViewController? { stand == .fertig ? seite : nil }
    override var childForStatusBarHidden: UIViewController? { seite }
    override var childForHomeIndicatorAutoHidden: UIViewController? { seite }
    override var supportedInterfaceOrientations: UIInterfaceOrientationMask { seite.supportedInterfaceOrientations }
}

/// Gibt Tipps auf die Karte weiter, obwohl die Seite darüber liegt. Knöpfe der Seite auf der Karte (frei) gehen vor
private final class Grund: UIView {
    private weak var haupt: HauptAnsicht?
    init(_ haupt: HauptAnsicht) { self.haupt = haupt; super.init(frame: UIScreen.main.bounds) }
    @available(*, unavailable) required init?(coder: NSCoder) { fatalError("Nur im Code") }

    override func hitTest(_ p: CGPoint, with e: UIEvent?) -> UIView? {
        let ziel = super.hitTest(p, with: e)
        guard let haupt, let k = haupt.karte, k.frame.contains(p), !k.frei.contains(where: { $0.contains(p) }), let ziel, ziel.isDescendant(of: haupt.seite.view) else { return ziel }
        return k.hitTest(convert(p, to: k), with: e) ?? ziel
    }
}

/// Die Web-App. Die Plugins aus node_modules meldet Capacitor selbst an, die der App hier.
final class SeitenAnsicht: CAPBridgeViewController {
    override func capacitorDidLoad() {
        bridge?.registerPluginInstance(StartPlugin())
        bridge?.registerPluginInstance(SymbolPlugin())
        bridge?.registerPluginInstance(LeistePlugin())
        bridge?.registerPluginInstance(AnmeldePlugin())
        bridge?.registerPluginInstance(KartePlugin())
        #if DEBUG
        Probe.los(webView)
        #endif
    }
}
