import AuthenticationServices
import Capacitor
import CryptoKit
import UIKit

/// Mit Apple und mit Google anmelden. Gibt nur den Ausweis (idToken) an die Seite, sie prüft ihn und meldet sich damit bei Firebase an.
/// Google läuft über das Anmeldefenster von iOS: In der Webansicht einer App lässt Google keine Anmeldung zu.
@objc(AnmeldePlugin)
final class AnmeldePlugin: CAPPlugin, CAPBridgedPlugin, ASAuthorizationControllerDelegate, ASAuthorizationControllerPresentationContextProviding, ASWebAuthenticationPresentationContextProviding {
    let identifier = "AnmeldePlugin"
    let jsName = "Anmelden"
    let pluginMethods: [CAPPluginMethod] = [
        CAPPluginMethod(name: "apple", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "google", returnType: CAPPluginReturnPromise)
    ]
    private var wartet: CAPPluginCall?
    private var fenster: ASWebAuthenticationSession?

    // MARK: Apple

    /// nonce ist schon die Prüfsumme, so steht sie danach auch im Ausweis
    @objc func apple(_ call: CAPPluginCall) {
        DispatchQueue.main.async { [self] in
            guard wartet == nil else { return call.reject("Die Anmeldung ist schon offen.", "abbruch") }
            wartet = call
            let frage = ASAuthorizationAppleIDProvider().createRequest()
            frage.requestedScopes = [.email]
            frage.nonce = call.getString("nonce", "")
            let c = ASAuthorizationController(authorizationRequests: [frage])
            c.delegate = self
            c.presentationContextProvider = self
            c.performRequests()
        }
    }

    func authorizationController(controller: ASAuthorizationController, didCompleteWithAuthorization a: ASAuthorization) {
        guard let call = wartet else { return }
        wartet = nil
        guard let k = a.credential as? ASAuthorizationAppleIDCredential, let t = k.identityToken, let tok = String(data: t, encoding: .utf8) else { return call.reject("Apple hat nicht geantwortet. Versuch es noch einmal.", "leer") }
        call.resolve(["tok": tok, "kode": k.authorizationCode.flatMap { String(data: $0, encoding: .utf8) } ?? ""])
    }

    func authorizationController(controller: ASAuthorizationController, didCompleteWithError fehler: Error) {
        guard let call = wartet else { return }
        wartet = nil
        if (fehler as? ASAuthorizationError)?.code == .canceled { call.reject("Abgebrochen.", "abbruch") } else { call.reject("Die Anmeldung mit Apple hat nicht geklappt. Bist du in den Einstellungen deines iPhones angemeldet?", "fehler", fehler) }
    }

    func presentationAnchor(for controller: ASAuthorizationController) -> ASPresentationAnchor { bridge?.webView?.window ?? ASPresentationAnchor() }
    func presentationAnchor(for session: ASWebAuthenticationSession) -> ASPresentationAnchor { bridge?.webView?.window ?? ASPresentationAnchor() }

    // MARK: Google

    private static func zufall() -> String { Data((0..<32).map { _ in UInt8.random(in: .min ... .max) }).fuerAdresse }

    /// id ist die iOS-Client-ID. Ablauf: Anmeldefenster, Code, dann mit dem Geheimnis (PKCE) gegen den Ausweis tauschen
    @objc func google(_ call: CAPPluginCall) {
        let id = call.getString("id", ""), ende = ".apps.googleusercontent.com"
        guard id.hasSuffix(ende) else { return call.reject("Die Anmeldung mit Google ist noch nicht eingerichtet.", "fehlt") }
        let schema = "com.googleusercontent.apps." + id.dropLast(ende.count), ziel = schema + ":/anmelden", geheim = Self.zufall(), stand = Self.zufall()
        var u = URLComponents(string: "https://accounts.google.com/o/oauth2/v2/auth")!
        u.queryItems = ["client_id": id, "redirect_uri": ziel, "response_type": "code", "scope": "openid email", "nonce": call.getString("nonce", ""), "state": stand, "prompt": "select_account",
                        "code_challenge_method": "S256", "code_challenge": Data(SHA256.hash(data: Data(geheim.utf8))).fuerAdresse].map { URLQueryItem(name: $0.key, value: $0.value) }
        guard let start = u.url else { return call.reject("Google lässt sich gerade nicht öffnen.", "fehler") }
        DispatchQueue.main.async { [self] in
            let f = ASWebAuthenticationSession(url: start, callbackURLScheme: schema) { [weak self] zurueck, fehler in
                self?.fenster = nil
                if (fehler as? ASWebAuthenticationSessionError)?.code == .canceledLogin { return call.reject("Abgebrochen.", "abbruch") }
                let q = zurueck.flatMap { URLComponents(url: $0, resolvingAgainstBaseURL: false)?.queryItems } ?? []
                func wert(_ n: String) -> String? { q.first { $0.name == n }?.value }
                if wert("error") == "access_denied" { return call.reject("Abgebrochen.", "abbruch") }
                guard wert("state") == stand, let code = wert("code") else { return call.reject("Google hat nicht geantwortet. Versuch es noch einmal.", "fehler", fehler) }
                Self.tausche(code, id: id, ziel: ziel, geheim: geheim, call)
            }
            f.presentationContextProvider = self
            fenster = f
            if !f.start() { fenster = nil; call.reject("Google lässt sich gerade nicht öffnen.", "fehler") }
        }
    }

    private static func tausche(_ code: String, id: String, ziel: String, geheim: String, _ call: CAPPluginCall) {
        var r = URLRequest(url: URL(string: "https://oauth2.googleapis.com/token")!, timeoutInterval: 20), k = URLComponents()
        r.httpMethod = "POST"
        r.setValue("application/x-www-form-urlencoded", forHTTPHeaderField: "Content-Type")
        k.queryItems = ["code": code, "client_id": id, "redirect_uri": ziel, "grant_type": "authorization_code", "code_verifier": geheim].map { URLQueryItem(name: $0.key, value: $0.value) }
        r.httpBody = k.percentEncodedQuery?.replacingOccurrences(of: "+", with: "%2B").data(using: .utf8)
        URLSession.shared.dataTask(with: r) { daten, _, fehler in
            guard let daten, let o = try? JSONSerialization.jsonObject(with: daten) as? [String: Any], let tok = o["id_token"] as? String else { return call.reject("Google hat nicht geantwortet. Prüf dein Internet und versuch es noch einmal.", "fehler", fehler) }
            call.resolve(["tok": tok])
        }.resume()
    }
}

private extension Data {
    /// Base64, wie es in Adressen erlaubt ist
    var fuerAdresse: String { base64EncodedString().replacingOccurrences(of: "+", with: "-").replacingOccurrences(of: "/", with: "_").replacingOccurrences(of: "=", with: "") }
}
