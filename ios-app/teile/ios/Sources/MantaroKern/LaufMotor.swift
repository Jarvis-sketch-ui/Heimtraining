import Foundation

/// Macht aus GPS-Punkten Strecke, Zeit und Kilometerzeiten.
/// Rechnet genau wie der Lauf-Motor in der Web-App (LM) und wie LaufMotor.kt. Ein Test vergleicht alle mit denselben Punkten.
public final class LaufMotor {
    public private(set) var m = 0.0
    public private(set) var ms = 0.0
    public private(set) var autoPause = false
    public private(set) var pause = false
    /// Sekunden bis zum Ende von Kilometer 1, 2, 3 …
    public private(set) var km: [Int] = []

    private struct Ort { var x: Double, y: Double }
    private struct Schritt { var t: Double, x: Double, y: Double }

    /// Kalman-Filter für eine Richtung: Ort, Tempo und wie unsicher beides ist
    private struct Achse {
        var x: Double, v = 0.0, p: Double, q = 0.0, w = 9.0
        init(_ x: Double, _ r: Double) { self.x = x; p = r }
        mutating func rechne(_ z: Double, _ r: Double, _ dt: Double) {
            if dt != 0 {
                let k = 0.35, d2 = dt * dt
                x += v * dt
                p += dt * (2 * q + dt * w) + k * d2 * d2 / 4
                q += dt * w + k * d2 * dt / 2
                w += k * d2
            }
            let s = p + r, k0 = p / s, k1 = q / s, e = z - x
            x += k0 * e
            v += k1 * e
            let p2 = p, p3 = q
            p -= k0 * p2
            q -= k0 * p3
            w -= k1 * p3
        }
    }

    private let auto: Bool
    private var tl = 0.0
    private var null: (lat: Double, lon: Double, mx: Double, my: Double)?
    private var ax: Achse?
    private var ay: Achse?
    private var anker: Ort?
    private var ruhe = Ort(x: 0, y: 0)
    private var aus = 0
    private var zur = 0
    private var fen: [Schritt] = []
    private var letzt: Double?
    private var sv = 0.0
    private var lv = -1.0
    private var qv = 0.0
    private var qp = 0.0

    public init(auto: Bool = true) { self.auto = auto }

    public func setzePause(_ an: Bool) {
        pause = an
        if !an { anker = nil; fen.removeAll(); autoPause = false }
    }

    private func neuAnsetzen(_ x: Double, _ y: Double, _ r: Double) { ax = Achse(x, r); ay = Achse(y, r); fen.removeAll() }

    /// Gibt false zurück, wenn der Punkt zu ungenau war und nicht zählt
    @discardableResult
    public func punkt(t: Double, lat: Double, lon: Double, acc acc0: Double?, spd: Double?) -> Bool {
        let acc = acc0 ?? 20
        if !lat.isFinite || !lon.isFinite || !(acc <= Self.genau) { return false }
        // Uhr wurde zurückgestellt: ab dem dritten Punkt neu ansetzen, sonst zählt nichts mehr
        if tl != 0 && t < tl - 10000 {
            zur += 1
            if zur < 3 { return false }
            tl = 0; ax = nil; ay = nil; anker = nil; fen.removeAll()
        }
        zur = 0
        if tl != 0 && t - tl < 400 { return false }
        let n = null ?? (lat, lon, 111320 * cos(lat * .pi / 180), 110574)
        null = n
        let x0 = (lon - n.lon) * n.mx, y0 = (lat - n.lat) * n.my
        let dt = tl != 0 ? (t - tl) / 1000 : 0
        let r = max(9, acc * acc * 0.6)
        if let a = ax, let b = ay, dt <= 25 {
            if hypot(x0 - a.x - a.v * dt, y0 - b.x - b.v * dt) > Self.tempo * dt + 3 * acc + 10 {
                aus += 1
                if aus < 5 { return false }
                neuAnsetzen(x0, y0, r)
                anker = nil; aus = 0
                if autoPause { ruhe = Ort(x: x0, y: y0) }
            } else {
                aus = 0
                ax?.rechne(x0, r, dt)
                ay?.rechne(y0, r, dt)
            }
        } else {
            neuAnsetzen(x0, y0, r)
            if dt > 25 { anker = nil }
            if autoPause { ruhe = Ort(x: x0, y: y0) } // Lücke in der automatischen Pause zählt nicht als Strecke
        }
        let alt = tl, x = ax?.x ?? x0, y = ay?.x ?? y0
        tl = t
        if pause { anker = nil; fen.removeAll(); return true }
        fen.append(Schritt(t: t, x: x, y: y))
        while fen.count > 2 && t - fen[0].t > 12000 { fen.removeFirst() }
        let fd = t - fen[0].t, weg = hypot(x - fen[0].x, y - fen[0].y)
        let v = spd ?? -1, hatV = v >= 0 && v < 12, lahm = hatV ? v < 0.6 : true
        if auto && !autoPause && fd >= 9000 && weg < 6 && lahm {
            autoPause = true
            ruhe = Ort(x: x, y: y)
            ms = max(0, ms - min(fd - (alt != 0 ? t - alt : 0), 9000))
        } else if autoPause && hypot(x - ruhe.x, y - ruhe.y) > (hatV && v < 0.8 ? 25 : max(9, acc * 1.3)) {
            autoPause = false
            anker = ruhe
            fen = [Schritt(t: t, x: x, y: y)]
        }
        if !autoPause && alt != 0 { ms += min(t - alt, 25000) }
        guard let an = anker else { anker = Ort(x: x, y: y); sv = 0; lv = hatV ? v : -1; return true }
        if hatV && lv >= 0 && sv >= 0 { sv += (lv + v) / 2 * dt } else { sv = -1e9 }
        lv = hatV ? v : -1
        if autoPause { sv = 0; return true }
        var d = hypot(x - an.x, y - an.y)
        if d < max(5, min(14, acc * 0.9)) { return true }
        var hatD = false
        if sv > 0 {
            qv = qv * 0.97 + sv
            qp = qp * 0.97 + d
            let q = qv / qp
            if q > 0.84 && q < 1.12 { d = sv; hatD = true }
        }
        sv = 0
        if !hatD { d *= 1 - min(0.045, acc * 0.0034) }
        if dt > 5 { d = min(d, Self.tempo * dt + 14) } // kurze Lücke: höchstens so weit, wie ein Mensch laufen kann
        let m0 = m
        anker = Ort(x: x, y: y)
        m += d
        let s = ms / 1000, s0 = letzt ?? 0
        while Int(floor(m / 1000)) > km.count { km.append(Self.rund(s0 + (s - s0) * (Double((km.count + 1) * 1000) - m0) / d)) }
        letzt = s
        return true
    }

    /// Ungenauere Punkte (Meter) zählen nicht
    public static let genau = 35.0
    /// Schneller läuft kein Mensch (Meter pro Sekunde)
    public static let tempo = 9.0

    /// Rundet wie Math.round in JavaScript
    public static func rund(_ v: Double) -> Int { Int(floor(v + 0.5)) }

    /// Zeit zum Vorlesen, zum Beispiel „5 Minuten 31“
    public static func sag(_ s0: Int) -> String {
        let h = s0 / 3600, m = s0 % 3600 / 60, x = s0 % 60
        var t: [String] = []
        if h > 0 { t.append("\(h) " + (h == 1 ? "Stunde" : "Stunden")) }
        if m > 0 { t.append("\(m) " + (m == 1 ? "Minute" : "Minuten")) }
        if h == 0 && (x > 0 || m == 0) { t.append(m == 0 ? "\(x) Sekunden" : "\(x)") }
        return t.joined(separator: " ")
    }
}
