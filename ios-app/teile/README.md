# Eingebaute Teile der iPhone-App

Ein kleines Capacitor-Paket mit vier Teilen in Swift. Sie heißen, fragen und antworten wie die Kotlin-Teile der Android-App, damit die Web-App nur eine Schnittstelle kennt (`window.HTNativ`).

| Teil | Was es macht | Datei |
|---|---|---|
| Geraet | Bildschirm anlassen, vorlesen, Datei speichern, Einstellungen öffnen, Schnellstart, hell oder dunkel | `GeraetPlugin.swift`, `Sprecher.swift` |
| Lauf | Läufe aufzeichnen, auch bei gesperrtem Bildschirm | `LaufPlugin.swift`, `LaufDienst.swift` |
| Gesundheit | Apple Health lesen und schreiben | `GesundheitPlugin.swift`, `Health.swift` |
| Abo | Abos über Apple | `AboPlugin.swift`, `Laden.swift` |

Alles, was nur rechnet, liegt in `ios/Sources/MantaroKern` und kennt kein iPhone: Lauf-Motor, Datei des Laufs, Schlafnächte, Tageswerte, Laufzeiten der Abos. Dazu gehören die Tests in `ios/Tests`. Der Lauf-Motor rechnet mit denselben Punkten wie Web und Android (`laeufe/`, aus `werkstatt/lauf/vektoren.mjs`).

Übersetzt und getestet wird auf einem Mac von GitHub: `.github/workflows/ios-teile.yml`.

## Was das iPhone-Projekt dafür braucht

In `package.json` der App: `"mantaro-teile": "file:./teile"`, danach `npx cap sync ios`. `Package.swift` hier ändert sich dabei nicht.

Info.plist:

- `UIBackgroundModes`: `location` für den Lauf und `audio` für die Ansagen (Kilometer, Halbzeit, Ziel) bei gesperrtem Bildschirm. Fehlt `location`, zeichnet der Lauf nur auf, solange die App vorn ist. Fehlt `audio`, bleiben die Ansagen bei gesperrtem Bildschirm stumm.
- `NSLocationWhenInUseUsageDescription`. „Immer“ fragt die App nie an, der Text `NSLocationAlwaysAndWhenInUseUsageDescription` ist dafür nicht nötig.
- `NSLocationTemporaryUsageDescriptionDictionary` mit dem Schlüssel `Lauf`, zum Beispiel: „Für Strecke und Tempo braucht Mantaro während des Laufs deinen genauen Standort.“ Ohne ihn meldet ein iPhone mit „Genauer Standort: aus“ sofort `verboten`.
- `NSHealthShareUsageDescription`, `NSHealthUpdateUsageDescription` und das Recht `com.apple.developer.healthkit`. Fehlt ein Text, sagt der Teil `fehlt`, statt abzustürzen.

Im `AppDelegate`, damit ein Lauf weitergeht, wenn iOS die App mittendrin beendet hat:

```swift
import MantaroTeile
func application(_ application: UIApplication, didFinishLaunchingWithOptions o: [UIApplication.LaunchOptionsKey: Any]?) -> Bool {
    MantaroTeile.gestartet()
    return true
}
```

## Was in HTNativ anders ist als bei Android

- `Abo.kaeufe({ suchen: true })`: nur wenn der Nutzer auf „Käufe wiederherstellen“ getippt hat. Findet sich nichts, fragt Apple nach dem Passwort und sucht noch einmal.
- `Abo.fertig({ nr: ['…'] })`: neu. Erst wenn der Server einen Kauf eingetragen hat. `nr` steht in jedem Kauf aus `kaufen` und `kaeufe`. Android bestätigt auf dem Server, bei Apple muss es die App tun.
- Ereignis `neu` von `Abo`: Ein Kauf kam nebenbei an (Eltern haben zugestimmt, verlängert, auf einem anderen Gerät gekauft). Dann `kaeufe()` holen und prüfen lassen.
- `Gesundheit.lesen` liefert zusätzlich `seit`, wenn jemand ab iOS 27 nur die letzte Zeit freigegeben hat.

Fehler mit Namen: Lauf `verboten`, `aus`. Geraet `abbruch`. Gesundheit `fehlt`. Abo `abbruch`, `schon`, `gesperrt`, `netz`, `unecht`, `leer`, `apple`.

## Apple Health sagt nie, ob das Lesen erlaubt ist

Apple verrät das mit Absicht nicht: Hat jemand Nein gesagt, sieht es aus, als gäbe es keine Werte ([Apple](https://developer.apple.com/documentation/healthkit/authorizing-access-to-health-data)). Darum zählt `lesen` in `stand()` nur, wonach schon gefragt wurde. 0 heißt: noch nie gefragt. Beim Schreiben ist die Antwort ehrlich.

Nach dem Verbinden darf die App also nie „Erlaubt“ behaupten. Kommen keine Werte, sagt sie: „Es sind noch keine Werte da. Entweder hat Apple Health keine, oder Mantaro darf sie nicht lesen. Schau in der App Health nach: tippe auf dein Bild, dann auf Apps und auf Mantaro.“

## Abos

Apple braucht für jede Laufzeit ein eigenes Produkt. In App Store Connect stehen in **einer** Abo-Gruppe genau diese vier Kennungen: `plus_monat`, `plus_jahr`, `pro_monat`, `pro_jahr`. Pro steht in der Rangfolge über Plus. Die kostenlose Probezeit ist ein „Introductory Offer“ vom Typ „Free Trial“ in Tagen oder Wochen.

### Was der Kauf-Dienst (`server/kauf`) für Apple noch braucht

Heute fragt er nur Google. Die App schickt für Apple dasselbe Paket: `{ kaeufe: [{ ids: ['plus'], token }] }`. Bei Apple ist `token` der von Apple unterschriebene Kauf (JWS, drei Teile mit Punkten dazwischen, einige Tausend Zeichen). Google-Token enthalten höchstens einen Punkt zufällig, sicherer ist ein eigenes Feld: Die App soll `shop: 'apple'` mitschicken.

1. **Grenzen.** `TOKEN` erlaubt höchstens 1500 Zeichen und `rumpf` 20000. Für Apple: bis 12000 Zeichen je Kauf und 50000 insgesamt.
2. **Unterschrift prüfen.** Kopf und Inhalt sind base64url, der Kopf nennt `alg: ES256` und in `x5c` die Zertifikate. Die Kette muss bis zu Apples Wurzel „Apple Root CA - G3“ reichen ([Zertifikate](https://www.apple.com/certificateauthority/)). Am einfachsten mit Apples eigener Bibliothek [app-store-server-library-node](https://github.com/apple/app-store-server-library-node), `SignedDataVerifier.verifyAndDecodeTransaction`. Ob sie in einem Cloudflare Worker läuft, ist nicht geprüft.
3. **Inhalt prüfen.** `bundleId` ist unsere App, `productId` eine der vier Kennungen, `appAccountToken` passt zum angemeldeten Konto (Rechnung unten). Fehlt `appAccountToken`, zum Beispiel nach einem Gutschein-Code, gehört der Kauf dem ersten Konto, das ihn schickt, wie bei Google.
4. **Aktuellen Stand holen.** Der Kauf aus der App kann alt sein. Darum immer nachfragen: `GET https://api.storekit.apple.com/inApps/v1/subscriptions/{transactionId}` ([Apple](https://developer.apple.com/documentation/appstoreserverapi/get-all-subscription-statuses)), für Testkäufe `api.storekit-sandbox.apple.com`. Welche Adresse gilt, steht im Kauf unter `environment` (`Production` oder `Sandbox`). `Sandbox` entspricht `test: true` bei Google. Achtung: Auch Apples Prüfer kaufen in der Sandbox, dort muss der Kauf in der echten App freischalten, solange geprüft wird.
5. **Ausweis für Apple.** Ein JWT mit `ES256`, `kid`, `iss`, `aud: appstoreconnect-v1`, `bid` und höchstens 60 Minuten Laufzeit ([Apple](https://developer.apple.com/documentation/appstoreserverapi/generating-json-web-tokens-for-api-requests)). Schlüssel, Kennung und Aussteller kommen aus App Store Connect und liegen nur als Geheimnis im Dienst, nie im Repo.
6. **Zustände übersetzen.** 1 aktiv: `ACTIVE` (ist `autoRenewStatus` 0: `CANCELED`), 2 abgelaufen: `EXPIRED`, 3 Zahlung klappt nicht: `ON_HOLD`, 4 Schonfrist: `IN_GRACE_PERIOD`, 5 zurückgezogen: `EXPIRED` ([Apple](https://github.com/apple/app-store-server-library-node/blob/main/models/Status.ts)). Ende ist `expiresDate`, Beginn `originalPurchaseDate`, Probezeit ist `offerType` 1 mit `offerDiscountType` `FREE_TRIAL`.
7. **Kennung des Kaufs.** Für `kaeufe/{Prüfsumme}` die `originalTransactionId` nehmen, nicht den Token: Der ist bei jeder Verlängerung ein anderer. Bei einem Wechsel in derselben Abo-Gruppe bleibt sie gleich, `linkedPurchaseToken` gibt es nicht.
8. **Meldungen von Apple.** Eine eigene Adresse, zum Beispiel `/apple`. Apple schickt `{ signedPayload }`, unterschrieben wie oben. Wie bei Google nur als Anstoß nehmen und den Stand frisch holen. Mit 200 antworten, sonst schickt Apple die Meldung noch fünfmal ([Apple](https://developer.apple.com/documentation/appstoreservernotifications/responding-to-app-store-server-notifications)).
9. **Bestätigen** entfällt auf dem Server. Das macht die App mit `fertig`.

### So wird aus dem Konto der `appAccountToken`

Apple bekommt nie die echte Kennung: SHA-256 von `ht:` und der Kennung, davon die ersten 16 Bytes, mit den festen Stellen einer UUID (Version 8). Die Tests in `RechnerTests.swift` halten ein Beispiel fest.

```js
const appleKonto = async uid => {
  const b = new Uint8Array(await crypto.subtle.digest('SHA-256', new TextEncoder().encode('ht:' + uid))).slice(0, 16);
  b[6] = b[6] & 0x0f | 0x80; b[8] = b[8] & 0x3f | 0x80;
  return [...b].map(x => x.toString(16).padStart(2, '0')).join('').replace(/^(.{8})(.{4})(.{4})(.{4})(.{12})$/, '$1-$2-$3-$4-$5');
};
```

## Nur auf einem echten iPhone zu beweisen

- Aufzeichnen in der Hosentasche über längere Zeit, Akku, Genauigkeit, Ansagen bei gesperrtem Bildschirm und mit Musik oder Kopfhörern
- Schlaf und Puls von einer echten Uhr
- Ein Kauf mit einem Testkonto von Apple. Dafür müssen die vier Produkte in App Store Connect stehen und der Vertrag für kostenpflichtige Apps unterschrieben sein.
