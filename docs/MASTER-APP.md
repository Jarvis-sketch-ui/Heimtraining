# Deine Master-App

Die Master-App ist nur für dich. Hier stellst du ein, was alle in Heimtraining sehen. Öffnen: die Adresse der Website, dahinter `/admin/`. Am iPhone: Teilen, „Zum Home-Bildschirm“, dann hast du sie als Symbol.

## Einmal in der Woche ansehen

Öffne **Übersicht** und stell oben auf „Echte Seite“.

1. **Meldungen:** Hier steht, was Leute gemeldet haben, eine Antwort der KI oder einen Spitznamen.
   - Schlimmer Spitzname: „Namen sperren“. Die Person muss sich dann einen anderen aussuchen.
   - Schlimme oder gefährliche KI-Antwort: Bildschirmfoto machen und Claude schicken.
   - Erledigt oder Unsinn: „Löschen“.
2. **Aktiv (7 Tage):** Wie viele Leute die App in der letzten Woche geöffnet haben.

Steht dort „In Firebase fehlen noch die neuen Regeln“, dann mach Punkt 2 aus [Was nur du machen kannst](SELBER-MACHEN.md). Bis dahin geht alles andere trotzdem.

## Testseite und echte Seite

Oben schaltest du um. Beide haben eigene Preise, Abos und Codes.

- **Testseite (gelb):** Hier kannst du alles ausprobieren.
- **Echte Seite (rot):** Das sehen alle Leute.

Probier Neues zuerst auf der Testseite aus. Was du änderst, sehen die Leute, sobald sie die App neu öffnen. Ein Geschenk kommt sofort an.

## Was jede Seite tut

| Seite | Wofür |
|---|---|
| Übersicht | Zahlen, Meldungen, die neuesten Rabattcodes |
| Codes | Rabattcodes anlegen, ausschalten, löschen. Einlösen geht nur auf der Website, nicht in der Android-App |
| Preise | Preise der Website, Gratis-Tage, Testmodus, Bezahlen in Android, KI-Coach |
| Funktionen | Was kostenlos ist und was zu Plus oder Pro gehört |
| Nutzer | Leute suchen, Abo verschenken, Abo beenden |
| Impressum | Name, Anschrift und E-Mail für die Rechtstexte. Jeder kann das lesen |
| Mehr | Ankündigung oben auf „Heute“, Abmelden |

## Ein Abo verschenken

1. Seite „Nutzer“ öffnen und bei „Suchen“ den Spitznamen oder Freundescode eintippen.
2. Bei der Person auf „Schenken“ tippen.
3. Plus oder Pro und die Monate wählen, dann den blauen Knopf „Schenken“.

Die Monate zählen ab heute. Findest du die Person nicht, benutzt sie die Freunde-Funktion nicht. Dann such ihre E-Mail in Firebase unter „Authentication“ und kopier von dort die Nutzer-ID.

„Beenden“ nimmt das Abo sofort weg. Ein bei Google Play gekauftes Abo kannst du nur in der Play Console beenden.

## Das lässt du besser, wie es ist

- **Testmodus:** Lass ihn an. Auf der Website kann man noch nicht bezahlen. Schaltest du ihn aus, gelten die Test-Abos nicht mehr, und niemand kann dort ein Abo abschließen.
- **Bezahlen in der Android-App:** Erst einschalten, wenn alle Schritte aus [Bezahlen einschalten](../server/kauf/README.md) fertig sind. Vorher ist dort alles kostenlos.
- **KI-Coach in der Android-App:** Erst einschalten, wenn der KI-Dienst verbunden ist und auf der Website antwortet.
- **Preise:** Ändere sie nur selten, und trag in der Play Console dieselben ein.

## Wenn etwas nicht klappt

- **„Keine Verbindung“:** Es wurde nichts geändert. Internet prüfen und noch einmal tippen.
- **„Hat hier keinen Zugriff“:** Du bist mit der falschen E-Mail angemeldet, oder in Firebase fehlen die Regeln.
- **„Deine Anmeldung ist abgelaufen“:** Unter „Mehr“ abmelden und neu anmelden.
- **Zahlen sind alt:** Oben auf „Neu laden“ tippen.
