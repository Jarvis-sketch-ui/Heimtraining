import Capacitor
import HealthKit
import MantaroTeile
import UIKit

@main
final class ProbeApp: UIResponder, UIApplicationDelegate {
    func application(_ application: UIApplication, didFinishLaunchingWithOptions o: [UIApplication.LaunchOptionsKey: Any]?) -> Bool {
        MantaroTeile.gestartet()
        return true
    }
}

/// Ab iOS 27 startet eine App nur noch mit einer Szene, das Fenster im AppDelegate reicht nicht mehr
final class ProbeSzene: UIResponder, UIWindowSceneDelegate {
    var window: UIWindow?

    func scene(_ scene: UIScene, willConnectTo session: UISceneSession, options: UIScene.ConnectionOptions) {
        guard let scene = scene as? UIWindowScene else { return }
        let fenster = UIWindow(windowScene: scene)
        window = fenster
        // In den Tests muss der Test-Laden stehen, bevor die Teile den App Store ansprechen, sonst kommen keine Abos. Der Test sagt Bescheid.
        if NSClassFromString("XCTestCase") != nil {
            fenster.rootViewController = UIViewController()
            NotificationCenter.default.addObserver(forName: Notification.Name("ProbeLos"), object: nil, queue: .main) { _ in
                MainActor.assumeIsolated { if !(fenster.rootViewController is ProbeAnsicht) { fenster.rootViewController = ProbeAnsicht() } }
            }
        } else { fenster.rootViewController = ProbeAnsicht() }
        fenster.makeKeyAndVisible()
    }
}

final class ProbeAnsicht: CAPBridgeViewController {
    override func capacitorDidLoad() { bridge?.registerPluginInstance(MusterPlugin()) }
}

/// Legt Beispielwerte in Apple Health ab und zählt nach, was die Teile eingetragen haben
@objc(MusterPlugin)
final class MusterPlugin: CAPPlugin, CAPBridgedPlugin {
    let identifier = "MusterPlugin"
    let jsName = "Muster"
    let pluginMethods: [CAPPluginMethod] = ["frag", "leg", "zaehl"].map { CAPPluginMethod(name: $0, returnType: CAPPluginReturnPromise) }
    private let store = HKHealthStore()
    private let schlaf = HKCategoryType(.sleepAnalysis), hrv = HKQuantityType(.heartRateVariabilitySDNN), ruhe = HKQuantityType(.restingHeartRate), schritte = HKQuantityType(.stepCount)

    @objc func frag(_ call: CAPPluginCall) {
        Task {
            do { try await store.requestAuthorization(toShare: [schlaf, hrv, ruhe, schritte], read: [HKQuantityType(.activeEnergyBurned)]); call.resolve() } catch { call.reject(error.localizedDescription) }
        }
    }

    /// Eine Nacht bis heute früh: 30 Minuten wach im Bett, 7,5 Stunden Schlaf, davon 1 Stunde tief, 1,5 Stunden REM
    @objc func leg(_ call: CAPPluginCall) {
        Task {
            do {
                let auf = Calendar.current.startOfDay(for: Date()).addingTimeInterval(60)
                func stueck(_ w: HKCategoryValueSleepAnalysis, _ von: Double, _ bis: Double) -> HKSample { HKCategorySample(type: schlaf, value: w.rawValue, start: auf.addingTimeInterval((von - 8) * 3600), end: auf.addingTimeInterval((bis - 8) * 3600)) }
                func wert(_ t: HKQuantityType, _ u: HKUnit, _ v: Double, _ stunde: Double) -> HKSample { let d = auf.addingTimeInterval(stunde * 3600); return HKQuantitySample(type: t, quantity: HKQuantity(unit: u, doubleValue: v), start: d, end: d) }
                let min = HKUnit.count().unitDivided(by: .minute())
                try await store.save([stueck(.awake, 0, 0.5), stueck(.asleepCore, 0.5, 3), stueck(.asleepDeep, 3, 4), stueck(.asleepREM, 4, 5.5), stueck(.asleepCore, 5.5, 8),
                                      wert(hrv, .secondUnit(with: .milli), 60, -4), wert(hrv, .secondUnit(with: .milli), 70, -2), wert(ruhe, min, 52, 0), wert(schritte, .count(), 1234, 0)])
                call.resolve()
            } catch { call.reject(error.localizedDescription) }
        }
    }

    @objc func zaehl(_ call: CAPPluginCall) {
        Task {
            do {
                let w = try await HKSampleQueryDescriptor(predicates: [.workout()], sortDescriptors: []).result(for: store)
                let kg = try await HKSampleQueryDescriptor(predicates: [.quantitySample(type: HKQuantityType(.bodyMass))], sortDescriptors: []).result(for: store)
                let km = w.compactMap { $0.statistics(for: HKQuantityType(.distanceWalkingRunning))?.sumQuantity()?.doubleValue(for: .meterUnit(with: .kilo)) }.max() ?? 0
                call.resolve(["w": w.count, "kg": kg.count, "km": km, "s": w.map(\.duration).max() ?? 0, "kc": w.compactMap { $0.statistics(for: HKQuantityType(.activeEnergyBurned))?.sumQuantity()?.doubleValue(for: .kilocalorie()) }.reduce(0, +)])
            } catch { call.reject(error.localizedDescription) }
        }
    }
}
