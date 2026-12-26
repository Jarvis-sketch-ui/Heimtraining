import Capacitor
import UIKit

/// Liegt über der ganzen Seite: unten Apples Leiste, oben rechts das Zahnrad mit seinem Menü.
/// Das Glas kommt ab iOS 26 vom System, davor sieht beides aus wie in Apples Apps dieser Zeit.
/// Berührungen neben Leiste und Knopf gehen durch zur Seite.
final class LeistenAnsicht: UIView, UITabBarDelegate {
    struct Tab: Equatable {
        let k, n, s: String
        init?(_ o: JSObject) {
            guard let k = o["k"] as? String, let n = o["n"] as? String else { return nil }
            self.k = k; self.n = n; s = o["s"] as? String ?? ""
        }
    }

    struct Punkt {
        let k, n, s: String, rot, an, reihe: Bool, punkte: [Punkt]
        init?(_ o: JSObject) {
            guard let n = o["n"] as? String else { return nil }
            k = o["k"] as? String ?? ""; self.n = n; s = o["s"] as? String ?? ""
            rot = o["rot"] as? Bool ?? false; an = o["an"] as? Bool ?? false; reihe = o["reihe"] as? Bool ?? false
            punkte = (o["punkte"] as? JSArray ?? []).compactMap { ($0 as? JSObject).flatMap(Punkt.init) }
        }
    }

    struct Platz: Equatable { var unten = 0.0, oben = 0.0 }

    var tipp: ((String) -> Void)?
    var wahl: ((String) -> Void)?
    var platzNeu: ((Platz) -> Void)?

    private let leiste = UITabBar()
    private let knopf = UIButton(configuration: LeistenAnsicht.knopfArt())
    private var tabs: [Tab] = []
    private var weg = true
    private var gemeldet = Platz()

    override init(frame: CGRect) {
        super.init(frame: frame)
        leiste.delegate = self
        leiste.isHidden = true
        knopf.isHidden = true
        knopf.showsMenuAsPrimaryAction = true
        knopf.preferredMenuElementOrder = .fixed
        // Sehr große Schrift: der Knopf bleibt klein, zeigt sein Zeichen aber groß, wenn man ihn hält. Die Leiste kann das von selbst
        knopf.showsLargeContentViewer = true
        knopf.scalesLargeContentImage = true
        knopf.addInteraction(UILargeContentViewerInteraction())
        for teil in [leiste, knopf] { teil.translatesAutoresizingMaskIntoConstraints = false; addSubview(teil) }
        NSLayoutConstraint.activate([
            leiste.leadingAnchor.constraint(equalTo: leadingAnchor), leiste.trailingAnchor.constraint(equalTo: trailingAnchor), leiste.bottomAnchor.constraint(equalTo: bottomAnchor),
            knopf.topAnchor.constraint(equalTo: safeAreaLayoutGuide.topAnchor, constant: 6), knopf.trailingAnchor.constraint(equalTo: safeAreaLayoutGuide.trailingAnchor, constant: -16),
            knopf.widthAnchor.constraint(equalToConstant: 44), knopf.heightAnchor.constraint(equalToConstant: 44)
        ])
    }

    @available(*, unavailable) required init?(coder: NSCoder) { fatalError("nur im Code") }

    private static func knopfArt() -> UIButton.Configuration {
        var art: UIButton.Configuration
        if #available(iOS 26.0, *) { art = .glass() } else {
            art = .gray()
            art.background.visualEffect = UIBlurEffect(style: .systemThinMaterial)
            art.background.backgroundColor = .clear
        }
        art.cornerStyle = .capsule
        art.contentInsets = .zero
        art.image = UIImage(systemName: "gearshape.fill", withConfiguration: UIImage.SymbolConfiguration(pointSize: 18, weight: .medium))
        art.baseForegroundColor = .label
        return art
    }

    // MARK: Leiste

    /// Was nil ist, bleibt wie es war
    func zeig(tabs neu: [Tab]?, an: String?, dunkel: Bool?, akzent: String?, weg: Bool) {
        if let dunkel {
            let stil: UIUserInterfaceStyle = dunkel ? .dark : .light
            if leiste.overrideUserInterfaceStyle != stil { leiste.overrideUserInterfaceStyle = stil; knopf.overrideUserInterfaceStyle = stil }
        }
        if let akzent, let farbe = UIColor.capacitor.color(fromHex: akzent) { leiste.tintColor = farbe }
        if let neu, neu != tabs {
            tabs = neu
            leiste.items = neu.enumerated().map { i, t in
                let punkt = UITabBarItem(title: t.n, image: UIImage(systemName: t.s) ?? UIImage(systemName: "circle"), tag: i)
                punkt.accessibilityIdentifier = "tab-" + t.k
                return punkt
            }
        }
        if let an { leiste.selectedItem = tabs.firstIndex { $0.k == an }.flatMap { leiste.items?[$0] } }
        zeigen(!weg && !tabs.isEmpty)
        setNeedsLayout()
    }

    private func zeigen(_ da: Bool) {
        guard weg == da else { return }
        weg = !da
        guard window != nil, !UIAccessibility.isReduceMotionEnabled else {
            leiste.isHidden = weg
            leiste.transform = .identity
            return
        }
        layoutIfNeeded()
        let unten = CGAffineTransform(translationX: 0, y: leiste.bounds.height + 20)
        if da, leiste.isHidden { leiste.transform = unten; leiste.isHidden = false }
        // Verschieben statt Ausblenden: durchsichtiges Glas verliert beim Ausblenden seine Wirkung
        UIView.animate(withDuration: 0.4, delay: 0, usingSpringWithDamping: 0.9, initialSpringVelocity: 0, options: [.beginFromCurrentState, .allowUserInteraction]) {
            self.leiste.transform = da ? .identity : unten
        } completion: { [weak self] _ in
            guard let self, weg else { return } // inzwischen wieder gezeigt
            leiste.isHidden = true
            leiste.transform = .identity
        }
    }

    func tabBar(_ tabBar: UITabBar, didSelect item: UITabBarItem) {
        guard tabs.indices.contains(item.tag) else { return }
        tipp?(tabs[item.tag].k)
    }

    // MARK: Zahnrad

    func menue(_ punkte: [Punkt], titel: String?) {
        let name = titel.flatMap { $0.isEmpty ? nil : $0 } ?? "Einstellungen"
        knopf.accessibilityLabel = name
        knopf.accessibilityIdentifier = "zahnrad"
        knopf.largeContentTitle = name
        knopf.menu = punkte.isEmpty ? nil : UIMenu(title: titel ?? "", children: punkte.map(eintrag))
        knopf.isHidden = punkte.isEmpty
        setNeedsLayout()
    }

    private func eintrag(_ p: Punkt) -> UIMenuElement {
        let bild = p.s.isEmpty ? nil : UIImage(systemName: p.s)
        if !p.punkte.isEmpty { return UIMenu(title: p.n, image: bild, options: p.reihe ? .displayInline : [], children: p.punkte.map(eintrag)) }
        return UIAction(title: p.n, image: bild, attributes: p.rot ? .destructive : [], state: p.an ? .on : .off) { [weak self] _ in self?.wahl?(p.k) }
    }

    /// Die Seite wurde neu geladen: beides sofort weg, ohne Bewegung
    func leer() {
        leiste.layer.removeAllAnimations()
        weg = true
        leiste.isHidden = true
        leiste.transform = .identity
        knopf.isHidden = true
        knopf.menu = nil
    }

    // MARK: Platz

    /// So viel Platz am Rand brauchen Leiste und Knopf, auch solange die Leiste gerade versteckt ist
    func platz() -> Platz { layoutIfNeeded(); return masse }

    private var masse: Platz { Platz(unten: tabs.isEmpty ? 0 : Double(leiste.bounds.height.rounded(.up)), oben: knopf.isHidden ? 0 : Double((knopf.frame.maxY + 6).rounded(.up))) }

    override func layoutSubviews() {
        super.layoutSubviews()
        // Gedreht oder anderes iPhone-Format: die Seite bekommt die neuen Maße
        let neu = masse
        if neu != gemeldet { gemeldet = neu; platzNeu?(neu) }
    }

    override func hitTest(_ point: CGPoint, with event: UIEvent?) -> UIView? {
        let ziel = super.hitTest(point, with: event)
        if ziel === self { return nil }
        // Ab iOS 26 schwebt die Leiste, daneben ist die Seite zu sehen und muss sich bedienen lassen
        if #available(iOS 26.0, *), ziel === leiste { return nil }
        return ziel
    }
}
