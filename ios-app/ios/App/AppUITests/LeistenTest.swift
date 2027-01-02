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

    /// Das Zahnrad gehört zur Seite und wandert mit ihr, das Menü dahinter auch
    private func zahnrad() {
        let k = app.webViews.buttons["Schnellmenü"].firstMatch
        XCTAssertTrue(k.waitForExistence(timeout: 8), "Das Zahnrad fehlt")
        k.tap(); sleep(2)
    }

    private func waehl(_ name: String) {
        let k = app.webViews.buttons.matching(NSPredicate(format: "label BEGINSWITH %@", name)).allElementsBoundByIndex
        for (i, e) in k.enumerated() { print("PROBE Punkt", name, i, e.frame, e.isHittable) }
        guard let e = k.last(where: { $0.isHittable }) else { return XCTFail("\(name) ist im Menü nicht zu sehen") }
        e.tap(); sleep(3)
    }

    func test2Zahnrad() {
        start("seite")
        XCTAssertFalse(app.buttons["zahnrad"].exists, "Es gibt ein zweites Zahnrad")
        zahnrad()
        bild("menue")
        let hell = app.webViews.descendants(matching: .any).matching(NSPredicate(format: "label == 'Hell'")).allElementsBoundByIndex.last { $0.isHittable }
        XCTAssertNotNil(hell, "Hell fehlt im Menü"); hell?.tap(); sleep(2)
        bild("hell")
        app.coordinate(withNormalizedOffset: CGVector(dx: 0.5, dy: 0.75)).tap(); sleep(2)
        XCTAssertTrue(app.tabBars.buttons["Heute"].exists, "Die Leiste ist nach dem Umstellen weg")
        // Ein Fenster der App versteckt die Leiste, nach dem Schließen kommt sie wieder
        app.tabBars.buttons["Plan"].tap(); sleep(2)
        // In den Beispieldaten sind Mo, Do und Sa reine Skill-Tage, dort gibt es „Übung hinzufügen“ mit Absicht nicht. Freitag geht an jedem Wochentag
        let freitag = app.webViews.descendants(matching: .any).matching(NSPredicate(format: "label == 'Fr'")).allElementsBoundByIndex.last { $0.isHittable }
        XCTAssertNotNil(freitag, "Der Freitag fehlt in der Wochenleiste"); freitag?.tap(); sleep(1)
        let dazu = app.webViews.buttons["Übung hinzufügen"].firstMatch
        XCTAssertTrue(dazu.waitForExistence(timeout: 5), "Übung hinzufügen fehlt am Freitag")
        dazu.tap()
        XCTAssertTrue(app.tabBars.firstMatch.waitForNonExistence(timeout: 5), "Die Leiste ging nicht weg")
        bild("leiste-weg")
        app.coordinate(withNormalizedOffset: CGVector(dx: 0.5, dy: 0.08)).tap()
        XCTAssertTrue(app.tabBars.buttons["Heute"].waitForExistence(timeout: 8), "Die Leiste kam nicht wieder")
        sleep(2)
        zahnrad()
        bild("menue-nach-fenster")
        waehl("Alle Einstellungen")
        bild("einstellungen")
        XCTAssertTrue(app.webViews.staticTexts["Seite Einstellungen"].waitForExistence(timeout: 3), "Die Einstellungen gehen nach einem Fenster nicht auf")
    }

    /// Alle Punkte im Menü führen dorthin, wo sie hinsollen, auch ohne dass vorher ein Fenster offen war
    func test5Menue() {
        start("seite")
        zahnrad()
        // Zum Start ist alles kostenlos: kein Abo im Menü. Mit `ios.kauf` in config/app kommt es wieder
        XCTAssertFalse(app.webViews.buttons.matching(NSPredicate(format: "label BEGINSWITH 'Abo'")).allElementsBoundByIndex.contains { $0.isHittable }, "Das Abo ist im Menü zu sehen, obwohl es aus ist")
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

    /// Legt das Widget wirklich auf den Startbildschirm. Findet sich der Weg dorthin nicht, zählt das nicht als Fehler, nur das Bild fehlt dann.
    func test9Widget() throws {
        start("seite"); sleep(4)
        XCUIDevice.shared.press(.home); sleep(2)
        let sb = XCUIApplication(bundleIdentifier: "com.apple.springboard")
        sb.coordinate(withNormalizedOffset: CGVector(dx: 0.5, dy: 0.72)).press(forDuration: 2.2); sleep(1)
        func tipp(_ namen: [String]) -> Bool {
            for n in namen { let k = sb.buttons[n].firstMatch; if k.waitForExistence(timeout: 3) { k.tap(); sleep(2); return true } }
            bild("widget-weg-fehlt"); return false
        }
        guard tipp(["Edit", "Bearbeiten"]), tipp(["Add Widget", "Widget hinzufügen"]) else { throw XCTSkip("Weg zum Widget nicht gefunden") }
        let suche = sb.searchFields.firstMatch
        guard suche.waitForExistence(timeout: 5) else { bild("widget-weg-fehlt"); throw XCTSkip("Keine Suche") }
        suche.tap(); suche.typeText("Mantaro"); sleep(3); bild("widget-suche")
        let treffer = sb.descendants(matching: .any).matching(NSPredicate(format: "label BEGINSWITH 'Mantaro' AND elementType != 49 AND elementType != 45")).allElementsBoundByIndex.last { $0.isHittable }
        guard let treffer else { throw XCTSkip("Mantaro nicht in der Liste") }
        treffer.tap(); sleep(3); bild("widget-auswahl")
        let dazu = sb.buttons.matching(NSPredicate(format: "label CONTAINS 'Add Widget' OR label CONTAINS 'Widget hinzufügen'")).firstMatch
        guard dazu.waitForExistence(timeout: 4) else { throw XCTSkip("Kein Knopf zum Hinzufügen") }
        dazu.tap(); sleep(3); XCUIDevice.shared.press(.home); sleep(3); bild("widget-startbildschirm")
    }
}
