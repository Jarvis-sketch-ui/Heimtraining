import MapKit
import UIKit

/// Ein gelaufener Weg: Stücke in der Farbe des Tempos, dazu Start und Ende
struct Weg {
    struct Teil { let farbe: UIColor, punkte: [CLLocationCoordinate2D] }
    var teile: [Teil] = [], start: CLLocationCoordinate2D?, ende: CLLocationCoordinate2D?

    /// Kleinstes Rechteck um den Weg, aber nie enger als 300 Meter. Sonst sieht man nur ein Stück Straße
    var rahmen: MKMapRect? {
        let alle = teile.flatMap(\.punkte) + [start, ende].compactMap { $0 }
        guard let erster = alle.first else { return nil }
        let r = alle.reduce(MKMapRect.null) { $0.union(MKMapRect(origin: MKMapPoint($1), size: MKMapSize(width: 0, height: 0))) }
        let m = MKMapPointsPerMeterAtLatitude(erster.latitude) * 300, b = max(r.width, m), h = max(r.height, m)
        return MKMapRect(x: r.midX - b / 2, y: r.midY - h / 2, width: b, height: h)
    }
}

/// Apples Karte mit dem Weg. Beim Laufen liegt sie hinter der Seite, die an dieser Stelle durchsichtig ist.
final class KartenAnsicht: UIView, MKMapViewDelegate, UIGestureRecognizerDelegate {
    private final class Linie: MKPolyline { var farbe = UIColor.systemBlue, breite: CGFloat = 5 }
    private final class Punkt: MKPointAnnotation { var farbe = UIColor.systemBlue }

    private let karte = MKMapView()
    private var hier: Punkt?
    private var gezogen = Date.distantPast
    /// Wo Knöpfe der Seite über der Karte liegen. Dort geht jeder Tipp an die Seite
    var frei: [CGRect] = []

    override init(frame: CGRect) {
        super.init(frame: frame)
        karte.delegate = self
        karte.preferredConfiguration = Self.aussehen
        karte.showsCompass = false
        karte.autoresizingMask = [.flexibleWidth, .flexibleHeight]
        karte.frame = bounds
        addSubview(karte)
        let zug = UIPanGestureRecognizer(target: self, action: #selector(zieht))
        zug.delegate = self
        karte.addGestureRecognizer(zug)
        karte.region = MKCoordinateRegion(center: CLLocationCoordinate2D(latitude: 51.16, longitude: 10.45), latitudinalMeters: 900_000, longitudinalMeters: 900_000)
    }

    @available(*, unavailable) required init?(coder: NSCoder) { fatalError("Nur im Code") }

    /// Ruhige Farben, echte Höhen, keine Läden und Lokale
    private static var aussehen: MKStandardMapConfiguration {
        let a = MKStandardMapConfiguration(elevationStyle: .realistic, emphasisStyle: .muted)
        a.pointOfInterestFilter = .excludingAll
        return a
    }

    /// Platz unten und oben, den die Seite verdeckt. Dort dürfen Apples Logo und „Rechtliches“ nicht liegen
    func rand(_ r: UIEdgeInsets) { if karte.layoutMargins != r { karte.layoutMargins = r } }

    // MARK: Weg

    func zeig(_ weg: Weg, live: Bool) {
        let alt = karte.overlays
        // Erst alle weißen oder schwarzen Säume, dann die Farben. So liegt kein Saum über einer Farbe
        for saum in [true, false] {
            karte.addOverlays(weg.teile.map { t in
                let l = Linie(coordinates: t.punkte, count: t.punkte.count)
                if saum { l.farbe = UIColor { $0.userInterfaceStyle == .dark ? .black.withAlphaComponent(0.6) : .white.withAlphaComponent(0.8) }; l.breite = 9 } else { l.farbe = t.farbe }
                return l
            }, level: .aboveRoads)
        }
        // Die alte Linie erst weg, wenn die neue steht. Sonst flackert es
        DispatchQueue.main.asyncAfter(deadline: .now() + 0.3) { [weak self] in self?.karte.removeOverlays(alt) }
        karte.removeAnnotations(karte.annotations.filter { $0 !== hier || !live })
        if let s = weg.start { karte.addAnnotation(punkt(s, .systemGreen)) }
        if live { if let e = weg.ende, hier == nil { laufe(nach: e) } } else {
            hier = nil
            if let e = weg.ende { karte.addAnnotation(punkt(e, .systemPink)) }
        }
    }

    private func punkt(_ ort: CLLocationCoordinate2D, _ farbe: UIColor) -> Punkt {
        let p = Punkt()
        p.coordinate = ort
        p.farbe = farbe
        return p
    }

    /// Der blaue Punkt wandert mit, die Karte auch. Hat jemand die Karte verschoben, bleibt sie 9 Sekunden stehen
    func laufe(nach ort: CLLocationCoordinate2D) {
        if let hier {
            UIView.animate(withDuration: 0.9, delay: 0, options: [.curveLinear, .beginFromCurrentState]) { hier.coordinate = ort }
            if Date().timeIntervalSince(gezogen) > 9 { karte.setCenter(ort, animated: true) }
        } else {
            let p = punkt(ort, .systemBlue)
            hier = p
            karte.addAnnotation(p)
            karte.setRegion(MKCoordinateRegion(center: ort, latitudinalMeters: 500, longitudinalMeters: 500), animated: false)
        }
    }

    func passe(_ weg: Weg, rand: UIEdgeInsets) {
        if let r = weg.rahmen { karte.setVisibleMapRect(r, edgePadding: rand, animated: false) }
    }

    @objc private func zieht() { gezogen = Date() }
    func gestureRecognizer(_ g: UIGestureRecognizer, shouldRecognizeSimultaneouslyWith other: UIGestureRecognizer) -> Bool { true }

    func mapView(_ mapView: MKMapView, rendererFor overlay: MKOverlay) -> MKOverlayRenderer {
        guard let l = overlay as? Linie else { return MKOverlayRenderer(overlay: overlay) }
        let r = MKPolylineRenderer(polyline: l)
        r.strokeColor = l.farbe.resolvedColor(with: mapView.traitCollection)
        r.lineWidth = l.breite
        r.lineCap = .round
        r.lineJoin = .round
        return r
    }

    func mapView(_ mapView: MKMapView, viewFor annotation: MKAnnotation) -> MKAnnotationView? {
        guard let p = annotation as? Punkt else { return nil }
        let v = mapView.dequeueReusableAnnotationView(withIdentifier: "punkt") ?? MKAnnotationView(annotation: p, reuseIdentifier: "punkt")
        v.annotation = p
        v.bounds = CGRect(x: 0, y: 0, width: 20, height: 20)
        v.layer.cornerRadius = 10
        v.layer.borderWidth = 3
        v.layer.borderColor = UIColor.white.cgColor
        v.backgroundColor = p.farbe
        v.isEnabled = false
        v.zPriority = p === hier ? .max : .defaultUnselected
        return v
    }

    // MARK: Standbild für gespeicherte Läufe

    static func bild(_ weg: Weg, groesse: CGSize, dunkel: Bool, fertig: @escaping (Data?) -> Void) {
        guard let r = weg.rahmen, groesse.width > 90, groesse.height > 90 else { return fertig(nil) }
        let o = MKMapSnapshotter.Options(), k = max(r.width / (groesse.width - 72), r.height / (groesse.height - 72)), b = groesse.width * k, h = groesse.height * k
        o.size = groesse
        o.mapRect = MKMapRect(x: r.midX - b / 2, y: r.midY - h / 2, width: b, height: h)
        o.mapType = .mutedStandard
        o.pointOfInterestFilter = .excludingAll
        o.traitCollection = UITraitCollection(traitsFrom: [UITraitCollection(userInterfaceStyle: dunkel ? .dark : .light), UITraitCollection(displayScale: 3)])
        MKMapSnapshotter(options: o).start(with: .main) { s, _ in
            guard let s else { return fertig(nil) }
            let f = UIGraphicsImageRendererFormat()
            f.scale = s.image.scale
            f.opaque = true
            fertig(UIGraphicsImageRenderer(size: s.image.size, format: f).jpegData(withCompressionQuality: 0.86) { _ in
                s.image.draw(at: .zero)
                for saum in [true, false] {
                    for t in weg.teile where t.punkte.count > 1 {
                        let p = UIBezierPath()
                        p.move(to: s.point(for: t.punkte[0]))
                        t.punkte.dropFirst().forEach { p.addLine(to: s.point(for: $0)) }
                        p.lineCapStyle = .round
                        p.lineJoinStyle = .round
                        p.lineWidth = saum ? 9 : 5
                        (saum ? (dunkel ? UIColor.black.withAlphaComponent(0.6) : UIColor.white.withAlphaComponent(0.8)) : t.farbe).setStroke()
                        p.stroke()
                    }
                }
                for (ort, farbe) in [(weg.start, UIColor.systemGreen), (weg.ende, UIColor.systemPink)] {
                    guard let ort else { continue }
                    let m = s.point(for: ort), kreis = UIBezierPath(ovalIn: CGRect(x: m.x - 8.5, y: m.y - 8.5, width: 17, height: 17))
                    farbe.setFill(); UIColor.white.setStroke()
                    kreis.lineWidth = 3
                    kreis.fill(); kreis.stroke()
                }
            })
        }
    }
}

/// Die Karte groß zum Anschauen, Verschieben und Zoomen
final class GrosseKarte: UIViewController {
    private let weg: Weg, karte = KartenAnsicht(frame: .zero)
    private var gepasst = false

    init(_ weg: Weg, dunkel: Bool) {
        self.weg = weg
        super.init(nibName: nil, bundle: nil)
        modalPresentationStyle = .fullScreen
        overrideUserInterfaceStyle = dunkel ? .dark : .light
    }

    @available(*, unavailable) required init?(coder: NSCoder) { fatalError("Nur im Code") }

    override func viewDidLoad() {
        super.viewDidLoad()
        var art: UIButton.Configuration
        if #available(iOS 26.0, *) { art = .glass() } else { art = .gray(); art.cornerStyle = .capsule }
        art.image = UIImage(systemName: "xmark", withConfiguration: UIImage.SymbolConfiguration(pointSize: 17, weight: .semibold))
        let zu = UIButton(configuration: art, primaryAction: UIAction { [weak self] _ in self?.dismiss(animated: true) })
        zu.accessibilityLabel = "Schließen"
        for teil in [karte, zu] { teil.translatesAutoresizingMaskIntoConstraints = false; view.addSubview(teil) }
        NSLayoutConstraint.activate([
            karte.topAnchor.constraint(equalTo: view.topAnchor), karte.bottomAnchor.constraint(equalTo: view.bottomAnchor),
            karte.leadingAnchor.constraint(equalTo: view.leadingAnchor), karte.trailingAnchor.constraint(equalTo: view.trailingAnchor),
            zu.topAnchor.constraint(equalTo: view.safeAreaLayoutGuide.topAnchor, constant: 8), zu.trailingAnchor.constraint(equalTo: view.safeAreaLayoutGuide.trailingAnchor, constant: -16),
            zu.widthAnchor.constraint(equalToConstant: 48), zu.heightAnchor.constraint(equalToConstant: 48)
        ])
        karte.zeig(weg, live: false)
    }

    override func viewDidLayoutSubviews() {
        super.viewDidLayoutSubviews()
        guard !gepasst, view.bounds.width > 0 else { return }
        gepasst = true
        karte.layoutIfNeeded()
        karte.passe(weg, rand: UIEdgeInsets(top: 90, left: 44, bottom: 60, right: 44))
    }
}
