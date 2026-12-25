# Stand vom 25. Dezember 2026

| Wo | Version |
|---|---|
| Echte Website | 30 |
| Testseite `/test/` | 31 |
| Zweig `werkstatt` | 33, noch nirgends hochgeladen |

## Der große Auftrag

App fehlerfrei machen, als Android-App in den Google Play Store bringen (Apple später), sehr guter Datenschutz und gute AGB, Bezahlen vorbereiten, richtiges Tutorial, vielleicht neuer Name, dazu ein Skill, der jeden Tag ein Video für TikTok, Instagram und YouTube schneidet.

## Wichtig zuerst

**Version 30 (online) speichert Einstellungen nicht mehr in der Wolke, sobald eine Körpergröße eingetragen ist.** `prof.hs` ist eine Liste in einer Liste, das lehnt Firestore ab (mit der echten Bibliothek 10.12.2 nachgestellt). Betroffen sind Plan, Läufe, Essen, Gewicht und Profil, Trainingssätze nicht. Auf dem Gerät ist alles da. Version 33 behebt das und führt beim ersten Start alles zusammen. Darum: Version 33 bald online bringen, bis dahin Sicherung als Datei.

## Fertig in Version 33

- Alles aus Version 32: Einwilligung am Anfang, Einrichtung mit eigenem Plan, Führung durch die App, Hilfe-Seite, Laufen mit Karte, neue Rechtstexte (`recht/`).
- **Abgleich zwischen Geräten neu:** Eintrag für Eintrag statt alles oder nichts, siehe `docs/TECHNIK.md`.
- **Rund 120 Fehler behoben** in acht Bereichen (Daten, Rechnen, Konto, Coach, Android, Essen, Laufen, Training). Die ausführliche Liste steht in den Nachrichten der Sicherungen: `git log 4ba9199..HEAD`.
- **Android:** Test-App und Release-Paket bauen, siehe `docs/ANDROID.md`.
- **Play Store:** alle Antworten, Texte und Bilder fertig, siehe `docs/PLAYSTORE.md`.
- **Freunde:** melden, sperren, neuer Code, „Diese Leute sehen dich“ (Google verlangt Melden und Sperren).
- **Bezahlen:** Kauf-Dienst `server/kauf` mit Anleitung, Karte in der Admin-App. Alles ausgeschaltet.
- **Tagesvideo:** Skill `tagesvideo`, 36 Themen, siehe `docs/VIDEOS.md`. Buffer verlangt 18 Jahre.
- **Anleitung für den Nutzer:** `docs/SELBER-MACHEN.md`.

## Als Nächstes, in dieser Reihenfolge

1. [ ] Version 33 auf die Testseite laden, vom Nutzer ansehen lassen, dann fragen, ob sie online darf.
2. [ ] Version 33 auf die echte Website laden (`veroeffentlichen.sh echt`), nur nach seinem Ja.
3. [ ] Erst danach die neuen Regeln in Firebase eintragen (macht der Nutzer). Die Datei mit Admin-Adresse bekommt er im Chat, Vorlage: `werkstatt/regeln/firestore.rules.vorlage`.
4. [ ] Impressum in der Admin-App ausfüllen. Rechtstexte vor dem Start prüfen lassen, sie sind keine Rechtsberatung.
5. [ ] Name entscheiden, davon hängt die Kennung der Android-App ab.
6. [ ] Android auf einem echten Handy testen, dann `docs/PLAYSTORE.md` von oben nach unten.
7. [ ] KI-Dienst bei Cloudflare einrichten oder erneuern (`server/ki/README.md`), erst danach den Schalter für Android einschalten.
8. [ ] Bezahlen einschalten, viel später (`server/kauf/README.md`).

## Nicht geprüft

- Kein Test auf einem echten Handy, weder iPhone noch Android.
- Rechtstexte hat niemand geprüft, der sich mit Recht auskennt.

## Bekannte Kleinigkeiten

- Puls-Schwankung (HRV) misst Android anders als Apple. Wer wechselt, braucht einige Tage, bis der Vergleich stimmt.
- Einladungs-Monate, die vor Version 33 entstanden sind, enden mit dem Testmodus.
- Gemeldete KI-Antworten löscht der Admin von Hand, sie sind in der Zahl nicht begrenzt.
