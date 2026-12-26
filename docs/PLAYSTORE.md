# Play Store: alles zum Abtippen

Stand: 25. Dezember 2026. Die Reihenfolge ist die gleiche wie in der Play Console, das ist die Seite von Google für App-Entwickler. In grauen Kästen steht Text zum Kopieren.

**Noch ist nichts bei Google eingetragen und nichts hochgeladen.**

„Ungeprüft“ heißt: Das steht nicht in der öffentlichen Google-Hilfe. Lies dann genau, was auf dem Bildschirm steht. Die deutschen Namen der Knöpfe können etwas anders lauten, die Hilfe von Google wurde auf Englisch gelesen.

Google prüft nur einen Teil deiner Angaben. Dass alles stimmt, dafür bist du verantwortlich. Ändert sich die App, müssen auch die Antworten hier geändert werden.

## Übersicht

1. [Vorher erledigen](#1-vorher-erledigen)
2. [Entwicklerkonto](#2-entwicklerkonto)
3. [App anlegen](#3-app-anlegen)
4. [App-Inhalte](#4-app-inhalte): Datenschutz, Werbung, Testkonto, Zielgruppe, Altersfreigabe, Gesundheit, Berechtigungen
5. [Datensicherheit](#5-datensicherheit)
6. [Store-Eintrag](#6-store-eintrag): Texte, Bilder, Kategorie
7. [Geschlossener Test](#7-geschlossener-test)
8. [Veröffentlichen](#8-veröffentlichen)
9. [Wo Google Nein sagen könnte](#9-wo-google-nein-sagen-könnte)
10. [Quellen](#10-quellen)

## 1. Vorher erledigen

Ohne diese Punkte lehnt Google die App ab oder du kommst nicht weiter:

- [ ] **Name entscheiden.** Der Name im Store lässt sich später ändern. Die Kennung `io.github.jarvissketchui.heimtraining` lässt sich nach dem ersten Hochladen **nie mehr** ändern.
- [ ] **Neue E-Mail-Adresse nur für die App anlegen.** Mehr dazu in Punkt 2.
- [ ] **Version 34 auf die Website laden.** Seit Version 33 stehen die Seiten für Datenschutz und Konto löschen im Internet, mit Version 34 passen die Texte genau zu diesem Formular.
- [ ] **Impressum in der Admin-App ausfüllen.** Datenschutz und „Konto löschen“ verweisen darauf. Ist es leer, fehlt der Kontakt.
- [ ] **Android-Handy ausleihen.** Du brauchst es zweimal: für dein Entwicklerkonto und für das Beweis-Video.
- [ ] **Neue Regeln in Firebase eintragen.** Erst danach klappen „Antwort melden“, Freunde sperren und das vollständige Löschen eines Kontos.

## 2. Entwicklerkonto

Anmelden unter `https://play.google.com/console/signup`.

**Was du brauchst**

- Du musst mindestens **18** sein. Bist du jünger, muss ein Erwachsener das Konto auf seinen Namen eröffnen. Dann steht auch sein Name im Store.
- **25 US-Dollar**, einmalig, mit Kreditkarte oder Debitkarte. Prepaid-Karten gehen nicht.
- Einen **Ausweis**. Name und Adresse im Konto müssen stimmen. Stimmen sie nicht, sind die 25 Dollar weg.
- Ein **echtes Android-Handy** mit Android 10 oder neuer. Darauf meldest du dich einmal in der App „Play Console“ an. Ein iPhone geht dafür nicht. Ausleihen reicht.
- Eine Telefonnummer für den Prüf-Code.

**Was du auswählst**

- Kontotyp: `Privat` (englisch „Personal“). Achtung: Google verlangt ein Konto für Organisationen bei „Health apps, such as medical apps“. Heimtraining ist keine medizinische App. An anderer Stelle zählt Google aber auch Fitness-Apps zu den Gesundheits-Apps. Frag deshalb den Support von Google, bevor du die 25 Dollar bezahlst, und heb die Antwort auf. Text zum Kopieren:
  > I am a private individual. My app is a fitness and workout tracker that reads data from Health Connect. It is not a medical app and not a research app. Can I publish it with a personal developer account, or do I need an organization account?
- Entwicklername: frei wählbar, er steht im Store. Zum Beispiel der Name der App. Nimm nicht den Namen einer fremden Firma.
- Händler oder nicht (englisch „Trader“)? Das musst du beim Anlegen angeben.
  - Solange die App nichts kostet, keine Werbung zeigt und ein Hobby ist: **kein Händler**.
  - Willst du mit der App Geld verdienen, bist du wahrscheinlich **Händler**. Eine falsche Angabe ist verboten. Bist du unsicher, frag jemanden, der sich mit Recht auskennt. Auch wenn du Bezahlen schon fest planst, lohnt sich diese Frage vor dem Start.

**Was alle im Store sehen**

| Angabe | Ohne Geld verdienen | Mit Geld verdienen |
|---|---|---|
| Entwicklername | ja | ja |
| Dein richtiger Name | ja | ja |
| Land | ja | ja |
| Entwickler-E-Mail | ja | ja |
| Volle Adresse | nein | **ja** |
| Telefonnummer | nein | ja, wenn du Händler bist |

Mit einem privaten Konto lässt sich dein richtiger Name nicht verstecken.

**So bleibt deine private E-Mail geheim**

Google fragt an drei Stellen nach einer E-Mail, die alle sehen: beim Entwicklerkonto, beim Anlegen der App und beim Kontakt im Store-Eintrag. Trag **überall die neue Adresse** ein.

- Leg ein neues Postfach nur für die App an, ohne deinen Namen in der Adresse. Es muss echt sein, denn Google schickt einen Code dorthin und Nutzer schreiben dir.
- Nimm dieselbe Adresse auch für das Impressum und die Altersfreigabe.
- Die Kontakt-E-Mail für Google selbst und die Telefonnummer dafür sieht niemand.

**Wenn du später Geld verdienst**

Dann stehen deine volle Adresse und als Händler auch eine Telefonnummer im Store. Willst du deine Wohnadresse nicht zeigen, klär vorher, ob eine Geschäftsadresse für dich geht (ungeprüft). Dazu kommen ein Zahlungsprofil bei Google und die Steuer. Ändere **zuerst** die Angabe zum Händler und schalte **danach** das Bezahlen ein.

## 3. App anlegen

Startseite der Play Console, dann „App erstellen“.

| Frage | Antwort |
|---|---|
| App-Name | `Heimtraining` (oder der neue Name) |
| Paketname | `io.github.jarvissketchui.heimtraining` |
| Standardsprache | Deutsch (Deutschland), de-DE |
| App oder Spiel | App |
| Kostenlos oder kostenpflichtig | Kostenlos |
| E-Mail für Nutzer | die neue Adresse |
| Richtlinien, US-Exportgesetze, Play App-Signatur | durchlesen und zustimmen |

„Kostenlos“ heißt: Das Herunterladen kostet nichts. Abos in der App kannst du später trotzdem anbieten.

Den Paketnamen musst du auch bei Google registrieren. Bei neuen Apps läuft das in der Play Console. Schau auf der Startseite, ob dort noch etwas offen ist.

## 4. App-Inhalte

Links im Menü: „Überwachen und verbessern“, „Richtlinien und Programme“, „App-Inhalte“ (englisch „Monitor and improve“, „Policy and programs“, „App content“).

### Datenschutzerklärung

```
https://jarvis-sketch-ui.github.io/Heimtraining/recht/datenschutz.html
```

Öffne die Adresse vorher auf dem Handy, ohne angemeldet zu sein. Sie muss gehen, und der Link zum Impressum muss einen Kontakt zeigen.

### Werbung

Enthält deine App Werbung? **Nein.** Das eigene Abo zählt nicht als Werbung.

### Anmeldedaten für die Prüfer

Die Prüfer von Google müssen alles in der App ausprobieren können.

1. Leg in der App ein neues Konto an, nur für Google. Nimm dafür eine zweite Adresse, die du öffnen kannst, nicht deine private.
2. Tippe auf den Link in der Bestätigungs-Mail. Ohne ihn kommen die Prüfer nicht hinein.
3. Melde dich einmal an, stimm der Datenseite zu und mach die Einrichtung fertig. Trag ein paar erfundene Trainings ein.
4. Schalte „Freunde“ ein und gib als Spitznamen `Test` ein.
5. Ändere das Passwort nie und lösch das Konto nie. Google prüft auch spätere Versionen.

**Schreib das Passwort nur in die Play Console, nicht in dieses Projekt.** Das Projekt ist öffentlich.

In der Play Console: „Einige Funktionen sind eingeschränkt“ wählen, dann „Anleitung hinzufügen“. Name der Anleitung: `Test account`. E-Mail und Passwort eintragen. Unter „Weitere Informationen“ kommt dieser Text hinein. Er muss englisch sein:

```
The app is in German. Sign in with the e-mail and password above. No code or second step is needed.
You can also use most features without an account: tap "Ohne Konto weiter (nur dieses Gerät)" on the first screen.
On the consent screen tick both boxes, then tap "Weiter".

All features are free in this version. There is nothing to buy.
Run tracking with GPS: tab "Heute" (Today), button "Lauf aufzeichnen", then "Start". To stop: "Pause", then "Beenden".
Health Connect: tab "Coach", then "Körper" at the top, then "Health Connect verbinden", then "Einverstanden und verbinden".
Friends: tab "Fortschritt" (Progress), then "Freunde" at the top. To report or block someone, tap "⋯" next to the name.
Delete account: tap the gear icon, "Alle Einstellungen", "Konto", "Konto und Daten löschen". Please do not delete this test account.
```

### Zielgruppe

- Altersgruppen: **13 bis 15**, **16 bis 17** und **18 und älter**. Alle Gruppen unter 13 bleiben leer.
- Könnte die App ungewollt Kinder ansprechen? **Nein.** Grund: Sie ist ein sachliches Sportprogramm ohne Figuren, Spielwelt oder Sprache für Kinder.

Was das bedeutet:

- Die strengen Familien-Regeln von Google gelten für Kinder unter 13. Hier gelten sie nicht. In manchen Ländern gelten aber auch 13- bis 17-Jährige als Kinder.
- Bilder und Texte im Store dürfen nicht nach Kinder-App aussehen. Sonst kann Google die Angabe ablehnen.
- Für 13 bis 15 brauchst du in Deutschland das Okay der Eltern, weil es um Gesundheitsdaten geht. Die App fragt das vor dem ersten Speichern ab, prüft es aber nicht nach.
- **Einfacher Weg:** Wähl nur „16 bis 17“ und „18 und älter“. Dann müssen auch die Einwilligung, die AGB und der Store-Text auf 16 geändert werden. Das ist deine Entscheidung.

### Altersfreigabe

Du füllst einen Fragebogen aus. Danach vergeben Prüfstellen wie die USK automatisch ein Alter. E-Mail: die neue Adresse. Kategorie: nicht Spiel, nicht soziales Netzwerk, sondern **alle anderen App-Typen**.

Die genauen Fragen stehen nicht in der Hilfe von Google (**ungeprüft**). Diese Antworten passen zur App:

| Thema | Antwort | Warum |
|---|---|---|
| Gewalt, Blut, Angst | Nein | kommt nicht vor |
| Sexuelle Inhalte, Nacktheit | Nein | die Körperkarte zeigt nur gezeichnete Muskeln |
| Schimpfwörter | Nein | kommt nicht vor |
| Drogen, Alkohol, Tabak | Nein | die App wirbt nicht dafür. Fragt Google nur, ob etwas **erwähnt** wird: In der Essenssuche können Getränke mit Alkohol auftauchen, dann „Ja, nur erwähnt“ |
| Glücksspiel, auch gespielt | Nein | Punkte und Ränge kann man nicht kaufen und nicht auszahlen |
| Können Nutzer miteinander in Kontakt kommen? | **Ja** | Freunde sehen Spitzname und Punkte. Es gibt keinen Chat und keine Bilder |
| Gibt es Inhalte, die Nutzer selbst schreiben und andere sehen? Kann man sie melden und Leute sperren? | **Ja** und **Ja** | nur der Spitzname. Beides geht unter „Freunde“ mit dem Knopf „⋯“ neben dem Namen |
| Wird der Standort an andere Nutzer weitergegeben? | Nein | Läufe sieht nur der Nutzer selbst |
| Kann man digitale Dinge kaufen? | Nein | ändern, sobald Bezahlen an ist |
| Ist die App ein Browser oder eine Suchmaschine? | Nein | |

### Gesundheits-Apps

Kreuz an:

- **Aktivität und Fitness** (Activity and Fitness)
- **Ernährung und Gewicht** (Nutrition and Weight Management)
- **Schlaf** (Sleep Management)

Alles andere bleibt leer. Bei „Stress“ geht es um Apps mit Anleitungen gegen Stress. Heimtraining lässt dich nur eine Zahl eintragen. Bei „Medizinisch“ kreuzt du nichts an und bei „Medizinprodukt“ **Nein**.

### Health Connect: jedes Recht mit Begründung

Google fragt bei jedem Recht, wofür die App es braucht. Kopier den englischen Text, der deutsche Satz erklärt ihn. Was gelesen wird, steht in `GesundheitPlugin.kt`, Zeilen 105 bis 165. Wofür es benutzt wird, steht in `index.html`, Zeilen 2221 bis 2335.

Es sind 14 Rechte, 10 zum Lesen und 4 zum Schreiben. `READ_VO2_MAX` und `READ_ACTIVE_CALORIES_BURNED` sind weg, weil die App diese Werte nirgends zeigte.

Fragt Google allgemein nach dem Zweck, wähl **Fitness, Wellness und Coaching** und nimm diesen Text:

```
Heimtraining is a fitness app. The user connects Health Connect with one tap after reading what is accessed. The in-app coach uses the data to estimate recovery and training load and shows the user which values led to the result. The app stores daily values and a short summary of each imported workout in the user's account, not single measurements. Each permission is optional and the app works without it. Data is not used for ads, not sold and not shared with other users.
```

**Lesen**

`READ_SLEEP`: Schlafdauer, Schlafphasen und Schlafzeiten.

```
Shows last night's sleep duration, sleep stages and bedtimes, and uses them in the daily recovery score. Without it the user has to type in the hours by hand.
```

`READ_HEART_RATE`: Durchschnittspuls bei Trainings aus anderen Apps.

```
Calculates the average heart rate during workouts recorded by other apps. This shows how hard the workout was, so that it counts correctly in the user's training load.
```

`READ_HEART_RATE_VARIABILITY`: Wert für die Erholung.

```
Averages heart rate variability during sleep and compares it with the user's own usual range. It is a main input of the daily recovery score.
```

`READ_RESTING_HEART_RATE`: Ruhepuls.

```
Shows the daily resting heart rate and compares it with the user's usual value. A higher value than usual lowers the recovery score.
```

`READ_RESPIRATORY_RATE`: Atemzüge in der Nacht.

```
Averages the breathing rate during sleep, shows it to the user and compares it with their usual value as one input of the recovery score. The app gives no diagnosis.
```

`READ_OXYGEN_SATURATION`: Sauerstoffwert in der Nacht.

```
Averages oxygen saturation during sleep and shows it next to the other night values as one input of the recovery score. It is a fitness value only. The app gives no diagnosis and no medical alert.
```

`READ_STEPS`: Schritte am Tag.

```
Shows today's and yesterday's steps in the coach. Also compares the user's training results after days with many steps and days with few steps, and shows whether everyday movement makes a difference for them.
```

`READ_EXERCISE`: Trainings aus anderen Apps.

```
Imports workouts recorded by other apps or watches with type, start time and duration, so that they count in the training load and the coach can suggest rest.
```

`READ_DISTANCE`: Strecke dieser Trainings.

```
Shows the distance of runs, walks and rides recorded by other apps next to the imported workout.
```

`READ_WEIGHT`: Gewicht von einer Waage oder aus einer anderen App.

```
Imports the body weight from a connected scale or another app into the user's weight chart, so that it does not have to be typed in twice.
```

**Schreiben** (nur wenn der Nutzer „Eigene Trainings eintragen“ einschaltet)

`WRITE_EXERCISE`: eigene Trainings und Läufe.

```
Saves the workouts and runs the user recorded in Heimtraining to Health Connect. This is off by default and starts only after the user switches it on. Workouts and runs deleted in the app within 7 days are removed there as well.
```

`WRITE_DISTANCE`: Strecke des Laufs.

```
Saves the distance of a run recorded in Heimtraining together with the workout. Only after the user switched on writing.
```

`WRITE_ACTIVE_CALORIES_BURNED`: verbrauchte Energie des Laufs.

```
Saves the estimated energy of a run recorded in Heimtraining together with the workout. Only after the user switched on writing.
```

`WRITE_WEIGHT`: eigenes Gewicht.

```
Saves the body weight the user typed into Heimtraining, so that other health apps show the same value. Only after the user switched on writing.
```

Wichtig: Android gibt der App nur Werte aus den letzten 30 Tagen vor der Erlaubnis. Versprich also nirgends „deine ganzen alten Daten“. Im Hintergrund liest die App nichts.

### Genauer Standort

Seit Dezember 2026 will Google wissen, warum eine App den genauen Standort braucht. Ab dem 27. Januar 2027 ist das Pflicht.

- Wofür? **Live-Verfolgung** (Live tracking). Google nennt dort selbst den Fortschritt eines Läufers als Beispiel.
- Warum reichen der ungefähre Standort oder der Standort-Knopf nicht?

```
Heimtraining records runs that the user starts by tapping a button. Distance, pace and route are calculated from a continuous series of precise positions, usually for 20 to 90 minutes. Coarse location is accurate to a few kilometres, so distance and pace would be wrong. The location button gives access for one-time actions, but a run needs updates until the user stops it, also while the screen is off. The recording is visible in a notification and ends when the user stops the run. Location is not used for ads or analytics and is not shared with other users.
```

- Fragt Google nach **Standort im Hintergrund** (ACCESS_BACKGROUND_LOCATION): Nein. Dieses Recht hat die App nicht.

### Dienst im Vordergrund mit Standort

So heißt bei Google die Aufzeichnung, die bei ausgeschaltetem Bildschirm weiterläuft. Kommt die Frage, wähl den Typ **Standort** (Location). „Lauf aufzeichnen“ fehlt in der Liste. Nimm deshalb „Sonstiges“ und schreib:

```
User-started run recording (fitness tracking)
```

Was macht die Funktion?

```
The user opens the run screen and taps "Start". The app then records precise location to measure distance, pace and route of this run. It keeps recording when the screen is off or another app is open. During the run a notification shows distance, time and pace with a button to pause. The service stops when the user ends the run. It never starts by itself.
```

Was passiert, wenn das System den Dienst später startet?

```
The first part of the run would be missing. Distance, time and pace would be wrong from the start.
```

Was passiert, wenn das System den Dienst unterbricht?

```
The route would have gaps, the distance would be too short, and the spoken kilometre announcements would stop. A run cannot be recorded again afterwards.
```

**Das Beweis-Video**

Google will einen Link zu einem Video. Lade es bei YouTube als „Nicht gelistet“ hoch, ohne Altersgrenze. Nimm es mit einem Android-Handy auf, etwa 60 bis 90 Sekunden, am Stück und ohne private Daten. Lauf nicht vor deiner Haustür los, denn auf der Karte sieht man den Ort. Zu sehen sein muss:

1. Die App öffnen und zum Laufen gehen.
2. Der Hinweis zum Standort in der App, dann die Frage von Android. „Bei Nutzung der App“ antippen.
3. **Auf „Start“ tippen.** Das ist für Google die wichtigste Stelle.
4. Ein paar Schritte gehen, Zeit und Strecke zählen hoch.
5. Zur Startseite des Handys wechseln und die Mitteilung mit Kilometern, Zeit und „Pause“ zeigen.
6. Bildschirm kurz aus und wieder an, die Mitteilung zählt weiter.
7. Zurück in die App, „Pause“, dann „Beenden“ und speichern.
8. Die Mitteilung ist weg.

Google verlangt ausdrücklich nur, dass man sieht, wie der Nutzer die Funktion startet. Der Rest macht es den Prüfern leichter.

### Weitere Rechte

Danach fragt Google normalerweise nicht. Falls doch:

| Recht | Wofür |
|---|---|
| Mitteilungen | Erinnerungen, Pausen-Timer und Anzeige beim Laufen. Erinnerungen sind aus, bis man sie einschaltet |
| Kamera | Barcode, Essen auf Fotos, Wiederholungen zählen. Alles auf dem Handy, nichts wird hochgeladen |
| Nach Neustart starten | stellt eingeschaltete Erinnerungen wieder her |
| Gerät wach halten | nur während eines Laufs, höchstens 12 Stunden |
| Internet, Vibrieren | Konto, Suche und Karte; Signal beim Timer |
| Google-Play-Abrechnung | steckt schon in der App, ist aber ausgeschaltet. Es gibt nichts zu kaufen |

Nicht in der App: Werbe-ID, Mikrofon, Kontakte, Fotos-Zugriff auf alle Bilder, genaue Wecker. Fragt Google nach der **Werbe-ID**: **Nein.**

### KI

Der KI-Coach ist in der Android-App zurzeit **aus**. Du schaltest ihn in der Admin-App unter „Preise“ ein. Darum steht er auch nicht im Store-Text. Fragt Google nach Inhalten, die eine KI erzeugt: **Nein.**

Das gilt nur, solange der Coach in Android aus bleibt. Google verlangt bei KI-Antworten einen Knopf, mit dem man schlechte Antworten **in der App melden** kann. Den gibt es jetzt: „Antwort melden“ unter jeder Antwort. Schaltest du den Coach in Android ein, hier mit **Ja** antworten.

Die Bilderkennung für Essen und das Zählen mit der Kamera sind keine KI in diesem Sinn. Sie erkennen etwas, erzeugen aber keine Texte oder Bilder.

### Übrige Fragen

Nachrichten-App: Nein. Behörden-App: Nein. Finanzfunktionen: keine. Einen Lauf teilt der Nutzer selbst als Bild, die App veröffentlicht nichts.

## 5. Datensicherheit

Auch unter „App-Inhalte“. Google meint mit **erhoben**: Daten verlassen das Handy. **Geteilt** heißt: Sie gehen an eine andere Firma, die sie für sich nutzt. Firmen, die nur für dich arbeiten, zählen nicht als „geteilt“. Schickt der Nutzer selbst etwas ab, zählt es auch nicht.

**Allgemeine Fragen**

| Frage | Antwort |
|---|---|
| Erhebt oder teilt die App Daten? | Ja |
| Werden alle Daten verschlüsselt übertragen? | Ja, die App lässt nur sichere Verbindungen zu |
| Wie legt man ein Konto an? | Mit E-Mail und Passwort. Ist „Weiter mit Google“ eingeschaltet, zusätzlich „OAuth“ ankreuzen |
| Können Nutzer ihre Daten löschen lassen? | Ja |
| Unabhängig auf Sicherheit geprüft? | Nein |

Adresse zum Löschen des Kontos:

```
https://jarvis-sketch-ui.github.io/Heimtraining/recht/konto-loeschen.html
```

Fragt Google, ob man auch Daten löschen kann, **ohne** das Konto zu löschen: Ja, dieselbe Adresse. Dort steht auch das.

**Diese Datenarten ankreuzen**

Für alle gilt: **erhoben: ja**, **geteilt: nein**, **nur kurz verarbeitet: nein**, **freiwillig: ja**. Freiwillig, weil man die App ohne Konto nutzen kann. Dann bleiben die Einträge auf dem Handy. Nur Online-Suche, Barcode und Karte gehen auch dann ins Internet, wenn man sie benutzt.

| Datenart bei Google | Was das in der App ist | Zweck ankreuzen |
|---|---|---|
| Standort: **Genauer Standort** | Weg eines Laufs im Konto; Ausschnitt der Karte, wenn man sie einschaltet | App-Funktionen |
| Persönliche Angaben: **Name** | Spitzname für Freunde, kein echter Name nötig. Beim Anmelden mit Google schickt Android auch den Namen des Google-Kontos mit, die App benutzt ihn nicht | App-Funktionen |
| Persönliche Angaben: **E-Mail-Adresse** | Anmeldung, auch die vom Google-Konto | App-Funktionen, Kontoverwaltung |
| Persönliche Angaben: **Nutzer-IDs** | zufällige Kennung des Kontos, Kennung des Google-Kontos beim Anmelden mit Google, Freundescode, wer wen gesperrt hat | App-Funktionen, Kontoverwaltung, Betrugsprävention, Sicherheit und Compliance |
| Persönliche Angaben: **Sonstige Angaben** | Alter und Geschlecht, wenn man sie einträgt | App-Funktionen, Personalisierung |
| Gesundheit und Fitness: **Gesundheitsdaten** | Größe, Gewicht, Maße, Schlaf, Puls, Tagescheck, Essen, Supplements, Werte aus Health Connect | App-Funktionen, Personalisierung |
| Gesundheit und Fitness: **Fitnessdaten** | Trainings, Läufe, Schritte, Rekorde, Pläne | App-Funktionen, Personalisierung |
| Kontakte: **Kontakte** | nur die Freundesliste in der App und wer deinen Code benutzt hat. Das Adressbuch liest die App nie | App-Funktionen |
| App-Aktivitäten: **App-Interaktionen** | letzte Nutzung und Version der App | Analyse |
| App-Aktivitäten: **Suchverlauf in der App** | Suchwort oder Barcode an Open Food Facts | App-Funktionen |
| App-Aktivitäten: **Sonstige nutzergenerierte Inhalte** | eigene Übungen, eigene Lebensmittel, gemeldete Spitznamen | App-Funktionen, Betrugsprävention, Sicherheit und Compliance |

Zu „Kontakte“ und „Suchverlauf“: Hier kann man streiten, ob sie dazugehören. Lieber zu viel angeben als zu wenig.

**Nicht ankreuzen**

| Datenart | Warum nicht |
|---|---|
| Ungefährer Standort | Läufe brauchen den genauen, der ist schon angegeben. Aus der IP-Adresse leitet die App keinen Ort ab |
| Fotos, Videos | werden auf dem Handy ausgewertet und nicht hochgeladen (`index.html`, Zeilen 6034 und 6106) |
| Ton | die Kamera läuft ohne Mikrofon (Zeile 5868) |
| Zahlungen, Kaufverlauf | es gibt nichts zu kaufen. **Ändern, sobald Bezahlen an ist** |
| Nachrichten | es gibt keinen Chat. **Ändern, sobald der KI-Coach an ist** |
| Dateien, Kalender | die Sicherung und Kalender-Dateien speichert der Nutzer selbst |
| Installierte Apps, Surfverlauf | liest die App nicht |
| Abstürze, Diagnose | es gibt keinen Dienst dafür |
| Geräte-IDs | keine Werbe-ID, keine Geräte-Kennung |

**Welche Firma bekommt was?** Das ist die Erklärung, falls Google nachfragt:

| Firma | Was | Zählt als „geteilt“? |
|---|---|---|
| Google Firebase | Konto und alle Einträge, Datenbank in Frankfurt | Nein, arbeitet im Auftrag |
| Google (Anmelden mit Google) | dass man sich bei Heimtraining anmeldet. Keine Trainings- oder Gesundheitsdaten | Nein, der Nutzer löst es aus |
| OpenFreeMap | IP-Adresse und Kartenausschnitt, erst nach Tipp auf „Karte anzeigen“. Der Weg selbst nicht | Nein, der Nutzer löst es aus und wird vorher informiert |
| Open Food Facts | Suchwort oder Barcode, IP-Adresse. Kein Name, kein Konto | Nein, der Nutzer löst es aus |
| Cloudflare | nur für den KI-Coach, in Android aus | zurzeit gar nicht |
| GitHub | IP-Adresse, wenn die Bilderkennung zum ersten Mal geladen wird | Nein, arbeitet im Auftrag |
| Health Connect | eigene Trainings, Läufe mit Strecke und Kalorien und Gewicht, nur wenn eingeschaltet. Bleibt auf dem Handy | Nein, der Nutzer schaltet es ein |

**Sobald der KI-Coach in Android läuft**, zusätzlich ankreuzen: Nachrichten, „Sonstige In-App-Nachrichten“ (erhoben, freiwillig, App-Funktionen). „Nur kurz verarbeitet“ passt hier nicht, weil gemeldete Antworten gespeichert werden.

**Sobald Bezahlen läuft**: Finanzdaten, „Kaufverlauf“ (erhoben, App-Funktionen und Kontoverwaltung).

## 6. Store-Eintrag

„Wachsen“, „Präsenz im Play Store“, „Haupteintrag im Play Store“ (Namen der Menüs ungeprüft).

Die Texte liegen fertig in [`werkstatt/playstore/texte/de-DE/`](../werkstatt/playstore/texte/de-DE/):

| Feld | Datei | Länge |
|---|---|---|
| App-Name | [`title.txt`](../werkstatt/playstore/texte/de-DE/title.txt) | 12 von 30 |
| Kurzbeschreibung | [`short.txt`](../werkstatt/playstore/texte/de-DE/short.txt) | 70 von 80 |
| Vollständige Beschreibung | [`full.txt`](../werkstatt/playstore/texte/de-DE/full.txt) | 2551 von 4000 |
| Neuerungen (beim Hochladen einer Version) | [`whatsnew.txt`](../werkstatt/playstore/texte/de-DE/whatsnew.txt) | 315 von 500 |

Den Absatz „WICHTIGER HINWEIS“ nie löschen. Google verlangt ihn bei Gesundheits-Apps.

**Bilder** kommen nach [`werkstatt/playstore/bilder/`](../werkstatt/playstore/bilder/):

- Symbol: 512 × 512, PNG, höchstens 1 MB
- Titelbild: 1024 × 500, nicht durchsichtig
- Bildschirmfotos vom Handy: 2 bis 8, besser mindestens 4 mit 1080 × 1920
- Tablet und Video: freiwillig

`python3 werkstatt/playstore/pruefen.py` prüft Längen und Größen.

Beschreib jedes Bild kurz für blinde Menschen, höchstens 140 Zeichen, zum Beispiel: `Startseite mit dem Training von heute und dem Wert für die Erholung.`

**Store-Einstellungen**

- Kategorie: **Gesundheit & Fitness**
- Schlagwörter (höchstens 5, nur aus der Liste von Google): such nach `Fitness`, `Workout`, `Laufen`, `Schlaf`, `Ernährung`. Ob sie genau so heißen, ist ungeprüft. Nimm nur, was wirklich passt.
- E-Mail: die neue Adresse
- Telefon: leer lassen, solange du kein Händler bist
- Website: `https://jarvis-sketch-ui.github.io/Heimtraining/`

**Länder:** am Anfang Deutschland, Österreich und die Schweiz, denn die App gibt es nur auf Deutsch.

## 7. Geschlossener Test

Neue private Konten müssen die App erst mit echten Leuten testen. Nötig sind **mindestens 12 Tester, die 14 Tage am Stück angemeldet bleiben.** Hör nicht bei 12 auf, lade 15 bis 20 ein. Springt einer ab, sind es sonst zu wenige.

**Wen fragen?** Familie, Freunde, Sportverein, Kollegen, Leute mit Android-Handy, die gern trainieren. Kaufe keine Tester. Google will echte Nutzung sehen.

**So geht es**

1. Alle Seiten aus Punkt 4 bis 6 ausfüllen.
2. „Testen“, „Geschlossener Test“, Version hochladen. Länder auswählen.
3. Tester eintragen: eine Liste mit den E-Mail-Adressen, mit denen sie im Play Store angemeldet sind. Schreib sie nur in die Play Console. Oder eine Google-Gruppe.
4. Bei „Feedback“ die neue E-Mail-Adresse eintragen. Die Tester sehen sie.
5. Zur Prüfung schicken und warten. Erst wenn die Version veröffentlicht ist, erscheint der Link zum Mitmachen.
6. Den Link verschicken:

```
Hallo! Ich habe eine Trainings-App gebaut und brauche Tester mit Android-Handy. So geht es:
1. Öffne diesen Link mit dem Google-Konto, das ich eingetragen habe: [LINK]
2. Tippe auf "Tester werden" und lade die App über den Play Store.
3. Bleib bitte mindestens 14 Tage angemeldet und lösch die App in der Zeit nicht.
4. Probier in den zwei Wochen aus: ein Training, einen Lauf, Schlaf und Essen eintragen, eine Erinnerung.
5. Schreib mir, was nicht klappt oder komisch ist. Auch "alles gut" hilft mir.
Danke!
```

Vor dem geschlossenen Test ist ein **interner Test** möglich, bis zu 100 Leute und ohne die ganzen Formulare. Gut für den ersten Versuch auf einem echten Handy. Er zählt aber nicht für die 14 Tage. Wer im internen Test ist, muss dort erst austreten.

**Schreib in den 14 Tagen mit**, denn Google fragt danach: Datum, wer, was gemeldet wurde, was geändert wurde.

**Was Google danach fragt**

Auf dem Dashboard „Produktionszugriff beantragen“. Setz bei den eckigen Klammern ein, was **wirklich** war:

*Wie leicht war es, Tester zu finden?*
```
[Leicht / mittel / schwer]. Ich habe Leute aus Familie, Freundeskreis und Verein gefragt. [Zahl] haben mitgemacht.
```

*Wie haben die Tester die App benutzt? Alle Funktionen? So wie erwartet?*
```
Die Tester haben Trainings eingetragen, Läufe aufgezeichnet und Schlaf und Essen notiert. Am meisten genutzt wurde [Funktion], am wenigsten [Funktion]. Anders als erwartet war: [Beobachtung].
```

*Welche Rückmeldungen gab es und wie hast du sie gesammelt?*
```
Gesammelt per E-Mail und im persönlichen Gespräch. Wichtigste Punkte: [Punkt 1], [Punkt 2], [Punkt 3].
```

*Für wen ist die App?*
```
Für Jugendliche ab 13 und Erwachsene, die zu Hause ohne viele Geräte trainieren oder laufen wollen. Sie sprechen Deutsch.
```

*Was bringt sie den Nutzern?*
```
Ein Trainingsplan, der zu Ziel, Zeit und Können passt. Die App verbindet Training, Laufen, Schlaf und Essen, erklärt ihre Vorschläge und zeigt keine Werbung.
```

*Wie viele Installationen erwartest du im ersten Jahr?* Die kleinste Stufe, die du für ehrlich hältst.

*Was hast du nach dem Test geändert?*
```
Behoben: [Fehler 1], [Fehler 2]. Verbessert: [Punkt].
```

*Warum ist die App bereit?*
```
Die gemeldeten Fehler sind behoben. In den letzten Tagen des Tests kamen keine Abstürze mehr vor. Training, Laufen, Health Connect und Konto löschen wurden auf [Zahl] verschiedenen Handys ausprobiert.
```

Die Antwort von Google kommt meist innerhalb von 7 Tagen per E-Mail. Manchmal dauert es länger.

## 8. Veröffentlichen

1. Schau auf „Veröffentlichungsübersicht“, ob alles grün ist.
2. Schalte dort die **verwaltete Veröffentlichung** ein. Dann geht die App erst online, wenn du selbst auf den Knopf tippst.
3. Version in „Produktion“ hochladen, Text aus `whatsnew.txt` einfügen, zur Prüfung senden.
4. Lehnt Google etwas ab, steht der Grund in der E-Mail. Kopier ihn vollständig in den Chat mit Claude. Schick nicht einfach dasselbe noch einmal.

## 9. Wo Google Nein sagen könnte

Das Wichtigste zuerst. „Für Claude“ heißt: Das muss im Code geändert werden, du musst nichts tun. Zeilen beziehen sich auf den Stand vom 25. Dezember 2026.

### 1. Standort ohne Erklärung vorher

**Erledigt.** Beim ersten Öffnen des Laufens kommt in der Android-App zuerst ein eigener Hinweis. Erst „Einverstanden“ fragt Android nach dem Standort, „Nicht jetzt“ schließt die Seite. Code: `ortFrage()` in `index.html`.

### 2. Zwei Gesundheitsrechte, die nichts tun

**Erledigt.** Beide Rechte sind entfernt, auch aus dem Text vor dem Verbinden und aus dem Datenschutz.

### 3. KI-Coach ohne Melde-Knopf

**Erledigt:** In der Android-App ist der KI-Coach versteckt, bis du ihn in der Admin-App unter „Preise“ für Android einschaltest. Unter jeder KI-Antwort steht „Antwort melden“ mit Grund. Die Meldungen siehst du in der Admin-App in der Übersicht. „Meine Werte mitschicken“ ist nicht mehr vorab angekreuzt. Der KI-Dienst lässt die Android-App zu und verlangt dort kein Pro, solange Bezahlen aus ist.

**Vor dem Einschalten:** Die neuen Firebase-Regeln eintragen und den KI-Dienst (`server/ki`) neu zu Cloudflare hochladen. Dann in Punkt 4 „KI“ und in Punkt 5 „Datensicherheit“ die Antworten ändern und den Store-Text ergänzen.

### 4. Datenschutz-Seite fehlt oder hat keinen Kontakt

**Problem:** Beide Seiten sind seit Version 33 im Internet. Ohne ausgefülltes Impressum fehlt dort aber der Kontakt.

**Lösung:** Punkt 1, Kästchen drei und vier. Danach beide Adressen auf dem Handy ansehen.

### 5. Die App stürzt ab oder tut nichts

**Problem:** Sie lief noch nie auf einem echten Android-Handy.

**Lösung:** Erst interner Test auf mindestens zwei echten Handys. Ausprobieren: Anmelden, Training, Lauf mit Bildschirm aus, Health Connect, Erinnerung, Konto löschen.

### 6. Google hält noch ein Gesundheitsrecht für unnötig

**Problem:** Auch nach Punkt 2 bleiben 14 Rechte. Am ehesten fraglich sind Schritte, Sauerstoff und Atemfrequenz.

**Lösung:** Die Begründungen aus Punkt 4 verwenden. Lehnt Google eins ab, nur dieses entfernen. Die Schritte von heute und gestern stehen jetzt sichtbar im Coach unter „Körper“ bei den Vitalwerten.

### 7. Texte, die nach Arzt klingen

**Erledigt:** Die App sagt nirgends mehr, dass Werte ein Infekt sein können. Sie nennt nur noch Müdigkeit, Stress, wenig Schlaf oder hartes Training und rät, bei Krankheit nicht zu trainieren.

### 8. Prüfer kommen nicht hinein

**Problem:** Die Mail-Adresse des Testkontos ist nicht bestätigt oder das Passwort wurde geändert.

**Lösung:** Vor jedem Einreichen selbst einmal damit anmelden.

### 9. Freunde ohne Melden und Blockieren (erledigt)

**Problem:** Spitznamen sind Inhalte von Nutzern. Google verlangt dafür Melden und Blockieren.

**Erledigt:** Unter „Freunde“ steht neben jedem Namen „⋯“ mit „Aus der Liste nehmen“, „Spitznamen melden“ und „Sperren“. Die Karte „Diese Leute sehen dich“ zeigt, wer den eigenen Code benutzt hat. „Neuer Code“ macht den alten Code und alle alten Zugänge ungültig. Die Sperre prüft die Datenbank selbst: Ein Profil sieht nur noch, wer mit dem jetzigen Code eingetragen und nicht gesperrt ist. Meldungen siehst du in der Admin-App in der Übersicht. Mit „Namen sperren“ verschwindet das Profil, bis die Person einen anderen Namen wählt.

**Das musst du noch tun:** Die neuen Firebase-Regeln eintragen (`werkstatt/regeln/firestore.rules.vorlage`), aber erst, wenn die neue Version der App online ist. Vorher zeigen ältere Versionen bei Freunden 0 Punkte. Ohne die neuen Regeln funktionieren Melden und Sperren nicht richtig. Schau danach regelmäßig in der Admin-App nach Meldungen, Google erwartet, dass jemand sie bearbeitet.

### 10. Alter 13 bis 15 und Gesundheitsdaten

**Problem:** Das Okay der Eltern ist nur ein Häkchen.

**Lösung:** Ab 16 starten ist der sicherste Weg, siehe „Zielgruppe“. **Für Claude**, falls ab 13: erst neutral nach dem Alter fragen, dann nur den passenden Satz zeigen.

### 11. Kamera ohne Erklärung vorher

**Erledigt.** Vor dem ersten Benutzen kommt in der Android-App ein Hinweis: wofür die Kamera da ist und dass kein Bild das Handy verlässt. Code: `kamFrei()` in `index.html`.

### 12. Kleinere Punkte

- **Marken bei Supplements:** Die Liste nennt Marken wie ESN oder Myprotein. Nicht auf Bildschirmfotos zeigen und keine Links zum Kaufen einbauen.
- **Versprechen im Store:** Die Bilder dürfen nur zeigen, was die Android-App wirklich kann. Also kein KI-Coach und keine Apple Watch.
- **Texte auf Bildern:** kein „kostenlos“, „neu“, „Nr. 1“ oder „jetzt laden“.
- **Codes und Abos:** Schaltet man Bezahlen ein, muss es über Google Play laufen. Codes, die außerhalb verkauft werden, sind dann ein Problem.
- **Gewicht doppelt:** erledigt. Aus Health Connect gelesenes Gewicht wird nicht mehr zurückgeschrieben.
- **Speicher:** Ab dem 15. Februar 2027 gelten Grenzen für den Speicherverbrauch. Ob die App sie einhält, ist nicht gemessen.
- **Android-Version:** in Ordnung. Google verlangt Ziel 36, die App hat 37.

## 10. Quellen

Alle gelesen am 25. Dezember 2026, englische Fassung.

- Konto: [Anmelden](https://support.google.com/googleplay/android-developer/answer/6112435), [nötige Angaben](https://support.google.com/googleplay/android-developer/answer/13628312), [Kontotyp](https://support.google.com/googleplay/android-developer/answer/13634885), [Händler](https://support.google.com/googleplay/android-developer/answer/17594752), [Prüfung der Person](https://support.google.com/googleplay/android-developer/answer/10841920), [Prüfung mit Handy](https://support.google.com/googleplay/android-developer/answer/14316361)
- Test: [Pflicht mit 12 Testern](https://support.google.com/googleplay/android-developer/answer/14151465), [Test einrichten](https://support.google.com/googleplay/android-developer/answer/9845334)
- App-Inhalte: [Übersicht](https://support.google.com/googleplay/android-developer/answer/9859455), [Anmeldedaten](https://support.google.com/googleplay/android-developer/answer/15748846), [Zielgruppe](https://support.google.com/googleplay/android-developer/answer/9867159), [Altersfreigabe](https://support.google.com/googleplay/android-developer/answer/9859655), [Werbe-ID](https://support.google.com/googleplay/android-developer/answer/6048248)
- Daten: [Datensicherheit](https://support.google.com/googleplay/android-developer/answer/10787469), [Konto löschen](https://support.google.com/googleplay/android-developer/answer/13327111), [Nutzerdaten und Hinweis vor Berechtigungen](https://support.google.com/googleplay/android-developer/answer/10144311)
- Gesundheit: [Formular](https://support.google.com/googleplay/android-developer/answer/14738291), [Regeln](https://support.google.com/googleplay/android-developer/answer/16679511), [Rechte](https://support.google.com/googleplay/android-developer/answer/12991134), [30 Tage bei Health Connect](https://developer.android.com/health-and-fitness/health-connect/read-data)
- Standort: [genauer Standort](https://support.google.com/googleplay/android-developer/answer/17033915), [Dienst im Vordergrund](https://support.google.com/googleplay/android-developer/answer/13392821), [Regeln für Rechte](https://support.google.com/googleplay/android-developer/answer/16558241)
- KI und Nutzer-Inhalte: [KI](https://support.google.com/googleplay/android-developer/answer/13985936), [Beispiele zu KI](https://support.google.com/googleplay/android-developer/answer/14094294), [Nutzer-Inhalte](https://support.google.com/googleplay/android-developer/answer/9876937)
- Store: [Texte](https://support.google.com/googleplay/android-developer/answer/9898842), [Bilder](https://support.google.com/googleplay/android-developer/answer/9866151), [Kategorie und Schlagwörter](https://support.google.com/googleplay/android-developer/answer/9859673), [App anlegen](https://support.google.com/googleplay/android-developer/answer/9859152)
- Termine: [Fristen](https://support.google.com/googleplay/android-developer/table/12921780), [Android-Ziel](https://support.google.com/googleplay/android-developer/answer/11926878)
