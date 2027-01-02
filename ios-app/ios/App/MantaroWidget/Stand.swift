import Foundation

/// Was die App den Widgets hinlegt (GeraetPlugin.widget schreibt die Datei, die Seite füllt sie in natWidget()). Fehlt etwas, bleibt es leer.
struct Stand: Codable {
    struct Tag: Codable { var d = "", s = 0, u: [String] = [] } // Tag, geplante Sätze, erste Übungen
    struct Essen: Codable { var k = 0, kz = 0, p = 0, pz = 0, w = 0, wz = 0 } // gegessen und Ziel: Kalorien, Eiweiß, Wasser

    var tag = "", fertig = 0, geplant = 0, serie = 0
    var woche: [Tag] = []
    var essen: Essen?
    var farbe = "#7c5cff" // Akzentfarbe der App

    init() {}
    init(from d: Decoder) throws {
        let c = try d.container(keyedBy: CodingKeys.self)
        tag = (try? c.decode(String.self, forKey: .tag)) ?? ""
        fertig = (try? c.decode(Int.self, forKey: .fertig)) ?? 0
        geplant = (try? c.decode(Int.self, forKey: .geplant)) ?? 0
        serie = (try? c.decode(Int.self, forKey: .serie)) ?? 0
        woche = (try? c.decode([Tag].self, forKey: .woche)) ?? []
        farbe = (try? c.decode(String.self, forKey: .farbe)) ?? "#7c5cff"
        essen = try? c.decode(Essen.self, forKey: .essen)
    }

    static func lies() -> Stand {
        guard let g = Bundle.main.object(forInfoDictionaryKey: "MantaroGruppe") as? String,
              let o = FileManager.default.containerURL(forSecurityApplicationGroupIdentifier: g),
              let d = try? Data(contentsOf: o.appendingPathComponent("widget.json")), let s = try? JSONDecoder().decode(Stand.self, from: d) else { return Stand() }
        return s
    }

    private static let tage: DateFormatter = {
        let f = DateFormatter()
        f.calendar = Calendar(identifier: .gregorian); f.locale = Locale(identifier: "en_US_POSIX"); f.dateFormat = "yyyy-MM-dd"
        return f
    }()
    static func name(_ d: Date) -> String { tage.string(from: d) }

    /// Der Stand gilt für den Tag, an dem die App zuletzt offen war. Für spätere Tage: nichts geschafft, und fehlt dazwischen ein geplantes Training, ist die Serie vorbei.
    func fuer(_ datum: Date) -> Stand {
        let t = Self.name(datum)
        guard !tag.isEmpty, t > tag else { return self }
        var s = self
        s.tag = t; s.fertig = 0
        s.geplant = woche.first { $0.d == t }?.s ?? 0
        let ausgefallen = (geplant > 0 && fertig == 0) || woche.contains { $0.d > tag && $0.d < t && $0.s > 0 }
        if ausgefallen { s.serie = 0 }
        s.essen = essen.map { Essen(k: 0, kz: $0.kz, p: 0, pz: $0.pz, w: 0, wz: $0.wz) }
        return s
    }

    var uebungen: [String] { woche.first { $0.d == tag }?.u ?? [] }
    var geschafft: Bool { geplant > 0 && fertig >= geplant }
    var anteil: Double { geplant > 0 ? min(1, Double(fertig) / Double(geplant)) : fertig > 0 ? 1 : 0 }

    /// „morgen“ oder „Donnerstag“, leer ohne Plan
    var naechstes: String {
        guard let n = woche.first(where: { $0.d > tag && $0.s > 0 }), let a = Self.tage.date(from: tag), let b = Self.tage.date(from: n.d) else { return "" }
        if Calendar.current.dateComponents([.day], from: a, to: b).day == 1 { return "morgen" }
        let f = DateFormatter(); f.locale = Locale(identifier: "de_DE"); f.dateFormat = "EEEE"
        return f.string(from: b)
    }

    static var muster: Stand {
        let t = name(Date()); var s = Stand()
        s.tag = t; s.fertig = 7; s.geplant = 12; s.serie = 12
        s.woche = [Tag(d: t, s: 12, u: ["Liegestütze", "Klimmzüge", "Kniebeugen"])]
        s.essen = Essen(k: 1480, kz: 2600, p: 92, pz: 120, w: 1750, wz: 2500)
        return s
    }
}
