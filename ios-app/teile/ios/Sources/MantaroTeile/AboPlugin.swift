import Capacitor
import MantaroKern
import StoreKit
import UIKit

/// Abos über Apple. Die App zeigt nur an und startet den Kauf.
/// Freigeschaltet wird erst, wenn der Server den Kauf geprüft hat. Danach meldet die Webseite „fertig“, und erst dann ist der Kauf auch bei Apple abgehakt.
@objc(AboPlugin)
public class AboPlugin: CAPPlugin, CAPBridgedPlugin {
    public let identifier = "AboPlugin"
    public let jsName = "Abo"
    public let pluginMethods: [CAPPluginMethod] = ["produkte", "kaufen", "kaeufe", "fertig", "verwalten"].map { CAPPluginMethod(name: $0, returnType: CAPPluginReturnPromise) }

    private let laden = Laden()
    private var horcher: Task<Void, Never>?
    /// Nur auf dem Haupt-Thread anfassen
    private var kauft = false

    /// Käufe, die nebenbei ankommen: Die Eltern haben zugestimmt, das Abo wurde verlängert oder auf einem anderen Gerät gekauft
    override public func load() {
        horcher = Task { [weak self] in
            for await e in Transaction.updates {
                guard case .verified(let t) = e, AboRechner.stufe(t.productID) != nil else { continue }
                self?.notifyListeners("neu", data: ["id": AboRechner.stufe(t.productID) ?? ""], retainUntilConsumed: true)
            }
        }
    }

    deinit { horcher?.cancel() }

    @objc func produkte(_ call: CAPPluginCall) {
        Task {
            do {
                let l = try await laden.angebote()
                // Leer heißt: Apple kennt die Abos (noch) nicht. Als Fehler, damit die App es später noch einmal versucht.
                if l.isEmpty { call.reject("Die Preise konnten nicht geladen werden.", "leer") } else { call.resolve(["l": l]) }
            } catch { call.reject("Die Preise konnten nicht geladen werden.", "apple", error) }
        }
    }

    @objc func kaufen(_ call: CAPPluginCall) {
        let konto = call.getString("konto", ""), nr = call.getString("token", "")
        guard !konto.isEmpty else { return call.reject("Bitte melde dich zuerst an.") }
        DispatchQueue.main.async { [self] in
            guard !kauft else { return call.reject("Es läuft schon ein Kauf.") }
            guard let vc = bridge?.viewController else { return call.reject("Der Kauf konnte nicht starten.") }
            kauft = true
            Task { @MainActor in
                do {
                    switch try await laden.kaufe(nr, konto: konto, vor: vc) {
                    case .gekauft(let k): call.resolve(["kaeufe": [k]])
                    case .abbruch: call.reject("Abgebrochen.", "abbruch")
                    case .schon: call.reject("Dieses Abo hast du schon. Tippe auf „Käufe wiederherstellen“.", "schon")
                    case .unbekannt: call.reject("Dieses Abo gibt es gerade nicht.")
                    case .unecht: call.reject("Der Kauf ließ sich nicht prüfen. Tippe später auf „Käufe wiederherstellen“.", "unecht")
                    }
                } catch Product.PurchaseError.purchaseNotAllowed {
                    call.reject("Käufe sind auf diesem iPhone gesperrt. Frag deine Eltern oder schau in den Einstellungen unter „Bildschirmzeit“.", "gesperrt")
                } catch StoreKitError.networkError {
                    call.reject("Du bist gerade offline. Es wurde nichts gekauft.", "netz")
                } catch { call.reject("Der Kauf hat nicht geklappt.", "apple", error) }
                kauft = false
            }
        }
    }

    /// Vorhandene Käufe, zum Beispiel nach einem neuen iPhone. suchen: Der Nutzer hat auf „Käufe wiederherstellen“ getippt.
    /// Findet sich nichts, fragt Apple dann noch einmal nach, dafür muss man sich vielleicht anmelden.
    @objc func kaeufe(_ call: CAPPluginCall) {
        let suchen = call.getBool("suchen", false)
        Task {
            var l = await laden.kaeufe()
            if l.isEmpty && suchen {
                do { try await AppStore.sync() } catch StoreKitError.userCancelled { return call.reject("Abgebrochen.", "abbruch") } catch { return call.reject("Der App Store ist gerade nicht erreichbar.", "apple", error) }
                l = await laden.kaeufe()
            }
            call.resolve(["kaeufe": l])
        }
    }

    /// Der Server hat diese Käufe eingetragen
    @objc func fertig(_ call: CAPPluginCall) {
        let nr = Set((call.options["nr"] as? [Any] ?? []).map { "\($0)" })
        Task { call.resolve(["n": await laden.fertig(nr)]) }
    }

    /// Apples eigenes Fenster zum Ändern und Kündigen
    @objc func verwalten(_ call: CAPPluginCall) {
        Task { @MainActor in
            guard let s = bridge?.viewController?.view.window?.windowScene else { return call.reject("Öffne die Einstellungen, tippe oben auf deinen Namen und dann auf „Abos“.") }
            do { try await AppStore.showManageSubscriptions(in: s); call.resolve() } catch { call.reject("Öffne die Einstellungen, tippe oben auf deinen Namen und dann auf „Abos“.", nil, error) }
        }
    }
}
