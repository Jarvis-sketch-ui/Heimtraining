import CryptoKit
import Foundation
import MantaroKern
import StoreKit
import UIKit

/// Alles, was mit dem App Store spricht. Kennt Capacitor nicht.
actor Laden {
    enum Ausgang { case gekauft([String: Any]), abbruch, schon, unbekannt, unecht }

    private var produkte: [String: Product] = [:]

    // MARK: Preise

    /// Je Abo und Laufzeit ein Eintrag, so wie die Preis-Seite der App ihn kennt. „token“ ist bei Apple die Produkt-Kennung.
    func angebote() async throws -> [[String: Any]] {
        for p in try await Product.products(for: AboRechner.produkte.map(\.produkt)) { produkte[p.id] = p }
        var l: [[String: Any]] = []
        for w in AboRechner.produkte {
            guard let p = produkte[w.produkt], let abo = p.subscription else { continue }
            var probe = ""
            // Die kostenlose Zeit nur zeigen, wenn dieser Mensch sie noch bekommt
            if let o = abo.introductoryOffer, o.paymentMode == .freeTrial, await abo.isEligibleForIntroOffer { probe = Self.dauer(o.period, mal: o.periodCount) }
            l.append(["id": w.id, "plan": w.plan, "angebot": probe.isEmpty ? "" : "probe", "preis": p.displayPrice, "mikro": NSDecimalNumber(decimal: p.price * 1_000_000).int64Value,
                      "zeitraum": Self.dauer(abo.subscriptionPeriod), "probe": probe, "token": p.id])
        }
        return l
    }

    private static func dauer(_ p: Product.SubscriptionPeriod, mal: Int = 1) -> String {
        let e: AboRechner.Einheit
        switch p.unit {
        case .day: e = .tag
        case .week: e = .woche
        case .month: e = .monat
        case .year: e = .jahr
        @unknown default: e = .tag
        }
        return AboRechner.zeitraum(p.value * max(1, mal), e)
    }

    // MARK: Kaufen

    func kaufe(_ nr: String, konto: String, vor vc: UIViewController) async throws -> Ausgang {
        guard AboRechner.stufe(nr) != nil else { return .unbekannt }
        if produkte[nr] == nil { _ = try await angebote() }
        guard let p = produkte[nr] else { return .unbekannt }
        if await verlaengertSich(p) { return .schon }
        guard let code = AboRechner.konto(Array(SHA256.hash(data: Data("ht:\(konto)".utf8)))) else { return .unbekannt }
        let o: Set<Product.PurchaseOption> = [.appAccountToken(code)]
        switch try await Self.starte(p, o, vor: vc) {
        case .success(let e):
            guard case .verified(let t) = e else { return .unecht }
            return .gekauft(Self.kauf(t, e.jwsRepresentation, fertig: false))
        case .pending: return .gekauft(["ids": [AboRechner.stufe(nr) ?? ""], "token": "", "nr": "", "offen": true, "bestaetigt": false]) // Die Eltern oder die Bank müssen noch zustimmen
        case .userCancelled: return .abbruch
        @unknown default: return .abbruch
        }
    }

    @MainActor private static func starte(_ p: Product, _ o: Set<Product.PurchaseOption>, vor vc: UIViewController) async throws -> Product.PurchaseResult {
        if #available(iOS 18.2, *) { return try await p.purchase(confirmIn: vc, options: o) }
        return try await p.purchase(options: o)
    }

    /// Läuft genau dieses Abo schon und wird nicht gerade beendet? Ein gekündigtes darf man wieder anschalten.
    private func verlaengertSich(_ p: Product) async -> Bool {
        for s in (try? await p.subscription?.status) ?? [] where s.state == .subscribed || s.state == .inGracePeriod {
            if case .verified(let r) = s.renewalInfo, case .verified(let t) = s.transaction, t.productID == p.id, r.willAutoRenew { return true }
        }
        return false
    }

    // MARK: Vorhandene Käufe

    /// Alles, was gerade gilt, und alles, was der Server noch nicht eingetragen hat. „nr“ geht nach der Prüfung an „fertig“.
    func kaeufe() async -> [[String: Any]] {
        var offen = Set<UInt64>(), o: [UInt64: (Transaction, String)] = [:]
        func nimm(_ e: VerificationResult<Transaction>) {
            // Je Abo zählt nur der neueste Kauf
            guard case .verified(let t) = e, AboRechner.stufe(t.productID) != nil, t.revocationDate == nil else { return }
            if let da = o[t.originalID], da.0.purchaseDate >= t.purchaseDate { return }
            o[t.originalID] = (t, e.jwsRepresentation)
        }
        for await e in Transaction.unfinished { nimm(e); if case .verified(let t) = e { offen.insert(t.id) } }
        for await e in Transaction.currentEntitlements { nimm(e) }
        return o.values.sorted { $0.0.purchaseDate > $1.0.purchaseDate }.map { Self.kauf($0.0, $0.1, fertig: !offen.contains($0.0.id)) }
    }

    /// token ist der von Apple unterschriebene Kauf. Damit prüft der Server, dass er echt ist und zu welchem Konto er gehört.
    private static func kauf(_ t: Transaction, _ jws: String, fertig: Bool) -> [String: Any] {
        ["ids": [AboRechner.stufe(t.productID) ?? ""], "token": jws, "nr": String(t.originalID), "offen": false, "bestaetigt": fertig]
    }

    /// Bei Apple abhaken, sonst schickt der App Store sie bei jedem Start wieder. nr: die Nummern aus „kaeufe“
    func fertig(_ nr: Set<String>) async -> Int {
        var n = 0
        for await e in Transaction.unfinished {
            guard case .verified(let t) = e, nr.contains(String(t.originalID)) else { continue }
            await t.finish()
            n += 1
        }
        return n
    }
}
