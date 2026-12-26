import Foundation

/// Was die App über ihre Abos wissen muss, ohne StoreKit
public enum AboRechner {
    /// Apple braucht für jede Laufzeit ein eigenes Produkt. Diese vier Kennungen müssen genau so in App Store Connect stehen.
    public static let produkte: [(produkt: String, id: String, plan: String)] = [
        ("plus_monat", "plus", "monat"), ("plus_jahr", "plus", "jahr"), ("pro_monat", "pro", "monat"), ("pro_jahr", "pro", "jahr")
    ]

    /// Zu welcher Stufe gehört ein Produkt? "plus", "pro" oder nil
    public static func stufe(_ produkt: String) -> String? { produkte.first { $0.produkt == produkt }?.id }

    public enum Einheit { case tag, woche, monat, jahr }

    /// Laufzeit in der Schreibweise der Web-App, zum Beispiel P1M oder P1Y
    public static func zeitraum(_ n: Int, _ e: Einheit) -> String {
        switch e {
        case .tag: return "P\(n)D"
        case .woche: return "P\(n * 7)D"
        case .monat: return n % 12 == 0 ? "P\(n / 12)Y" : "P\(n)M"
        case .jahr: return "P\(n)Y"
        }
    }

    /// Apple bekommt nie die echte Nutzer-Kennung, nur einen Code daraus. bytes: SHA-256 von "ht:" + Kennung.
    /// Die ersten 16 Bytes werden eine gültige UUID (Version 8, frei wählbarer Inhalt). Der Kauf-Server rechnet genauso.
    public static func konto(_ bytes: [UInt8]) -> UUID? {
        guard bytes.count >= 16 else { return nil }
        var b = Array(bytes.prefix(16))
        b[6] = b[6] & 0x0f | 0x80
        b[8] = b[8] & 0x3f | 0x80
        return UUID(uuid: (b[0], b[1], b[2], b[3], b[4], b[5], b[6], b[7], b[8], b[9], b[10], b[11], b[12], b[13], b[14], b[15]))
    }
}
