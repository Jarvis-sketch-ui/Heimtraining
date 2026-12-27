import CoreLocation
import MantaroKern
import UIKit

/// Zeichnet einen Lauf auf, auch wenn der Bildschirm aus ist.
/// Der Standort läuft nur, solange die Lauf-Seite offen ist oder ein Lauf aufgezeichnet wird, und nur für einen Lauf auch im Hintergrund.
/// Nur vom Haupt-Thread aus benutzen.
final class LaufDienst: NSObject, CLLocationManagerDelegate {
    static let da = LaufDienst()

    enum Fehler { case verboten, aus }

    let aufnahme = LaufAufnahme(ordner: FileManager.default.urls(for: .applicationSupportDirectory, in: .userDomainMask)[0].appendingPathComponent("lauf", isDirectory: true))
    /// Ein Punkt, bevor der Lauf begonnen hat
    var punkt: (LaufPunkt) -> Void = { _ in }

    private let ort = CLLocationManager()
    /// Lauf-Seite offen: Signal schon einmal suchen
    private var warm = false
    /// Wie oft gestoppt wurde. So merkt „bereit“, dass die Lauf-Seite während der Frage nach dem Standort geschlossen wurde.
    private(set) var stopps = 0
    /// Ältere Punkte hat das iPhone noch vom letzten Mal, sie gehören nicht zum Lauf
    private var seit = Date.distantPast
    private var fragen: [(Fehler?) -> Void] = []
    /// Ab iOS 17: hält die Aufzeichnung im Hintergrund am Leben. Endet, wenn niemand sie mehr festhält.
    private var sitzung: AnyObject?

    override private init() {
        super.init()
        ort.delegate = self
        ort.desiredAccuracy = kCLLocationAccuracyBest
        ort.distanceFilter = kCLDistanceFilterNone
        ort.activityType = .fitness
        // An der Ampel darf iOS nicht von selbst aufhören, sonst fehlt der Rest des Laufs
        ort.pausesLocationUpdatesAutomatically = false
        aufnahme.sprich = { Sprecher.da.sag($0) }
        aufnahme.brumm = { Sprecher.da.brumm() }
        let n = NotificationCenter.default
        n.addObserver(self, selector: #selector(hinten), name: UIApplication.didEnterBackgroundNotification, object: nil)
        n.addObserver(self, selector: #selector(vorn), name: UIApplication.willEnterForegroundNotification, object: nil)
    }

    // MARK: Erlaubnis

    /// Fragt nach dem Standort, wenn nötig. nil heißt: darf und ist genau genug
    func frage(_ fertig: @escaping (Fehler?) -> Void) {
        // Ist der Standort am ganzen iPhone aus? Die Antwort kann dauern, darum nicht auf dem Haupt-Thread
        DispatchQueue.global(qos: .userInitiated).async {
            let an = CLLocationManager.locationServicesEnabled()
            DispatchQueue.main.async { [self] in
                guard an else { return fertig(.aus) }
                fragen.append(fertig)
                if fragen.count == 1 { pruefe() }
            }
        }
    }

    private func pruefe() {
        switch ort.authorizationStatus {
        case .notDetermined: ort.requestWhenInUseAuthorization() // weiter geht es in locationManagerDidChangeAuthorization
        case .authorizedAlways, .authorizedWhenInUse:
            if ort.accuracyAuthorization == .fullAccuracy { return antworte(nil) }
            // „Genauer Standort“ ist aus: für diesen Lauf darum bitten. Der Text dazu steht in der Info.plist.
            ort.requestTemporaryFullAccuracyAuthorization(withPurposeKey: "Lauf") { [weak self] _ in
                DispatchQueue.main.async { if let self { self.antworte(self.darf ? nil : .verboten) } }
            }
        default: antworte(.verboten)
        }
    }

    private func antworte(_ f: Fehler?) {
        let l = fragen
        fragen = []
        for x in l { x(f) }
    }

    private var erlaubt: Bool { ort.authorizationStatus == .authorizedWhenInUse || ort.authorizationStatus == .authorizedAlways }
    private var darf: Bool { erlaubt && ort.accuracyAuthorization == .fullAccuracy }

    func locationManagerDidChangeAuthorization(_ m: CLLocationManager) {
        if !fragen.isEmpty && m.authorizationStatus != .notDetermined { pruefe() }
        // Erlaubnis mitten im Lauf weggenommen: Der Lauf bleibt gespeichert, die App bietet ihn wieder an
        if aufnahme.laeuft && !erlaubt { stopp() }
    }

    // MARK: Aufzeichnung

    func waerme() {
        guard !aufnahme.laeuft, !warm else { return }
        warm = true
        if UIApplication.shared.applicationState != .background { horche() }
    }

    /// Steht der Hintergrund-Modus nicht in der Info.plist, würde iOS die App beenden
    private static let hintergrund = (Bundle.main.object(forInfoDictionaryKey: "UIBackgroundModes") as? [String])?.contains("location") == true

    private func horche(lauf: Bool = false, ab: Date = Date()) {
        ort.stopUpdatingLocation()
        seit = ab
        if lauf && Self.hintergrund {
            ort.allowsBackgroundLocationUpdates = true
            ort.showsBackgroundLocationIndicator = true
            if #available(iOS 17.0, *) { sitzung = CLBackgroundActivitySession() }
        }
        ort.startUpdatingLocation()
    }

    private func still() {
        ort.stopUpdatingLocation()
        if ort.allowsBackgroundLocationUpdates { ort.allowsBackgroundLocationUpdates = false }
        ort.showsBackgroundLocationIndicator = false
        if #available(iOS 17.0, *) { (sitzung as? CLBackgroundActivitySession)?.invalidate() }
        sitzung = nil
        warm = false
    }

    /// fort: mit dem Lauf aus der Datei weitermachen, wenn es ihn gibt
    func start(auto: Bool, ton: Bool, ziel: String, fort: Bool, pause: Bool) {
        warm = false
        if !(fort && aufnahme.weiter(pause: pause)) { aufnahme.beginne(auto: auto, ton: ton, ziel: ziel) }
        horche(lauf: true)
    }

    func stopp() {
        stopps += 1
        aufnahme.ende()
        still()
    }

    /// iOS hat die App mitten im Lauf beendet und jetzt im Hintergrund neu gestartet: einfach weiter aufzeichnen
    /// Direkt beim Start sagt iOS bei Apps mit Szenen immer „Hintergrund“, auch wenn der Nutzer die App gerade öffnet.
    /// Erst kurz danach steht fest, was stimmt. Öffnet er sie selbst, fragt die Lauf-Seite ihn, ob es weitergehen soll.
    func weckruf() {
        guard aufnahme.unterbrochen, Self.hintergrund else { return }
        DispatchQueue.main.asyncAfter(deadline: .now() + 1) { [self] in weiterHinten() }
    }

    private func weiterHinten() {
        guard aufnahme.unterbrochen, darf, UIApplication.shared.applicationState == .background else { return }
        // Was iOS inzwischen gesammelt hat, liefert es nach
        if aufnahme.weiter(hoechstens: 14 * 3_600_000) { horche(lauf: true, ab: aufnahme.punkte.last.map { Date(timeIntervalSince1970: $0.t / 1000 + 1) } ?? Date()) }
    }

    @objc private func hinten() { if warm && !aufnahme.laeuft { ort.stopUpdatingLocation() } }
    @objc private func vorn() { if warm && !aufnahme.laeuft { horche() } }

    func locationManager(_ m: CLLocationManager, didUpdateLocations l: [CLLocation]) {
        for x in l where x.horizontalAccuracy >= 0 && x.timestamp > seit.addingTimeInterval(-1) {
            let p = LaufPunkt(x)
            if aufnahme.laeuft { aufnahme.nimm(p) } else if warm { punkt(p) }
        }
    }

    func locationManager(_ m: CLLocationManager, didFailWithError e: Error) {
        // Kein Signal ist kein Fehler, das GPS sucht weiter. Verboten meldet locationManagerDidChangeAuthorization.
        if (e as? CLError)?.code != .locationUnknown { NSLog("Mantaro: Standort: %@", e.localizedDescription) }
    }
}

extension LaufPunkt {
    init(_ l: CLLocation) {
        self.init(t: (l.timestamp.timeIntervalSince1970 * 1000).rounded(), lat: l.coordinate.latitude, lon: l.coordinate.longitude, acc: l.horizontalAccuracy,
                  alt: l.verticalAccuracy > 0 ? l.altitude : .nan, spd: l.speed >= 0 ? l.speed : .nan)
    }
}

/// Für die App selbst: gleich beim Start aufrufen, in application(_:didFinishLaunchingWithOptions:)
public enum MantaroTeile {
    /// Hat iOS die App während eines Laufs beendet und im Hintergrund neu gestartet, geht die Aufzeichnung weiter
    @MainActor public static func gestartet() { LaufDienst.da.weckruf() }
}
