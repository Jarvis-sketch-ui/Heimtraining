# Mantaro auf dein iPhone bringen

Stand: 26. Dezember 2026. Alle Angaben kommen aus den Hilfe-Seiten von Apple, Capacitor und GitHub. Die Adressen stehen unten.

Es gibt zwei Wege:

| | Mit Kabel | Mit TestFlight |
|---|---|---|
| Kosten | 0 € | 99 US-Dollar im Jahr |
| Brauchst du dein MacBook? | ja | nein |
| Wie lange läuft die App? | 7 Tage, dann neu aufspielen | 90 Tage je Version |
| Wer kann sie benutzen? | nur du | du und Leute, die du einlädst |
| Gut für | jetzt ausprobieren | kurz vor dem App Store |

**Mein Rat:** Nimm jetzt das Kabel. TestFlight kommt, wenn du die 99 Dollar bezahlst. Die brauchst du für den App Store sowieso.

Expo Go geht nicht. Es öffnet nur Apps, die mit Expo gebaut sind. Mantaro ist mit Capacitor gebaut. Das Fake-iPhone auf dem Mac brauchst du auch nicht.

## Weg 1: Mit Kabel

### Einmal vorbereiten

Rechne mit ein bis zwei Stunden. Das meiste davon ist Warten.

1. **Mac aktualisieren.** Apfel oben links, „Systemeinstellungen“, „Allgemein“, „Softwareupdate“. Du brauchst macOS 26.6 oder neuer.
2. **Platz schaffen.** Es sollten etwa 40 bis 50 GB frei sein.
3. **Xcode laden.** App Store auf dem Mac öffnen, „Xcode“ suchen, laden. Es ist kostenlos.
4. **Xcode öffnen.** Fragt es, was du dazu laden willst, nimm **iOS**. Das sind rund 9 GB.
5. **Anmelden.** In Xcode oben auf „Xcode“, „Settings“, „Apple Accounts“. Dort meldest du dich mit deinem normalen Apple Account an. Das kostet nichts.
6. **Projekt vorbereiten lassen.** Das macht Claude auf deinem Mac, siehe [Claude macht das meiste](#claude-macht-das-meiste-auf-deinem-mac).

### App aufs iPhone spielen

1. iPhone mit dem Kabel an den Mac stecken und entsperren.
2. Auf dem iPhone auf „Vertrauen“ tippen.
3. In Xcode das Projekt im Ordner `ios-app` öffnen.
4. Oben in der Mitte dein iPhone auswählen.
5. Auf **Play** drücken, das Dreieck oben links. Beim ersten Mal dauert es einige Minuten.
6. **Nur beim ersten Mal:** Das iPhone will den Entwicklermodus. Auf dem iPhone „Einstellungen“, „Datenschutz & Sicherheit“, ganz unten „Entwicklermodus“ einschalten. Es startet neu. Danach „Einschalten“ tippen und den Code eingeben. Dann noch einmal Play drücken.
7. **Nur beim ersten Mal:** Das iPhone kennt den Entwickler nicht. Der bist du. „Einstellungen“, „Allgemein“, „VPN & Geräteverwaltung“, deinen Namen antippen, „Vertrauen“. Dafür brauchst du Internet.
8. Mantaro öffnen.

**Fertig, wenn** das Mantaro-Symbol auf deinem Startbildschirm liegt und die App aufgeht.

### Nach 7 Tagen

Die App geht dann nicht mehr auf. Kabel dran, in Xcode wieder Play drücken, fertig. Lösch die App vorher **nicht**, sonst sind Einträge ohne Konto weg. Mit Konto liegen sie im Internet und kommen wieder.

### Wenn etwas hakt

| Das siehst du | Das hilft |
|---|---|
| Dein iPhone steht nicht in der Liste | iPhone entsperren, Kabel neu stecken, auf „Vertrauen“ tippen. Das Kabel muss Daten können, manche laden nur |
| „Entwicklermodus“ fehlt auf dem iPhone | Er erscheint erst, wenn das iPhone einmal mit Xcode verbunden war |
| Neben dem Gerät steht „Get“ | Darauf klicken. Dann lädt Xcode den Teil für iOS nach |
| „Signing“ oder „Team“ in Rot | Links auf das Projekt klicken, „Signing & Capabilities“, bei „Team“ deinen Namen mit „Personal Team“ wählen |
| „Bundle Identifier is not available“ | Schreib Claude. Die Kennung muss geändert werden |
| „Kein vertrauenswürdiger Entwickler“ | Schritt 7 machen |
| Der Mac wird langsam | Alles andere schließen, vor allem den Browser. 8 GB Arbeitsspeicher sind für Xcode knapp |

Sonst: Bildschirmfoto machen und in den Chat schicken.

### Claude macht das meiste auf deinem Mac

Du brauchst dafür die Claude-App auf dem Mac mit Claude Code, geöffnet im Ordner des Projekts. Kopier diesen Text hinein:

```
Lies docs/IPHONE.md, den Abschnitt "Für Claude auf dem Mac". Bereite die iPhone-App vor und spiel sie auf mein iPhone. Es ist mit dem Kabel verbunden. Sag mir jedes Mal genau, wenn ich etwas antippen muss. Bezahle nichts und veröffentliche nichts.
```

**Das kannst nur du:** dich bei Apple anmelden, dein Passwort eingeben, auf dem iPhone auf „Vertrauen“ tippen und den Entwicklermodus einschalten.

## Weg 2: Ohne Mac mit TestFlight

TestFlight ist eine kostenlose App von Apple. Damit lädst du Mantaro aufs iPhone, bevor es im App Store ist. Gebaut wird auf einem Mac von GitHub, den Claude startet. Dein MacBook bleibt aus.

**Einmal einrichten**

1. **Mitglied werden.** App „Apple Developer“ aus dem App Store laden, anmelden, „Account“, „Enroll Now“. Du brauchst deinen Ausweis und eine Zahlungsart in deinem Apple Account, die dir gehört. Guthaben und Geschenkkarten gehen nicht. Kosten: 99 US-Dollar im Jahr, den Preis in Euro siehst du vor dem Bezahlen. **Bist du unter 18, macht das ein Elternteil**, mit eigenem Apple Account, eigenem Ausweis und eigener Karte.
2. **Vertrag bestätigen.** Auf `appstoreconnect.apple.com` anmelden, „Business“ öffnen und zustimmen.
3. **App anlegen.** „Apps“, Plus, „New App“. Alle Antworten stehen in [APPSTORE.md](APPSTORE.md).
4. **Schlüssel machen.** „Users and Access“, „Integrations“, „App Store Connect API“, „Request Access“. Danach „Team Keys“, „Generate API Key“, Name `GitHub`, Zugriff **Admin**. Die Datei lässt sich nur **einmal** laden. Heb sie gut auf.
5. **Schlüssel bei GitHub eintragen.** Auf der Seite des Projekts „Settings“, „Secrets and variables“, „Actions“, „New repository secret“. Drei Stück: `ASC_KEY` (der ganze Inhalt der Datei), `ASC_KEY_ID` und `ASC_ISSUER_ID` (stehen neben dem Schlüssel).

**Schick den Schlüssel nie in den Chat und leg ihn nie ins Projekt.** Das Projekt ist öffentlich. Wer den Schlüssel hat, kann in deinem Namen Apps hochladen. Ist er doch einmal irgendwo gelandet: in App Store Connect sofort auf „Revoke“.

**Danach bei jeder Version**

1. Claude baut die App bei GitHub und lädt sie zu Apple hoch.
2. Nach einer Weile meldet sich TestFlight auf deinem iPhone.
3. In TestFlight auf „Installieren“ tippen. Kein Kabel, kein Entwicklermodus.

**Freunde testen lassen:** Bis zu 100 Leute kannst du als Mitarbeiter in App Store Connect einladen, die bekommen jede Version sofort. Mit einem Link gehen bis zu 10.000 Leute, dafür schaut Apple die erste Version vorher an.

## Was geht mit welchem Konto?

| Funktion | Kostenlos (Kabel) | 99 Dollar im Jahr |
|---|---|---|
| App auf dem eigenen iPhone | ja, 7 Tage | ja, länger |
| Geräte | 3 | 100 iPhones im Jahr |
| Eigene Apps auf einem iPhone | 3 | keine solche Grenze |
| Apple Health lesen und schreiben | **ja** | ja |
| Lauf aufzeichnen bei ausgeschaltetem Bildschirm | **ja** | ja |
| Erinnerungen, die die App selbst stellt | ja | ja |
| Widget | ja | ja |
| Bezahlen mit Apple | **nein** | ja |
| Nachrichten vom Server (Push) | **nein** | ja |
| Mit Apple anmelden | **nein** | ja |
| TestFlight und App Store | **nein** | ja |

Du kannst also fast alles testen, ohne etwas zu bezahlen.

**Was die 99 Dollar bedeuten**

- Sie kosten jedes Jahr. Zahlst du nicht weiter, kann niemand mehr die App laden. Zahlst du später doch, ist sie wieder da.
- Das Geld gibt es nicht zurück.
- Im App Store steht als Anbieter **dein echter Name**, oder der von deinem Elternteil. Ein Fantasie-Name geht mit einem privaten Konto nicht.
- Verkaufst du Abos, stehen auch Adresse, Telefon und E-Mail öffentlich im Store. Mehr dazu in [APPSTORE.md](APPSTORE.md).

## Für Claude auf dem Mac

Ziel: App auf das angeschlossene iPhone, ohne Simulator, ohne Bezahlen. Der Nutzer programmiert nicht. Ein Schritt nach dem anderen, jeweils sagen, was er antippen muss.

**Prüfen**

```
sw_vers -productVersion          # 26.6 oder neuer
uname -m                         # arm64
df -h /                          # 40 bis 50 GB frei
xcodebuild -version              # Xcode 27 oder neuer
node --version                   # 24 oder neuer
```

Fehlt Node: das fertige Paket von `https://nodejs.org` nehmen. Zeigt `xcode-select -p` auf die CommandLineTools: `sudo xcode-select -s /Applications/Xcode.app` (das Passwort tippt der Nutzer selbst).

**Vorbereiten**

```
xcodebuild -runFirstLaunch
xcodebuild -downloadPlatform iOS   # rund 9 GB, auch für ein echtes iPhone nötig
cd ios-app && npm ci
npm run sync                       # baut www und ruft cap sync auf, siehe package.json
npx cap open ios
```

`npm ci` muss vor dem ersten Öffnen in Xcode laufen. Das Projekt holt Capacitor aus `node_modules`, sonst findet Xcode die Pakete nicht.

**Kennung für den Kabel-Weg ändern.** Nimm für das kostenlose Konto eine **andere** Kennung als die echte, zum Beispiel `app.mantaro.test`. Eine Kennung gehört dem Team, das sie zuerst benutzt. Entwickler berichten, dass eine Kennung aus einem kostenlosen „Personal Team“ danach im bezahlten Konto gesperrt war. Apple sagt nur, dass solche Kennungen nach 7 Tagen ablaufen. Darum die echte Kennung erst mit dem bezahlten Konto benutzen. Diese Änderung nicht einchecken.

**Signieren.** Automatisch, Team ist das „Personal Team“ des Nutzers. Im Projekt dürfen keine Rechte stehen, die das kostenlose Konto nicht hat (In-App-Kauf, Push, Mit Apple anmelden, iCloud, Associated Domains). HealthKit, Hintergrund-Modi und App-Gruppen gehen.

**Aufspielen** geht mit Play in Xcode oder in der Kommandozeile:

```
xcrun devicectl list devices
xcodebuild -project ios/App/App.xcodeproj -scheme App -configuration Debug \
  -destination 'id=KENNUNG' -allowProvisioningUpdates -derivedDataPath build
xcrun devicectl device install app --device KENNUNG build/Build/Products/Debug-iphoneos/App.app
```

Zeig dem Nutzer lieber Play in Xcode, dann kann er es nach 7 Tagen selbst.

**Verboten ohne sein Ja:** Mitglied werden, bezahlen, hochladen, seine Anmeldedaten irgendwo speichern. Team-Kennung, Name und E-Mail nie einchecken, das Projekt ist öffentlich.

**Ungeprüft:** Diese Befehle wurden hier unter Linux geschrieben und nicht auf einem Mac ausgeführt. Der Ordner `ios-app` entsteht gerade in einem anderen Zweig. Vor dem ersten Mal die Namen von Projekt und Schema prüfen.

## Für Claude: bauen und hochladen auf GitHubs Mac

- `runs-on: xcode-27`. Das Etikett `macos-26` hat höchstens Xcode 26.6, Capacitor 9 braucht aber Xcode 27. **`.github/workflows/ios.yml` steht noch auf `macos-26` und muss geändert werden.**
- Auf `xcode-27` liegen Xcode 27.0 bis 27.3. Vorgabe ist 27.1, für eine andere Version `DEVELOPER_DIR` setzen.
- Der Mac kostet bei öffentlichen Projekten nichts. Er hat 7 GB Arbeitsspeicher und 14 GB Platz.
- Ohne Konto bauen (nur prüfen, ob es übersetzt): `CODE_SIGNING_ALLOWED=NO`.
- Hochladen: `xcodebuild archive` und dann `xcodebuild -exportArchive`, beide mit `-allowProvisioningUpdates -authenticationKeyPath … -authenticationKeyID … -authenticationKeyIssuerID …`. In den Export-Optionen `method` = `app-store-connect` und `destination` = `upload`. Apple legt Zertifikat und Profil in der Cloud an, ein eigenes Zertifikat ist nicht nötig.
- Der Schlüssel muss ein **Team**-Schlüssel mit der Rolle **Admin** sein. Schlüssel für einzelne Personen dürfen keine Profile anlegen.
- Schlüssel nur im Schritt zum Hochladen aus dem Secret in eine Datei unter `$RUNNER_TEMP` schreiben und danach löschen. Den Ablauf nur von Hand starten lassen (`workflow_dispatch`), nie bei fremden Pull Requests.
- Jede Version braucht eine neue Build-Nummer, zum Beispiel `github.run_number`.

**Ungeprüft:** Das Hochladen ganz ohne eigenen Mac steht so bei Apple beschrieben, wurde für Mantaro aber noch nie ausgeführt. Es geht erst mit dem bezahlten Konto. Die beiden Werte für die Export-Optionen vor dem ersten Lauf mit `xcodebuild -help` nachsehen.

## Hintergrund mit Quellen

Alle gelesen am 26. Dezember 2026, meist in der englischen Fassung. Knöpfe können auf Deutsch etwas anders heißen.

**Läuft Xcode auf dem MacBook Neo?** Ja, nach den Angaben von Apple.

- Xcode 27 bis 27.3 braucht macOS Tahoe 26.6 oder neuer: [Xcode, Voraussetzungen](https://developer.apple.com/xcode/system-requirements/), [Xcode im Mac App Store](https://apps.apple.com/us/app/xcode/id497799835?mt=12)
- „Xcode 27 will only install and run on Apple silicon Macs“: [Neues in Xcode 27](https://developer.apple.com/documentation/xcode-release-notes/xcode-27-release-notes)
- Das Neo hat den Chip A18 Pro, 8 GB Arbeitsspeicher und 256 oder 512 GB Platz: [Technische Daten](https://support.apple.com/en-us/126322)
- Es steht auch auf der Liste für macOS 27: [Passende Macs](https://support.apple.com/en-us/127255)
- Im Mac App Store steht „M1 oder neuer“, das Neo wird dort nicht genannt. Ein Testbericht sagt, dass Xcode darauf läuft: [Digital Trends](https://digitaltrends.com/computing/the-macbook-neo-is-a-fine-machine-for-building-apps-and-i-am-utterly-surprised/). In Apples Forum schreibt jemand, es gehe, mache aber keinen Spaß: [Apple Community](https://discussions.apple.com/thread/256256251)

**Wie viel Platz?**

- Xcode 27.3 selbst: Der App Store nennt 3,2 GB zum Laden. Ausgepackt ist es deutlich größer.
- Der Teil für iOS 27.3: 8,99 GB, aus [Apples eigener Liste](https://devimages-cdn.apple.com/downloads/xcode/simulators/index2.dvtdownloadableindex)
- Wie viel am Ende belegt ist, sagt Apple nirgends. 40 bis 50 GB frei ist eine **Schätzung**, keine Angabe von Apple.

**Braucht man den Teil für iOS auch ohne Fake-iPhone?** Ja. „If you don't have platform support installed for your target, you can't build and run your app on a device.“ [App auf einem Gerät starten](https://developer.apple.com/documentation/xcode/running-your-app-on-simulated-or-physical-devices). Laden: [Zusätzliche Teile](https://developer.apple.com/documentation/xcode/downloading-and-installing-additional-xcode-components). Gestartet wird das Fake-iPhone dabei nie.

**Entwicklermodus:** Er erscheint erst, wenn das iPhone mit Xcode gekoppelt wurde. Für TestFlight und App Store braucht man ihn nicht. [Entwicklermodus](https://developer.apple.com/documentation/xcode/enabling-developer-mode-on-a-device), [Geräte koppeln](https://developer.apple.com/documentation/xcode/managing-your-simulated-and-physical-devices-in-device-hub)

**Dem Entwickler vertrauen:** [Anleitung von Apple](https://support.apple.com/en-us/118254). Sie ist für Firmen-Apps geschrieben, der Weg ist derselbe.

**Kostenloses Konto:**

- 10 Kennungen, 3 Geräte, 3 Apps je Gerät, alles 7 Tage gültig: [Übersicht zum Konto](https://developer.apple.com/help/account/basics/about-your-developer-account)
- Welche Funktion mit welchem Konto geht: [Tabelle](https://developer.apple.com/help/account/reference/supported-capabilities-ios/)
- Ab 13 Jahren: „You also certify that you are at least thirteen years of age“, [Apple Developer Agreement](https://developer.apple.com/support/downloads/terms/apple-developer-agreement/Apple-Developer-Agreement-20250318-English.pdf). Vorab-Versionen (Beta) sind erst ab 18.
- Kennung aus einem kostenlosen Konto später gesperrt: nur Berichte von Entwicklern, [Forum 1](https://developer.apple.com/forums/thread/107350), [Forum 2](https://developer.apple.com/forums/thread/80294). Die Seiten waren hier nur als Suchtreffer lesbar.

**Bezahltes Konto:**

- 99 US-Dollar im Jahr, volljährig, echter Name als Anbieter, kein Postfach als Adresse: [Mitglied werden](https://developer.apple.com/programs/enroll/)
- Anmelden mit der App, Ausweis, keine Zahlung mit Guthaben, kein Geld zurück: [Anmelden in der App](https://developer.apple.com/help/account/membership/enrolling-in-the-app/), [Prüfung der Person](https://developer.apple.com/help/account/membership/identity-verification/)
- „at least 18 years of age in many countries or regions“: [Vertrag](https://developer.apple.com/support/terms/apple-developer-program-license-agreement/)

**Geräte und Verlängern:** 100 Geräte je Art und Jahr: [Geräte](https://developer.apple.com/help/account/devices/devices-overview/). Nach dem Ablauf sind die Apps erst nach dem Verlängern wieder zu laden: [Verlängern](https://developer.apple.com/help/account/membership/renewal/)

**TestFlight:** 100 interne Tester, 10.000 mit Einladung, 90 Tage je Version, erste Version für fremde Tester wird geprüft: [TestFlight](https://developer.apple.com/help/app-store-connect/test-a-beta-version/testflight-overview/)

**Ohne eigenen Mac hochladen:**

- Mit Schlüssel statt Anmeldung, Zertifikat in der Cloud: [Video von Apple, WWDC21](https://developer.apple.com/videos/play/wwdc2021/10204/), [Zertifikate in der Cloud](https://developer.apple.com/help/account/certificates/cloud-managed-certificates/)
- Schlüssel anlegen: [App Store Connect API](https://developer.apple.com/help/app-store-connect/get-started/app-store-connect-api), [Regeln für Schlüssel](https://developer.apple.com/documentation/appstoreconnectapi/creating-api-keys-for-app-store-connect-api)
- Neue Apps müssen mit Xcode 26 oder neuer gebaut sein: [Anstehende Pflichten](https://developer.apple.com/support/upcoming-requirements/)
- GitHubs Mac mit Xcode 27: [Ankündigung](https://github.blog/changelog/2026-10-15-xcode-27-runner-image-generally-available/), [was darauf ist](https://github.com/actions/runner-images/blob/main/images/macos/xcode-27-arm64-Readme.md), [kostenlos bei öffentlichen Projekten](https://docs.github.com/en/actions/reference/runners/github-hosted-runners)

**Capacitor 9:** Xcode 27, iOS 16, Node 24, vor dem Öffnen `npm install` und `npx cap sync ios`: [Umstieg auf 9](https://capacitorjs.com/docs/updating/9-0), [Einrichten](https://capacitorjs.com/docs/getting-started/environment-setup), [iOS](https://capacitorjs.com/docs/ios)

## Mit Apple und Google anmelden einschalten (erst mit bezahltem Konto)

Alles ist gebaut und unsichtbar, bis diese Schritte erledigt sind:

1. Bei Apple (developer.apple.com, Identifiers) für `app.mantaro` „Sign in with Apple“ ankreuzen und einen Schlüssel dafür anlegen.
2. In Firebase unter Authentication „Apple“ einschalten und den Schlüssel dort eintragen. Den Schlüssel nie in den Chat oder ins Projekt.
3. Für Google in Firebase eine iOS-App mit der Kennung `app.mantaro` anlegen und „Google“ einschalten. Dort steht die iOS-Client-ID.
4. In `index.html` `APPLE_ID = 'app.mantaro'` und `GOOGLE_IOS` setzen, `bauen.py`, dann auf einem echten iPhone anmelden, verbinden, trennen und löschen.

Google allein geht schon vorher in der Test-App per Kabel: nur Schritt 3 und `GOOGLE_IOS`, die Kennung ist nicht geheim. Im App Store erscheint Google erst zusammen mit Apple (Regel 4.8). Die Testseite zeigt beide Knöpfe nur zum Ansehen.

Google zeigt beim Anmelden die E-Mail-Adresse des Betreibers. Dafür die eigene Adresse der App nehmen.
