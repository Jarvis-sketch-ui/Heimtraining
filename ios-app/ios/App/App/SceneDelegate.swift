import Capacitor
import UIKit

/// Das Fenster der App. Links und Wünsche vom Startbildschirm kommen hier an.
final class SceneDelegate: UIResponder, UIWindowSceneDelegate {
    var window: UIWindow?

    func scene(_ scene: UIScene, willConnectTo session: UISceneSession, options: UIScene.ConnectionOptions) {
        guard let scene = scene as? UIWindowScene else { return }
        if let kurz = options.shortcutItem { StartPlugin.melde(kurz.type) } // vor der Seite, dann findet sie den Wunsch beim Start
        if let link = options.urlContexts.first { Self.widget(link.url) }
        let fenster = UIWindow(windowScene: scene)
        fenster.rootViewController = HauptAnsicht()
        window = fenster
        fenster.makeKeyAndVisible()
        SceneDelegateProxy.shared.scene(scene, willConnectTo: session, options: options)
    }

    func windowScene(_ windowScene: UIWindowScene, performActionFor shortcutItem: UIApplicationShortcutItem, completionHandler: @escaping (Bool) -> Void) {
        StartPlugin.melde(shortcutItem.type)
        completionHandler(true)
    }

    func scene(_ scene: UIScene, openURLContexts URLContexts: Set<UIOpenURLContext>) {
        if let link = URLContexts.first, Self.widget(link.url) { return }
        SceneDelegateProxy.shared.scene(scene, openURLContexts: URLContexts)
    }

    /// Tipp auf ein Widget: mantaro-widget://training, essen oder heute
    @discardableResult private static func widget(_ url: URL) -> Bool {
        guard url.scheme == "mantaro-widget" else { return false }
        if let w = url.host, w != "heute" { StartPlugin.melde(w) }
        return true
    }

    func scene(_ scene: UIScene, continue userActivity: NSUserActivity) { SceneDelegateProxy.shared.scene(scene, continue: userActivity) }
}
