import Foundation

/// Rechnet aus einzelnen Messungen Tageswerte. Tage heißen „2026-12-24“.
public struct GesundheitRechner {
    public struct Wert: Sendable {
        public let t: Date, v: Double
        public init(t: Date, v: Double) { self.t = t; self.v = v }
    }

    public let kalender: Calendar
    /// Erster Tag, der zählt
    public let vonTag: String
    public let von: Date

    /// frueh: So weit zurück darf die App lesen. Der angeschnittene erste Tag fällt weg, sonst wären seine Werte zu klein.
    public init(tage: Int, jetzt: Date = Date(), frueh: Date? = nil, zone: TimeZone = .current) {
        var k = Calendar(identifier: .gregorian)
        k.timeZone = zone
        kalender = k
        let heute = k.startOfDay(for: jetzt)
        var a = k.date(byAdding: .day, value: 1 - min(200, max(1, tage)), to: heute) ?? heute
        if let frueh, let f = k.date(byAdding: .day, value: 1, to: k.startOfDay(for: frueh)), frueh > a { a = min(f, heute) }
        von = a
        vonTag = Self.name(a, k)
    }

    private static func name(_ d: Date, _ k: Calendar) -> String {
        let c = k.dateComponents([.year, .month, .day], from: d)
        func zwei(_ n: Int?) -> String { let s = String(n ?? 0); return s.count < 2 ? "0" + s : s }
        return "\(c.year ?? 0)-\(zwei(c.month))-\(zwei(c.day))"
    }

    public func tag(_ d: Date) -> String { Self.name(d, kalender) }

    /// Schlaf zählt für den Tag, an dem man aufwacht. Melden mehrere Apps dieselbe Nacht, gewinnt die mit den meisten Einzelheiten.
    public func naechte(_ stuecke: [SchlafRechner.Stueck]) -> [String: SchlafRechner.Nacht] {
        var o: [String: SchlafRechner.Nacht] = [:]
        for (t, l) in Dictionary(grouping: SchlafRechner.sitzungen(stuecke), by: { tag($0.bis) }) where t >= vonTag {
            // nur „im Bett“ ist die schwächste Angabe: sie zählt nur, wenn niemand echten Schlaf meldet
            let echt = l.filter { !$0.phasen.isEmpty }
            if let ende = l.first?.bis, let n = SchlafRechner.nacht(echt, tag: kalender.startOfDay(for: ende)) ?? SchlafRechner.nacht(l, tag: kalender.startOfDay(for: ende)) { o[t] = n }
        }
        return o
    }

    /// Werte, die in der Nacht am aussagekräftigsten sind: zuerst die aus dem Schlaf, sonst der Tagesschnitt
    public func nachts(_ l: [Wert], _ naechte: [String: SchlafRechner.Nacht]) -> [String: Double] {
        var o: [String: Double] = [:]
        for (t, w) in Dictionary(grouping: l, by: { tag($0.t) }) where t >= vonTag {
            let im = naechte[t].map { n in l.filter { $0.t >= n.von && $0.t <= n.bis } } ?? []
            o[t] = Self.stellen(Self.schnitt(im.isEmpty ? w : im), 1)
        }
        return o
    }

    /// Der Schnitt aller Werte eines Tages
    public func tageweise(_ l: [Wert], stellen: Int) -> [String: Double] {
        Dictionary(grouping: l, by: { tag($0.t) }).filter { $0.key >= vonTag }.mapValues { Self.stellen(Self.schnitt($0), stellen) }
    }

    /// Der letzte Wert eines Tages, der älteste Tag zuerst
    public func letzte(_ l: [Wert], stellen: Int) -> [(tag: String, v: Double)] {
        Dictionary(grouping: l, by: { tag($0.t) }).filter { $0.key >= vonTag }.compactMap { t, w in w.max { $0.t < $1.t }.map { (t, Self.stellen($0.v, stellen)) } }.sorted { $0.0 < $1.0 }
    }

    private static func schnitt(_ l: [Wert]) -> Double { l.isEmpty ? 0 : l.reduce(0) { $0 + $1.v } / Double(l.count) }

    public static func stellen(_ v: Double, _ n: Int) -> Double {
        let f = [1.0, 10, 100][min(2, max(0, n))]
        return floor(v * f + 0.5) / f
    }
}
