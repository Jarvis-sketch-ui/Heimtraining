import XCTest

/// Was nur von außen geht: App in den Hintergrund, App beenden, Fenster von Apple antippen
final class ProbeUITests: XCTestCase {
    private let app = XCUIApplication()

    override func setUp() { continueAfterFailure = false; app.launch(); XCTAssertTrue(app.webViews.buttons["Lauf an"].waitForExistence(timeout: 30)) }

    /// Tippt einen Knopf der Seite und wartet auf eine Ausgabe, die so beginnt
    @discardableResult private func tipp(_ knopf: String, bis anfang: String, _ s: Double = 20) -> String {
        app.webViews.buttons[knopf].tap()
        let t = app.webViews.staticTexts.matching(NSPredicate(format: "label BEGINSWITH %@", anfang)).firstMatch
        let da = t.waitForExistence(timeout: s)
        if !da { lage() }
        XCTAssertTrue(da, "\(knopf): keine Antwort \(anfang)")
        print("PROBE", knopf, "->", t.label)
        return t.label
    }

    /// Was gerade zu sehen ist, in einer Zeile fürs Protokoll
    private func lage() {
        print("PROBE Lage", app.webViews.staticTexts.allElementsBoundByIndex.map { $0.label })
        let alles = app.debugDescription.split(separator: "\n").map { $0.trimmingCharacters(in: .whitespaces) }.filter { $0.contains("label:") || $0.contains("identifier:") }
        for i in stride(from: 0, to: min(alles.count, 60), by: 6) { print("PROBE Lage", alles[i..<min(i + 6, alles.count)].joined(separator: " | ")) }
    }

    private func zahl(_ s: String) -> Int { Int(s.components(separatedBy: "=").last ?? "") ?? -1 }

    func test1LaufImHintergrundUndNachAbbruch() {
        tipp("Lauf an", bis: "gestartet")
        sleep(5)
        let vor = zahl(tipp("Lauf fragen", bis: "laeuft true"))
        XCUIDevice.shared.press(.home)
        sleep(25)
        app.activate()
        let nach = zahl(tipp("Lauf fragen", bis: "laeuft true"))
        print("PROBE Hintergrund: vorher \(vor), nach 25 Sekunden \(nach)")
        XCTAssertGreaterThan(nach, vor + 12)
        app.terminate()
        app.launch()
        XCTAssertTrue(app.webViews.buttons["Rest holen"].waitForExistence(timeout: 30))
        XCTAssertGreaterThanOrEqual(zahl(tipp("Rest holen", bis: "da true")), nach)
    }

    func test2Health() {
        app.webViews.buttons["Muster erlauben"].tap()
        // In einem frisch gestarteten Simulator ist Apple Health manchmal noch nicht wach und zeigt das erste Fenster nie. Dann einmal neu starten
        if !fenster.waitForExistence(timeout: 45) {
            print("PROBE Apple Health: zweiter Versuch")
            app.terminate()
            app.launch()
            XCTAssertTrue(app.webViews.buttons["Muster erlauben"].waitForExistence(timeout: 30))
            app.webViews.buttons["Muster erlauben"].tap()
        }
        erlaube()
        tipp2("gelegt")
        // Wie in der echten App: erst nur lesen, später auch eintragen, danach noch einmal neu verbinden
        app.webViews.buttons["Health erlauben"].tap()
        erlaube()
        tipp2("vorher 0/0 nachher 12/0")
        app.webViews.buttons["Health eintragen"].tap()
        erlaube()
        tipp2("eintragen 12/4 danach 12/4")
        let e = tipp("Health rechnen", bis: "{", 60)
        // Zwei Trainings, ein Gewicht, 450 Kilokalorien. Danach 6 statt 5 Kilometer ohne doppelten Eintrag, am Ende alles wieder weg
        let o = (try? JSONSerialization.jsonObject(with: Data(e.utf8))) as? [String: Any] ?? [:]
        func z(_ t: String, _ k: String) -> Double { ((o[t] as? [String: Any])?[k] as? NSNumber)?.doubleValue ?? -1 }
        XCTAssertEqual(o["recht"] as? String, "12/4")
        XCTAssertEqual(o["n1"] as? Int, 6)
        XCTAssertEqual([z("z1", "w"), z("z1", "kg"), z("z1", "km"), z("z1", "kc")], [2, 1, 5, 450])
        XCTAssertEqual([z("z2", "w"), z("z2", "kg"), z("z2", "km"), z("z2", "kc")], [2, 1, 6, 450])
        XCTAssertEqual([z("z3", "w"), z("z3", "kg")], [0, 0])
    }

    private func tipp2(_ anfang: String) {
        let t = app.webViews.staticTexts.matching(NSPredicate(format: "label BEGINSWITH %@", anfang)).firstMatch
        let da = t.waitForExistence(timeout: 20)
        if !da { lage() }
        XCTAssertTrue(da, "Antwort fehlt: \(anfang)")
        print("PROBE Antwort", t.label)
    }

    /// Der erste Knopf im Fenster von Apple Health
    private var fenster: XCUIElement { app.descendants(matching: .any).matching(NSPredicate(format: "identifier == %@ OR label IN %@", "UIA.Health.AuthSheet.AllCategoryButton", ["Turn On All", "Alle aktivieren"])).firstMatch }

    /// Das Fenster von Apple Health: alles einschalten und erlauben. Die Namen wechseln mit der iOS-Version.
    private func erlaube() {
        let alle = fenster
        if !alle.waitForExistence(timeout: 60) { lage(); let b = XCUIApplication(bundleIdentifier: "com.apple.springboard"); print("PROBE Lage System", b.alerts.allElementsBoundByIndex.map { $0.label }); return XCTFail("Das Fenster von Apple Health kam nicht") }
        alle.tap()
        // Seit iOS 27 ist der Knopf zum Bestätigen nicht immer als Knopf gemeldet und kann erst am Ende der Liste stehen
        let wahl = NSPredicate(format: "label IN %@ OR identifier CONTAINS %@ OR identifier CONTAINS %@", ["Allow", "Erlauben", "Next", "Weiter", "Continue", "Done", "Share"], "AuthSheet.Allow", "AuthSheet.Next")
        let blatt = app.descendants(matching: .any).matching(identifier: "Health Access").firstMatch
        var menge = false
        for n in 0..<8 where blatt.exists {
            // Zweite Seite seit iOS 27: Wie viele alte Daten? Vorher bleibt „Erlauben“ grau.
            let alt = app.staticTexts.matching(NSPredicate(format: "label BEGINSWITH %@ OR label BEGINSWITH %@", "All Recorded Data", "Alle aufgezeichneten Daten")).firstMatch
            if !menge, alt.exists { print("PROBE Health Menge", alt.label); alt.tap(); menge = true; sleep(1) }
            let weiter = app.descendants(matching: .any).matching(wahl)
            _ = weiter.firstMatch.waitForExistence(timeout: 6)
            if let k = weiter.allElementsBoundByIndex.last(where: { $0.isHittable && $0.isEnabled }) { print("PROBE Health tippt", k.label, k.identifier); k.tap(); sleep(2); continue }
            let alles = app.debugDescription.split(separator: "\n").map { $0.trimmingCharacters(in: .whitespaces) }.filter { ($0.contains("label:") || $0.contains("identifier:")) && !$0.contains("SwitchCell") }
            for z in alles.dropFirst(14) { print("PROBE Health sucht", n, z) }
            app.swipeUp()
        }
    }
}
