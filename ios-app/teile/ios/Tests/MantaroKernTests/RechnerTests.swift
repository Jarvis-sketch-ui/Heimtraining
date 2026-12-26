import XCTest
@testable import MantaroKern

final class RechnerTests: XCTestCase {
    private let zone = TimeZone(identifier: "Europe/Berlin")!
    private typealias S = SchlafRechner

    private func d(_ s: String) -> Date {
        let f = DateFormatter()
        f.locale = Locale(identifier: "en_US_POSIX")
        f.timeZone = zone
        f.dateFormat = "yyyy-MM-dd'T'HH:mm:ss"
        return f.date(from: s.count == 16 ? s + ":00" : s)!
    }
    private func p(_ a: String, _ b: String, _ art: S.Art, _ app: String = "uhr") -> S.Stueck { S.Stueck(app: app, von: d(a), bis: d(b), art: art) }
    private func nacht(_ l: [S.Sitzung]) -> S.Nacht? { S.nacht(l, tag: d("2026-12-24T00:00")) }
    private func sitzung(_ app: String, _ a: String, _ b: String, _ p: [S.Stueck] = []) -> S.Sitzung { S.Sitzung(app: app, von: d(a), bis: d(b), phasen: p) }

    // MARK: die Fälle aus SchlafRechnerTest.kt

    private var ganzeNacht: [S.Stueck] {
        [p("2026-12-23T22:40", "2026-12-23T23:00", .wach), p("2026-12-23T23:00", "2026-12-24T02:00", .leicht), p("2026-12-24T02:00", "2026-12-24T03:30", .tief), p("2026-12-24T03:30", "2026-12-24T03:45", .wach),
         p("2026-12-24T03:45", "2026-12-24T05:15", .rem), p("2026-12-24T05:15", "2026-12-24T06:45", .leicht), p("2026-12-24T06:45", "2026-12-24T07:00", .wach)]
    }

    private func pruefe(_ n: S.Nacht) {
        XCTAssertEqual(n.stunden, 7.5)
        XCTAssertEqual([n.eingeschlafen, n.aufgewacht, n.wach, n.tief, n.rem, n.leicht], [-60, 405, 15, 90, 90, 270])
        XCTAssertTrue(n.phasen)
    }

    func testNachtMitPhasen() throws { pruefe(try XCTUnwrap(nacht([sitzung("uhr", "2026-12-23T22:40", "2026-12-24T07:00", ganzeNacht)]))) }

    func testOhnePhasenZaehltDieGanzeZeit() throws {
        let n = try XCTUnwrap(nacht([sitzung("a", "2026-12-24T00:30", "2026-12-24T08:00")]))
        XCTAssertEqual(n.stunden, 7.5)
        XCTAssertEqual([n.eingeschlafen, n.aufgewacht], [30, 480])
        XCTAssertFalse(n.phasen)
    }

    func testZweiAppsZaehlenNichtDoppelt() throws {
        let n = try XCTUnwrap(nacht([sitzung("fit", "2026-12-23T23:00", "2026-12-24T07:30"), sitzung("samsung", "2026-12-23T23:10", "2026-12-24T07:10", [p("2026-12-23T23:10", "2026-12-24T07:10", .leicht)])]))
        XCTAssertEqual(n.stunden, 8)
        XCTAssertTrue(n.phasen)
    }

    func testGeteilteNachtWirdVerbunden() throws {
        let n = try XCTUnwrap(nacht([sitzung("a", "2026-12-23T23:00", "2026-12-24T03:00"), sitzung("a", "2026-12-24T03:40", "2026-12-24T07:00")]))
        XCTAssertEqual(n.stunden, 7.3)
        XCTAssertEqual([n.eingeschlafen, n.aufgewacht], [-60, 420])
    }

    func testMittagsschlafVerfaelschtDieNachtNicht() throws {
        let n = try XCTUnwrap(nacht([sitzung("a", "2026-12-23T23:00", "2026-12-24T07:00"), sitzung("a", "2026-12-24T14:00", "2026-12-24T15:10")]))
        XCTAssertEqual(n.stunden, 8)
        XCTAssertEqual(n.aufgewacht, 420)
    }

    func testZuKurzIstKeineNacht() { XCTAssertNil(nacht([sitzung("a", "2026-12-24T13:00", "2026-12-24T13:30")])) }

    // MARK: Apple Health liefert nur einzelne Stücke

    private func rechner(_ tage: Int = 3, frueh: Date? = nil) -> GesundheitRechner { GesundheitRechner(tage: tage, jetzt: d("2026-12-24T16:30"), frueh: frueh, zone: zone) }

    func testStueckeWerdenEineNacht() throws {
        let n = rechner().naechte(ganzeNacht.reversed())
        XCTAssertEqual(Array(n.keys), ["2026-12-24"])
        pruefe(try XCTUnwrap(n["2026-12-24"]))
    }

    func testKurzePhasenVerlierenKeineZeit() throws {
        // 400 Stücke zu je 70 Sekunden: in ganzen Minuten gerechnet fehlten über eine Stunde
        let a = d("2026-12-23T23:00")
        let l = (0..<400).map { (i: Int) -> S.Stueck in
            let von = a.addingTimeInterval(TimeInterval(i * 70))
            return S.Stueck(app: "uhr", von: von, bis: von.addingTimeInterval(70), art: i % 2 == 0 ? .leicht : .rem)
        }
        let n = try XCTUnwrap(rechner().naechte(l)["2026-12-24"])
        XCTAssertEqual(n.stunden, 7.8)
        XCTAssertEqual(n.leicht + n.rem, 466, accuracy: 1)
    }

    func testImBettZaehltNurAllein() throws {
        let bett = p("2026-12-23T22:00", "2026-12-24T07:30", .bett, "iphone")
        XCTAssertEqual(rechner().naechte([bett])["2026-12-24"]?.stunden, 9.5)
        // dieselbe Quelle oder eine andere kennt den echten Schlaf: dann gilt der, auch ohne genaue Phasen
        for app in ["iphone", "uhr"] {
            let n = try XCTUnwrap(rechner().naechte([bett, p("2026-12-23T23:00", "2026-12-24T06:00", .schlaeft, app)])["2026-12-24"])
            XCTAssertEqual(n.stunden, 7)
            XCTAssertEqual(n.eingeschlafen, -60)
            XCTAssertFalse(n.phasen)
        }
        XCTAssertTrue(rechner().naechte([p("2026-12-24T13:00", "2026-12-24T14:30", .bett)]).isEmpty, "kurz hingelegt ist keine Nacht")
    }

    func testDoppeltGemeldeteZeitZaehltEinmal() throws {
        // eine App schreibt die ganze Nacht als „schläft“ und dazu die Phasen
        let l = [p("2026-12-23T23:00", "2026-12-24T07:00", .schlaeft), p("2026-12-23T23:00", "2026-12-24T01:00", .tief), p("2026-12-24T01:00", "2026-12-24T03:00", .rem), p("2026-12-24T02:00", "2026-12-24T03:30", .wach)]
        let n = try XCTUnwrap(rechner().naechte(l)["2026-12-24"])
        XCTAssertEqual(n.stunden, 8)
        XCTAssertEqual([n.tief, n.rem, n.leicht, n.wach], [120, 120, 240, 0])
    }

    func testSommerzeit() throws {
        // In der Nacht zum 28. März 2027 fehlt eine Stunde
        let r = GesundheitRechner(tage: 2, jetzt: d("2027-03-28T12:00"), zone: zone)
        let n = try XCTUnwrap(r.naechte([p("2027-03-27T23:00", "2027-03-28T07:00", .leicht)])["2027-03-28"])
        XCTAssertEqual(n.stunden, 7)
        XCTAssertEqual(n.eingeschlafen, -60)
        XCTAssertEqual(r.vonTag, "2027-03-27")
    }

    func testTage() {
        XCTAssertEqual(rechner(1).vonTag, "2026-12-24")
        XCTAssertEqual(rechner(3).vonTag, "2026-12-22")
        XCTAssertEqual(rechner(0).vonTag, "2026-12-24")
        XCTAssertEqual(rechner(900).vonTag, "2026-06-08", "höchstens 200 Tage")
        // Der Nutzer gibt nur die letzten 30 Tage frei: der angeschnittene erste Tag fällt weg
        let f = d("2026-11-24T16:30")
        XCTAssertEqual(rechner(200, frueh: f).vonTag, "2026-11-25")
        XCTAssertEqual(rechner(3, frueh: f).vonTag, "2026-12-22")
        XCTAssertEqual(rechner(3, frueh: d("2026-12-24T09:00")).vonTag, "2026-12-24")
        XCTAssertEqual(rechner().tag(d("2026-12-24T23:59:59")), "2026-12-24")
    }

    func testNachtwerte() {
        let r = rechner(), n = r.naechte(ganzeNacht)
        func w(_ t: String, _ v: Double) -> GesundheitRechner.Wert { GesundheitRechner.Wert(t: d(t), v: v) }
        let l = [w("2026-12-23T23:30", 60), w("2026-12-24T04:00", 71), w("2026-12-24T15:00", 20), w("2026-12-23T12:00", 40), w("2026-12-23T13:00", 45.06), w("2026-12-20T12:00", 99)]
        XCTAssertEqual(r.nachts(l, n), ["2026-12-24": 65.5, "2026-12-23": 48.4])
        XCTAssertEqual(r.tageweise([w("2026-12-24T01:00", 51), w("2026-12-24T09:00", 54)], stellen: 0), ["2026-12-24": 53])
        let kg = r.letzte([w("2026-12-24T09:00", 70.26), w("2026-12-24T07:00", 71), w("2026-12-23T07:00", 72), w("2026-12-01T07:00", 80)], stellen: 1)
        XCTAssertEqual(kg.map(\.tag), ["2026-12-23", "2026-12-24"])
        XCTAssertEqual(kg.map(\.v), [72, 70.3])
    }

    // MARK: Abo

    func testAbo() {
        XCTAssertEqual(AboRechner.zeitraum(1, .monat), "P1M")
        XCTAssertEqual(AboRechner.zeitraum(1, .jahr), "P1Y")
        XCTAssertEqual(AboRechner.zeitraum(12, .monat), "P1Y")
        XCTAssertEqual(AboRechner.zeitraum(1, .woche), "P7D")
        XCTAssertEqual(AboRechner.zeitraum(3, .tag), "P3D")
        XCTAssertEqual(AboRechner.stufe("pro_jahr"), "pro")
        XCTAssertEqual(AboRechner.stufe("plus_monat"), "plus")
        XCTAssertNil(AboRechner.stufe("anderes"))
        XCTAssertEqual(Set(AboRechner.produkte.map(\.produkt)).count, 4)
        // SHA-256 von "ht:u1"
        let h = "c7f474ab0ab64919415d556360acdf2605457ebc262c2b2479c76499a4362184"
        let b = stride(from: 0, to: 64, by: 2).map { UInt8(h.dropFirst($0).prefix(2), radix: 16)! }
        XCTAssertEqual(AboRechner.konto(b)?.uuidString, "C7F474AB-0AB6-8919-815D-556360ACDF26")
        XCTAssertNil(AboRechner.konto([1, 2, 3]))
    }
}
