import StoreKit
import StoreKitTest
import WebKit
import XCTest

/// Ruft die Teile so auf, wie die Webseite es tut: über die Brücke von Capacitor, in einer echten App im Simulator.
@MainActor
final class ProbeTests: XCTestCase {
    /// Einer für alle Tests, und zwar bevor die Seite startet (siehe ProbeSzene)
    private static let testladen = Result { try SKTestSession(configurationFileNamed: "Probe") }

    /// Der erste Kauf in einem frischen Simulator bleibt manchmal hängen. Dann lieber früh abbrechen und wiederholen
    override func setUp() async throws { executionTimeAllowance = 120 }

    private func seite() async throws -> WKWebView {
        _ = try Self.testladen.get()
        func such(_ v: UIView) -> WKWebView? { v as? WKWebView ?? v.subviews.lazy.compactMap(such).first }
        for _ in 0..<100 {
            NotificationCenter.default.post(name: Notification.Name("ProbeLos"), object: nil)
            if let v = UIApplication.shared.connectedScenes.compactMap({ ($0 as? UIWindowScene)?.windows }).joined().lazy.compactMap(such).first,
               (try? await v.evaluateJavaScript("typeof N")) as? String == "function" { return v }
            try await Task.sleep(nanoseconds: 200_000_000)
        }
        throw XCTSkip("Seite kam nicht")
    }

    private func js(_ s: String, _ a: [String: Any] = [:]) async throws -> Any? {
        let v = try await seite()
        return try await v.callAsyncJavaScript(s, arguments: a, contentWorld: .page)
    }

    /// Antwort des Teils. Fehler stehen unter „fehler“ und „code“.
    private func ruf(_ t: String, _ m: String, _ o: [String: Any] = [:]) async throws -> [String: Any] {
        let r = try await js("try { return (await N(t, m, o)) || {}; } catch (e) { return { fehler: e.message, code: e.code || '' }; }", ["t": t, "m": m, "o": o])
        return try XCTUnwrap(r as? [String: Any])
    }

    private func liste(_ m: String, _ feld: String) async throws -> [[String: Any]] {
        let r = try await ruf("Abo", m)
        return try XCTUnwrap(r[feld] as? [[String: Any]], "\(r)")
    }

    private func bis(_ sekunden: Double, _ f: () async throws -> Bool) async throws -> Bool {
        let ende = Date().addingTimeInterval(sekunden)
        while Date() < ende { if try await f() { return true }; try await Task.sleep(nanoseconds: 300_000_000) }
        return false
    }

    // MARK: Abo

    private func laden() async throws -> SKTestSession {
        let s = try Self.testladen.get()
        s.resetToDefaultState(); s.disableDialogs = true; s.clearTransactions()
        // Der Test-Laden braucht im Simulator manchmal einen Moment, bis er die Abos kennt
        var n = 0
        while n < 40, try await Product.products(for: ["plus_monat"]).isEmpty { n += 1; try await Task.sleep(nanoseconds: 500_000_000) }
        print("PROBE Laden: Abos nach", n, "Versuchen, Kennung", Bundle.main.bundleIdentifier ?? "", "Land", await Storefront.current?.countryCode ?? "keins")
        return s
    }

    func testAboPreiseUndKauf() async throws {
        let s = try await laden()
        defer { s.clearTransactions() }
        let l = try await liste("produkte", "l")
        XCTAssertEqual(l.map { $0["token"] as? String }, ["plus_monat", "plus_jahr", "pro_monat", "pro_jahr"])
        XCTAssertEqual(l.map { $0["zeitraum"] as? String }, ["P1M", "P1Y", "P1M", "P1Y"])
        XCTAssertEqual(l.map { $0["probe"] as? String }, ["P14D", "P14D", "P14D", "P14D"])
        XCTAssertEqual(l.map { $0["mikro"] as? Int }, [2_990_000, 24_990_000, 5_990_000, 49_990_000])
        print("PROBE Preis", l[0]["preis"] ?? "")
        XCTAssertTrue((l[0]["preis"] as? String ?? "").contains("2"))

        let ohne = try await ruf("Abo", "kaufen", ["id": "plus", "token": "plus_monat"])
        XCTAssertEqual(ohne["fehler"] as? String, "Bitte melde dich zuerst an.")

        let r = try await ruf("Abo", "kaufen", ["id": "plus", "token": "plus_monat", "konto": "u1"])
        XCTAssertNil(r["fehler"], "\(r)")
        let k = try XCTUnwrap((r["kaeufe"] as? [[String: Any]])?.first)
        XCTAssertEqual(k["ids"] as? [String], ["plus"])
        XCTAssertEqual(k["offen"] as? Bool, false)
        XCTAssertEqual(k["bestaetigt"] as? Bool, false)
        let teile = (k["token"] as? String ?? "").split(separator: ".")
        XCTAssertEqual(teile.count, 3)
        print("PROBE Token", (k["token"] as? String ?? "").count, "Zeichen")
        var b = teile[1].replacingOccurrences(of: "-", with: "+").replacingOccurrences(of: "_", with: "/")
        while b.count % 4 != 0 { b += "=" }
        let inhalt = try XCTUnwrap(JSONSerialization.jsonObject(with: try XCTUnwrap(Data(base64Encoded: b))) as? [String: Any])
        XCTAssertEqual((inhalt["appAccountToken"] as? String)?.uppercased(), "C7F474AB-0AB6-8919-815D-556360ACDF26")
        XCTAssertEqual(inhalt["productId"] as? String, "plus_monat")

        // Erst wenn der Server den Kauf hat, wird er abgehakt
        let vorher = try await liste("kaeufe", "kaeufe")
        XCTAssertEqual(vorher.count, 1)
        XCTAssertEqual(vorher.first?["bestaetigt"] as? Bool, false)
        let n = try await ruf("Abo", "fertig", ["nr": [try XCTUnwrap(k["nr"] as? String)]])
        XCTAssertEqual(n["n"] as? Int, 1)
        let nachher = try await liste("kaeufe", "kaeufe")
        XCTAssertEqual(nachher.first?["bestaetigt"] as? Bool, true)

        let nochmal = try await ruf("Abo", "kaufen", ["id": "plus", "token": "plus_monat", "konto": "u1"])
        XCTAssertEqual(nochmal["code"] as? String, "schon")
        // Wer die Probezeit hatte, bekommt sie nicht noch einmal angezeigt
        let danach = try await liste("produkte", "l")
        XCTAssertEqual(danach.first?["probe"] as? String, "")
    }

    /// Heißt mit Z, damit er nach dem normalen Kauf läuft
    func testAboZElternFragen() async throws {
        let s = try await laden()
        defer { s.askToBuyEnabled = false; s.clearTransactions() }
        s.askToBuyEnabled = true
        _ = try await js("window.kam = 0; Capacitor.addListener('Abo', 'neu', () => { window.kam++; }); return 1")
        // Nicht darauf warten, sonst hängt der ganze Test, wenn Apple hier ein Fenster zeigt
        _ = try await js("window.kauf = ''; N('Abo', 'kaufen', { id: 'pro', token: 'pro_monat', konto: 'u1' }).then(r => { window.kauf = JSON.stringify(r); }, e => { window.kauf = 'Fehler ' + e.message; }); return 1")
        let fertig = try await bis(40) { (try await self.js("return window.kauf") as? String ?? "") != "" }
        let antwort = try await js("return window.kauf") as? String ?? ""
        print("PROBE Eltern", fertig, antwort.prefix(300), "| Käufe:", s.allTransactions().map { "\($0.productIdentifier) wartet=\($0.pendingAskToBuyConfirmation)" }, "| Fenster:", UIApplication.shared.connectedScenes.compactMap { ($0 as? UIWindowScene)?.windows.map { String(describing: type(of: $0.rootViewController?.presentedViewController)) } })
        let r = try XCTUnwrap(JSONSerialization.jsonObject(with: Data(antwort.utf8)) as? [String: Any], "Der Kauf antwortet nicht: \(antwort)")
        let k = try XCTUnwrap((r["kaeufe"] as? [[String: Any]])?.first, "\(r)")
        XCTAssertEqual(k["offen"] as? Bool, true)
        let t = try XCTUnwrap(s.allTransactions().first { $0.pendingAskToBuyConfirmation })
        try s.approveAskToBuyTransaction(identifier: t.identifier)
        let kam = try await bis(15) { (try await self.js("return window.kam") as? Int ?? 0) > 0 }
        XCTAssertTrue(kam, "Ereignis neu fehlt")
        let l = try await liste("kaeufe", "kaeufe")
        XCTAssertEqual(l.first?["ids"] as? [String], ["pro"])
    }

    // MARK: Lauf (den Weg gibt simctl vor)

    func testLauf() async throws {
        _ = try await ruf("Lauf", "vergiss", ["alles": true])
        _ = try await js("window.vor = 0; Capacitor.addListener('Lauf', 'punkt', () => { window.vor++; }); window.neu = 0; Capacitor.addListener('Lauf', 'neu', () => { window.neu++; }); return 1")
        let b = try await ruf("Lauf", "bereit")
        XCTAssertNil(b["fehler"], "\(b)")
        XCTAssertEqual(b["laeuft"] as? Bool, false)
        let vor = try await bis(20) { (try await self.js("return window.vor") as? Int ?? 0) > 1 }
        XCTAssertTrue(vor, "Vor dem Start kamen keine Punkte")
        let st = try await ruf("Lauf", "start", ["auto": true, "ton": false, "ziel": "k5"])
        XCTAssertNil(st["fehler"], "\(st)")
        let genug = try await bis(30) { (try await self.ruf("Lauf", "stand")["n"] as? Int ?? 0) >= 8 }
        XCTAssertTrue(genug, "Beim Laufen kamen zu wenige Punkte")
        _ = try await ruf("Lauf", "pause", ["an": true])
        let p = try await ruf("Lauf", "punkte", ["ab": 0]), l = try XCTUnwrap(p["p"] as? [[Any]])
        XCTAssertEqual(p["pausiert"] as? Bool, true)
        XCTAssertEqual(p["ziel"] as? String, "k5")
        XCTAssertEqual(l.first?.count, 6)
        XCTAssertEqual(try XCTUnwrap(l.first?[1] as? Double), 48.7758, accuracy: 0.05)
        let marke = try XCTUnwrap(l.first { $0[1] is NSNull })
        XCTAssertEqual(marke[2] as? Int, 1)
        let neu = try await js("return window.neu") as? Int ?? 0
        XCTAssertGreaterThan(neu, 5)
        print("PROBE Lauf", l.count, "Einträge, erster", l[0])
        _ = try await ruf("Lauf", "stopp")
        let r = try await ruf("Lauf", "rest")
        XCTAssertEqual(r["da"] as? Bool, true)
        XCTAssertGreaterThanOrEqual((r["p"] as? [Any])?.count ?? 0, l.count)
        _ = try await ruf("Lauf", "vergiss")
        let leer = try await ruf("Lauf", "rest")
        XCTAssertEqual(leer["da"] as? Bool, false)
    }

    // MARK: Gerät

    func testGeraet() async throws {
        _ = try await ruf("Geraet", "wach", ["an": true])
        XCTAssertTrue(UIApplication.shared.isIdleTimerDisabled)
        _ = try await ruf("Geraet", "wach", ["an": false])
        XCTAssertFalse(UIApplication.shared.isIdleTimerDisabled)
        let w = try await ruf("Geraet", "wunsch")
        XCTAssertNotNil(w["dunkel"] as? Bool)
        XCTAssertEqual(w["w"] as? String, "")
        _ = try await js("window.w = ''; Capacitor.addListener('Geraet', 'wunsch', e => { window.w = e.w; }); return 1")
        NotificationCenter.default.post(name: Notification.Name("CapacitorOpenURLNotification"), object: ["url": URL(string: "mantaro://laufen")!])
        let kam = try await bis(5) { (try await self.js("return window.w") as? String) == "laufen" }
        XCTAssertTrue(kam, "Wunsch aus dem Link kam nicht an")
        let o = try await ruf("Geraet", "widget", ["tag": "2026-12-26", "fertig": 1, "geplant": 3, "serie": 5, "text": "Noch 2 Sätze", "essen": ["k": 1480, "kz": 2600]])
        XCTAssertNil(o["fehler"])
        // Kommt es so im gemeinsamen Ordner an, wie das Widget es liest?
        let ordner = try XCTUnwrap(FileManager.default.containerURL(forSecurityApplicationGroupIdentifier: "group.app.mantaro.probe"))
        let stand = try XCTUnwrap(JSONSerialization.jsonObject(with: Data(contentsOf: ordner.appendingPathComponent("widget.json"))) as? [String: Any])
        XCTAssertEqual(stand["tag"] as? String, "2026-12-26")
        XCTAssertEqual(stand["serie"] as? Int, 5)
        XCTAssertEqual((stand["essen"] as? [String: Any])?["k"] as? Int, 1480)
        let sag = try await ruf("Geraet", "sag", ["t": "Hallo"])
        XCTAssertNil(sag["fehler"])
        let kaputt = try await ruf("Geraet", "speichern", ["name": "a.txt", "daten": "%%%kein base64"])
        print("PROBE speichern kaputt", kaputt)
    }
}
