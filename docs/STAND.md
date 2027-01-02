# Stand vom 1. Januar 2027

| Wo | Version |
|---|---|
| Echte Website | 33, seit dem 25. Dezember |
| Testseite `/test/` | 36 (1.0), zuletzt am 2. Januar mit Gerichten, Essensvorschlägen, Kamera-Coach und neuer Person |
| Zweig `werkstatt` | 36, für Nutzer „Version 1.0“, auf der Testseite. Auf GitHub gesichert (Entwurf Nr. 1, nie zusammenführen) |

## Der große Auftrag

App fehlerfrei machen, als iPhone-App in Apples App Store bringen (Android liegt still), sehr guter Datenschutz und gute AGB, Bezahlen vorbereiten, richtiges Tutorial, Name Mantaro, später Englisch, dazu ein Skill, der jeden Tag ein Video schneidet.

## Wichtig zuerst

**Version 36 liegt auf der Testseite.** Beispiel-Konto mit Pro und Daten: `/test/?beispiel`, zurück mit `/test/?neu` oder in den Einstellungen (`werkstatt/beispiel.js`, Test `neu33/beispiel.py`). Die echte Website braucht ein eigenes Ja. Er will vorher eine kurze Liste alles Neuen mit Bildern. Achtung: `veroeffentlichen.sh test` lädt auch `recht/`, `fb/`, `zxing/` und `figur/` hoch, die Rechtstexte der echten Website ändern sich also schon dabei. Darum bald danach auch `echt`.

**Fehler, der online noch da ist (Version 33):** Wer ein Konto anlegt, die E-Mail nicht bestätigt und die App neu öffnet, bleibt bei „Einen Moment“ hängen. Version 34 behebt es.

**Neue Richtung (2. Januar):** nur noch iPhone-App, keine Web-Version mehr. Apple-Mitgliedschaft nach den Ferien. Version 36 muss nicht mehr auf die echte Website. Die neuen Firebase-Regeln passen erst, wenn dort nicht mehr Version 33 läuft. Näheres in `docs/ENTSCHEIDUNGEN.md`.

**Offene Entscheidungen des Nutzers:** siehe `docs/RECHT-LISTE.md` (Impressum, Mindestalter, Werte der Uhr, Markenregister).

## Fertig in Version 36 (sichtbar als 1.0)

- Erster Start: 5 Folien (Plan, Kamera-Trainer, Handstand, Essen, Uhr; Bilder aus `werkstatt/mensch/folien.py`), Einwilligung ohne Verzögerung, 4 Fragen mit „Was hast du zu Hause?“ vor dem Plan
- Apple Health: Frage beim Einrichten (iPhone-App), Werte kommen von selbst beim Öffnen und alle 10 Minuten. Die Testseite spielt es mit Beispielwerten nach (`HPROBE`), die echte Website behält Kurzbefehl und Export
- Sichtbare Version zählt ab dem App Store 1.0, 1.1, 2.0 (`VER`), `APP_VER` bleibt die ganze Zahl für Updates
- „Das ist neu“ verkauft: Nutzen statt Technik, höchstens fünf Punkte, Rest als „Kleine Fehler behoben“
- Einstellungen und Listen als ruhige Zeilen mit Pfeil, Varianten nur mit Prozent in Grün und Rot, Haken und Brummen nach jedem Satz, flaches Wasserglas, weiche Ecken wie bei Apple, Person mit mehr Punkten

## Dazu am 1. Januar, auf der Testseite

Wunsch: Diagramme nie verstecken, die wichtigste Zahl steht dabei, Einzelheiten kommen erst beim Antippen, kurze Texte.

- Baustein `dk(k, name, wert, diagramm, mehr)` in `index.html`: Karte mit Name und wichtigstem Wert, das Diagramm immer sichtbar, `mehr` klappt auf (gleicher Speicher wie `falt`, `set.st_<k>`).
- Statistik: Ziel, Kalender, Wochenrückblick (Säulen gegen die Woche davor), Muskelring, Monatsziele, Rang, Gewicht, Schlaf, Laufen und Maße stehen offen da. Ohne Werte oder gesperrt bleibt eine Zeile. Die doppelte Rekord-Liste ist weg.
- Plan und Heute: „Diese Woche“ ist immer da. Rekorde: kleine Kurve in jeder Zeile.
- Coach: BMI steht offen unter „Körper“, Form, Gleichgewicht und Leichte Woche zeigen nur das Wichtigste, lange Texte sind gekürzt oder eingeklappt.
- iPhone-Prüfung: Apple Health war im frischen Simulator nicht wach, jetzt wird es vorher geöffnet und einmal neu versucht. Am 1. Januar lief alles grün durch.

## Liste „App-Verbesserungen“ (PDF vom 1. Januar), eine Aufgabe nach der anderen, nach jeder zeigen

1. Schneller Fix: **fertig, auf der Testseite.** Sie beginnt wieder ganz von vorn und abgemeldet (`NR` in `werkstatt/testseite.js`). „Essen & Trinken“ steht nicht mehr auf „Heute“. Die Einrichtung fragt auf einer eigenen Folie nach dem Geburtsdatum (`prof.geb`, nur gespeichert, wenn es eins gibt). `prof()` rechnet daraus das Alter, wer nur das Alter eingetragen hatte, behält es.
2. Figur und Übungen: **fertig, auf der Testseite.** Neuer Körper für Mann und Frau mit echten Muskeln, Haut und Haaren. Beim Klimmzug beult sich nichts mehr aus. Farben am Körper und Schilder unter der Übung kommen beide aus `werkstatt/mensch/muskeln.txt`. Frogstand: beide Knie auf den Oberarmen, beide Füße in der Luft. Alle 123 Übungen für beide durchgesehen, repariert wurden vor allem Mountain Climbers, Burpees, Aufstehen auf einem Bein und der Aufschwung zum Handstand. Auf einem echten iPhone noch nicht angesehen.
3. Essen als Gerichte: **fertig, auf der Testseite.** 130 Gerichte mit Zutaten (`GER_TXT`), Inhaltsangaben je Zutat (`DRIN_TXT`). Ein Gericht ist ein Eintrag mit Zutatenliste `z`, alte Versionen lesen es wie ein normales Essen. Eigene Gerichte liegen in `myFood` mit `z`. Test `neu33/gerichte.py`.
4. Coach mit Essensvorschlägen: **fertig, auf der Testseite.** Gehört zu Pro (`nutriCoach`). Rechnet mit offenen Kalorien und Eiweiß, Ziel, Gewicht, Training des Tages und dem, was in den letzten 3 Tagen gegessen wurde. Vorlieben `set.es_*`, Daumen `set.ed_*`, beides gilt als Gesundheitsdaten und fällt beim Widerruf weg. Der KI-Coach bekommt die Unverträglichkeiten noch nicht, das gehört zum KI-Coach-Tag. Test `neu33/essenscoach.py`.
5. Treuepreis: **entschieden (2. Januar):** feste Preise zum Start, Test erst ab etwa 100 zahlenden Kunden. Apple senkt nicht von selbst je Kunde, es ginge nur mit Aktionsangeboten, die man selbst antippt.

Dazu im Chat gewünscht:

- Kamera-Coach für Skills: **fertig, auf der Testseite.** Gehört zu Pro (`kamera`). Siehe „Kamera-Coach“ in `docs/TECHNIK.md`. Nur mit der 3D-Person geprüft, nie mit echten Menschen.
- Widgets: **fertig**, auf GitHubs Mac gebaut und im Simulator auf dem Startbildschirm geprüft (1. Januar). Nie auf einem echten iPhone. Anleitung in der App unter Einstellungen, Training (nur iPhone).
- Anmelden mit Apple und Google: **fertig, unsichtbar**, bis `APPLE_ID` und `GOOGLE_IOS` gesetzt sind. Nie mit echtem Apple oder Google gelaufen.
- E-Mail-Bestätigung, Anmeldung auf jeder privaten Seite, Nachricht bei Abstürzen: **fertig.** Der Nutzer muss noch die neuen Datenbank-Regeln in Firebase einfügen. Für die Nachricht aufs Handy braucht es den Kauf-Dienst bei Cloudflare.
- Dranbleiben und Nachrichten: Vorschlag ist beim Nutzer (gleiches Blatt). Gebaut wird erst nach der Antwort.
- Lücke geschlossen: Wer abgemeldet trainiert und sich wieder anmeldet, wird gefragt, ob es ins Konto soll (`gastMerk`, `gastNeu`, `gastHol`, Test `neu33/gast.py`). Es kommt nur dazu, nichts wird überschrieben.
- Ganzer Code als Paket: `python3 werkstatt/code-paket/packen.py <ordner>`.

## Fertig in Version 34

- **Name und Logo:** Mantaro, vier Symbole zur Wahl. Speicher, Firebase und Adressen heißen technisch weiter Heimtraining.
- **Aussehen:** schwarz und weiß mit wählbarer Akzentfarbe, 12 Hintergründe, Glas nur an Leisten oder überall. Schrift Geist, Diagramme in festen Farben, geprüft in Schriftgrößen von 100 bis 200 Prozent.
- **Start:** Logo-Animation, fünf Folien, drei Fragen, der Coach baut sichtbar den Plan, danach einmal der Abo-Vorschlag. Ohne Konto möglich.
- **Ruhiger:** „Heute“ mit drei Kreisen und dem Training, Rest klappt auf, Bereiche lassen sich ausblenden, kleiner Text ist weg.
- **3D-Person** (`figur/`): macht Übungen vor, drehbar, mit Schritten und Fehlern.
- **Varianten** von Übungen mit berechneter Schwierigkeit. Die Faktoren sind teils gemessen, teils geschätzt.
- **Fenster** folgen dem Finger und lassen sich jederzeit umkehren.
- **Joggen:** „Dein Ziel“ erklärt sich, großer Knopf zum Aufzeichnen.
- **Gesundheitsdaten freiwillig**, jederzeit widerrufbar. Alle Nutzer werden einmal neu gefragt.
- **Rechtstexte** auch für iPhone, Apple Health und App Store.
- **19-Punkte-Liste** aus dem Video: `werkstatt/tests/neu33/liste19.py`.
- **iPhone-App** (`ios-app/`): baut auf GitHubs Mac, Apples Leiste und Menü sind verdrahtet. Anleitung `docs/IPHONE.md`, Store-Texte `docs/APPSTORE.md`.
- **Im iPhone-Simulator geprüft (27.12.):** Leiste, Menü, App-Symbol, Lauf im Hintergrund und nach einem Abbruch, Abo-Preise, Kauf mit Test-Laden, Zustimmung der Eltern, Apple Health lesen und eintragen. Der erste Kauf in einem frischen Simulator hängt oft, darum läuft im Test einer zum Aufwärmen vorweg. Ab iOS 27 ersetzt eine neue Health-Abfrage die alte, deshalb fragt `Health.frage` erteilte Rechte wieder mit an.

## Fertig in Version 33

- Alles aus Version 32: Einwilligung am Anfang, Einrichtung mit eigenem Plan, Führung durch die App, Hilfe-Seite, Laufen mit Karte, neue Rechtstexte (`recht/`).
- **Abgleich zwischen Geräten neu:** Eintrag für Eintrag statt alles oder nichts, siehe `docs/TECHNIK.md`.
- **Der Fall aus Version 30 ist durchgespielt:** zwölf Abläufe mit iPhone und iPad, danach war überall alles da. Hat Version 30 das Gerät überschrieben, holt Version 33 die automatische Kopie zurück (`rettV30`).
- **Rund 150 Fehler behoben** in zehn Bereichen (Daten, Rechnen, Konto, Coach, Android, Essen, Laufen, Training, Oberfläche, Master-App). Die ausführliche Liste steht in den Nachrichten der Sicherungen: `git log 4ba9199..HEAD`.
- **Android:** Test-App und Release-Paket bauen, siehe `docs/ANDROID.md`.
- **Play Store:** alle Antworten, Texte und Bilder fertig, siehe `docs/PLAYSTORE.md`.
- **Wünsche vom 25. Dezember:** Krähe heißt Frogstand, Skill-Tage stehen im Wochenplan, solange der normale Plan pausiert, Suppen zählen als Trinken.
- **Anmelden mit Google:** Website, Master-App und Android-App. Bleibt unsichtbar, bis die Web-Client-ID in `GOOGLE_ID` steht (`index.html` **und** `admin/index.html`, dann `bauen.py`). Schritte für den Nutzer: `docs/SELBER-MACHEN.md`, 4a. Mit dem echten Google noch nie gelaufen.
- **Master-App** (`admin/`): komplett geprüft, Anleitung `docs/MASTER-APP.md`.
- **Freunde:** melden, sperren, neuer Code, „Diese Leute sehen dich“ (Google verlangt Melden und Sperren).
- **Bezahlen:** Kauf-Dienst `server/kauf` mit Anleitung, Karte in der Admin-App. Alles ausgeschaltet.
- **Tagesvideo:** Skill `tagesvideo`, 36 Themen, siehe `docs/VIDEOS.md`. Buffer verlangt 18 Jahre.
- **Anleitung für den Nutzer:** `docs/SELBER-MACHEN.md`.

## Als Nächstes, in dieser Reihenfolge

1. [x] Version 33 auf der Testseite.
2. [x] Version 33 auf der echten Website, nach dem Ja des Nutzers am 25. Dezember.
3. [x] Neue Regeln in Firebase eingetragen (laut Nutzer am 25. Dezember, von außen nicht prüfbar. Erkennbar an „Diese Leute sehen dich“ bei Freunde). Die Datei mit Admin-Adresse hat er im Chat bekommen, Vorlage: `werkstatt/regeln/firestore.rules.vorlage`.
4. [ ] Version 36 zeigen, nach dem Ja Testseite, nach dem nächsten Ja echte Website.
5. [ ] Impressum in der Master-App ausfüllen.
6. [ ] iPhone-App per Kabel aufs iPhone oder über TestFlight (`docs/IPHONE.md`).
7. [ ] Apple-Mitgliedschaft (99 US-Dollar im Jahr), dann `docs/APPSTORE.md` von oben nach unten.
8. [ ] App auf Englisch.
9. [ ] Umzug aus dem öffentlichen GitHub (`docs/UMZUG.md`).
10. [ ] KI-Dienst bei Cloudflare (`server/ki/README.md`), an einem anderen Tag. Der Nutzer legt ein kostenloses Konto an und verbindet „Cloudflare“ in Claude.
11. [ ] Zurückgestellt: Anmelden mit Google (`docs/SELBER-MACHEN.md`, 4a).
12. [ ] Bezahlen, viel später. Im Kauf-Dienst fehlt der Teil für Apple (`ios-app/teile/README.md`).

## Nicht geprüft

- Kein Test auf einem echten Handy, weder iPhone noch Android.
- Rechtstexte hat niemand geprüft, der sich mit Recht auskennt.

## Bekannte Kleinigkeiten

- Solange irgendwo noch Version 30 läuft, kann dort einzelnes Gelöschtes zurückkommen. Alle Geräte bald einmal öffnen.
- Die Einstellungen im Konto dürfen 1 MiB groß werden. Bei sehr fleißiger Nutzung sind es nach fünf Jahren etwa 0,85 MiB (geschätzt), dann braucht es eine Aufteilung.
- Hat jemand seine E-Mail nie bestätigt und meldet sich mit derselben Adresse über Google an, verfällt das alte Passwort. So macht es Firebase, „Passwort vergessen?“ hilft.
- Puls-Schwankung (HRV) misst Android anders als Apple. Wer wechselt, braucht einige Tage, bis der Vergleich stimmt.
- Einladungs-Monate, die vor Version 33 entstanden sind, enden mit dem Testmodus.
- Gemeldete KI-Antworten löscht der Admin von Hand, sie sind in der Zahl nicht begrenzt.
