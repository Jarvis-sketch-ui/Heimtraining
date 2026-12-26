import Foundation

/// Macht aus den Schlafdaten einer Nacht einen Tageswert. Rechnet wie SchlafRechner.kt, zählt aber Sekunden statt ganzer Minuten,
/// denn die Apple Watch meldet viele kurze Phasen und je Phase ginge sonst bis zu einer Minute verloren.
public enum SchlafRechner {
    public enum Art: Int, Sendable {
        case wach = 1, schlaeft = 2, leicht = 4, tief = 5, rem = 6
        /// liegt im Bett, ob geschlafen wird ist unbekannt
        case bett = 0
        var schlaf: Bool { self != .wach && self != .bett }
        var genau: Bool { self == .leicht || self == .tief || self == .rem }
    }

    /// Ein Stück Schlaf aus Apple Health
    public struct Stueck: Sendable {
        public let app: String, von: Date, bis: Date, art: Art
        public init(app: String, von: Date, bis: Date, art: Art) { self.app = app; self.von = von; self.bis = bis; self.art = art }
        var dauer: TimeInterval { max(0, bis.timeIntervalSince(von)) }
    }

    /// Eine zusammenhängende Aufzeichnung. Ohne Phasen zählt die ganze Zeit als Schlaf.
    public struct Sitzung: Sendable {
        public let app: String, von: Date, bis: Date, phasen: [Stueck]
        public init(app: String, von: Date, bis: Date, phasen: [Stueck]) { self.app = app; self.von = von; self.bis = bis; self.phasen = phasen }
        var schlaf: TimeInterval { phasen.isEmpty ? max(0, bis.timeIntervalSince(von)) : phasen.filter { $0.art.schlaf }.reduce(0) { $0 + $1.dauer } }
        var genau: Bool { phasen.contains { $0.art.genau } }
    }

    /// Minuten zählen ab Mitternacht des Tages, abends davor sind sie negativ
    public struct Nacht: Equatable, Sendable {
        public let von: Date, bis: Date
        public let stunden: Double
        public let eingeschlafen: Int, aufgewacht: Int
        /// Gibt es echte Schlafphasen? Nur dann gelten wach, rem, tief und leicht.
        public let phasen: Bool
        public let wach: Int, rem: Int, tief: Int, leicht: Int
    }

    static let luecke: TimeInterval = 90 * 60

    public static func nacht(_ alle: [Sitzung], tag: Date) -> Nacht? {
        // je App: Teile mit höchstens 90 Minuten Lücke gehören zusammen
        let kand = gruppen(alle, nach: \.app).compactMap { l -> [Sitzung]? in
            var g: [[Sitzung]] = []
            for x in l.sorted(by: { $0.von < $1.von }) {
                if let ende = g.last?.map(\.bis).max(), x.von.timeIntervalSince(ende) <= luecke { if x.von >= ende { g[g.count - 1].append(x) } } else { g.append([x]) }
            }
            return g.max { summe($0) < summe($1) }
        }.filter { summe($0) >= 3600 }
        // die Aufzeichnung mit echten Schlafphasen gewinnt, sonst die längste
        guard let b = kand.max(by: { ($0.contains(where: \.genau) ? 1 : 0, summe($0)) < ($1.contains(where: \.genau) ? 1 : 0, summe($1)) }) else { return nil }
        let p = b.flatMap(\.phasen), s = p.filter { $0.art.schlaf }
        guard let von = (s.isEmpty ? b.map(\.von) : s.map(\.von)).min(), let bis = (s.isEmpty ? b.map(\.bis) : s.map(\.bis)).max() else { return nil }
        func minuten(_ a: Art...) -> Int { rund(p.filter { a.contains($0.art) }.reduce(0) { $0 + max(0, min($1.bis, bis).timeIntervalSince(max($1.von, von))) } / 60) }
        func seit(_ d: Date) -> Int { rund(d.timeIntervalSince(tag) / 60) }
        return Nacht(von: von, bis: bis, stunden: Double(rund(summe(b) / 360)) / 10, eingeschlafen: seit(von), aufgewacht: seit(bis), phasen: b.contains(where: \.genau),
                     wach: minuten(.wach), rem: minuten(.rem), tief: minuten(.tief), leicht: minuten(.schlaeft, .leicht))
    }

    private static func summe(_ l: [Sitzung]) -> TimeInterval { l.reduce(0) { $0 + $1.schlaf } }
    private static func rund(_ v: Double) -> Int { Int(floor(v + 0.5)) }

    private static func gruppen<T>(_ l: [T], nach k: KeyPath<T, String>) -> [[T]] {
        var o: [[T]] = [], wo: [String: Int] = [:]
        for x in l { if let i = wo[x[keyPath: k]] { o[i].append(x) } else { wo[x[keyPath: k]] = o.count; o.append([x]) } }
        return o
    }

    /// Apple Health kennt keine ganzen Nächte, nur einzelne Stücke. Diese Stücke zu Aufzeichnungen verbinden.
    public static func sitzungen(_ alle: [Stueck]) -> [Sitzung] {
        gruppen(alle.filter { $0.dauer > 0 && $0.dauer <= 86400 }, nach: \.app).flatMap { l -> [Sitzung] in
            let schlaf = ketten(ohneDoppelte(l.filter { $0.art != .bett })).filter { $0.contains { $0.art.schlaf } }
            let o = schlaf.map { k in Sitzung(app: k[0].app, von: k[0].von, bis: k.map(\.bis).max() ?? k[0].bis, phasen: k) }
            // „im Bett“ zählt nur, wenn dieselbe Quelle keinen Schlaf kennt, und erst ab zwei Stunden
            let bett = ketten(l.filter { $0.art == .bett }).map { k in Sitzung(app: k[0].app, von: k[0].von, bis: k.map(\.bis).max() ?? k[0].bis, phasen: []) }
            return o + bett.filter { b in b.schlaf >= 7200 && !o.contains { $0.von < b.bis && $0.bis > b.von } }
        }
    }

    private static func ketten(_ l: [Stueck]) -> [[Stueck]] {
        var o: [[Stueck]] = [], ende = Date.distantPast
        for x in l.sorted(by: { $0.von < $1.von }) {
            if !o.isEmpty && x.von.timeIntervalSince(ende) <= luecke { o[o.count - 1].append(x) } else { o.append([x]); ende = .distantPast }
            ende = max(ende, x.bis)
        }
        return o
    }

    /// Meldet eine Quelle dieselbe Zeit mehrmals, zählt sie einmal: genaue Phasen vor „schläft“, „schläft“ vor „wach“
    private static func ohneDoppelte(_ l: [Stueck]) -> [Stueck] {
        var o: [Stueck] = []
        for stufe in [l.filter { $0.art.genau }, l.filter { $0.art == .schlaeft }, l.filter { $0.art == .wach }] {
            for x in stufe.sorted(by: { $0.von < $1.von }) {
                var frei = [(x.von, x.bis)]
                for b in o where b.von < x.bis && b.bis > x.von { frei = frei.flatMap { [($0.0, min($0.1, b.von)), (max($0.0, b.bis), $0.1)] }.filter { $0.0 < $0.1 } }
                o += frei.map { Stueck(app: x.app, von: $0.0, bis: $0.1, art: x.art) }
            }
        }
        return o
    }
}
