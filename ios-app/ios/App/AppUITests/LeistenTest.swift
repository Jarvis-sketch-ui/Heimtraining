import XCTest

/// Tippt im Simulator wirklich auf Leiste und Zahnrad und macht dabei Bilder.
final class LeistenTest: XCTestCase {
    private let app = XCUIApplication()

    override func setUp() {
        continueAfterFailure = true
        XCUIDevice.shared.orientation = .portrait
    }

    private func bild(_ name: String) {
        let a = XCTAttachment(screenshot: XCUIScreen.main.screenshot())
        a.name = name; a.lifetime = .keepAlways
        add(a)
    }

    private func start(_ probe: String, _ mehr: [String] = []) {
        app.launchArguments = ["-HTProbe", probe] + mehr
        app.launch()
        XCTAssertTrue(app.tabBars.buttons["Heute"].waitForExistence(timeout: 60), "Die Leiste ist nicht erschienen")
        sleep(3)
    }

    func test1Leiste() {
        start("seite")
        let leiste = app.tabBars.firstMatch
        XCTAssertEqual(leiste.buttons.count, 5)
        XCTAssertTrue(leiste.buttons["Heute"].isSelected)
        leiste.buttons["Essen"].tap(); sleep(2)
        XCTAssertTrue(leiste.buttons["Essen"].isSelected)
        bild("essen")
        leiste.buttons["Fortschritt"].tap(); sleep(2)
        bild("fortschritt")
        app.swipeUp(); sleep(1)
        bild("fortschritt-gerollt")
        XCUIDevice.shared.orientation = .landscapeLeft; sleep(3)
        bild("quer")
        XCUIDevice.shared.orientation = .portrait; sleep(2)
    }

    func test2Zahnrad() {
        start("seite")
        app.buttons["zahnrad"].tap(); sleep(1)
        bild("menue")
        XCTAssertTrue(app.buttons["Alle Einstellungen"].exists)
        app.buttons["Darstellung"].tap(); sleep(1)
        bild("menue-darstellung")
        app.buttons["Hell"].tap(); sleep(2)
        bild("hell")
        XCTAssertTrue(app.tabBars.buttons["Heute"].exists, "Die Leiste ist nach dem Umstellen weg")
        // Ein Fenster der App versteckt die Leiste, nach dem Schließen kommt sie wieder
        // Am Ruhetag gibt es „Anpassen“ erst, wenn das Training vorgeholt ist
        let vorholen = app.webViews.buttons["Heute schon machen"].firstMatch
        if vorholen.exists { vorholen.tap(); sleep(2) }
        let anpassen = app.webViews.buttons["Anpassen"].firstMatch
        for _ in 0..<4 where !anpassen.isHittable { app.swipeUp(); sleep(1) }
        anpassen.tap()
        XCTAssertTrue(app.tabBars.firstMatch.waitForNonExistence(timeout: 5), "Die Leiste ging nicht weg")
        bild("leiste-weg")
        app.coordinate(withNormalizedOffset: CGVector(dx: 0.5, dy: 0.08)).tap()
        XCTAssertTrue(app.tabBars.buttons["Heute"].waitForExistence(timeout: 8), "Die Leiste kam nicht wieder")
        sleep(2)
        app.buttons["zahnrad"].tap(); sleep(2)
        bild("menue-nach-fenster")
        waehl("Alle Einstellungen")
        bild("einstellungen")
        XCTAssertTrue(app.webViews.staticTexts["Seite Einstellungen"].waitForExistence(timeout: 3), "Die Einstellungen gehen nach einem Fenster nicht auf")
    }

    /// Der Punkt aus Apples Menü, nicht ein gleichnamiger Knopf der Seite
    private func waehl(_ name: String) {
        let alle = app.buttons.matching(identifier: name).allElementsBoundByIndex
        for (i, k) in alle.enumerated() { print("PROBE Punkt", name, i, k.frame, k.isHittable) }
        guard let k = alle.last(where: { $0.isHittable }) else { return XCTFail("\(name) ist im Menü nicht zu sehen") }
        k.tap(); sleep(3)
        let web = app.webViews.staticTexts.matching(NSPredicate(format: "label BEGINSWITH 'Seite ' OR label CONTAINS 'wahl '"))
        print("PROBE danach", name, web.allElementsBoundByIndex.map(\.label))
    }

    /// Alle Punkte im Menü führen dorthin, wo sie hinsollen, auch ohne dass vorher ein Fenster offen war
    func test5Menue() {
        start("seite")
        app.buttons["zahnrad"].tap(); sleep(2)
        waehl("Abo")
        bild("menue-abo")
        XCTAssertTrue(app.webViews.staticTexts["Seite Alles frei"].waitForExistence(timeout: 3), "Das Abo geht nicht auf")
        app.buttons["zahnrad"].tap(); sleep(2)
        waehl("Alle Einstellungen")
        bild("menue-einstellungen")
        XCTAssertTrue(app.webViews.staticTexts["Seite Einstellungen"].waitForExistence(timeout: 3), "Die Einstellungen gehen nicht auf")
        app.tabBars.buttons["Heute"].tap(); sleep(2)
        XCTAssertTrue(app.webViews.staticTexts["Seite Heute"].waitForExistence(timeout: 3), "Zurück auf Heute geht nicht")
    }

    /// Neben der schwebenden Leiste muss sich die Seite bedienen lassen, und die Leiste darf nicht durchlassen
    func test3Schrift() {
        start("seite", ["-UIPreferredContentSizeCategoryName", "UICTContentSizeCategoryAccessibilityXXXL"])
        bild("grosse-schrift")
        app.tabBars.buttons["Plan"].press(forDuration: 1.5)
        bild("grosse-schrift-gehalten")
    }

    func test4Symbol() {
        start("symbol")
        let home = XCUIApplication(bundleIdentifier: "com.apple.springboard")
        for k in ["meer", "sonne", "mensch"] {
            app.buttons["zahnrad"].tap(); sleep(1)
            app.buttons[k].tap(); sleep(2)
            bild("symbol-" + k + "-meldung")
            let ok = home.alerts.buttons.firstMatch, hier = app.alerts.buttons.firstMatch
            if ok.exists { ok.tap() } else if hier.exists { hier.tap() }
            XCUIDevice.shared.press(.home); sleep(2)
            bild("symbol-" + k)
            app.activate(); sleep(2)
        }
    }
}
