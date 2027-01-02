# App Store: alles zum Abtippen

Stand: 26. Dezember 2026. **Noch ist nichts bei Apple eingetragen und nichts hochgeladen.** Eingetragen wird alles auf `appstoreconnect.apple.com`. Das geht erst, wenn du Mitglied bist (99 US-Dollar im Jahr, siehe [IPHONE.md](IPHONE.md)).

So liest du die Liste:

- **fertig**: steht hier, nur noch abtippen
- **fehlt**: Claude muss noch etwas bauen oder prüfen
- **nur du**: das kannst nur du machen oder entscheiden

In grauen Kästen steht Text zum Kopieren. Die Hilfe von Apple wurde auf Englisch gelesen, Knöpfe können auf Deutsch anders heißen. „Ungeprüft“ heißt: Das steht nicht in Apples Hilfe.

Für die Antworten bist du verantwortlich. Ändert sich die App, müssen auch die Antworten geändert werden.

## Übersicht

1. [Was noch fehlt](#1-was-noch-fehlt)
2. [Konto und Händler](#2-konto-und-händler)
3. [App anlegen](#3-app-anlegen)
4. [Texte](#4-texte)
5. [Bilder und Symbol](#5-bilder-und-symbol)
6. [Altersfreigabe](#6-altersfreigabe)
7. [Datenschutz-Angaben](#7-datenschutz-angaben)
8. [Weitere Fragen](#8-weitere-fragen): Medizinprodukt, Verschlüsselung, fremde Inhalte, Barrierefreiheit
9. [Prüfer von Apple](#9-prüfer-von-apple)
10. [Apple Health, Standort, Kamera](#10-apple-health-standort-kamera)
11. [Abos](#11-abos)
12. [Regeln: Wo Apple Nein sagen könnte](#12-regeln-wo-apple-nein-sagen-könnte)
13. [Einreichen](#13-einreichen)
14. [Quellen](#14-quellen)

## 1. Was noch fehlt

**Nur du**

- [ ] Alter festlegen: ab 13 oder ab 16 (Punkt 6)
- [ ] Neue E-Mail-Adresse nur für die App
- [ ] Impressum in der Admin-App ausfüllen
- [ ] Mitglied werden, 99 US-Dollar im Jahr. Unter 18 macht das ein Elternteil
- [ ] Händler oder nicht (Punkt 2). Das entscheidet, ob deine Adresse öffentlich wird
- [ ] Testkonto für die Prüfer anlegen (Punkt 9)
- [ ] App auf deinem iPhone ausprobieren

**Fehlt noch, macht Claude** (Stand 2. Januar 2027)

- [ ] Bilder für den Store (Punkt 5)
- [ ] Bezahlen über Apple (Punkt 11): Im Kauf-Dienst fehlt der Teil für Apple. Zum Start nicht nötig, dann ist alles frei

**Fertig:** iPhone-App baut auf GitHubs Mac, Widgets, Apple Health, Texte für die Fragen vom iPhone, Datenschutz-Datei (`PrivacyInfo.xcprivacy`), Datenschutz und AGB mit iPhone-App, Store-Texte, kein Android und kein Google Play mehr in App und Rechtstexten.

## 2. Konto und Händler

| Punkt | Stand |
|---|---|
| Mitglied im „Apple Developer Program“ als Einzelperson | nur du |
| Vertrag für kostenlose Apps bestätigen („Business“) | nur du |
| Vertrag für bezahlte Apps, Bankkonto, Steuer | nur du, erst wenn du Abos verkaufst |
| Händler oder nicht | nur du |

**Händler oder nicht?** Das fragt Apple jeden, auch ohne Abos. Grund ist ein Gesetz der EU, der Digital Services Act. Apple entscheidet das nicht für dich. Auf der Seite steht:

- Du bist wahrscheinlich **kein Händler**, wenn die App ein Hobby ist und du nie damit Geld verdienen willst. Dann steht im Store der Hinweis, dass Verbraucherrechte aus der EU für Verträge mit dir nicht gelten.
- Für **Händler** spricht, wenn du mit der App Geld verdienst, zum Beispiel mit Käufen in der App, wenn du Werbung für dein Angebot machst oder wenn du es als Geschäft betreibst.

**Verkaufst du Abos, spricht fast alles für Händler.** Planst du die Abos schon fest, klär die Frage vor dem Start. Eine falsche Angabe kann dazu führen, dass die App verschwindet.

**Als Händler stehen für alle in der EU sichtbar im Store:**

| Angabe | Öffentlich? |
|---|---|
| Name | ja, immer, auch ohne Händler |
| Adresse oder Postfach | **ja** |
| Telefonnummer | **ja** |
| E-Mail-Adresse | **ja** |

Apple prüft alles: ein Code an die E-Mail, ein Code ans Telefon und ein Papier, das Name und Adresse zeigt.

So bleibt möglichst viel privat:

- **Postfach statt Wohnung:** Bei Apple ist es für diese Anzeige erlaubt. Du brauchst dafür einen Beleg. Für die Mitgliedschaft selbst geht kein Postfach.
- **Eigene Nummer:** eine zweite Nummer nur für die App.
- **Eigene E-Mail** ohne deinen Namen.
- **Vorsicht:** Im Impressum reicht ein Postfach in Deutschland wahrscheinlich nicht (ungeprüft). Frag das bei der Industrie- und Handelskammer oder einem Anwalt.

**Bist du unter 18?** Dann ist dein Elternteil der Verkäufer. Sein Name steht im Store, als Händler auch seine Kontaktdaten, und er bekommt das Geld. Willst du selbst ein Gewerbe haben, brauchst du das Okay deiner Eltern **und** vom Familiengericht (§ 112 BGB). Das ist keine Rechtsberatung.

## 3. App anlegen

„Apps“, Plus, „New App“. **Stand: fertig**, abtippen kannst nur du.

| Frage | Antwort |
|---|---|
| Platform | iOS |
| Name | `Mantaro` |
| Primary Language | German |
| Bundle ID | `app.mantaro` (muss genau so im Projekt stehen, geht nach dem ersten Hochladen **nie mehr** zu ändern) |
| SKU | `mantaro-1` (sieht niemand) |
| User Access | Full Access |

Ist der Name schon vergeben, meldet Apple das erst hier. Dann hilft ein Zusatz, zum Beispiel `Mantaro Training`. Frag in dem Fall Claude.

**Preis und Länder** („Pricing and Availability“):

| Frage | Antwort |
|---|---|
| Preis | 0 Euro. Abos gehen trotzdem |
| Länder | Deutschland, Österreich, Schweiz, denn die App gibt es nur auf Deutsch |
| Steuer-Kategorie | nichts ändern („App Store software“) |
| Vorbestellen | nein |

## 4. Texte

Alle Texte liegen in [`docs/appstore/texte/`](appstore/texte/). `python3 docs/appstore/pruefen.py` prüft die Längen. **Stand: fertig.**

| Feld bei Apple | Datei | Länge |
|---|---|---|
| Name | [`name.txt`](appstore/texte/name.txt) | 7 von 30 |
| Subtitle | [`untertitel.txt`](appstore/texte/untertitel.txt) | 28 von 30 |
| Promotional Text | [`werbetext.txt`](appstore/texte/werbetext.txt) | 143 von 170 |
| Description | [`beschreibung.txt`](appstore/texte/beschreibung.txt) | 2642 von 4000 |
| Keywords | [`suchwoerter.txt`](appstore/texte/suchwoerter.txt) | 99 von 100 |

Untertitel:

```
Training zu Hause und Laufen
```

Werbetext. Den kannst du jederzeit ändern, ohne dass Apple neu prüft:

```
102 Übungen, ein Plan für deine Woche, Läufe mit GPS, Schlaf und Essen in einer App. Wird es zu leicht oder zu schwer, passt sich dein Plan an.
```

Suchwörter. Keine Leerzeichen, keine Namen von anderen Apps. Apple zählt nicht Buchstaben, sondern Byte, ein ü zählt doppelt:

```
liegestütze,calisthenics,trainingsplan,workout,fitness,joggen,schlaf,kalorien,sport,plank,erholung
```

**Weitere Felder**

| Feld | Antwort | Stand |
|---|---|---|
| Kategorie | Health & Fitness | fertig |
| Zweite Kategorie | leer lassen | fertig |
| Support URL | `https://jarvis-sketch-ui.github.io/Heimtraining/recht/impressum.html` | nur du: Impressum ausfüllen, Apple will dort echte Kontaktdaten |
| Marketing URL | `https://jarvis-sketch-ui.github.io/Heimtraining/` | fertig |
| Privacy Policy URL | `https://jarvis-sketch-ui.github.io/Heimtraining/recht/datenschutz.html` | fehlt: Teil für iPhone |
| Privacy Choices URL (freiwillig) | `https://jarvis-sketch-ui.github.io/Heimtraining/recht/konto-loeschen.html` | fertig |
| Copyright | `2026` und dein Name | nur du |
| Version | `1.0` | fertig |
| License Agreement | Apples eigener Vertrag. Die AGB stehen zusätzlich als Link in der Beschreibung | fertig |
| What's New | gibt es bei der ersten Version nicht | fertig |
| Version Release | Manuell, damit du selbst auf den Knopf tippst | fertig |

Den Absatz „WICHTIGER HINWEIS“ in der Beschreibung nie löschen. Die Beschreibung darf nur versprechen, was die iPhone-App wirklich kann. **Vor dem Einreichen Satz für Satz auf dem iPhone prüfen.**

## 5. Bilder und Symbol

**Stand:** GitHubs Mac macht sie bei jedem Bau von selbst, in 1206 × 2622, mit erfundenen Daten (`ios-app/probe/laden.js`, Startangabe `laden1` bis `laden7`). Sie liegen beim Lauf unter „Artifacts“ als `laden-1.png` bis `laden-7.png`.

| Bild | Größe | Pflicht? |
|---|---|---|
| iPhone, mittlere Größe (iPhone 17, 18 Pro) | 1206 × 2622 oder 1179 × 2556 | **ja**, mindestens 1, höchstens 10 |
| iPhone, groß (17 Pro Max, 18 Pro Max) | 1320 × 2868, 1290 × 2796 oder 1260 × 2736 | nein, aber empfohlen |
| iPad 13 Zoll | 2064 × 2752 oder 2048 × 2732 | nur wenn die App auch fürs iPad ist |
| iPhone Duo (zum Aufklappen) | außen 1398 × 2034, innen 2007 × 2853 | **ab April 2027**, wenn die App mit Xcode 27.1 oder neuer gebaut ist |

Alle als PNG oder JPG und nicht durchsichtig.

**Empfehlung:** App nur für das iPhone anbieten, dann braucht es keine iPad-Bilder. Und vor April 2027 einreichen oder die Bilder für das iPhone Duo gleich mitmachen.

Welche Bilder, in dieser Reihenfolge:

1. Heute mit dem Training
2. Eine Übung mit der Anleitung
3. Wochenplan
4. Lauf mit Strecke
5. Coach mit der Einschätzung zur Erholung
6. Essen
7. Fortschritt

Regeln dafür:

- Die App muss zu sehen sein, nicht nur ein Titelbild oder die Anmeldung.
- Nur erfundene Namen und Werte.
- Keine Preise, kein „kostenlos“, kein „Nr. 1“.
- Keine Bilder aus der Health-App von Apple und keine Ringe, die wie die von Apple aussehen.
- Keine Marken von Supplements.
- Zeigt ein Bild etwas, das nur im Abo dabei ist, muss das dabeistehen. Gilt erst, wenn es Abos gibt.

**Symbol:** quadratisch, ohne runde Ecken, die schneidet Apple selbst. Es kommt mit der App, nicht von Hand. Wer Hell und Dunkel getrennt gestalten will, nimmt „Icon Composer“ aus Xcode.

## 6. Altersfreigabe

„App Information“, „Age Ratings“, „Set Up Age Ratings“. Apple hat seit 2026 neue Fragen und die Stufen 4+, 9+, 13+, 16+ und 18+. **Stand: fertig, bis auf deine Entscheidung am Ende.**

| Frage | Antwort | Warum |
|---|---|---|
| Parental Controls | Nein | gibt es nicht |
| Age Assurance | Nein | die App fragt nur, sie prüft nicht |
| Unrestricted Web Access | Nein | kein Browser in der App |
| User-Generated Content | Nein | gemeint sind Inhalte, die an viele verteilt werden. Bei Mantaro sehen nur verbundene Freunde den Spitznamen. Steht auch in den Hinweisen für die Prüfer |
| Social Media | Nein | es gibt keinen Feed |
| Messaging and Chat | Nein | es gibt keinen Chat |
| Shared Location | Nein | Läufe sieht nur der Nutzer selbst |
| Advertising | Nein | keine Werbung |
| Profanity or Crude Humor | None | |
| Horror/Fear Themes | None | |
| Alcohol, Tobacco, or Drug Use or References | **Infrequent** | in der Online-Suche für Essen findet man auch Bier und Wein |
| Dating and Relationships | None | |
| Medical or Treatment Information | **Infrequent** | Tipps bei Schmerzen und bei schlechter Erholung, mit dem Rat zum Arzt zu gehen |
| Health or Wellness Topics | **Ja** | Kalorien, Training, Schlaf |
| Mature or Suggestive Themes, Sexual Content, Nudity | None | die Körperkarte zeigt nur gezeichnete Muskeln |
| Violence, Guns or Other Weapons | None | |
| Gambling, Simulated Gambling, Loot Boxes | Nein und None | Punkte kann man nicht kaufen |
| Contests | **Frequent** | Freunde vergleichen jede Woche ihre Punkte |

**Ergebnis: 13+.** Das ist nach der Tabelle von Apple ausgerechnet, nicht im Formular probiert.

„Made for Kids“ bleibt **aus**. Das geht nie mehr rückgängig.

**Nur du: ab 13 oder ab 16?**

- **Ab 13:** passt zu 13+. Weil es um Gesundheitsdaten geht, brauchen 13- bis 15-Jährige in Deutschland das Okay der Eltern. Die App fragt das, prüft es aber nicht.
- **Ab 16:** der einfachere und sicherere Weg. Dann müssen Einwilligung, AGB und Beschreibung geändert werden, und hier wählst du „Override to Higher Age Rating“ und **16+**. Apple verlangt das, wenn die AGB ein höheres Alter nennen als das Ergebnis.

**Prüft Apple das Alter?** In Brasilien, Australien, Singapur und einigen Staaten der USA gelten dafür eigene Gesetze. Für Deutschland, Österreich und die Schweiz nennt Apple auf der Seite dazu nichts. Es gibt eine Funktion von Apple, mit der eine App nach der Altersgruppe fragen kann („Declared Age Range“). Sie ist für Mantaro freiwillig.

## 7. Datenschutz-Angaben

„App Privacy“, „Get Started“. Daraus macht Apple das Schild auf der Seite im Store. **Stand: fertig.** Apple meint mit **collect**: Daten verlassen das iPhone und werden länger gespeichert, als für die Antwort nötig ist. Was nur auf dem iPhone bleibt, zählt nicht.

Erste Frage: „Yes, we collect data from this app“.

Für alle gilt: **Tracking: Nein.**

| Bereich bei Apple | Datenart | Was das ist | Wofür | Mit der Person verknüpft? |
|---|---|---|---|---|
| Contact Info | **Email Address** | Anmeldung | App Functionality | ja |
| Health & Fitness | **Health** | Größe, Gewicht, Maße, Schlaf, Puls, Tagescheck, Essen, Supplements, Werte aus Apple Health | App Functionality, Product Personalization | ja |
| Health & Fitness | **Fitness** | Trainings, Läufe, Schritte, Rekorde, Pläne | App Functionality, Product Personalization | ja |
| Location | **Precise Location** | Weg eines Laufs im Konto | App Functionality | ja |
| Contacts | **Contacts** | nur die Freundesliste in der App. Das Adressbuch liest die App nie | App Functionality | ja |
| User Content | **Other User Content** | eigene Übungen und Lebensmittel, Notizen, gemeldete Spitznamen | App Functionality | ja |
| Search History | **Search History** | Suchwort oder Barcode an Open Food Facts | App Functionality | **nein**, geht ohne Namen und Konto hinaus |
| Identifiers | **User ID** | Kennung des Kontos, Spitzname, Freundescode | App Functionality | ja |
| Usage Data | **Product Interaction** | letzte Nutzung und Version der App | Analytics | ja |
| Diagnostics | **Crash Data** | Absturz-Meldung: Art des Fehlers, Stelle im Programm, Gerät, Version, ohne Namen und Kennung | App Functionality | **nein** |
| Other Data | **Other Data Types** | Geburtsdatum und Geschlecht, wenn man sie einträgt | App Functionality, Product Personalization | ja |

Bei „Contacts“ und „Search History“ kann man streiten. Lieber zu viel angeben als zu wenig.

**Nicht ankreuzen:** Name (es gibt nur einen Spitznamen), Telefonnummer, Adresse, Zahlungsdaten, Fotos, Ton, Geräte-Kennung, Werbung. Fotos und Kamerabilder werden nur auf dem iPhone ausgewertet. Einen fremden Dienst für Abstürze oder Statistik gibt es nicht.

**Das muss sich ändern, sobald**

| Was | Dann zusätzlich |
|---|---|
| Abos laufen | Purchases: **Purchase History**, App Functionality, verknüpft |
| der KI-Coach in der iPhone-App läuft | Fragen an die KI unter **Other User Content**. Prüfen, ob auch „Emails or Text Messages“ passt |
| „Weiter mit Google“ angeht | Contact Info: **Name** |

**Wer bekommt was?** Google Firebase: Konto und Einträge, arbeitet in deinem Auftrag, Datenbank in Frankfurt. Open Food Facts: Suchwort oder Barcode. OpenFreeMap: Kartenausschnitt, erst nach einem Tipp. GitHub: beim Laden der Datei für die Foto-Erkennung. Alle sehen dabei die IP-Adresse, die App nutzt sie für nichts.

## 8. Weitere Fragen

**Medizinprodukt** („App Compliance“, „Regulated Medical Devices“). Pflicht für alle Apps in „Health & Fitness“. Antwort: **No.** Stand: fertig.

**Verschlüsselung** („Export Compliance“). Mantaro benutzt nur die Verschlüsselung, die im iPhone schon drin ist. Dafür will Apple keine Papiere. Stand: Im Projekt muss `ITSAppUsesNonExemptEncryption` auf `NO` stehen, dann fragt Apple nicht jedes Mal. Fragt Apple doch:

- Welche Verschlüsselung? **None of the algorithms mentioned above** (Wortlaut ungeprüft, gemeint ist: nur die von Apples System).

**Fremde Inhalte** („Content Rights“): **Ja, und ich habe die Rechte.** Die App zeigt Lebensmittel von Open Food Facts und Karten von OpenStreetMap. Beide erlauben das, wenn sie genannt werden. Stand: fertig.

**Nur für Korea, China, Vietnam:** leer lassen, dort gibt es die App nicht.

**Barrierefreiheit** („App Accessibility“). Noch freiwillig. Apple schreibt, dass es später Pflicht wird. Ankreuzen darfst du etwas nur, wenn man damit **alles Wichtige** schafft: Einrichten, Anmelden, Training, Einstellungen. Stand: fehlt, muss auf dem iPhone geprüft werden.

| Schild | Vorschlag | Was dafür noch fehlt |
|---|---|---|
| Dark Interface | wahrscheinlich ja | auf dem iPhone ansehen: Es darf nirgends hell aufblitzen, auch nicht beim Start |
| Reduced Motion | wahrscheinlich ja | die App achtet schon darauf, auf dem iPhone prüfen |
| Larger Text | noch nicht | Text muss auf 200 Prozent gehen. Muss auf die Einstellung vom iPhone hören |
| Sufficient Contrast | noch nicht | Kontrast messen, vor allem auf Glas |
| Differentiate Without Color Alone | noch nicht | in Grau durchgehen, vor allem Körperkarte und Kurven |
| VoiceOver, Voice Control | noch nicht | alle wichtigen Wege einmal mit VoiceOver gehen |
| Captions, Audio Descriptions | nein | es gibt keine Videos |

Kreuz lieber wenig an. Falsche Angaben sind verboten (Regel 2.3).

## 9. Prüfer von Apple

„App Review Information“. **Stand: Text fertig, Testkonto und Kontakt nur du.**

- **Kontakt:** Name, E-Mail und Telefon mit `+49`. Das sieht nur Apple.
- **Sign-in required:** Haken setzen und das Testkonto eintragen, damit Apple auch „Freunde“ prüfen kann.

**Testkonto anlegen:** neues Konto in der App mit einer zweiten Adresse, Link in der Mail antippen, einmal einrichten, ein paar erfundene Trainings eintragen, „Freunde“ einschalten mit dem Spitznamen `Test`. Passwort nie ändern, Konto nie löschen. **Das Passwort steht nur bei Apple, nie in diesem Projekt.**

Der Text für „Notes“ liegt in [`hinweise-fuer-pruefer.txt`](appstore/texte/hinweise-fuer-pruefer.txt). Er ist englisch und erklärt, wie man alles ohne Konto ausprobiert, wofür Standort, Apple Health und Kamera da sind und wie man ein Konto löscht. Der Weg ohne Konto wurde am 26. Dezember auf der Website nachgespielt. **Vor dem Einreichen auf dem iPhone Wort für Wort nachgehen**, vor allem den Weg zu Apple Health.

Zeig den Prüfern immer alles. Eine Funktion zu verstecken und erst nach der Prüfung einzuschalten ist verboten (Regel 2.3.1) und kann das Konto kosten. **Das gilt auch für die Schalter in der Admin-App:** Bezahlen und KI-Coach für das iPhone erst einschalten, wenn Apple eine Version geprüft hat, in der beides zu sehen und beschrieben war.

## 10. Apple Health, Standort, Kamera

Das iPhone fragt den Nutzer jedes Mal selbst. Dabei steht ein Satz aus der App. Ohne diese Sätze stürzt die App ab. **Stand: Texte fertig, im Projekt prüfen.**

| Schlüssel im Projekt | Satz |
|---|---|
| `NSHealthShareUsageDescription` | `Mantaro liest Schlaf, Puls, Schritte, Trainings und Gewicht. Daraus schätzt der Coach, wie erholt du bist, und du musst weniger von Hand eintragen.` |
| `NSHealthUpdateUsageDescription` | `Mantaro trägt deine Trainings und dein Gewicht in Apple Health ein, wenn du das einschaltest.` |
| `NSLocationWhenInUseUsageDescription` | `Mantaro misst damit Strecke, Tempo und Weg deiner Läufe. Nur während du einen Lauf aufzeichnest.` |
| `NSCameraUsageDescription` | `Mit der Kamera zählt Mantaro Wiederholungen, liest Barcodes und erkennt Essen. Die Bilder bleiben auf deinem iPhone.` |

Regeln von Apple für Gesundheitsdaten, die wir einhalten müssen:

- Im Text heißt es immer **Apple Health**, nie HealthKit.
- Erst fragen, wenn der Nutzer es braucht, nicht gleich beim Start.
- Vor dem Verbinden sagen, was gelesen wird und dass es ins Konto kommt.
- Daten nie für Werbung benutzen, nie verkaufen, keine falschen Werte hineinschreiben.
- Gesundheitsdaten nicht in iCloud speichern. Mantaro benutzt iCloud nicht. **Offen:** Die normale Sicherung vom iPhone kann auch die Daten der App enthalten. Ob Apple das meint, steht dort nicht.
- Kein eigener Bildschirm, der wie die Abfrage von Apple aussieht.

**Standort bei ausgeschaltetem Bildschirm** (Regel 2.5.4): erlaubt, weil der Nutzer den Lauf selbst startet. Nötig ist „Beim Verwenden der App“, **nicht** „Immer“. Nach dem Lauf muss die Aufzeichnung wirklich aufhören.

## 11. Abos

**Zum Start gibt es keine Abos, alles ist frei.** Dieser Teil gilt, wenn du Bezahlen einschaltest. In der iPhone-App dürfen Abos **nur über Apple** laufen. Stand: Texte fertig, Technik fehlt.

**Gruppe:** eine einzige, damit niemand zwei Abos auf einmal kauft. Interner Name `Mantaro Abo`, sichtbarer Name `Mantaro Abo`.

| Stufe | Kennung | Name (höchstens 30) | Beschreibung (höchstens 45) | Dauer | Preis |
|---|---|---|---|---|---|
| 1 | `app.mantaro.pro.monat` | `Mantaro Pro Monat` | `Alles aus Plus, dazu Kamera und Foto` | 1 Monat | 5,99 € |
| 1 | `app.mantaro.pro.jahr` | `Mantaro Pro Jahr` | `Alles aus Plus, dazu Kamera und Foto` | 1 Jahr | 49,99 € |
| 2 | `app.mantaro.plus.monat` | `Mantaro Plus Monat` | `Mehr Pläne, GPS-Läufe und der ganze Coach` | 1 Monat | 2,99 € |
| 2 | `app.mantaro.plus.jahr` | `Mantaro Plus Jahr` | `Mehr Pläne, GPS-Läufe und der ganze Coach` | 1 Jahr | 24,99 € |

- Stufe 1 ist die mit den meisten Funktionen. So stuft Apple beim Wechseln richtig hoch und runter.
- Im Namen gehen keine Umlaute und Sonderzeichen, darum „Jahr“ statt „jährlich“.
- Kennungen lassen sich nie mehr ändern und müssen zum Code passen.
- **Gratis testen:** „Introductory Offer“, „Free Trial“, **1 Week**. Jeder bekommt das nur einmal in der Gruppe.
- Zu jedem Abo will Apple ein Bild von der Seite, auf der man es kauft.
- Das erste Abo muss zusammen mit einer neuen Version der App eingereicht werden.
- In die Beschreibung kommt dann der Absatz aus [`beschreibung-abo.txt`](appstore/texte/beschreibung-abo.txt).

**Was bekommst du?** In der EU behält Apple 26 Prozent. Mit dem „Small Business Program“ sind es **15 Prozent**. Dafür musst du dich einmal extra anmelden. Es gilt für alle unter 1 Million US-Dollar im Jahr.

**Das muss auf der Kaufseite stehen** (Regel 3.1.2 und Vertrag):

| Pflicht | In der App jetzt |
|---|---|
| Name des Abos | ja, Plus und Pro |
| Wie lange es läuft | ja, Monat oder Jahr |
| Was man dafür bekommt | ja, Liste |
| Voller Preis, groß und klar. Der Betrag, der abgebucht wird, muss am größten sein | ja. „entspricht … im Monat“ darf nur klein daneben |
| Bei Gratis-Zeit: wie lange, und was es danach kostet | ja: „14 Tage kostenlos, danach 5,99 €“. In App Store Connect bei allen vier Abos ein Einführungsangebot „Kostenlos, 2 Wochen“ anlegen, sonst zeigt die App keine Gratis-Zeit |
| Käufe wiederherstellen | ja, Knopf ist da |
| Links zu AGB und Datenschutz, auf der Seite und im Store | ja |
| Bezahlt wird über Apple, so kündigst du | **fehlt**, dort steht noch Google |

**Zwei Dinge gehen in der iPhone-App nicht**, sobald es Abos gibt:

- **Rabattcodes aus der Admin-App.** Apple verbietet eigene Codes, die etwas freischalten. Dafür gibt es „Offer Codes“ von Apple. In der iPhone-App ist das Feld schon versteckt.
- **Ein Monat Plus fürs Einladen von Freunden.** Auch das schaltet etwas ohne Apple frei. Vorher abschalten oder über „Offer Codes“ lösen. Solange alles frei ist, zeigt die App das nicht.

Wer auf der Website ein Abo hat, darf es in der iPhone-App benutzen. Die App darf aber nicht darauf hinweisen, dass es woanders auch zu kaufen ist.

## 12. Regeln: Wo Apple Nein sagen könnte

Der Text der Regeln ist vom 16. Oktober 2026.

| Regel | Was Apple will | Mantaro | Stand |
|---|---|---|---|
| **4.2** Mehr als eine Website | „elevate it beyond a repackaged website“ | Apple Health, Läufe bei ausgeschaltetem Bildschirm, Erinnerungen, Kamera, läuft ohne Internet. Apples eigene Leiste ist geplant | **größtes Risiko.** fehlt: Die Teile vom iPhone müssen beim Einreichen drin sein und in den Hinweisen stehen |
| **2.3.10** Keine anderen Plattformen | keine Namen von anderen Handy-Systemen in App und Store | aus App und Rechtstexten entfernt | fertig |
| **2.1** Fertig und stabil | auf dem Gerät getestet, keine leeren Seiten, Testkonto | lief noch nie auf einem iPhone | **fehlt**, Test nur du |
| **3.1.1** Kaufen nur über Apple | keine eigenen Codes | zum Start gibt es nichts zu kaufen | fertig, ändert sich mit Abos |
| **3.1.2** Abos klar erklären | siehe Punkt 11 | Seite ist da, mit Text für Google | fehlt, erst mit Abos nötig |
| **4.8** Anmelden | mit „Weiter mit Google“ muss es auch einen Weg geben, der die E-Mail verbergen kann | nur E-Mail und Passwort, Google ist aus | fertig. **Google in der iPhone-App auslassen** oder „Mit Apple anmelden“ dazubauen |
| **5.1.1 (i)** Datenschutz | Link im Store und leicht in der App zu finden | beides da | fehlt: Text für iPhone und Apple Health |
| **5.1.1 (ii), (iv)** Einwilligung | freiwillig, leicht zu widerrufen, nichts erzwingen | die Zustimmung zu Gesundheitsdaten ist freiwillig, Widerruf in den Einstellungen | fertig |
| **5.1.1 (v)** Konto | ohne Konto nutzbar, Löschen in der App | geht beides. Beim Löschen mit Abo muss die App sagen, dass es bei Apple weiterläuft | fertig, der Abo-Satz nennt noch Google |
| **5.1.1 (ix)** Sensible Bereiche | Gesundheitswesen und Dienste mit sensiblen Daten soll eine Firma einreichen, keine Einzelperson | Mantaro ist Sport, keine Medizin, und geht ohne Gesundheitsdaten | **Risiko, nicht lösbar vorab.** Fragt Apple nach, ehrlich antworten |
| **5.1.2 (i)** KI von anderen | klar sagen, wohin Daten gehen, vorher fragen | KI-Coach ist in der App aus | fertig, vor dem Einschalten prüfen |
| **5.1.3** Gesundheitsdaten | keine Werbung, genau sagen, was gelesen wird, nichts Falsches eintragen, nicht in iCloud | siehe Punkt 10 | fehlt: Text vor dem Verbinden fürs iPhone |
| **1.4.1** Medizin | keine Messungen versprechen, die nicht stimmen. An den Arzt erinnern | Hinweis im Store und in der App. Sauerstoff kommt aus Apple Health, die App misst ihn nicht | fertig. Der Coach soll weiter von „Schätzung“ sprechen |
| **1.2** Inhalte von Nutzern | melden, sperren, filtern, Kontakt | Spitznamen melden und sperren geht. Kontakt steht im Impressum | nur du: Impressum. Meldungen in der Admin-App ansehen |
| **2.5.4** Im Hintergrund | nur für den echten Zweck | nur während eines Laufs | fehlt: auf dem iPhone prüfen, dass es danach aufhört |
| **4.2.3** Große Downloads | Größe nennen und vorher fragen | „etwa 80 MB“ steht vor dem Laden der Foto-Erkennung | fertig |
| **4.10** Eingebautes nicht verkaufen | Kamera und Apple-Dienste selbst darf man nicht verkaufen | in Pro stecken Zählen mit der Kamera und Werte aus Apple Health im Coach. Verkauft wird die Auswertung, nicht die Kamera | kleines Risiko, erst mit Abos |

Sagt Apple Nein, steht der Grund in App Store Connect. Kopier ihn vollständig in den Chat. Meist reicht eine Änderung oder eine ehrliche Erklärung. Schick nicht einfach dasselbe noch einmal.

## 13. Einreichen

1. Version über TestFlight aufs iPhone laden und alles durchgehen.
2. Punkte 3 bis 10 eintragen.
3. Unter „Build“ die Version auswählen.
4. „Add for Review“, dann „Submit for Review“.
5. Sagt Apple Ja, tippst **du** auf „Release“. Erst dann ist die App für alle da.

Neue Apps müssen mit Xcode 26 oder neuer gebaut sein.

## 14. Quellen

Alle gelesen am 26. Dezember 2026, englische Fassung.

- Regeln: [App Review Guidelines](https://developer.apple.com/app-store/review/guidelines/), [Konto löschen](https://developer.apple.com/help/app-review/guideline-reference/5-1-1-account-deletion), [Vertrag](https://developer.apple.com/support/terms/apple-developer-program-license-agreement/) (Abos: Schedule 2, Punkt 3.8. Apple Health: 3.3.3 H)
- Felder und Längen: [App](https://developer.apple.com/help/app-store-connect/reference/app-information/app-and-compliance-information), [Version](https://developer.apple.com/help/app-store-connect/reference/app-information/platform-version-information), [App anlegen](https://developer.apple.com/help/app-store-connect/create-an-app-record/add-a-new-app), [Kategorien](https://developer.apple.com/app-store/categories/), [Länder](https://developer.apple.com/help/app-store-connect/manage-your-apps-availability/manage-availability-for-your-app-on-the-app-store), [Steuer-Kategorie](https://developer.apple.com/help/app-store-connect/manage-app-information/set-a-tax-category/)
- Bilder: [Größen](https://developer.apple.com/help/app-store-connect/reference/app-information/screenshot-specifications), [Symbol](https://developer.apple.com/design/human-interface-guidelines/app-icons)
- Alter: [Fragen und Stufen](https://developer.apple.com/help/app-store-connect/reference/app-information/age-ratings-values-and-definitions), [Einstellen](https://developer.apple.com/help/app-store-connect/manage-app-information/set-an-app-age-rating), [Pflichten in anderen Ländern](https://developer.apple.com/news/?id=f5zj08ey), [Declared Age Range](https://developer.apple.com/documentation/declaredagerange)
- Datenschutz: [Datenarten](https://developer.apple.com/app-store/app-privacy-details/), [Eintragen](https://developer.apple.com/help/app-store-connect/manage-app-information/manage-app-privacy), [Datei im Projekt](https://developer.apple.com/documentation/bundleresources/describing-use-of-required-reason-api)
- Weitere Fragen: [Medizinprodukt](https://developer.apple.com/help/app-store-connect/manage-app-information/declare-regulated-medical-device-status), [Verschlüsselung](https://developer.apple.com/help/app-store-connect/reference/app-information/export-compliance-documentation-for-encryption), [Schlüssel dafür](https://developer.apple.com/documentation/bundleresources/information-property-list/itsappusesnonexemptencryption), [Barrierefreiheit](https://developer.apple.com/help/app-store-connect/manage-app-accessibility/overview-of-accessibility-nutrition-labels)
- Händler: [Apple zum DSA](https://developer.apple.com/help/app-store-connect/manage-compliance-information/manage-european-union-digital-services-act-trader-requirements), [§ 112 BGB](https://www.gesetze-im-internet.de/bgb/__112.html) (nur als Suchtreffer gelesen)
- Apple Health: [Daten schützen](https://developer.apple.com/documentation/healthkit/protecting-user-privacy), [Gestaltung und Namen](https://developer.apple.com/design/human-interface-guidelines/healthkit)
- Abos: [Kaufseite und Regeln](https://developer.apple.com/app-store/subscriptions/), [Felder](https://developer.apple.com/help/app-store-connect/reference/in-app-purchases-and-subscriptions/auto-renewable-subscription-information), [Namen und Längen](https://developer.apple.com/help/app-store-connect/reference/in-app-purchases-and-subscriptions/in-app-purchase-information), [Gratis testen](https://developer.apple.com/help/app-store-connect/manage-subscriptions/set-up-introductory-offers-for-auto-renewable-subscriptions), [Einreichen](https://developer.apple.com/help/app-store-connect/manage-submissions-to-app-review/submit-an-in-app-purchase), [Anteil in der EU](https://developer.apple.com/support/apps-in-the-eu), [Small Business Program](https://developer.apple.com/app-store/small-business-program/)
- Termine: [Anstehende Pflichten](https://developer.apple.com/support/upcoming-requirements/)
