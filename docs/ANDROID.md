# Android-App

Ordner `android-app/`, gebaut mit Capacitor 9. Kennung `io.github.jarvissketchui.heimtraining` (nach dem ersten Hochladen nicht mehr änderbar, also vorher über den Namen entscheiden). Android 8 bis 17 (minSdk 26, Ziel 37).

## Aufbau

`bauen.py` macht aus der Website die Dateien in `www/`. `nativ/src.js` verbindet sie mit Android und legt `window.HTNativ` an. Der Teil in `index.html` steht unter „v32: Android-App“.

| Kotlin-Datei | Aufgabe |
|---|---|
| `LaufService`, `LaufMotor`, `LaufPlugin` | zeichnet Läufe mit ausgeschaltetem Bildschirm auf, spricht Ansagen, sichert jeden Punkt in eine Datei |
| `GesundheitPlugin`, `SchlafRechner` | Health Connect lesen und schreiben |
| `GeraetPlugin` | Bildschirm anlassen, sprechen, Datei speichern, Einstellungen, Widget, Schnellstart |
| `HeuteWidget` | Widget auf dem Startbildschirm |
| `AboPlugin` | Google-Play-Abos `plus` und `pro`, noch ausgeschaltet |
| `GooglePlugin` | Anmelden mit Google über den Android Credential Manager, gibt nur den Ausweis (idToken) an den Web-Teil |
| `MainActivity` | Start der App ohne Titelleiste. Stürzt der eingebaute Browser ab, lädt sie die Seite neu, höchstens dreimal in 10 Minuten |
| `DatenschutzActivity` | Datenschutz für Health Connect. Lädt die öffentliche Seite mit dem Impressum, ohne Netz die Fassung aus dem Paket |

## Bauen

`bash werkstatt/einrichten.sh android`, dann `ANDROID_HOME=... python3 android-app/bauen.py test apk`. Ergebnis: `android-app/android/app/build/outputs/apk/debug/`. Ist Maven Central gesperrt, `spiegel.gradle` nach `~/.gradle/init.d/` kopieren. In der Cloud-Umgebung von Claude Code muss `dl.google.com` erlaubt sein, am einfachsten Netzwerkzugriff „Full“.

## Geprüft und nicht geprüft

- Geprüft: Bauen, 25 Tests (Lauf-Motor rechnet wie die Website, Schlaf, Konto-Code, Fehler beim Anmelden mit Google, Health Connect, unterbrochene Läufe, Schnellstart, Mitteilungen; `AppTest` läuft mit nachgebautem Android, Robolectric), Bedienung mit nachgebautem Android (`werkstatt/tests/nativ/`, `werkstatt/tests/neu33/android.py`).
- Emulator ohne Beschleunigung: Android 16 startete (`ANDROID_I_WANT_MY_TCG=yes`, danach als root `setprop ro.hw_timeout_multiplier 60; stop; start`), das Startbild der App erschien, dann stürzte der eingebaute Browser ab. Die Android-eigene HTML-Anzeige stürzte dort genauso ab, es lag also wohl am Emulator. Mit Android 14 stürzte sie nicht ab, die App wurde dort aber nicht mehr probiert.
- Release-Paket (`bauen.py echt aab`, ohne Schlüssel): baut, 19 MB, alle Plugin-Klassen und ihre Funktionen sind nach dem Verkleinern noch da, die Google-Prüfung `lintVital` ist ohne Fehler. Gestartet wurde es noch nie.
- **Nicht geprüft:** die App auf einem echten Handy, Health Connect mit echten Daten, GPS im Hintergrund, Mitteilungen, Widget, Käufe.

## Noch offen

- [x] KI-Coach in Android: ausgeblendet, bis er in der Admin-App unter „Preise“ eingeschaltet wird
- [ ] Auf einem echten Handy testen
- [ ] Release-Paket unterschreiben. Den Schlüssel erst nach Rücksprache erzeugen und außerhalb des Repos sicher aufbewahren. Umgebungswerte: `HT_KEYSTORE`, `HT_KEYSTORE_PASS`, `HT_KEY_ALIAS`, `HT_KEY_PASS`
- [ ] Bei jedem Hochladen `HT_CODE` in `android/gradle.properties` erhöhen
- [x] KI-Dienst erlaubt die Android-App (`https://localhost`). Er muss einmal neu zu Cloudflare hochgeladen werden
- [ ] Käufe: Der Kauf-Dienst ist fertig geschrieben (`server/kauf`), aber noch nicht eingerichtet und nicht mit dem echten Google getestet. Er prüft das Kauf-Token bei Google und trägt das Abo in `subs` ein. Die App ruft `config/app.droid.pruef` auf, `config/app.droid.kauf = true` schaltet Bezahlen ein. Der Schalter ist in der Admin-App unter „Preise“. Beim Start meldet die App (`abonNach`) Käufe nach, die noch nicht im Konto stehen. Solange `kauf` aus ist, sind alle Funktionen frei. Schritte: [server/kauf/README.md](../server/kauf/README.md).

- [ ] Anmelden mit Google: Der Code ist fertig, auf einem echten Handy lief er noch nie. Er braucht die Web-Client-ID in `GOOGLE_ID` (index.html) und in Firebase je eine Android-App mit Paketnamen und SHA-1: `io.github.jarvissketchui.heimtraining` (SHA-1 aus der Play Console, „App-Signatur“) und zum Testen `io.github.jarvissketchui.heimtraining.test` (SHA-1 des Test-Schlüssels vom Rechner, auf dem gebaut wurde). Fehlt das, sagt die App „noch nicht eingerichtet“. Die Datei `google-services.json` wird nicht gebraucht. `googleid` bleibt bei 1.2.0, denn 1.2.1 verlangt Kotlin 2.4.

## Play Store

**Alle Antworten, Texte und möglichen Ablehnungsgründe stehen fertig in [PLAYSTORE.md](PLAYSTORE.md).** Kurz das Wichtigste:

- Das Entwicklerkonto gibt es erst ab 18 und es kostet einmalig 25 US-Dollar ([Quelle](https://support.google.com/googleplay/android-developer/answer/6112435)). Google prüft dabei die Identität.
- Neue private Konten brauchen vor der Veröffentlichung einen geschlossenen Test mit mindestens 12 Testern, 14 Tage am Stück ([Quelle](https://support.google.com/googleplay/android-developer/answer/14151465)).
- Datenschutz-Adresse: `https://jarvis-sketch-ui.github.io/Heimtraining/recht/datenschutz.html`, Konto löschen: `.../recht/konto-loeschen.html`. Beide sind online, brauchen aber noch das ausgefüllte Impressum.
- Formulare: Datensicherheit, Gesundheits-Apps mit Health Connect ([Quelle](https://support.google.com/googleplay/android-developer/answer/12991134)), Dienst im Vordergrund mit Standort, Zielgruppe ab 13, Altersfreigabe.
- Texte liegen in `werkstatt/playstore/texte/`, `python3 werkstatt/playstore/pruefen.py` prüft Texte und Bilder. Symbol, Titelbild und acht Bildschirmfotos liegen in `werkstatt/playstore/bilder/`.
- Empfehlung: kostenlos starten, Bezahlen später.
