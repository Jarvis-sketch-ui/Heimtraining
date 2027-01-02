# Deine Master-App

Die Master-App ist nur für dich. Hier stellst du ein, was alle in Mantaro sehen. Öffnen: die Adresse der Website, dahinter `/admin/`. Am iPhone: Teilen, „Zum Home-Bildschirm“, dann hast du sie als Symbol.

## Einmal in der Woche ansehen

Öffne **Übersicht** und stell oben auf „Echte Seite“. Ganz oben steht, was zu tun ist: Fehler, Meldungen, Geschenke, die bald enden. Steht dort „Alles ruhig“, bist du fertig.

- Schlimmer Spitzname: „Namen sperren“. Die Person muss sich dann einen anderen aussuchen.
- Fehler: „Für Claude kopieren“ und hier schicken.
- Erledigt oder Unsinn: „Löschen“.

Steht dort „In Firebase fehlen noch die neuen Regeln“, dann mach Punkt 2 aus [Was nur du machen kannst](SELBER-MACHEN.md). Bis dahin geht alles andere trotzdem.

## Testseite und echte Seite

Oben schaltest du um. Beide haben eigene Preise, Abos und Codes.

- **Testseite (gelb):** Hier kannst du alles ausprobieren.
- **Echte Seite (rot):** Das sehen alle Leute.

Probier Neues zuerst auf der Testseite aus. Was du änderst, sehen die Leute, sobald sie die App neu öffnen. Ein Geschenk kommt sofort an.

## Was jede Seite tut

Über das Suchfeld in der Übersicht findest du jede Funktion und jede Person.

| Unten | Darin |
|---|---|
| Übersicht | Was zu tun ist, Zahlen, wer zuletzt da war, Verlauf als Kurve, Training diese Woche, benutzte Versionen |
| Leute | Suchen, filtern, sortieren, merken. Tippe eine Person an: Abo schenken oder beenden, ihr allein schreiben, Spitznamen sperren |
| App | Nachricht an alle, Challenge, Update-Hinweis, Funktionen, Notschalter, KI-Coach |
| Geld | Preise, Codes (auch viele auf einmal), Einnahmen-Rechner, Abo in der App, Android |
| Mehr | Liste bis zum App Store, Impressum, Meldungen, Übernehmen, Meine Änderungen, Sicherung, Abmelden |

- **Nachricht:** Überschrift, Text, Knopf, für wen und bis wann. Die alte Website (Version 33) zeigt nur den Text und kennt kein Enddatum.
- **Challenge:** Ein Ziel für alle, zum Beispiel 200 Liegestütze in einer Woche. Die App zählt bei jedem von selbst mit. Du siehst nicht, wer wie weit ist.
- **Notschalter:** Geht etwas kaputt, schaltest du es ab. Wirkt, sobald die Leute die App neu öffnen.
- **Übernehmen:** Zeigt, was Testseite und echte Seite unterscheidet, und überträgt es einzeln.
- **Meine Änderungen:** Die letzten 60 Einstellungen, mit „Zurück“.
- **Verlauf:** Die Kurve kennt nur Tage, an denen du die Master-App geöffnet hast.
- **Abo in der App:** Auf der Testseite frei zum Ausprobieren. Auf der echten Seite gesperrt, bis das Bezahlen bei Apple fertig ist.

Notschalter, Challenge, Update-Hinweis und einzelne Nachrichten gehen ab Version 36.

## Ein Abo verschenken

1. Unten auf „Leute“ tippen und die Person suchen.
2. Die Person antippen.
3. Plus oder Pro und die Monate wählen, dann „Schenken“.

Mehreren auf einmal: unter der Liste auf „Mehreren auf einmal schenken“. Es bekommen alle, die gerade in der Liste stehen, höchstens 200. Wer schon etwas Besseres hat, behält es.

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
