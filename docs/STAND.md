# Stand vom 26. Dezember 2026

| Wo | Version |
|---|---|
| Echte Website | 33, seit dem 25. Dezember |
| Testseite `/test/` | 33, seit dem 25. Dezember |
| Zweig `werkstatt` | 34, fertig gebaut, noch nicht hochgeladen. Auf GitHub gesichert (Entwurf Nr. 1, nie zusammenführen) |

## Der große Auftrag

App fehlerfrei machen, als Android-App in den Google Play Store bringen (Apple später), sehr guter Datenschutz und gute AGB, Bezahlen vorbereiten, richtiges Tutorial, vielleicht neuer Name, dazu ein Skill, der jeden Tag ein Video für TikTok, Instagram und YouTube schneidet.

## Wichtig zuerst

**Version 34 wartet auf das Ja des Nutzers**, erst für die Testseite, dann für die echte Website. Achtung: `veroeffentlichen.sh test` lädt auch `recht/`, `fb/` und `zxing/` hoch, die Rechtstexte der echten Website ändern sich also schon dabei. Sie beschreiben Version 34, darum bald danach auch `echt`.

**Offene Entscheidungen des Nutzers** (Einzelheiten in `privat/befunde/`): Mindestalter 13 oder 16, Uhr-Werte nur auf dem Gerät oder im Konto, Frage an Google zum Kontotyp, neue Nummer 11 der AGB.

**Version 30 (bis 25. Dezember online) speichert Einstellungen nicht mehr in der Wolke, sobald eine Körpergröße eingetragen ist.** `prof.hs` ist eine Liste in einer Liste, das lehnt Firestore ab (mit der echten Bibliothek 10.12.2 nachgestellt). Betroffen sind Plan, Läufe, Essen, Gewicht und Profil, Trainingssätze nicht. Auf dem Gerät ist alles da. Version 33 behebt das und führt beim ersten Start alles zusammen. Seit dem 25. Dezember ist Version 33 online.

## Fertig in Version 34

- **Gesundheitsdaten freiwillig:** eigenes Häkchen, in den Einstellungen widerrufbar. Dann löscht die App nur die Gesundheitsdaten, auf allen Geräten. Plan, Trainings und Läufe bleiben. Alle Nutzer werden einmal neu gefragt.
- **Rechtstexte:** 36 Punkte geprüft und gegengeprüft, Wortlaut angepasst. Offen ist nur, was der Nutzer entscheiden muss.
- **Weniger fremde Server:** Firebase und Barcode-Leser liegen auf der eigenen Website. Vor der Zustimmung geht keine Anfrage an Google.
- **Joggen:** Die Auswahl heißt „Dein Ziel“, darunter steht, was sie tut. Beim Laufen steht am Balken, wie weit es noch ist.
- **Leiste oben:** Abstand und weicher Rand auf allen Seiten. Ganz weg geht die iOS-Unschärfe nur mit einem neu angelegten Symbol auf dem Startbildschirm.
- **Glas:** weniger Arbeit beim Scrollen und beim Seitenwechsel, gleiches Aussehen. Gemessen am Rechner, nicht am iPhone.
- **Android:** keine Titelleiste, Neustart der Seite nach einem Absturz des eingebauten Browsers, Datenschutz-Seite mit Impressum.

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
4. [ ] Impressum in der Admin-App ausfüllen. Rechtstexte vor dem Start prüfen lassen, sie sind keine Rechtsberatung.
5. [ ] Name entscheiden, davon hängt die Kennung der Android-App ab.
6. [ ] Android auf einem echten Handy testen, dann `docs/PLAYSTORE.md` von oben nach unten.
7. [ ] KI-Dienst bei Cloudflare einrichten oder erneuern (`server/ki/README.md`), erst danach den Schalter für Android einschalten. Der Nutzer will das an einem anderen Tag machen. Leichtester Weg: Er legt ein kostenloses Cloudflare-Konto an und verbindet „Cloudflare“ in Claude unter Connectors, dann kann Claude den Dienst selbst einrichten. Die drei Modelle gab es am 25. Dezember noch.
8. [ ] Zurückgestellt (siehe `ENTSCHEIDUNGEN.md`): Web-Client-ID vom Nutzer eintragen, zuerst auf der Testseite probieren: Anmelden, „Ich habe schon ein Konto“, Konto ohne Passwort löschen, und auf dem iPhone vom Startbildschirm aus. Einrichten geht auch mit dem Firebase-Werkzeug: `firebase deploy --only auth` mit `googleSignIn` und den vier Adressen. Der Anmelde-Link dafür gilt nur fünf Minuten.
9. [ ] Bezahlen einschalten, viel später (`server/kauf/README.md`).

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
