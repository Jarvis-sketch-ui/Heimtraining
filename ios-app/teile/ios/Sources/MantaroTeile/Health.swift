import Foundation
import HealthKit
import MantaroKern

/// Alles, was mit HealthKit spricht. Kennt Capacitor nicht.
final class Health {
    let store = HKHealthStore()

    static let schlaf = HKCategoryType(.sleepAnalysis), training = HKObjectType.workoutType()
    static let hrv = HKQuantityType(.heartRateVariabilitySDNN), ruhepuls = HKQuantityType(.restingHeartRate), puls = HKQuantityType(.heartRate)
    static let atem = HKQuantityType(.respiratoryRate), sauerstoff = HKQuantityType(.oxygenSaturation), temperatur = HKQuantityType(.appleSleepingWristTemperature)
    static let schritte = HKQuantityType(.stepCount), minuten = HKQuantityType(.appleExerciseTime), strecke = HKQuantityType(.distanceWalkingRunning)
    static let energie = HKQuantityType(.activeEnergyBurned), gewicht = HKQuantityType(.bodyMass)

    /// Nur was der Coach wirklich benutzt
    static let lesenArten: [HKSampleType] = [schlaf, hrv, ruhepuls, atem, sauerstoff, temperatur, puls, schritte, minuten, training, strecke, gewicht]
    static let schreibenArten: [HKSampleType] = [training, strecke, energie, gewicht]

    private static let proMinute = HKUnit.count().unitDivided(by: .minute())

    // MARK: Erlaubnis

    func stand() async throws -> [String: Any] {
        var n = 0
        // Einzeln fragen: Kommt mit einem Update eine Art dazu, gilt die Verbindung trotzdem noch
        for t in Self.lesenArten where try await store.statusForAuthorizationRequest(toShare: [], read: [t]) == .unnecessary { n += 1 }
        return ["lesen": n, "schreiben": Self.schreibenArten.filter(darf).count]
    }

    /// Ab iOS 27 ersetzt eine neue Abfrage die alte. Was schon eingetragen werden darf, muss darum wieder mit hinein, sonst ist das Recht weg.
    func frage(schreiben: Bool) async throws { try await store.requestAuthorization(toShare: Set(schreiben ? Self.schreibenArten : Self.schreibenArten.filter(darf)), read: Set(Self.lesenArten)) }

    private func darf(_ t: HKSampleType) -> Bool { store.authorizationStatus(for: t) == .sharingAuthorized }

    // MARK: Neue Werte melden

    private let schloss = NSLock()
    private var wartet = false

    /// Erst nach der Frage aufrufen, vorher bricht Apple die Beobachtung ab. Mehrfach aufrufen schadet nicht.
    func beobachte(_ neu: @escaping () -> Void) {
        schloss.lock()
        defer { schloss.unlock() }
        guard !wartet else { return }
        wartet = true
        for t in [Self.schlaf, Self.hrv, Self.ruhepuls, Self.gewicht, Self.training] as [HKSampleType] {
            store.execute(HKObserverQuery(sampleType: t, predicate: nil) { _, fertig, fehler in
                if fehler == nil { neu() }
                fertig()
            })
        }
    }

    // MARK: Lesen

    /// Nach einer Art wurde nie gefragt: Dann kommen die übrigen Werte trotzdem
    private func wennErlaubt<T>(_ leer: T, _ f: () async throws -> T) async throws -> T {
        do { return try await f() } catch let e as HKError where [.errorAuthorizationNotDetermined, .errorAuthorizationDenied, .errorNoData].contains(e.code) { return leer }
    }

    private func werte(_ t: HKQuantityType, _ u: HKUnit, ab: Date, fremd: Bool = false) async throws -> [GesundheitRechner.Wert] {
        var p = HKQuery.predicateForSamples(withStart: ab, end: nil)
        if fremd { p = NSCompoundPredicate(andPredicateWithSubpredicates: [p, NSCompoundPredicate(notPredicateWithSubpredicate: HKQuery.predicateForObjects(from: .default()))]) }
        return try await wennErlaubt([]) {
            try await HKSampleQueryDescriptor(predicates: [.quantitySample(type: t, predicate: p)], sortDescriptors: [SortDescriptor(\.startDate)]).result(for: store).map { .init(t: $0.startDate, v: $0.quantity.doubleValue(for: u)) }
        }
    }

    /// Schritte und Minuten zählt Apple selbst zusammen, damit iPhone und Uhr nicht doppelt zählen
    private func summen(_ t: HKQuantityType, _ u: HKUnit, _ r: GesundheitRechner) async throws -> [String: Double] {
        try await wennErlaubt([:]) {
            let d = HKStatisticsCollectionQueryDescriptor(predicate: .quantitySample(type: t, predicate: HKQuery.predicateForSamples(withStart: r.von, end: nil)), options: .cumulativeSum, anchorDate: r.von, intervalComponents: DateComponents(day: 1))
            var o: [String: Double] = [:]
            for s in try await d.result(for: store).statistics() { if let v = s.sumQuantity()?.doubleValue(for: u), v > 0 { o[r.tag(s.startDate)] = GesundheitRechner.stellen(v, 0) } }
            return o
        }
    }

    /// Ab iOS 27 kann man auch nur die letzte Zeit freigeben. Älteres ist dann unbekannt.
    private func frueh() async -> Date? {
        guard #available(iOS 27.0, *) else { return nil }
        return try? await store.earliestAuthorizedSampleDate(for: Set(Self.lesenArten)).values.max()
    }

    func lesen(tage: Int) async throws -> [String: Any] {
        let grenze = await frueh(), r = GesundheitRechner(tage: tage, frueh: grenze)
        var d: [String: [String: Any]] = [:]
        func setz(_ k: String, _ w: [String: Double]) { for (t, v) in w { d[t, default: [:]][k] = v } }

        let stuecke = try await wennErlaubt([]) {
            try await HKSampleQueryDescriptor(predicates: [.categorySample(type: Self.schlaf, predicate: HKQuery.predicateForSamples(withStart: r.von - 86400, end: nil))], sortDescriptors: []).result(for: store).compactMap(SchlafRechner.Stueck.init)
        }
        let naechte = r.naechte(stuecke)
        for (t, n) in naechte {
            d[t, default: [:]].merge(["sl": n.stunden, "sb": n.eingeschlafen, "sw": n.aufgewacht]) { $1 }
            if n.phasen { d[t, default: [:]].merge(["wa": n.wach, "re": n.rem, "ti": n.tief, "ke": n.leicht]) { $1 } }
        }
        let abend = r.von - 43200
        setz("hv", r.nachts(try await werte(Self.hrv, .secondUnit(with: .milli), ab: abend), naechte))
        setz("at", r.nachts(try await werte(Self.atem, Self.proMinute, ab: abend), naechte))
        setz("sa", r.nachts(try await werte(Self.sauerstoff, .percent(), ab: abend).map { .init(t: $0.t, v: $0.v * 100) }, naechte))
        setz("te", r.nachts(try await werte(Self.temperatur, .degreeCelsius(), ab: abend), naechte))
        setz("rp", r.tageweise(try await werte(Self.ruhepuls, Self.proMinute, ab: r.von), stellen: 0))
        setz("st", try await summen(Self.schritte, .count(), r))
        setz("tm", try await summen(Self.minuten, .minute(), r))

        let kg = r.letzte(try await werte(Self.gewicht, .gramUnit(with: .kilo), ab: r.von, fremd: true), stellen: 1).map { ["d": $0.tag, "kg": $0.v] as [String: Any] }
        var o: [String: Any] = ["d": d, "w": try await trainings(r), "kg": kg]
        if grenze != nil { o["seit"] = r.vonTag }
        return o
    }

    /// Trainings anderer Apps
    private func trainings(_ r: GesundheitRechner) async throws -> [String: Any] {
        let p = NSCompoundPredicate(andPredicateWithSubpredicates: [HKQuery.predicateForSamples(withStart: r.von, end: nil), NSCompoundPredicate(notPredicateWithSubpredicate: HKQuery.predicateForObjects(from: .default()))])
        var o: [String: Any] = [:]
        for w in try await wennErlaubt([], { try await HKSampleQueryDescriptor(predicates: [.workout(p)], sortDescriptors: [SortDescriptor(\.startDate)]).result(for: store) }) where w.duration >= 180 {
            let ms = (w.startDate.timeIntervalSince1970 * 1000).rounded()
            var x: [String: Any] = ["d": r.tag(w.startDate), "t": ms, "k": Self.sport(w.workoutActivityType), "m": GesundheitRechner.stellen(w.duration / 60, 0)]
            if let hr = try await puls(w) { x["hr"] = GesundheitRechner.stellen(hr, 0) }
            if let km = w.statistics(for: Self.strecke)?.sumQuantity()?.doubleValue(for: .meterUnit(with: .kilo)), km > 0.05 { x["km"] = GesundheitRechner.stellen(km, 2) }
            o[String(Int64(ms / 60000))] = x
        }
        return o
    }

    /// Nicht jede App verknüpft den Puls mit dem Training. Dann zählt, was in dieser Zeit gemessen wurde.
    private func puls(_ w: HKWorkout) async throws -> Double? {
        if let q = w.statistics(for: Self.puls)?.averageQuantity() { return q.doubleValue(for: Self.proMinute) }
        return try await wennErlaubt(nil) {
            try await HKStatisticsQueryDescriptor(predicate: .quantitySample(type: Self.puls, predicate: HKQuery.predicateForSamples(withStart: w.startDate, end: w.endDate)), options: .discreteAverage).result(for: store)?.averageQuantity()?.doubleValue(for: Self.proMinute)
        }
    }

    // MARK: Schreiben

    enum Art { case kraft, lauf, kg }

    struct Eintrag {
        let art: Art, id: String, v: Int64, von: Date, bis: Date
        let name: String, km: Double, kcal: Double, kg: Double

        init?(_ e: [String: Any]) {
            func zahl(_ k: String) -> Double { let v = (e[k] as? NSNumber)?.doubleValue ?? 0; return v.isFinite ? v : 0 }
            let arten: [String: Art] = ["kraft": .kraft, "lauf": .lauf, "kg": .kg]
            guard let a = arten[e["art"] as? String ?? ""], let i = e["id"] as? String, zahl("t") > 0 else { return nil }
            art = a; id = "ht-" + i; v = max(1, Int64(zahl("v")))
            von = Date(timeIntervalSince1970: zahl("t") / 1000)
            bis = a == .kg ? von : von + min(43200, max(60, zahl("s")))
            name = e["n"] as? String ?? "Mantaro"; km = zahl("km"); kcal = zahl("kc"); kg = zahl("kg")
            if bis > Date() || a == .kg && kg <= 0 { return nil } // Zukünftiges lehnt Apple Health ab
        }

        /// Dieselbe Kennung mit höherer Nummer ersetzt den alten Eintrag
        func marke(_ zusatz: String = "") -> [String: Any] { [HKMetadataKeySyncIdentifier: id + zusatz, HKMetadataKeySyncVersion: NSNumber(value: v)] }
    }

    func schreiben(_ l: [Eintrag], weg: [String]) async throws -> Int {
        var n = 0
        // nur eintragen, was erlaubt ist
        for e in l {
            if e.art == .kg {
                guard darf(Self.gewicht) else { continue }
                var m = e.marke()
                m[HKMetadataKeyWasUserEntered] = true
                try await store.save(HKQuantitySample(type: Self.gewicht, quantity: HKQuantity(unit: .gramUnit(with: .kilo), doubleValue: e.kg), start: e.von, end: e.von, metadata: m))
                n += 1
            } else if darf(Self.training) { n += try await trainiert(e) }
        }
        // Im Training Gelöschtes auch dort entfernen. Apple Health löscht dabei nur, was diese App selbst eingetragen hat.
        let ids = weg.map { "ht-" + $0 }
        if !ids.isEmpty {
            for (t, zusatz) in [(Self.strecke, "-d"), (Self.energie, "-k"), (Self.gewicht, ""), (Self.training, "")] as [(HKSampleType, String)] where darf(t) {
                do { _ = try await store.deleteObjects(of: t, predicate: HKQuery.predicateForObjects(withMetadataKey: HKMetadataKeySyncIdentifier, allowedValues: ids.map { $0 + zusatz })) } catch { NSLog("Mantaro: Health löschen: %@", error.localizedDescription) }
            }
        }
        return n
    }

    private func trainiert(_ e: Eintrag) async throws -> Int {
        let c = HKWorkoutConfiguration()
        c.activityType = e.art == .lauf ? .running : .functionalStrengthTraining
        c.locationType = e.art == .lauf ? .outdoor : .indoor
        var proben: [HKSample] = []
        if e.art == .lauf && e.km > 0 && darf(Self.strecke) { proben.append(HKQuantitySample(type: Self.strecke, quantity: HKQuantity(unit: .meterUnit(with: .kilo), doubleValue: e.km), start: e.von, end: e.bis, metadata: e.marke("-d"))) }
        if e.kcal > 0 && darf(Self.energie) { proben.append(HKQuantitySample(type: Self.energie, quantity: HKQuantity(unit: .kilocalorie(), doubleValue: e.kcal), start: e.von, end: e.bis, metadata: e.marke("-k"))) }
        let b = HKWorkoutBuilder(healthStore: store, configuration: c, device: .local())
        try await b.beginCollection(at: e.von)
        do {
            if !proben.isEmpty { try await b.addSamples(proben) }
            try await b.addMetadata(e.marke().merging([HKMetadataKeyWorkoutBrandName: e.name]) { $1 })
            try await b.endCollection(at: e.bis)
            _ = try await b.finishWorkout()
        } catch {
            b.discardWorkout()
            throw error
        }
        return 1 + proben.count
    }

    // MARK: Namen

    /// Namen wie im Export der Health-App, denn danach entscheidet der Coach
    static func sport(_ t: HKWorkoutActivityType) -> String { namen[t] ?? "Other" }

    private static let namen: [HKWorkoutActivityType: String] = [
        .running: "Running", .walking: "Walking", .hiking: "Hiking", .cycling: "Cycling", .handCycling: "Cycling", .swimming: "Swimming", .soccer: "Soccer", .basketball: "Basketball", .handball: "Handball", .volleyball: "Volleyball", .hockey: "Hockey",
        .americanFootball: "AmericanFootball", .rugby: "Rugby", .tennis: "Tennis", .badminton: "Badminton", .tableTennis: "TableTennis", .trackAndField: "TrackAndField", .climbing: "Climbing", .rowing: "Rowing", .martialArts: "MartialArts",
        .boxing: "Boxing", .kickboxing: "Kickboxing", .wrestling: "Wrestling", .gymnastics: "Gymnastics", .cardioDance: "CardioDance", .socialDance: "Dance", .yoga: "Yoga", .pilates: "Pilates", .elliptical: "Elliptical",
        .stairClimbing: "StairClimbing", .stairs: "Stairs", .stepTraining: "Stairs", .jumpRope: "JumpRope", .downhillSkiing: "DownhillSkiing", .snowboarding: "Snowboarding", .crossCountrySkiing: "CrossCountrySkiing", .skatingSports: "SkatingSports",
        .traditionalStrengthTraining: "TraditionalStrengthTraining", .functionalStrengthTraining: "FunctionalStrengthTraining", .coreTraining: "CoreTraining", .highIntensityIntervalTraining: "HighIntensityIntervalTraining",
        .crossTraining: "CrossTraining", .mixedCardio: "MixedCardio", .cooldown: "Cooldown", .flexibility: "Flexibility", .mindAndBody: "MindAndBody"
    ]
}

extension SchlafRechner.Stueck {
    init?(_ s: HKCategorySample) {
        let art: SchlafRechner.Art
        switch HKCategoryValueSleepAnalysis(rawValue: s.value) {
        case .inBed: art = .bett
        case .awake: art = .wach
        case .asleepCore: art = .leicht
        case .asleepDeep: art = .tief
        case .asleepREM: art = .rem
        case .asleepUnspecified: art = .schlaeft
        default: return nil
        }
        self.init(app: s.sourceRevision.source.bundleIdentifier, von: s.startDate, bis: s.endDate, art: art)
    }
}
