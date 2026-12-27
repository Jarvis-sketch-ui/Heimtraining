import Capacitor
import MantaroTeile
import UIKit

@main
final class AppDelegate: UIResponder, UIApplicationDelegate {
    func application(_ application: UIApplication, didFinishLaunchingWithOptions launchOptions: [UIApplication.LaunchOptionsKey: Any]?) -> Bool {
        MantaroTeile.gestartet() // Hat iOS die App mitten im Lauf beendet und im Hintergrund neu gestartet, zeichnet sie weiter auf
        return true
    }

    // Capacitor-Plugins dürfen das Drehen sperren, sonst gelten die Angaben aus der Info.plist
    func application(_ application: UIApplication, supportedInterfaceOrientationsFor window: UIWindow?) -> UIInterfaceOrientationMask {
        ApplicationDelegateProxy.shared.application(application, supportedInterfaceOrientationsFor: window)
    }
}
