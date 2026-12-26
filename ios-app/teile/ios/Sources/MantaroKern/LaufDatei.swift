import Foundation

/// Ein Eintrag der Aufzeichnung: Zeit (ms), Breite, Länge, Genauigkeit, Höhe, Tempo.
/// Ohne Breite ist es eine Marke: Pause an (Länge 1) oder aus (Länge 0). Was fehlt, ist NaN.
public struct LaufPunkt: Equatable {
    public var t, lat, lon, acc, alt, spd: Double

    public init(t: Double, lat: Double, lon: Double, acc: Double, alt: Double = .nan, spd: Double = .nan) {
        self.t = t; self.lat = lat; self.lon = lon; self.acc = acc; self.alt = alt; self.spd = spd
    }

    public static func pause(_ an: Bool, t: Double) -> LaufPunkt { LaufPunkt(t: t, lat: .nan, lon: an ? 1 : 0, acc: 0) }

    /// nil: ein echter Punkt. Sonst: Pause an oder aus
    public var pause: Bool? { lat.isNaN ? lon == 1 : nil }

    public var werte: [Double] { [t, lat, lon, acc, alt, spd] }

    var zeile: String { werte.map { $0.isNaN ? "" : "\($0)" }.joined(separator: ",") }

    init?(zeile: Substring) {
        let w = zeile.split(separator: ",", omittingEmptySubsequences: false).map { Double($0) ?? .nan }
        // eine halbe letzte Zeile (Strom weg beim Schreiben) zählt nicht
        guard w.count == 6, !w[0].isNaN else { return nil }
        self.init(t: w[0], lat: w[1], lon: w[2], acc: w[3], alt: w[4], spd: w[5])
    }
}

/// Ein Lauf, wie er in der Datei steht
public struct LaufRest {
    /// Beginn in ms
    public let start: Double
    public let auto: Bool
    public let ton: Bool
    /// "" oder zum Beispiel "k5" (5 Kilometer) oder "m30" (30 Minuten)
    public let ziel: String
    public let punkte: [LaufPunkt]

    var kopf: String { "S,\(Int64(start)),\(auto),\(ton),\(ziel)" }
    /// Zeit des letzten Eintrags in ms
    var zuletzt: Double { max(start, punkte.last?.t ?? 0) }
}

/// Unterbrochene Läufe: der neueste liegt als lauf.csv bereit, ältere daneben. Nach sieben Tagen verschwinden sie.
public struct LaufDatei {
    public static let tage = 7.0
    public static let tag = 86_400_000.0
    let ordner: URL

    public init(ordner: URL) { self.ordner = ordner }

    public var jetzt: URL { ordner.appendingPathComponent("lauf.csv") }
    /// Liegt nur da, solange gerade aufgezeichnet wird. Findet die App sie beim Start, wurde sie mitten im Lauf beendet.
    var marke: URL { ordner.appendingPathComponent("lauf-an") }

    /// Der Ordner bleibt aus dem Backup heraus: Wege gehören nicht in die iCloud. Und er ist auch bei gesperrtem iPhone beschreibbar.
    func anlegen() throws {
        try FileManager.default.createDirectory(at: ordner, withIntermediateDirectories: true)
        #if os(iOS)
        try FileManager.default.setAttributes([.protectionKey: FileProtectionType.completeUntilFirstUserAuthentication], ofItemAtPath: ordner.path)
        var u = ordner, w = URLResourceValues()
        w.isExcludedFromBackup = true
        try u.setResourceValues(w)
        #endif
    }

    public func lies(_ u: URL) -> LaufRest? {
        guard let s = try? String(contentsOf: u, encoding: .utf8) else { return nil }
        let z = s.split(separator: "\n")
        guard let k = z.first?.split(separator: ",", omittingEmptySubsequences: false), k.count >= 5, k[0] == "S", let start = Double(k[1]), start > 0 else { return nil }
        return LaufRest(start: start, auto: k[2] == "true", ton: k[3] == "true", ziel: String(k[4]), punkte: z.dropFirst().compactMap { LaufPunkt(zeile: $0) })
    }

    private func alleDateien() -> [URL] {
        let l = (try? FileManager.default.contentsOfDirectory(at: ordner, includingPropertiesForKeys: nil)) ?? []
        return l.filter { $0.lastPathComponent.range(of: "^lauf(-[0-9]+)?\\.csv$", options: .regularExpression) != nil }
    }

    func alleWeg(auchJetzt: Bool) {
        for u in alleDateien() where auchJetzt || u.lastPathComponent != jetzt.lastPathComponent { try? FileManager.default.removeItem(at: u) }
    }

    public func weg() { try? FileManager.default.removeItem(at: jetzt) }

    /// Vor einem neuen Lauf: den alten beiseitelegen
    public func weglegen() {
        guard FileManager.default.fileExists(atPath: jetzt.path) else { return }
        let ziel = ordner.appendingPathComponent("lauf-\(Int64(lies(jetzt)?.start ?? 0)).csv")
        try? FileManager.default.removeItem(at: ziel)
        try? FileManager.default.moveItem(at: jetzt, to: ziel)
    }

    /// Zu alte oder kaputte Dateien löschen. Liegt kein Lauf bereit, den neuesten beiseitegelegten nehmen.
    public func vorholen(zeit: Double) {
        var gut: [(URL, LaufRest)] = []
        for u in alleDateien() {
            if let r = lies(u), zeit - r.zuletzt <= Self.tage * Self.tag { gut.append((u, r)) } else { try? FileManager.default.removeItem(at: u) }
        }
        if gut.contains(where: { $0.0.lastPathComponent == jetzt.lastPathComponent }) { return }
        if let neu = gut.max(by: { $0.1.start < $1.1.start }) { try? FileManager.default.moveItem(at: neu.0, to: jetzt) }
    }
}
