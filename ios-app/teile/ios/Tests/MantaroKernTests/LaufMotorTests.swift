import XCTest
@testable import MantaroKern

/// Die iPhone-App, die Android-App und die Web-App müssen aus denselben Punkten dasselbe Ergebnis machen.
/// Die Punkte stammen aus werkstatt/lauf/vektoren.mjs, die übrigen Fälle aus werkstatt/lauf/test.mjs.
final class LaufMotorTests: XCTestCase {
    private func zeilen(_ n: String) throws -> [Substring] {
        let u = try XCTUnwrap(Bundle.module.url(forResource: n, withExtension: nil, subdirectory: "laeufe"))
        return try String(contentsOf: u, encoding: .utf8).split(separator: "\n")
    }

    func testRechnetWieDieWebApp() throws {
        let soll = try zeilen("soll.txt")
        XCTAssertEqual(soll.count, 9)
        for z in soll {
            let s = z.split(separator: ";", omittingEmptySubsequences: false).map(String.init), l = LaufMotor()
            let punkte = try zeilen(s[0] + ".csv").map { try XCTUnwrap(LaufPunkt(zeile: $0)) }
            XCTAssertGreaterThan(punkte.count, 400)
            for p in punkte { if let an = p.pause { l.setzePause(an) } else { l.punkt(t: p.t, lat: p.lat, lon: p.lon, acc: p.acc, spd: p.spd.isNaN ? nil : p.spd) } }
            XCTAssertEqual(l.m, try XCTUnwrap(Double(s[1])), accuracy: 0.01, "\(s[0]) Strecke")
            XCTAssertEqual(l.ms, try XCTUnwrap(Double(s[2])), accuracy: 1, "\(s[0]) Zeit")
            XCTAssertEqual(l.km.map(String.init).joined(separator: " "), s[3], "\(s[0]) Kilometer")
        }
    }

    func testSchlechteWerte() {
        let l = LaufMotor()
        XCTAssertFalse(l.punkt(t: 1e12, lat: .nan, lon: 9, acc: 5, spd: nil))
        XCTAssertFalse(l.punkt(t: 1e12, lat: 48, lon: 9, acc: 90, spd: nil))
        XCTAssertFalse(l.punkt(t: 1e12, lat: 48, lon: 9, acc: .nan, spd: nil))
        XCTAssertTrue(l.punkt(t: 1e12, lat: 48, lon: 9, acc: nil, spd: -1))
        XCTAssertFalse(l.punkt(t: 1e12 + 100, lat: 48, lon: 9, acc: 5, spd: 3))
        XCTAssertEqual(l.m, 0)
    }

    func testTexte() {
        XCTAssertEqual([331, 60, 3725, 45, 605, 7200, 0].map(LaufMotor.sag), ["5 Minuten 31", "1 Minute", "1 Stunde 2 Minuten", "45 Sekunden", "10 Minuten 5", "2 Stunden", "0 Sekunden"])
        XCTAssertEqual([2.5, 3.49, 0.5].map(LaufMotor.rund), [3, 3, 1])
    }

    // MARK: nachgemachte Läufe im Park, wie im Test der Web-App

    private var seed = 7.0
    private func rnd() -> Double { seed = (seed * 16807).truncatingRemainder(dividingBy: 2147483647); return seed / 2147483647 }
    private func g() -> Double { (rnd() + rnd() + rnd() + rnd() + rnd() + rnd() - 3) / 0.7071 }
    private func ort(_ x: Double, _ y: Double) -> (Double, Double) { (48.7758 + y / 110574, 9.1829 + x / (111320 * cos(48.7758 * .pi / 180))) }

    /// Runde von 760 Metern als Rechteck
    private func weg(_ m: Double) -> (Double, Double) {
        let a = 240.0, b = 140.0
        var s = m.truncatingRemainder(dividingBy: 2 * (a + b))
        if s < a { return (s, 0) }
        s -= a
        if s < b { return (a, s) }
        s -= b
        return s < a ? (a - s, b) : (0, b - (s - a))
    }

    private enum Tempo { case ohne, richtig, null, falsch }

    private struct Fall {
        var name: String, km: Double, pace: Double, noise: Double, tol: Double
        var corr = 0.97, dt = 1000.0, stops: [(Double, Double)] = [], jump = 0.0, loch: (Double, Double)?, weiss = 0.4, v = Tempo.ohne
    }

    private func lauf(_ f: Fall) -> (l: LaufMotor, echt: Double, m: Double) {
        let l = LaufMotor()
        var t = 1e12, m = 0.0, ex = 0.0, ey = 0.0, echt = 0.0, stops = f.stops
        while m < f.km * 1000 {
            let st = stops.firstIndex { m >= $0.0 && $0.1 > 0 }
            if let st { stops[st].1 -= f.dt / 1000 } else { m += f.dt / f.pace; echt += f.dt / 1000 }
            ex = ex * f.corr + g() * f.noise * (1 - f.corr * f.corr).squareRoot()
            ey = ey * f.corr + g() * f.noise * (1 - f.corr * f.corr).squareRoot()
            var (x, y) = weg(m)
            x += ex + g() * f.weiss
            y += ey + g() * f.weiss
            if f.jump > 0 && rnd() < f.jump { x += 150 * g(); y += 150 * g() }
            t += f.dt
            if let c = f.loch, m > c.0, m < c.1 { continue }
            let (lat, lon) = ort(x, y), acc = max(3, f.noise * 1.3 * (0.8 + rnd() * 0.4))
            _ = g() // die Höhe rechnet nur die Web-App
            let spd: Double?
            switch f.v {
            case .ohne: spd = nil
            case .richtig: spd = max(0, (st != nil ? 0 : 1000 / f.pace) + g() * 0.25)
            case .null: spd = 0
            case .falsch: spd = 1000 / f.pace * 1.6
            }
            l.punkt(t: t, lat: lat, lon: lon, acc: acc, spd: spd)
        }
        return (l, echt, m)
    }

    func testNachgemachteLaeufe() {
        let alle = [
            Fall(name: "mit Tempo-Sensor", km: 5, pace: 330, noise: 5, tol: 0.012, v: .richtig),
            Fall(name: "schwach, mit Tempo-Sensor", km: 5, pace: 330, noise: 9, tol: 0.015, v: .richtig),
            Fall(name: "gehen mit Tempo-Sensor", km: 2, pace: 700, noise: 5, tol: 0.02, v: .richtig),
            Fall(name: "Ampeln mit Tempo-Sensor", km: 4, pace: 330, noise: 4, tol: 0.02, stops: [(1200, 60), (2600, 45)], v: .richtig),
            Fall(name: "Tempo-Sensor liefert immer 0", km: 3, pace: 330, noise: 4, tol: 0.04, v: .null),
            Fall(name: "Tempo-Sensor falsch", km: 3, pace: 330, noise: 4, tol: 0.04, v: .falsch),
            Fall(name: "zittriges Handy", km: 5, pace: 330, noise: 4, tol: 0.05, corr: 0.85, weiss: 1),
            Fall(name: "gutes GPS 5 km", km: 5, pace: 330, noise: 3, tol: 0.02),
            Fall(name: "normales GPS 5 km", km: 5, pace: 330, noise: 5, tol: 0.03),
            Fall(name: "schwaches GPS 5 km", km: 5, pace: 330, noise: 9, tol: 0.05),
            Fall(name: "schnell 10 km", km: 10, pace: 230, noise: 4, tol: 0.03),
            Fall(name: "langsam 3 km", km: 3, pace: 480, noise: 5, tol: 0.04),
            Fall(name: "gehen 2 km", km: 2, pace: 700, noise: 4, tol: 0.05),
            Fall(name: "alle 3 s ein Punkt", km: 5, pace: 330, noise: 4, tol: 0.03, dt: 3000),
            Fall(name: "alle 5 s", km: 5, pace: 330, noise: 4, tol: 0.04, dt: 5000),
            Fall(name: "Ausreißer", km: 5, pace: 330, noise: 4, tol: 0.04, jump: 0.02),
            Fall(name: "zwei Ampeln", km: 4, pace: 330, noise: 4, tol: 0.04, stops: [(1200, 60), (2600, 45)]),
            Fall(name: "Tunnel 15 s", km: 3, pace: 300, noise: 4, tol: 0.05, loch: (1200, 1245))
        ]
        for f in alle {
            let r = lauf(f)
            XCTAssertEqual(r.l.m / r.m, 1, accuracy: f.tol, "\(f.name) Strecke")
            XCTAssertEqual(r.l.ms / 1000 / r.echt, 1, accuracy: 0.04, "\(f.name) Zeit")
            XCTAssertEqual(r.l.km.count, Int(r.l.m / 1000), "\(f.name) Kilometer")
            for (i, s) in r.l.km.enumerated() { XCTAssertEqual(Double(s - (i > 0 ? r.l.km[i - 1] : 0)) / f.pace, 1, accuracy: 0.09, "\(f.name) Kilometer \(i + 1)") }
        }
    }

    /// Zehn Minuten stehen, während das GPS wandert: genau dasselbe Ergebnis wie in der Web-App mit denselben Zufallszahlen
    func testStehenWieInDerWebApp() {
        let l = LaufMotor()
        var ex = 0.0, ey = 0.0
        for i in 0..<600 {
            ex = ex * 0.97 + g() * 5 * 0.24
            ey = ey * 0.97 + g() * 5 * 0.24
            let (lat, lon) = ort(ex, ey)
            l.punkt(t: 1e12 + Double(i) * 1000, lat: lat, lon: lon, acc: 8, spd: nil)
        }
        XCTAssertEqual(l.m, 109.374, accuracy: 0.001)
        XCTAssertEqual(l.ms, 26000)
    }

    func testPauseVonHandZaehltNicht() {
        let l = LaufMotor()
        var t = 1e12
        func gehe(_ a: Int, _ b: Int) { for m in stride(from: a, to: b, by: 3) { let (lat, lon) = ort(Double(m), 0); t += 1000; l.punkt(t: t, lat: lat, lon: lon, acc: 5, spd: nil) } }
        gehe(0, 600)
        let m1 = l.m, s1 = l.ms
        l.setzePause(true)
        gehe(600, 1200)
        XCTAssertEqual(l.m, m1)
        XCTAssertEqual(l.ms, s1)
        l.setzePause(false)
        gehe(1200, 1800)
        XCTAssertEqual(l.m, 1200, accuracy: 40)
    }

    /// Läuft geradeaus, mit Lücken und einer verstellten Uhr
    private final class Bau {
        let l = LaufMotor(), ort: (Double, Double) -> (Double, Double)
        var t = 1.8e12, x = 0.0
        init(_ ort: @escaping (Double, Double) -> (Double, Double)) { self.ort = ort }
        func los(_ n: Int, _ v: Double) { for _ in 0..<n { t += 1000; x += v; let (lat, lon) = ort(x, 0); l.punkt(t: t, lat: lat, lon: lon, acc: 6, spd: v) } }
        func loch(_ s: Double, _ m: Double) { t += s * 1000; x += m }
    }

    func testLochInDerAutomatischenPauseZaehltNicht() {
        let b = Bau(ort)
        b.los(300, 3)
        b.los(20, 0)
        let m = b.l.m, s = b.l.ms
        b.loch(900, 3000)
        b.los(30, 3)
        XCTAssertLessThan(b.l.m - m, 120)
        XCTAssertLessThan(b.l.ms - s, 32000)
        XCTAssertTrue(b.l.km.isEmpty)
        XCTAssertFalse(b.l.autoPause)
    }

    func testKurzeLuecke() {
        var b = Bau(ort)
        b.los(300, 3)
        b.loch(20, 60)
        b.los(300, 3)
        XCTAssertEqual(b.l.m, 1860, accuracy: 25)
        // höchstens so schnell, wie ein Mensch laufen kann
        b = Bau(ort)
        b.los(300, 3)
        let m = b.l.m
        b.loch(19, 197)
        b.los(2, 3)
        XCTAssertLessThanOrEqual(b.l.m - m, 9 * 20 + 14 + 10)
    }

    func testUhrSpringtZurueck() {
        let b = Bau(ort)
        b.los(300, 3)
        b.t -= 36e5
        b.los(600, 3)
        XCTAssertEqual(b.l.m, 2700, accuracy: 30)
        XCTAssertEqual(b.l.ms, 9e5, accuracy: 6000)
    }
}
