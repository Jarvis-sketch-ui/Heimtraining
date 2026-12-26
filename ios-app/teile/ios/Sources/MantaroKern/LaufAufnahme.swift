import Foundation

/// Der Lauf, der gerade aufgezeichnet wird: sammelt Punkte im Speicher und in einer Datei und sagt Kilometer, Halbzeit und Ziel an.
/// Kennt weder GPS noch Ton, damit sich alles ohne iPhone testen lässt. Immer vom selben Thread aus benutzen.
public final class LaufAufnahme {
    public private(set) var laeuft = false
    public private(set) var pausiert = false
    /// Beginn in ms
    public private(set) var start = 0.0
    public private(set) var auto = true
    public private(set) var ziel = ""
    public private(set) var punkte: [LaufPunkt] = []
    public var ton = true

    public var sprich: (String) -> Void = { _ in }
    public var brumm: () -> Void = {}
    /// Ein Eintrag ist dazugekommen
    public var neu: () -> Void = {}

    public let datei: LaufDatei
    private let uhr: () -> Double
    private var motor = LaufMotor()
    private var stift: FileHandle?
    private var gesagt = 0
    private var zielSchritt = 0
    private var verwerfen = false

    /// uhr: jetzige Zeit in ms
    public init(ordner: URL, uhr: @escaping () -> Double = { (Date().timeIntervalSince1970 * 1000).rounded() }) {
        datei = LaufDatei(ordner: ordner)
        self.uhr = uhr
    }

    public func beginne(auto: Bool, ton: Bool, ziel: String) {
        schliesse()
        punkte = []; verwerfen = false; pausiert = false; gesagt = 0; zielSchritt = 0
        self.auto = auto; self.ton = ton
        self.ziel = ziel.range(of: "^[km][0-9]+(\\.[0-9]+)?$", options: .regularExpression) == nil ? "" : ziel
        start = uhr()
        motor = LaufMotor(auto: auto)
        try? datei.anlegen()
        datei.weglegen() // ein unterbrochener Lauf, über den noch nicht entschieden ist, bleibt liegen
        let kopf = LaufRest(start: start, auto: auto, ton: ton, ziel: self.ziel, punkte: []).kopf + "\n"
        try? kopf.write(to: datei.jetzt, atomically: true, encoding: .utf8)
        los()
        if ton { sprich("Los geht's.") }
    }

    /// Mit dem Lauf aus der Datei weitermachen. false: Es gibt keinen oder er ist zu alt.
    public func weiter(pause: Bool? = nil, hoechstens ms: Double = LaufDatei.tage * LaufDatei.tag) -> Bool {
        schliesse()
        guard let r = datei.lies(datei.jetzt), uhr() - r.zuletzt <= ms else { return false }
        start = r.start; auto = r.auto; ton = r.ton; ziel = r.ziel; punkte = r.punkte
        pausiert = false; verwerfen = false
        motor = LaufMotor(auto: auto)
        for p in punkte { if let an = p.pause { pausiert = an; motor.setzePause(an) } else { rechne(p) } }
        gesagt = motor.km.count
        let a = anteil ?? 0
        zielSchritt = a >= 1 ? 2 : a >= 0.5 ? 1 : 0
        los()
        if let pause, pause != pausiert { stelle(pause: pause, sagen: false) }
        return true
    }

    /// Wurde die App mitten in einer Aufzeichnung beendet?
    public var unterbrochen: Bool { !laeuft && FileManager.default.fileExists(atPath: datei.marke.path) }

    private func los() {
        try? Data().write(to: datei.marke)
        stift = try? FileHandle(forWritingTo: datei.jetzt)
        _ = try? stift?.seekToEnd()
        laeuft = true
    }

    private func schliesse() { try? stift?.close(); stift = nil }

    public func stelle(pause an: Bool, sagen: Bool = true) {
        guard laeuft, pausiert != an else { return }
        pausiert = an
        motor.setzePause(an)
        merk(.pause(an, t: uhr()))
        if ton && sagen { sprich(an ? "Pause." : "Weiter geht's.") }
    }

    /// Ein neuer Punkt vom GPS
    public func nimm(_ p: LaufPunkt) {
        guard laeuft, p.acc <= 200 else { return }
        merk(p)
        rechne(p)
        sagAn()
    }

    private func rechne(_ p: LaufPunkt) { motor.punkt(t: p.t, lat: p.lat, lon: p.lon, acc: p.acc, spd: p.spd.isNaN ? nil : p.spd) }

    private func merk(_ p: LaufPunkt) {
        punkte.append(p)
        try? stift?.write(contentsOf: Data((p.zeile + "\n").utf8))
        if punkte.count % 60 == 0 { try? stift?.synchronize() }
        neu()
    }

    private func sagAn() {
        let n = motor.km.count
        if n > gesagt {
            gesagt = n
            if ton {
                let ganz = motor.km[n - 1], letzter = ganz - (n > 1 ? motor.km[n - 2] : 0)
                sprich("\(n) Kilometer. Zeit \(LaufMotor.sag(ganz)). Letzter Kilometer \(LaufMotor.sag(letzter)).")
                brumm()
            }
        }
        guard let a = anteil else { return }
        if a >= 0.5 && zielSchritt < 1 {
            zielSchritt = 1
            if ton && a < 0.98 { sprich("Halbzeit. Weiter so.") }
        }
        if a >= 1 && zielSchritt < 2 {
            zielSchritt = 2
            if ton { sprich("Ziel geschafft. Stark!"); brumm() }
        }
    }

    /// Wie viel vom Ziel geschafft ist, 1 heißt ganz
    private var anteil: Double? {
        guard let z = Double(ziel.dropFirst()), z > 0 else { return nil }
        return ziel.hasPrefix("k") ? motor.m / (z * 1000) : motor.ms / 60000 / z
    }

    /// Die Datei bleibt liegen, bis der Lauf gespeichert oder verworfen ist (vergiss)
    public func ende() {
        guard laeuft else { return }
        laeuft = false; pausiert = false
        schliesse()
        try? FileManager.default.removeItem(at: datei.marke)
        if verwerfen { verwerfen = false; datei.weg(); punkte = [] }
    }

    /// Lauf ist gespeichert oder verworfen: Datei löschen, notfalls erst, wenn die Aufzeichnung zu Ende ist
    public func vergiss(alles: Bool = false) {
        if laeuft { verwerfen = true } else { datei.weg(); punkte = [] }
        if alles { datei.alleWeg(auchJetzt: !laeuft) }
    }

    /// Ein Lauf, der unterbrochen wurde. nil: Es gibt keinen oder gerade läuft einer.
    public func rest() -> LaufRest? {
        if laeuft { return nil }
        datei.vorholen(zeit: uhr())
        return datei.lies(datei.jetzt)
    }
}
