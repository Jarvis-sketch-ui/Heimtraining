# Technik

## Bausteine

- **App:** eine Datei, `index.html`, ohne Framework. Vorn CSS, dann `glas.js` (WebGL-Glas), dann das Hauptprogramm. Namen im Code sind deutsch.
- **Daten:** `S.cfg` (Plan, Einstellungen, Läufe, Essen), `S.m` (Trainingssätze je Monat), `S.hk` (Uhr-Werte). Lokal in `localStorage`, mit Konto in Firestore. `persist()` speichert lokal, `markDirty()` merkt für die Cloud vor, `touchCfg()` macht beides und zeichnet neu.
- **Vergangene Tage:** `S.cfg.set.tage` hält je Tag fest, was geplant war (`p` = Listen `id:übung:sätze`, `t` = Monat, Tag, Kürzel; `0` nichts geplant, `!` krank, `-` vor der Einrichtung). `tageFest()` schreibt fehlende Tage fest, bevor etwas den Plan ändert, beim Abgleich zählt jeder Tag einzeln (`tag/…` in `flach`). Serie, Kalender, Abzeichen und Punkte rechnen für alte Tage nur damit.
- **Knöpfe:** `data-a="name"` ruft `A.name(d)` auf. Seiten stehen in `views`, Fenster von unten in `openSheet({kind})` und `SHX`.
- **Firebase** (`heimtraining-d3218`, Frankfurt): Anmeldung mit E-Mail oder Google, Firestore. Sammlungen: `users/{uid}/docs` (cfg, m-JJJJ-MM, hk), `users/{uid}/routes`, `config`, `subs`, `promo`, `pub`, `fcodes`, `rewards`, `watch`, `meta`, `zugang/{besitzer}/von/{gast}` (wer wessen Freunde-Profil sieht, dazu Sperren), `namen` (gesperrte Spitznamen, schreibt der Admin), `meldungen` (gemeldete KI-Antworten und Spitznamen, ohne den, der meldet, liest nur der Admin). Die Testseite nutzt dieselben mit `test_` davor. Der Web-Schlüssel im Code ist öffentlich und das ist richtig so, geschützt wird über die Regeln.
- **Abo-Eintrag** (`subs/{uid}`): Das eigentliche Abo steht in `tier`, `until`, `test`. Geschenke vom Admin stehen zusätzlich in `gTier` und `gBis`, Einladungs-Monate in `refBis` (dazu `refVon`, `refEin`). Nur diese gelten nach dem Testmodus weiter, die Regeln schützen sie. `aboGilt()` in index.html rechnet aus, was gerade gilt, `darf()` in server/ki und `rechne()` in server/kauf rechnen genauso. Der Kauf-Dienst schreibt nur das eigentliche Abo (dazu `play: true`), Geschenke und Einladungs-Monate fasst er nie an. Seine Sammlungen `kaeufe` und `kaufkonto` kann keine App lesen.
- **Admin:** `admin/index.html`, wer Admin ist, entscheidet nur die Regel in Firestore. Jedes Speichern geht durch `schreib()` (Transaktion: liest neu, schreibt nur das Geänderte, ohne Netz sofort eine Meldung), Einstellungen durch `saveCfg()`. Anleitung für den Besitzer: `docs/MASTER-APP.md`, Test mit Emulator und echten Regeln: `werkstatt/tests/neu33/master.py`.
- **KI-Coach:** `server/ki` (Cloudflare Worker mit Workers AI). Er prüft Anmeldung und Pro, begrenzt Fragen und hilft bei Krisenwörtern mit Notrufnummern. Die Android-App (Herkunft `https://localhost`) ist erlaubt, angezeigt wird der Chat dort erst mit `config/app.droid.ki` (Admin-App, Preise). Solange `droid.kauf` aus ist, braucht es dort kein Pro. Die Liste der Krisensätze steht wortgleich in `server/ki/src/krise.js` und `index.html` (`node werkstatt/ki-dienst/krise.mjs`).
- **Bilderkennung:** `ki/` läuft auf dem Gerät. Die großen Dateien merkt sie sich selbst (`ht-ki-1`), ihr Programm merkt sich `sw.js` (`ht-kip-1`), damit sie auch ohne Netz startet. Karte: MapLibre in `karte/`, Kacheln von OpenFreeMap, nur nach Zustimmung.
- **Läufe:** `LM` rechnet Strecke und Zeit, `RTE` speichert den Weg klein, einzeln unter `routes`.
- **Rechtstexte:** `werkstatt/recht/texte.py` ist die Quelle, `recht/*.html` das Ergebnis, die App zeigt dieselben Seiten. Name und Anschrift kommen aus der Admin-App (`config/app`, Feld `imp`). In die Texte gehören keine langen Striche, `bau.py` bricht sonst ab.
- **Eigene Kopien:** Firebase 10.12.2 liegt in `fb/`, der Barcode-Leser in `zxing/`. So fragt die Website beim Öffnen keinen fremden Server. `sw.js` hält `fb/` für den Start ohne Netz bereit (`ht-fb-1`, bei einer neuen Fassung `ht-fb-2`).
- **Fassungen:** Website (`HT_SITE`), private Artifact-Fassung (alles frei, ohne Firebase), Vorschau (`HT_DEMO`, Beispieldaten), Android (`HTNativ`).
- **Schutz:** CSP mit Prüfsummen, SRI, `esc()` für alle Eingaben, `rein()` für Sicherungen, `frRein()` für Daten von Freunden.

## Anmelden mit Google
- Schalter: `GOOGLE_ID` in `index.html` und `admin/index.html` (Web-Client-ID, öffentlich). Leer heißt: nirgends ein Knopf.
- Kein `signInWithPopup` oder `signInWithRedirect`, das lädt fremde Skripte und geht auf dem iPhone-Startbildschirm nicht zuverlässig. Die ganze Seite geht zu Google (`gStart`), kommt mit `#id_token` auf die eigene Adresse zurück und meldet mit `signInWithCredential` an ([Firebase, Option 5](https://firebase.google.com/docs/auth/web/redirect-best-practices)). Die Schutzregel (CSP) blieb unverändert.
- `ht-g` merkt sich `state`, den rohen `nonce`, Zweck, Zeit und uid, gilt einmal und 10 Minuten. `gPruef` vergleicht state, nonce, Aussteller, Empfänger und Ablauf, danach prüft Firebase die Unterschrift. Der Ausweis steht nur im Arbeitsspeicher (`GG.gc`).
- Zwecke: `an` anmelden, `verb` verbinden, `weg` Löschen bestätigen, `leer` ein gerade entstandenes leeres Konto wieder löschen.
- **Kein zweites leeres Konto:** Firebase legt bei einer neuen Google-Adresse sofort ein Konto an. Während der Anmeldung hält `FB.halt` den Beobachter an. `gFragen` prüft, ob das Konto neu oder leer ist, dann kommt „Neues Konto?“, bevor etwas geladen oder übernommen wird. `ht-gneu` merkt sich die offene Frage über einen Neustart. „Ich habe schon ein Konto“ löscht das leere Konto, aber nur, wenn unter `users` und `test_users` wirklich nichts liegt, und verbindet Google nach der Passwort-Anmeldung (`gNach`).
- Gleiche E-Mail wie ein Passwort-Konto: Firebase verbindet beides bei Gmail-Adressen, die uid bleibt. War die E-Mail nie bestätigt, verfällt dabei das Passwort. Bei anderen Adressen verlangt Firebase einmal das Passwort, danach verbindet die App.
- **Jeden Ausweis möglichst nur einmal benutzen:** Mit nonce kann Firebase denselben ein zweites Mal ablehnen („Duplicate credential received“, `auth/missing-or-invalid-nonce`), der Emulator tut das nicht. Darum fragt die App nach einer gelungenen Bestätigung 3 Minuten lang nicht noch einmal (`gFrisch`), auch nicht vor dem Löschen. Nur `gNach` benutzt ihn ein zweites Mal. Lehnt Firebase ab, steht in den Einstellungen „Fast fertig: Tippe hier auf „Verbinden““.
- Die Admin-App schreibt beim Anmelden auch `ht-gneu`: Ist die App im selben Browser offen, meldet Firebase sie mit an, und sie soll dann erst fragen.
- Android: `GooglePlugin` holt den Ausweis über den Credential Manager, danach derselbe Weg (`gFertig`). Google sperrt die Anmeldung in eingebauten Web-Ansichten, auch im Browser von Instagram oder TikTok, dort sagt `gStart` das.
- Die Admin-App legt nie ein Konto an. Für die Regel zählt die E-Mail des Mantaro-Kontos, nicht die des verbundenen Google-Kontos.
- **iPhone-App, Apple und Google:** `AnmeldePlugin.swift` holt den Ausweis (Apple über das Fenster von iOS, Google über `ASWebAuthenticationSession` mit PKCE), danach derselbe Weg. Schalter in `index.html`: `APPLE_ID` (`app.mantaro`) und `GOOGLE_IOS` (iOS-Client-ID). Beide leer: kein Knopf. Google erscheint auf dem iPhone nur zusammen mit Apple. `GG.p` ist der Anbieter, um den es gerade geht, `gT` setzt den Namen in die Texte ein.
- Das Recht „Mit Apple anmelden“ steht nur in `AppStore.entitlements` (Release). Das kostenlose Konto für den Kabel-Weg (Debug) hat es nicht.
- Löschen: Wer mit Apple bestätigt, dessen Verbindung endet auch bei Apple (`accounts:revokeToken`). Dafür braucht Firebase den Apple-Schlüssel. Noch nie mit dem echten Apple geprüft.
- **E-Mail muss bestätigt sein:** Die App lässt niemanden ohne Bestätigung hinein, und die Datenbank-Regeln nehmen ohne Bestätigung keine Daten an. Lesen und Löschen der eigenen Daten geht immer.
- Warum beide zusammen: Bietet die App Google an, verlangt Apple dazu eine gleichwertige Anmeldung mit mehr Datenschutz ([Regel 4.8](https://developer.apple.com/app-store/review/guidelines/#login-services)).
- Tests: `werkstatt/tests/neu33/google.py` (`a`, `b`, `c`), `google2.py` (Master-App `m`, Android `n`), `googleemu.py` (echte Bibliothek gegen den Emulator), `apple_anmelden.py` (iPhone-App mit nachgebautem Apple).

## Freunde
- `fcodes/{CODE}` nennt die Konto-Kennung, `pub/{uid}` ist das Profil mit Punkten. Wer einen Code benutzt, legt zuerst `zugang/{besitzer}/von/{gast}` mit `{ code, name, at }` an (`zgEin`), erst dann erlauben die Regeln das Lesen von `pub`. Passt der Code nicht mehr zu dem in `pub`, ist der Zugang wertlos. So wirkt „Neuer Code“ sofort.
- Eine Sperre ist derselbe Eintrag als `{ sperr: true, at }`, ohne Namen. Den Namen kennt nur `cfg.soc.sp` der Person, die gesperrt hat. Im Abgleich hat jede Sperre einen eigenen Pfad (`sperr/uid`), der Spitzname auch (`sname`), damit ein neuer Name den neuen Code nicht zurückdreht.
- `frHol` liest ein Profil. Wird es abgelehnt, trägt es den Zugang einmal je Sitzung ein (Freunde aus älteren Versionen) und liest noch einmal, sonst steht da „Nicht mehr sichtbar“.
- Was ohne Netz nicht gelöscht oder gesperrt werden konnte, steht in `localStorage` unter `…:frnach` (`frNach`).
- Mit den alten Regeln (Version 30) wird `zugang` abgelehnt und `pub` ist für alle mit Konto lesbar: Dann läuft alles wie früher, nur ohne „Diese Leute sehen dich“.
- Gemeldeter Spitzname: „Namen sperren“ in der Admin-App schreibt `namen/{uid}` und löscht `pub/{uid}`. Mit diesem Namen lehnen die Regeln das Profil ab, auch anders groß geschrieben oder mit Leerzeichen (`nameKern`, in der App `nmK`), die App fragt dann einmal nach einem anderen (`frNein`).
- Tests: `werkstatt/tests/neu33/freunde.py` und `freunde2.py` (mehrere Geräte), die Regeln in `werkstatt/regeln/t2.mjs`.

## Abgleich zwischen Geräten
- Jedes Schreiben ist eine Transaktion: Stand vom Server lesen, zusammenführen, schreiben (`flush`). Vor dem ersten Stand vom Server wird nichts geschrieben (`gesehen`), auf dem Gerät wird immer sofort gespeichert.
- Einstellungen (`cfg`, mit Läufen, Essen, Gewicht, Plan ...) führt `cfgMerge` Eintrag für Eintrag zusammen. Jeder Eintrag hat einen Pfad (`flach`, zurück mit `falte`), verglichen wird mit dem letzten gemeinsamen Stand `S.b` (nur auf dem Gerät, je Pfad ein kurzer Prüfwert). Haben beide Seiten denselben Eintrag geändert, gilt der neuere Stand.
- Gelöschtes steht als Vermerk „Pfad Tag“ in `cfg.weg` (höchstens 1200, die ältesten fallen heraus). Schickt eine laufende Version 30 Gelöschtes noch mit, bleibt es weg (`nieNeu`), außer bei Dingen von heute und eigenen Lebensmitteln. Fehlt ein Eintrag ohne Vermerk, gilt er nicht als gelöscht, denn Version 30 kennt die Vermerke nicht.
- Beim ersten Abgleich nach dem Update (`S.b.neu`) und bei einem Stand von Version 30 zählt die Uhrzeit des Stands wenig: Ein Gerät mit wochenaltem Plan kann zuletzt geschrieben haben. Ein ganzer Plan kommt deshalb von der Seite mit der neuesten Übung (die Kennung aus `newId` fängt mit der Uhrzeit an), eingetragen schlägt leer (`CLEER`: Größe, Ziel, Lernplan ...). Ein Gerät, dessen Größe die Wolke nicht kennt, war ausgesperrt und gilt als das neuere.
- Kommt der eigene Stand vom Server zurück, bevor das Schreiben bestätigt ist, erkennt ihn `onSnap` an `fahrt`. Zwei Tabs gleichen sich über das `storage`-Ereignis ab.
- Neue Listen in `cfg` brauchen einen Platz in `normCfg` und in `flach`/`falte` (Listen mit Kennung: `CLI`, einzelne Werte: `CREG`), sonst werden sie nicht abgeglichen. `set.*` geht von selbst.
- Listen in Listen lehnt Firestore ab, in der Wolke stehen sie als `{_l:[...]}` (`fsZu`, `fsAuf`).
- `S.b.v` merkt sich, was zum ersten Mal unterwegs ist (`vorm`), falls die Antwort des Servers nie ankommt. Dreht Version 30 die Uhrzeit in der Wolke zurück, macht der nächste Stand sie wieder neuer als `S.b.u` (`zur` in `cfgMerge`).
- Falsche Uhren: Was etwas Vorhandenes ändert (`setEntry`, `hkRein`, `wipeDo`), ist immer mindestens eins neuer als das, was schon da ist. `hkRest` lässt Uhr-Daten in der Wolke, die dieses Gerät für zu alt oder für Zukunft hält.
- Voller Speicher (iPhone etwa 2,6 Millionen Zeichen): `legeS` räumt alte Strecken und automatische Stände weg, danach speichert `duenn` nur die letzten Monate. Ältere, die schon im Konto sind, kommen beim nächsten Öffnen zurück, bis dahin gibt es keine Sicherung und kein „Alles löschen“ (`fehltAlt`).
- Größe von `cfg` in der Wolke (sehr fleißig: 14 Lebensmittel am Tag, jeden zweiten Tag ein Lauf): etwa 500 KiB nach einem, 590 nach zwei, 860 nach fünf Jahren, Grenze 1024. Die Strecken liegen einzeln und zählen nicht mit. Darüber sagt die Startseite, dass der Platz voll ist (`gross`).
- Version 30 konnte einen Stand mit Größe oder Lernplan nie hochladen und hat ihn manchmal mit einem alten aus dem Konto überschrieben. `rettV30` holt ihn beim ersten Start aus `:pre` oder `:snap` zurück.
- Sicherung laden: `bkForm` lässt nur herein, was die richtige Form hat. Einträge kommen dazu, bei gleichem Eintrag gilt der auf dem Gerät, Plan und Einstellungen kommen aus der Datei. Der Stand davor liegt danach unter den automatischen Ständen.
- Tests: `werkstatt/tests/neu33/daten.py` und `daten2.py`, mit `HT_EMU=1` gegen den echten Emulator, dazu `HT_REGELN=neu` oder `alt` mit den richtigen Regeln.

## Einwilligung und Gesundheitsdaten (seit Version 34)
- `cfg.ok = { v, t }` ist das Ja zu den AGB, `OKV` die Fassung. **Bei jeder echten Änderung der AGB `OKV` um 1 erhöhen**, dann fragt die App alle einmal neu. Alter ist Pflicht, Gesundheitsdaten sind ein eigenes, freiwilliges Häkchen.
- `cfg.ges = { j, n }` merkt sich das letzte Ja und das letzte Nein zu Gesundheitsdaten, `null` heißt: nie einzeln gefragt, dann gilt `cfg.ok`. `ohneG(c)` ist wahr, wenn das Nein neuer ist. Beim Abgleich zählt von beiden Seiten jeweils der höhere Wert.
- Was Gesundheit ist, steht an einer Stelle: `GESL` (Listen, werden gelöscht) und `GESE` (einzelne Werte, werden geleert). `gesOhne` sagt, was von einem Eintrag übrig bleibt: Ein kranker Tag bleibt eine Pause, damit die Serie stimmt. **Neue Felder mit Gesundheitsdaten dort eintragen.**
- Widerruf (`gesWeg`): leert die Einstellungen, die Uhr-Werte, die automatischen Stände und den KI-Chat, auf jedem Gerät, sobald es das neue Nein sieht (`gesNach`). Alte Gesundheitsdaten eines Geräts, das das Nein noch nicht kannte, lässt `cfgMerge` nicht mehr herein, Trainings und Läufe immer.
- Trägt jemand nach dem Nein etwas ein, hält `gesWache` (am Anfang von `persist`) es in `GESH` fest und fragt. Erst nach dem Ja wird es gespeichert. `gesErst(f)` fragt vorher, etwa bei der Uhr und beim KI-Coach.
- Version 33 kennt `ges` nicht und kann Gesundheitsdaten wieder hochladen. Die neue Version löscht sie dann noch einmal, höchstens fünfmal je Sitzung (`gesM`).
- **Ohne Konto:** `S.gf` heißt, dass Daten aus der Zeit ohne Konto auf die Frage warten. Solange wird nichts hochgeladen, und ein Nein von vorher löscht nichts im Konto.
- Die geheime Adresse der Uhr löscht `uhrZu`. Klappt das ohne Netz nicht, steht sie bis dahin in `…:uhx` (`uhxLos`).
- Tests: `werkstatt/tests/neu33/schutz.py` (`wider` bis `wider7`, `wuerfel`), `werkstatt/tests/sim/einr2.py` und `zust.py`.

## Glas (seit Version 34)
- Zwei Malflächen: `WELLE` malt Hintergrund und Karten, `Glas` die Leisten darüber. Unter die Leisten kommt kein Bild der ganzen Seite mehr, sondern nur der Streifen, der wirklich unter dem Glas liegt (`streifen`), mit Hintergrund und Karten frisch gemalt (`szene`) und der Schrift aus einem Ring von Kacheln (`kachel`).
- Kacheln entstehen in Pausen, beim Scrollen nur die fehlende. `Glas.seite()` wirft sie bei einer neuen Seite weg, `Glas.wach()` meldet, dass sich der Hintergrund bewegt hat. `takt` bremst die Bewegung im Ruhezustand.
- Der Seitenwechsel läuft über CSS (`#page.herein`), nicht mehr Bild für Bild im Programm.
- Leiste oben: Ein altes Symbol auf dem iPhone-Startbildschirm lässt die Seite hinter der Uhrzeit beginnen (`altkopf`), dort legt iOS 26 seine eigene Unschärfe darüber. Die App hält deshalb Abstand (`--oben`, `--saum`, `#rand`). Mit einem neu angelegten Symbol beginnt die Seite unter der Uhrzeit.

## Wo steht was in index.html (Zeilen am 26.12.2026)

- 1405: Start
- 1456: state
- 1468: v28: Calisthenics lernen
- 1615: v29: Daten von der Apple Watch
- 1658: sammelt einzelne Messungen und rechnet daraus Tageswerte
- 1697: Text aus dem Kurzbefehl
- 1730: Export aus der Health-App: export.zip auf dem Gerät lesen
- 1772: Abgleich der Einstellungen (cfg): Eintrag für Eintrag statt „der Neuere gewinnt ganz“
- 1818: Einwilligung für Gesundheitsdaten. Ist das letzte Nein neuer als das letzte Ja, bleiben nur Plan und Training
- 1990: deload: a lighter week that leaves the plan itself untouched
- 2012: vergangene Tage bleiben, wie sie waren
- 2046: calculations
- 2127: views
- 2351: muscles
- 2419: coach engine: personal strength, load, recovery, readiness
- 2531: v29: Vitalwerte, dein eigener Normalbereich
- 2553: andere Sportarten von der Uhr zählen in Belastung und Erholung
- 2572: Bereitschaft aus bis zu 21 Faktoren
- 2644: Leistung je Tag und was bei dir einen Unterschied macht
- 2684: Form: Fitness (42 Tage) gegen Müdigkeit (7 Tage)
- 2692: jede Übung: geht es voran, und wenn nicht, warum?
- 2718: Ferien und Feiertage: Tage ab 1.12.2026, Quelle OpenHolidays (ODbL), reicht bis Sommer 2030
- 2729: Schlafplan für heute Abend
- 2738: Gleichgewicht
- 2743: Wachstum: nur für 10 bis 17 Jahre, aus deinen Größen-Einträgen
- 2781: profile: age and height tune recovery, step size, deload timing
- 2835: weekly review
- 2877: deload advice
- 2897: exercise guides
- 2923: exercise library: 100 exercises, text only, with equipment and muscles
- 3029: 3: warm-up and stretching, chosen by today's muscles
- 3062: 2: badges and records
- 3098: "what is new": shown once per device after each update
- 3165: monthly goals: targets come from last month, finished ones are stored and give points
- 3189: jogging, body measurements, weekly goal, reminders
- 3305: rank, badges, daily check, widget details
- 3575: 4: monthly max test
- 3590: 5: move a training
- 3601: exercise library: search, filter by muscle, level and equipment
- 3618: adjust today: shorter, easier, without a muscle group
- 3647: 8-week programs: test, plan, final test
- 3702: 6: several plans
- 3713: one plan proposal from the coach
- 3757: coach: rule-based progression + optional answers from Claude
- 3824: v29: Coach, Hinweise nach Wichtigkeit
- 3881: Bausteine
- 3951: Fragen, ohne KI aus deinen Daten beantwortet
- 3967: worauf sich der Coach stützt
- 4029: KI-Coach: freie Fragen. Website: eigener Dienst bei Cloudflare, Claude-Version: Claude
- 4080: Meldungen an den Betreiber, ohne Konto-Kennung
- 4212: Glas zum Anfassen: alles bleibt an seinem Platz, dehnt sich aber leicht; Linsen lassen sich ziehen
- 4301: Hintergrund und Widgets in einem Bild: weiches Farblicht, das sich in den Glaskarten wirklich bricht
- 4533: rest timer
- 4546: sheets
- 4706: workout mode: guided, full screen, every set saved at once
- 4798: actions
- 5109: sync (per-person data in the artifact's database)
- 5190: Einwilligung zurücknehmen: Gesundheitsdaten weg, Plan, Trainings und Läufe bleiben
- 5290: website: accounts with Firebase (e-mail, password, confirmation link)
- 5861: v29: Apple Watch verbinden
- 5958: v17: subscriptions, legal, backup, records
- 6125: legal texts (operator data comes from the admin app)
- 6130: backup: file, text, automatic snapshots
- 6208: personal records
- 6257: v17: supplements
- 6385: v17: food and drinks
- 6392: Getränke: zählen mit ihrem Wasseranteil zum Trinken, egal ob gesucht, gescannt oder fotografiert
- 6457: Portionen: zu jedem Lebensmittel passende Mengen
- 6671: Zählen: aus 17 Körperpunkten wird eine Bewegung von 0 (Start) bis 1 (ganz ausgeführt)
- 6725: Kamera zählt mit: Bild bleibt auf dem Gerät, die Punkte rechnet ein Hintergrund-Arbeiter aus
- 6824: Foto: Bilderkennung direkt auf dem Gerät (Website) oder über Claude (private Version)
- 6845: Foto: ganze Teller. Aus den Bereichen im Bild wird eine Liste, ohne Doppeltes und ohne Zutaten eines fertigen Gerichts
- 7019: nutrition and supplements inside the coach
- 7038: v17: friends and leaderboard (website with account)
- 7232: v17: charts, section looks, motion
- 7314: example data for the private preview
- 7357: v18: invite friends, first-run intro, share pictures
- 7407: share pictures
- 7450: intro on the very first start
- 7551: Calisthenics: Stand, Steigerung und Wochenplan
- 7616: Calisthenics: Ansichten
- 7704: Lauf-Motor: macht aus GPS-Punkten Strecke, Zeit und Kilometerzeiten. Gleiche Rechnung wie in der Android-App
- 7755: Strecken: liegen einzeln, damit die App beim Start schnell bleibt
- 7778: Karte: wird erst geladen, wenn man sie erlaubt. Sonst zeichnet die App nur die Linie
- 7814: Lauf aufzeichnen
- 7925: gespeicherten Lauf ansehen
- 7947: v32: Einrichtung, Plan-Baukasten, Führung und Hilfe
- 7948: Plan-Baukasten: wählt Übungen nach Stand, Geräten, Zeit und Ziel
- 8003: Einrichtung nach der ersten Anmeldung
- 8066: Führung: dunkelt ab und zeigt nacheinander die wichtigen Stellen
- 8136: Hilfe: Führungen und häufige Fragen
- 8163: v32: Rechtstexte. Die App zeigt dieselben Seiten, die auch öffentlich unter recht/ stehen
- 8180: Einwilligung: einmal, bevor etwas gespeichert wird. Danach kommt für Neue die Einrichtung
- 8212: v32: Android-App. Alles hier läuft nur in der installierten App (window.HTNativ), nie auf der Website
- 8214: Mitteilungen: Training, Serie und Schlafenszeit. Die nächsten 14 Tage werden bei jeder Änderung neu geplant
- 8227: Widget auf dem Startbildschirm
- 8234: Health Connect: die Sammelstelle von Android für Gesundheitsdaten (früher Google Fit)
- 8297: Zurück-Taste: schließt immer das Oberste. false heißt: App in den Hintergrund
- 8312: Lauf: Anschluss an den Dienst, der im Hintergrund aufzeichnet
- 8326: Abo in der App: solange Bezahlen aus ist, sind alle Funktionen frei
- 8345: Start der App

## Schrift, Diagrammfarben, große Schrift

- **Schrift:** Geist (OFL 1.1) liegt in `werkstatt/schrift/`. `bauen.py` setzt sie zwischen `/*SCHRIFT*/` und `/*ENDE-SCHRIFT*/` in `index.html` ein. Rechtsseiten und Master-App nutzen die Schrift des Systems.
- **Diagrammfarben:** `--f1` bis `--f6`, hell und dunkel getrennt gewählt und auf Farbenblindheit geprüft. Fest pro Thema: Sätze f1, Wiederholungen f2, Woche und Eiweiß f3, Kohlenhydrate f4, Fett f5, Wasser, Schlaf und Gewicht f6. Violett nie direkt neben Blau.
- **Große Schrift:** `platz()` setzt `--tk` (bremst Text in Kreisen und festen Feldern) und die Klassen `eng` und `riesig`. Neues immer mit `python3 neu33/schriftgroessen.py 390:1.4 390:2 320:1.3` prüfen. Mit `+` am Ende (`390:2+`) nur die Seiten mit allen Abschnitten aufgeklappt.

## Kamera-Coach für Skills

Handy hinstellen, üben, der Coach schaut zu: Er sagt Fehler an, färbt die Körperstelle im Bild und wertet danach aus. Alles rechnet auf dem Gerät.

- Ablauf: Bild → `ki/koerper.js` (17 Körperpunkte) → `kMass` (Winkel und Neigungen) → `SkillCoach` (Ansagen) → `kamCoach` (Bild, Ton, Stimme) → `kamCoEnde` (Auswertung).
- `KSK` beschreibt je Übung (Schlüssel wie in `CX`): `t` Halteübung, `h` Aufstell-Hinweis, `lage` ist die Person überhaupt in der Übung, `mit` Prüfpunkte die ganze Zeit, `tief` am Umkehrpunkt, `oben` in der Startposition, `lang` Mindestdauer, `um` Bild zusätzlich auf den Kopf gedreht rechnen. Reihenfolge der Prüfpunkte = Wichtigkeit, angesagt wird immer nur einer.
- Das letzte Ergebnis steht in `S.cfg.set.kc_<übung>`, die Stimme in `S.cfg.set.kamton`.
- Prüfstand: `node werkstatt/coach/test.mjs` spielt echte Messwerte der Körpererkennung durch. Die 3D-Person macht dafür jeden Skill einmal richtig und einmal falsch vor. Neue Messwerte: `werkstatt/coach/alle.sh <ordner>`, dann `daten.py <ordner>`. Im Browser mit Kamerafilm: `film.py` und `werkstatt/tests/neu33/kamera_coach.py`.
- Was die Kamera von der Seite nicht sieht, steht in `BLIND` in `test.mjs` (zum Beispiel Knie nach innen, Blickrichtung). Dazu sagt der Coach nichts.
- Nicht geprüft: echte Menschen vor einer echten Kamera. Die Grenzwerte stammen von der 3D-Person.
- `figur/gulasch.webp` (Folien am Anfang): echtes Foto, https://pxhere.com/en/photo/1384848, CC0 (frei, auch zum Geldverdienen, keine Nennung nötig), geholt am 2.1.2027, zugeschnitten
