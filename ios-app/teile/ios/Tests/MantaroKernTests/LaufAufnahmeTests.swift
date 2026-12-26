import XCTest
@testable import MantaroKern

/// Aufzeichnen, Ansagen, Absturz und Weiterlaufen, ohne iPhone
final class LaufAufnahmeTests: XCTestCase {
    private var ordner = URL(fileURLWithPath: "/")
    private var jetzt = 1_800_000_000_000.0
    private var gesagt: [String] = []
    private let std = 3_600_000.0

    override func setUpWithError() throws {
        ordner = FileManager.default.temporaryDirectory.appendingPathComponent("lauf-\(UUID().uuidString)")
        gesagt = []
    }
    override func tearDownWithError() throws { try? FileManager.default.removeItem(at: ordner) }

    private func neu() -> LaufAufnahme {
        let a = LaufAufnahme(ordner: ordner) { [unowned self] in self.jetzt }
        a.sprich = { [unowned self] in self.gesagt.append($0) }
        return a
    }

    private func punkt(_ s: Double, _ i: Int, acc: Double = 6) -> LaufPunkt { LaufPunkt(t: s + Double(i) * 1000, lat: 48.77 + Double(i) * 2.7e-5, lon: 9.18, acc: acc, alt: 250, spd: 3) }

    /// Ein unterbrochener Lauf mit etwa 3 Metern pro Sekunde
    @discardableResult
    private func leg(vor: Double, _ n: Int, ziel: String = "") throws -> Double {
        let s = jetzt - vor, d = LaufDatei(ordner: ordner)
        try d.anlegen()
        try ("S,\(Int64(s)),true,true,\(ziel)\n" + (0..<n).map { punkt(s, $0).zeile + "\n" }.joined()).write(to: d.jetzt, atomically: true, encoding: .utf8)
        return s
    }

    func testAbsturzVerliertNichts() throws {
        let a = neu()
        a.beginne(auto: true, ton: true, ziel: "k5")
        let s = jetzt
        for i in 1...500 { a.nimm(punkt(s, i)) }
        a.stelle(pause: true)
        a.stelle(pause: false)
        a.nimm(punkt(s, 520))
        XCTAssertEqual(gesagt, ["Los geht's.", "1 Kilometer. Zeit 5 Minuten 34. Letzter Kilometer 5 Minuten 34.", "Pause.", "Weiter geht's."])
        // die App ist weg, ohne dass ende() lief
        let b = neu()
        XCTAssertTrue(b.unterbrochen)
        XCTAssertFalse(b.laeuft)
        let r = try XCTUnwrap(b.rest())
        XCTAssertEqual(r.start, s)
        XCTAssertEqual(r.ziel, "k5")
        XCTAssertEqual(r.punkte.count, 503)
        for (x, y) in zip(r.punkte, a.punkte) { XCTAssertTrue(zip(x.werte, y.werte).allSatisfy { $0 == $1 || $0.isNaN && $1.isNaN }) }
        XCTAssertEqual(r.punkte.compactMap(\.pause), [true, false])
        XCTAssertTrue(b.weiter())
        XCTAssertTrue(b.laeuft)
        XCTAssertEqual(b.punkte.count, 503)
        b.nimm(punkt(s, 521))
        b.ende()
        XCTAssertFalse(b.unterbrochen)
        XCTAssertEqual(neu().rest()?.punkte.count, 504)
    }

    func testHalbeLetzteZeile() throws {
        try leg(vor: std, 100)
        let u = LaufDatei(ordner: ordner).jetzt, h = try FileHandle(forWritingTo: u)
        try h.seekToEnd()
        try h.write(contentsOf: Data("1800000000000.0,48.7".utf8))
        try h.close()
        XCTAssertEqual(neu().rest()?.punkte.count, 100)
    }

    func testUnterbrochenerLaufBleibtEineWoche() throws {
        for t in [1, 15, 7 * 24] { try leg(vor: Double(t) * std, 1800); XCTAssertEqual(neu().rest()?.punkte.count, 1800, "nach \(t) Stunden") }
        try leg(vor: 20 * 24 * std, 1800)
        XCTAssertNil(neu().rest())
        XCTAssertFalse(FileManager.default.fileExists(atPath: LaufDatei(ordner: ordner).jetzt.path))
    }

    func testAltenLaufWeiterlaufen() throws {
        let s = try leg(vor: 40 * std, 600, ziel: "k5"), a = neu()
        XCTAssertTrue(a.weiter())
        XCTAssertTrue(a.laeuft)
        XCTAssertEqual(a.start, s)
        XCTAssertEqual(a.ziel, "k5")
        XCTAssertEqual(a.punkte.count, 600)
        XCTAssertFalse(a.pausiert)
        XCTAssertFalse(neu().weiter(hoechstens: 14 * std))
    }

    func testPausierterLaufBleibtPausiert() throws {
        try leg(vor: std, 600)
        let a = neu()
        XCTAssertTrue(a.weiter(pause: true))
        XCTAssertTrue(a.pausiert)
        a.ende()
        let b = neu()
        XCTAssertTrue(b.weiter())
        XCTAssertTrue(b.pausiert, "steht in der Datei")
        XCTAssertEqual(gesagt, [])
    }

    func testNeuerLaufUeberschreibtDenAltenNicht() throws {
        let s = try leg(vor: 15 * std, 1800), a = neu()
        a.beginne(auto: true, ton: false, ziel: "m20")
        XCTAssertEqual(a.ziel, "m20")
        XCTAssertNil(a.rest(), "gerade läuft einer")
        a.ende()
        a.vergiss()
        let r = try XCTUnwrap(a.rest())
        XCTAssertEqual(r.start, s)
        XCTAssertEqual(r.punkte.count, 1800)
        a.vergiss()
        XCTAssertNil(a.rest())
    }

    func testVergissWaehrendDesLaufs() throws {
        try leg(vor: 15 * std, 10)
        let a = neu()
        a.beginne(auto: true, ton: false, ziel: "")
        a.nimm(punkt(jetzt, 1))
        a.vergiss(alles: true)
        XCTAssertTrue(a.laeuft)
        a.nimm(punkt(jetzt, 2))
        XCTAssertEqual(a.punkte.count, 2)
        a.ende()
        XCTAssertNil(a.rest())
        XCTAssertEqual(try FileManager.default.contentsOfDirectory(atPath: ordner.path), [])
    }

    func testUnterbrocheneLaeufe() throws {
        let d = LaufDatei(ordner: ordner), t = jetzt, f = d.jetzt
        func schreib(_ s: String) throws { try s.write(to: f, atomically: true, encoding: .utf8) }
        func start() -> Double? { d.lies(f)?.start }
        try d.anlegen()
        try schreib("S,\(Int64(t)),true,true,k5\n")
        d.weglegen()
        XCTAssertNil(start())
        try schreib("S,\(Int64(t + LaufDatei.tag)),true,true,\n")
        d.vorholen(zeit: t + 2 * LaufDatei.tag)
        XCTAssertEqual(start(), t + LaufDatei.tag)
        d.weg()
        d.vorholen(zeit: t + 2 * LaufDatei.tag)
        XCTAssertEqual(start(), t, "danach kommt der ältere dran")
        d.vorholen(zeit: t + 8 * LaufDatei.tag)
        XCTAssertEqual(try FileManager.default.contentsOfDirectory(atPath: ordner.path), [])
        d.weglegen()
        try schreib("kaputt")
        d.vorholen(zeit: t)
        XCTAssertFalse(FileManager.default.fileExists(atPath: f.path))
    }

    func testHalbzeitNurEinmal() throws {
        let s = try leg(vor: 1_400_000, 1341, ziel: "k5"), a = neu()
        XCTAssertTrue(a.weiter(hoechstens: 14 * std))
        for i in 1341...1346 { a.nimm(punkt(s, i)) }
        XCTAssertEqual(gesagt, [])
        // Es wird also gesprochen, nur das Alte nicht noch einmal: Kilometer 5 und das Ziel kommen
        for i in 1347...1720 { a.nimm(punkt(s, i)) }
        XCTAssertEqual(gesagt.filter { $0.contains("Kilometer") }.count, 1)
        XCTAssertEqual(gesagt.filter { $0 == "Ziel geschafft. Stark!" }.count, 1)
        XCTAssertFalse(gesagt.contains { $0.contains("Halbzeit") })
    }

    func testZieleUndTon() {
        let a = neu()
        var brumm = 0, neue = 0
        a.brumm = { brumm += 1 }
        a.neu = { neue += 1 }
        a.beginne(auto: true, ton: true, ziel: "k1")
        let s = jetzt
        for i in 1...360 { a.nimm(punkt(s, i)) }
        XCTAssertEqual(gesagt.filter { $0 == "Halbzeit. Weiter so." }.count, 1)
        XCTAssertEqual(gesagt.last, "Ziel geschafft. Stark!")
        XCTAssertEqual(brumm, 2)
        XCTAssertEqual(neue, 360)
        gesagt = []
        a.beginne(auto: true, ton: false, ziel: "m2")
        for i in 1...360 { a.nimm(punkt(s, i)) }
        XCTAssertEqual(gesagt, [])
        a.beginne(auto: true, ton: true, ziel: "x,\n9")
        XCTAssertEqual(a.ziel, "")
        a.nimm(punkt(s, 1, acc: 250))
        XCTAssertEqual(a.punkte.count, 0, "viel zu ungenau")
    }
}
