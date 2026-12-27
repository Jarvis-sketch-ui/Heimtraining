import Capacitor
import HealthKit
import MantaroKern
import UIKit

/// Liest Schlaf, Puls und Trainings aus Apple Health und schreibt eigene Trainings hinein
@objc(GesundheitPlugin)
public class GesundheitPlugin: CAPPlugin, CAPBridgedPlugin {
    public let identifier = "GesundheitPlugin"
    public let jsName = "Gesundheit"
    public let pluginMethods: [CAPPluginMethod] = ["stand", "erlauben", "oeffnen", "lesen", "schreiben"].map { CAPPluginMethod(name: $0, returnType: CAPPluginReturnPromise) }

    private let health = Health()
    private var fragt = false

    /// Apple verrät nie, ob das Lesen erlaubt wurde. „lesen“ zählt darum, wonach schon gefragt wurde: 0 heißt noch nie gefragt.
    @objc func stand(_ call: CAPPluginCall) {
        guard HKHealthStore.isHealthDataAvailable() else { return call.resolve(["da": false, "laden": false, "lesen": 0, "schreiben": 0]) }
        Task {
            do {
                let s = try await health.stand()
                if s["lesen"] as? Int == Health.lesenArten.count { beobachte() }
                call.resolve(["da": true].merging(s) { $1 })
            } catch { call.reject("Apple Health antwortet nicht.", nil, error) }
        }
    }

    @objc func erlauben(_ call: CAPPluginCall) {
        guard bereit(call) else { return }
        let schreiben = call.getBool("schreiben", false)
        DispatchQueue.main.async { [self] in
            guard !fragt else { return call.reject("Es läuft schon eine Anfrage.") }
            fragt = true
            Task { @MainActor in
                do {
                    try await health.frage(schreiben: schreiben)
                    call.resolve(try await health.stand())
                    beobachte()
                } catch { call.reject("Apple Health antwortet nicht.", nil, error) }
                fragt = false
            }
        }
    }

    /// Solange die App läuft, meldet Apple Health neue Werte. Die App holt sie dann selbst ab, höchstens einmal in der Minute.
    private func beobachte() { health.beobachte { [weak self] in DispatchQueue.main.async { self?.notifyListeners("neu", data: [:]) } } }

    /// Fehlen die Texte in der Info.plist, würde iOS die App beim Fragen beenden
    private func bereit(_ call: CAPPluginCall) -> Bool {
        let texte = ["NSHealthShareUsageDescription", "NSHealthUpdateUsageDescription"].allSatisfy { Bundle.main.object(forInfoDictionaryKey: $0) != nil }
        if HKHealthStore.isHealthDataAvailable() && texte { return true }
        call.reject("Apple Health gibt es auf diesem Gerät nicht.", "fehlt")
        return false
    }

    /// Die Health-App öffnen. Dort stehen die Rechte unter: Profilbild, Apps, Mantaro
    @objc func oeffnen(_ call: CAPPluginCall) {
        DispatchQueue.main.async {
            guard let u = URL(string: "x-apple-health://") else { return call.reject("Das lässt sich hier nicht öffnen.") }
            UIApplication.shared.open(u) { if $0 { call.resolve() } else { call.reject("Das lässt sich hier nicht öffnen.") } }
        }
    }

    @objc func lesen(_ call: CAPPluginCall) {
        guard bereit(call) else { return }
        let tage = call.getInt("tage", 3)
        Task {
            do { call.resolve(try await health.lesen(tage: tage)) } catch { call.reject("Die Werte konnten nicht gelesen werden.", nil, error) }
        }
    }

    /// Eigene Trainings, Läufe und Gewicht eintragen. Dieselbe Kennung überschreibt, statt doppelt zu speichern.
    @objc func schreiben(_ call: CAPPluginCall) {
        guard bereit(call) else { return }
        let l = (call.options["eintraege"] as? [[String: Any]] ?? []).prefix(200).compactMap(Health.Eintrag.init)
        let weg = (call.options["weg"] as? [String] ?? []).prefix(50)
        Task {
            do { call.resolve(["n": try await health.schreiben(l, weg: Array(weg))]) } catch { call.reject("Das Eintragen in Apple Health hat nicht geklappt.", nil, error) }
        }
    }
}
