# Bezahlen einschalten

Diese Anleitung ist für später. Bis dahin ist in der Android-App alles kostenlos, und du musst hier nichts tun.

**Was ist das?** Ein kleines Programm im Internet, der „Kauf-Dienst“. Kauft jemand Plus oder Pro in der Android-App, fragt der Dienst bei Google nach, ob der Kauf echt und bezahlt ist. Erst dann schaltet er das Abo frei.

**Wie lange dauert es?** Etwa zwei Stunden am Computer. Dazu kommt Wartezeit: Google braucht für manche Freigaben bis zu einen Tag oder länger.

## Was es kostet

| Was | Kosten |
|---|---|
| Kauf-Dienst bei Cloudflare | 0 €. Das kostenlose Paket reicht für den Anfang |
| Meldungen von Google (Schritt 6) | 0 € bei dieser kleinen Menge |
| Google behält von jedem Abo | in Europa zurzeit 15 %: 10 % Gebühr und 5 % für die Abrechnung ([Quelle](https://android-developers.googleblog.com/2026/06/play-expanded-billing.html)) |
| Gewerbe anmelden | einmal, je nach Stadt etwa 15 bis 65 € (Schätzung, frag deine Stadt) |

Von 2,99 € gehen also etwa 45 Cent an Google. Dazu kommen Steuern.

## Vorher klären

- [ ] Gewerbe angemeldet. Bist du unter 18, müssen deine Eltern mitmachen, auch bei Google.
- [ ] Mit jemandem gesprochen, der sich mit Steuern auskennt.
- [ ] Impressum in der Admin-App ausgefüllt.
- [ ] AGB, Widerruf und Datenschutz geprüft. Sie müssen sagen, dass Google Play das Geld einzieht und dass der Kauf-Dienst bei Cloudflare läuft. Sag Claude: „Passe die Rechtstexte für Käufe in Google Play an.“
- [ ] Die App ist im Play Store oder dort im geschlossenen Test.

## Schritt 1: Abos in der Play Console anlegen

1. Öffne die [Play Console](https://play.google.com/console) und richte dein **Zahlungsprofil** ein.
2. Ändere die Angabe zum **Händler**. Was dann sichtbar wird, steht in [PLAYSTORE.md](../../docs/PLAYSTORE.md) bei „Wenn du später Geld verdienst“.
3. Wähle deine App, dann **Mit Google Play monetarisieren**, **Produkte**, **Abos**.
4. Lege zwei Abos an. Die Kennung (Produkt-ID) muss genau so heißen, du kannst sie später nicht ändern: `plus` und `pro`.
5. Gib jedem Abo zwei Basis-Abos, beide mit automatischer Verlängerung:

| Kennung | Zeitraum | Preis Plus | Preis Pro |
|---|---|---|---|
| `monatlich` | 1 Monat | 2,99 € | 5,99 € |
| `jaehrlich` | 1 Jahr | 24,99 € | 49,99 € |

6. Schalte alle vier auf **Aktiv**.
7. Wenn du willst: Füge ein Angebot mit 7 Tagen kostenloser Testphase hinzu, nur für neue Kunden.

Die App zeigt immer die Preise aus der Play Console. Die Preise in der Admin-App gelten nur für die Website und für deine Übersicht. Trag dort dieselben ein.

## Schritt 2: Zugang für den Dienst erstellen

Der Dienst braucht einen eigenen Zugang zu Google, ein „Dienstkonto“.

1. Öffne die [Google Cloud Console](https://console.cloud.google.com) mit dem Google-Konto, mit dem du Firebase eingerichtet hast.
2. Wähle oben das Projekt **heimtraining-d3218**.
3. Suche oben nach **Google Play Android Developer API** und tippe auf **Aktivieren**.
4. Suche nach **Dienstkonten**, tippe auf **Dienstkonto erstellen**, Name: `kauf-dienst`.
5. Gib ihm genau eine Rolle: **Cloud Datastore-Nutzer**. Dann **Fertig**.
6. Kopiere seine E-Mail-Adresse. Sie endet mit `.iam.gserviceaccount.com`. Du brauchst sie gleich zweimal.
7. Öffne das Dienstkonto, dann **Schlüssel**, **Schlüssel hinzufügen**, **Neuen Schlüssel erstellen**, **JSON**. Eine Datei wird geladen.

> **Achtung:** Diese Datei ist wie ein Generalschlüssel für alle Nutzerdaten. Schick sie niemandem, auch nicht Claude, und lege sie nie in dieses Projekt. Nach Schritt 4 löschst du sie.

## Schritt 3: Dem Dienst Rechte in der Play Console geben

1. Play Console, **Nutzer und Berechtigungen**, **Neue Nutzer einladen**.
2. Füge die E-Mail-Adresse aus Schritt 2 ein.
3. Wähle bei **App-Berechtigungen** nur Heimtraining und dort nur diese zwei:
   - Finanzdaten, Bestellungen und Antworten auf Kündigungsumfragen ansehen
   - Bestellungen und Abos verwalten
4. Einladung senden. Es kann bis zu einen Tag oder länger dauern, bis Google die Rechte freigibt.

## Schritt 4: Den Dienst bei Cloudflare starten

Das geht erst, wenn der Ordner `server/kauf` in diesem Projekt online ist. Sag Claude vorher: „Lade den Kauf-Dienst ins Projekt hoch.“

1. Tippe auf diesen Knopf und melde dich bei Cloudflare an:

   [![Deploy to Cloudflare](https://deploy.workers.cloudflare.com/button)](https://deploy.workers.cloudflare.com/?url=https://github.com/Jarvis-sketch-ui/heimtraining/tree/main/server/kauf)

2. Cloudflare fragt nach `GOOGLE_KONTO`. Öffne die Datei aus Schritt 2 mit einem Textprogramm, kopiere **alles** und füge es dort ein.
3. Starten und kurz warten. Du bekommst eine Adresse wie `https://heimtraining-kauf.….workers.dev`. Kopiere sie.
4. Lösche die Datei aus Schritt 2, auch aus dem Papierkorb.

Hat Cloudflare nicht gefragt? Öffne den Dienst, **Einstellungen**, **Variablen und Geheimnisse**, füge `GOOGLE_KONTO` als **Geheimnis** hinzu.

## Schritt 5: Erst in der Testversion probieren

1. Sag Claude: „Baue ein Testpaket mit Testdaten für den internen Test.“ Lade es in der Play Console unter **Interner Test** hoch, nie unter „Produktion“. Installiere es über den Link, den Google dir dort gibt. Die Testapp, die du sonst direkt installierst, kann nichts kaufen, denn Google kennt sie nicht.
2. Play Console, **Einstellungen**, **Lizenztest**: Trag das Google-Konto ein, das auf deinem Test-Handy angemeldet ist. Käufe damit kosten nichts.
3. Admin-App: Wähle oben die **Testversion**, dann **Preise**, weiter unten **Bezahlen in der Android-App**.
4. Füge die Adresse aus Schritt 4 ein, tippe auf **Speichern**, dann auf **Prüfen**. Es müssen drei grüne Haken kommen.
5. Tippe auf **Bezahlen einschalten** und bestätige.
6. Kaufe in der App Plus. Testabos verlängern sich alle paar Minuten und enden von selbst.
7. Probiere auch: kündigen, von Plus zu Pro wechseln, **Käufe wiederherstellen**.

## Schritt 6: Meldungen von Google (empfohlen)

Damit erfährt der Dienst sofort von Kündigungen und Erstattungen. Ohne diesen Schritt fragt er selbst nach, dann dauert es bis zu einem Tag. Will Google hier eine Kreditkarte, kannst du den Schritt weglassen.

1. Cloud Console, gleiches Projekt. Suche nach **Pub/Sub**, tippe auf **Thema erstellen**, Name: `play-kaeufe`. Nimm den Haken bei „Standardabo hinzufügen“ weg.
2. Öffne beim Thema die **Berechtigungen** und füge `google-play-developer-notifications@system.gserviceaccount.com` mit der Rolle **Pub/Sub-Publisher** hinzu ([Quelle](https://developer.android.com/google/play/billing/getting-ready)).
3. Tippe beim Thema auf **Abo erstellen**:
   - Name: `kauf-dienst`
   - Zustellung: **Push**
   - Endpunkt: deine Adresse aus Schritt 4 mit `/google` am Ende
   - **Authentifizierung aktivieren**, Dienstkonto `kauf-dienst`, das Feld „Zielgruppe“ leer lassen
   - Ablauf: **Läuft nie ab**
4. Play Console, deine App, **Mit Google Play monetarisieren**, **Monetarisierung einrichten**. Schalte die Echtzeit-Benachrichtigungen ein und trag `projects/heimtraining-d3218/topics/play-kaeufe` ein. Tippe auf **Testbenachrichtigung senden** und speichere.
5. Admin-App, **Prüfen**: Dort steht jetzt „Letzte Meldung von Google“.

## Schritt 7: Echt einschalten

1. Sag deinen Nutzern Bescheid, am besten zwei Wochen vorher. Die App verspricht das.
2. Ändere die Formulare in der Play Console. In [PLAYSTORE.md](../../docs/PLAYSTORE.md) steht überall „ändern, sobald Bezahlen an ist“.
3. Schalte in der Admin-App oben auf die **echte Version**. Der **Testmodus** unter „Preise“ muss aus sein, sonst kann sich jeder über die Website kostenlos Pro holen.
4. Trag bei **Bezahlen in der Android-App** dieselbe Adresse ein, **Speichern**, **Prüfen**, **Bezahlen einschalten**.

## Danach

- **Ausschalten:** gleicher Ort. Danach ist wieder alles kostenlos. Google bucht laufende Abos aber weiter ab, bis sie gekündigt werden.
- **Geld zurückgeben:** Play Console, **Bestellungen**. Wähle „Erstatten und entziehen“, dann endet das Abo in der App von selbst.
- **Geschenke:** Geschenke und Einladungs-Monate gelten weiter, auch neben einem gekauften Abo.
- **Konto gelöscht:** Der Dienst löscht seine Einträge spätestens nach einem Tag. Das Abo bei Google muss die Person selbst kündigen, darauf weist die App hin.

| Problem | Lösung |
|---|---|
| Kein Haken bei „Anmeldung bei Google“ | `GOOGLE_KONTO` bei Cloudflare neu einfügen, die ganze Datei |
| Kein Zugriff auf die Datenbank | Schritt 2, Punkt 5: Rolle prüfen |
| Kein Zugriff auf Google Play | Schritt 3 prüfen, sonst einen Tag warten |
| Jemand hat bezahlt und hat kein Abo | In der App mit dem richtigen Konto anmelden, Seite „Abo“, **Käufe wiederherstellen** |
| Die Schlüssel-Datei ist in falsche Hände geraten | Cloud Console, Dienstkonto, **Schlüssel**: alten löschen, neuen erstellen und bei Cloudflare eintragen |

## Für Claude und Entwickler

- Code: `src/index.js`, Test: `bash werkstatt/kauf-dienst/test.sh` (Google nachgebaut, Datenbank-Emulator) und `python3 werkstatt/tests/neu33/kauf.py` (Admin-Karte und App).
- `POST /` prüft Käufe für die echte App, `POST /test` für die Testversion, `POST /google` nimmt Meldungen an, `POST /pruefen` ist der Selbsttest für den Admin.
- Der Dienst schreibt in `subs` nur die Felder des eigentlichen Abos. `gTier`, `gBis`, `refBis`, `refVon`, `refEin` fasst er nie an. Gerechnet wird wie in `aboGilt()` in `index.html`.
- Eigene Sammlungen `kaeufe` und `kaufkonto`, die nur das Dienstkonto lesen kann. Ein Kauf gehört zu genau einem Konto.
- Grenzen: 6 Versuche pro Minute und 60 am Tag je Person, 3000 am Tag für alle. Die Runde alle 10 Minuten prüft 6 Konten, also rund 860 am Tag. Ab etwa 700 zahlenden Kunden muss das erhöht werden.
- Testpaket aus Schritt 5: `python3 android-app/bauen.py test aab` (echter Paketname, Test-Sammlungen, braucht den Schlüssel). `test apk` hat `.test` am Paketnamen und kann nichts kaufen.
- Nicht mit dem echten Google getestet, nur mit dem Nachbau.
