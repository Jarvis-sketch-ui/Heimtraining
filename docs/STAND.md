# Stand vom 25. Dezember 2026

| Wo | Version |
|---|---|
| Echte Website | 30 |
| Testseite `/test/` | 31 |
| Zweig `werkstatt` | 32, noch nirgends hochgeladen |

## Der große Auftrag

App fehlerfrei machen, als Android-App in den Google Play Store bringen (Apple später), sehr guter Datenschutz und gute AGB, Bezahlen vorbereiten, richtiges Tutorial, vielleicht neuer Name, dazu ein Skill, der jeden Tag ein Video für TikTok, Instagram und YouTube schneidet.

## Fertig

- **Version 31:** KI-Coach-Chat, Ferien und Feiertage (Baden-Württemberg voreingestellt), mehrere Lebensmittel auf einmal eintragen, die 10 Sicherheitspunkte aus dem Video.
- **Version 32:** Einwilligung am Anfang, Einrichtung mit eigenem Plan, Führung durch die App, Hilfe-Seite, Laufen mit Karte, Kilometerzeiten, Ansagen und Zielen, neue Rechtstexte (`recht/`), Essenssuche versteht „Kartoffeln mit Quark“.
- **30-Tage-Test** mit drei erfundenen Personen: keine Programmfehler. Kleine Funde behoben (Tage vor der Einrichtung zählten als verpasst, falsche Satzzahl in der Statistik).
- **Zufallsklicker:** Läufe 1 bis 5, 7 und 9 ohne Fehler.
- **Datenbank-Regeln:** 164 Prüfungen, 0 Fehler. Noch nicht in Firebase eingetragen.
- **Android:** App baut, 10 Tests laufen, siehe `docs/ANDROID.md`.

## Als Nächstes, in dieser Reihenfolge

1. [ ] Version 32 auf die Testseite laden, vom Nutzer ansehen lassen, dann fragen, ob sie online darf.
2. [ ] Regeln in Firebase eintragen (macht der Nutzer: Firebase-Konsole, Firestore, Regeln, alles ersetzen, Veröffentlichen). Datei mit Admin-Adresse hat er privat bekommen, Vorlage: `werkstatt/regeln/firestore.rules.vorlage`.
3. [ ] Noch prüfen: Konto löschen in der Oberfläche, Aussehen der Hilfe-Seite, große Systemschrift, 320 Pixel („Wiederholungen“ war in der Ringkarte abgeschnitten).
4. [ ] Android auf einem echten Handy testen, dann Play-Store-Schritte aus `docs/ANDROID.md`.
5. [ ] Impressum: Name und Anschrift der verantwortlichen Person in der Admin-App eintragen. Erst dann sind die Rechtstexte vollständig. Vor dem Start prüfen lassen, sie sind keine Rechtsberatung.
6. [ ] KI-Dienst bei Cloudflare einrichten (`server/ki/README.md`), sonst antwortet der Chat nur mit den eingebauten Antworten.
7. [ ] Bezahlen: App-Seite ist vorbereitet und ausgeschaltet, der Server zum Prüfen der Käufe fehlt.
8. [ ] Neue Namen vorschlagen und prüfen, ob sie frei sind. Noch nichts recherchiert.
9. [x] Video-Skill: fertig, siehe `docs/VIDEOS.md` und Skill `tagesvideo`.
10. [ ] Einfache Schritt-für-Schritt-Anleitung für alles, was nur der Nutzer selbst machen kann.

## Bekannte Kleinigkeiten

- Eine Sicherung als Datei enthält die Läufe, aber nicht die Wege auf der Karte.
- Die dunkle Karte ist sehr dunkel, der Stil `fiord` von OpenFreeMap wäre einen Versuch wert.
- „Diese Woche“ zählt nur ganz geschaffte Trainings, der Wochenrückblick jeden Trainingstag. Das kann verwirren.
- Puls-Schwankung (HRV) misst Android anders als Apple. Wer wechselt, braucht einige Tage, bis der Vergleich stimmt.
