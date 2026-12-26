# Was nur du machen kannst

Alles andere macht Claude. Geh einfach von oben nach unten durch. Hängst du fest, schick ein Bildschirmfoto in den Chat.

| | Schritt | Dauer | Kosten |
|---|---|---|---|
| 0 | Sicherung als Datei machen, **am besten sofort** | 1 Min | 0 € |
| 1 | Neue Version ansehen und Ja sagen | 15 Min | 0 € |
| 2 | Regeln in Firebase eintragen | 5 Min | 0 € |
| 3 | Neue E-Mail-Adresse und Impressum | 10 Min | 0 € |
| 4 | KI-Coach verbinden (kann warten) | 10 Min | 0 € |
| 4a | Anmelden mit Google einschalten (kann warten) | 15 Min | 0 € |
| 5 | Namen entscheiden | 15 Min | 0 € |
| 6 | App auf einem echten Android-Handy testen | 30 Min | 0 € |
| 7 | Entwicklerkonto bei Google | 30 Min, dann warten | 25 US-Dollar, einmalig |
| 8 | Schlüssel für die App | 5 Min | 0 € |
| 9 | App bei Google eintragen | 2 Stunden | 0 € |
| 10 | 12 Tester, 14 Tage lang | 14 Tage | 0 € |
| 11 | Bezahlen einschalten (viel später) | | Gewerbe |

## Teil 1: Neue Version auf die Website

### 0. Sicherung als Datei machen

Version 33 ist seit dem 25. Dezember online. In Version 30 steckte ein Fehler: Mit eingetragener Körpergröße kamen Plan, Läufe, Essen und Gewicht nicht mehr in deinem Konto an. Auf deinem Handy ist alles da.

1. App öffnen, auf das Zahnrad tippen, dann „Alle Einstellungen“. Weiter unten bei „Sicherung“ auf „Als Datei sichern“ tippen.
2. Die App auf jedem deiner Geräte einmal öffnen, solange du Internet hast. Das Update kommt von selbst, danach auch deine Daten ins Konto.
3. Vorher weder die App noch die Browserdaten löschen.

### 1. Ansehen und Ja sagen

Für Version 33 erledigt. Bei jeder neuen Version zeigt Claude dir die Bilder im Chat und fragt dann genau, was wohin hochgeladen wird. Erst kommt die Testseite, dann die echte Website.

### 2. Regeln in Firebase eintragen

Die Regeln schützen die Daten aller Nutzer. **Erst eintragen, wenn Version 33 auf der echten Website ist**, sonst sehen sich Freunde in der alten Version nicht mehr. Am besten am Computer.

1. `console.firebase.google.com` öffnen und anmelden.
2. Dein Projekt „heimtraining“ öffnen.
3. Links auf „Firestore Database“, oben auf „Regeln“.
4. Den alten Text kopieren und in eine Notiz legen, zur Sicherheit.
5. Alles markieren und löschen.
6. Den ganzen Text aus der Datei einfügen, die Claude dir im Chat schickt. Deine Admin-Adresse steht schon drin, darum gehört die Datei nur dir.
7. Auf „Veröffentlichen“ tippen.

**Fertig, wenn** du dich danach in der App anmelden kannst und die Admin-App deine Nutzer zeigt. Klappt etwas nicht, füg den alten Text aus deiner Notiz wieder ein und schreib Claude.

### 3. Neue E-Mail-Adresse und Impressum

1. Leg ein neues Postfach nur für die App an, ohne deinen Namen in der Adresse. Diese Adresse sehen später alle.
2. Admin-App öffnen, unten auf „Impressum“.
3. Name, Straße, **Postleitzahl und Ort** und die neue E-Mail eintragen, speichern. Bist du unter 18, tragen deine Eltern sich ein.
4. Nur du trägst das ein, nicht Claude: Das Projekt auf GitHub ist öffentlich, dort dürfen die Angaben nicht hinein. Alle Rechtstexte holen sie sich danach von selbst.

Das steht dann öffentlich in der App. Ohne Impressum lehnt Google die App ab.

### 4. KI-Coach verbinden (kann warten)

Ohne diesen Schritt antwortet der Coach mit den eingebauten Antworten.

1. Kostenloses Konto bei `dash.cloudflare.com` anlegen.
2. Auf GitHub im Projekt den Ordner `server/ki` öffnen und den Knopf „Deploy to Cloudflare“ antippen.
3. Allem zustimmen und warten, bis eine Adresse erscheint. Sie endet auf `workers.dev`.
4. Admin-App öffnen, oben „Echte Seite“, unten „Preise“. Bei „KI-Coach“ die Adresse einfügen und speichern.

Hast du den Dienst schon eingerichtet, muss er nach dem Hochladen der neuen Version einmal erneuert werden. In der Android-App bleibt der KI-Chat aus, bis du ihn in der Admin-App unter „Preise“ einschaltest.

### 4a. Anmelden mit Google einschalten (zurückgestellt)

**Am 25. Dezember zurückgestellt:** Google zeigt dabei allen Nutzern deine E-Mail-Adresse. Willst du es später doch, leg zuerst ein Google-Konto nur für die App an, ohne deinen Namen, und nimm es bei „Support-E-Mail“.

Solange du das nicht machst, sieht niemand etwas davon. Am besten am Computer. Am iPhone in Safari links in der Adresszeile auf das Symbol und dann auf „Desktop-Website anfordern“. Google ändert manchmal die Namen der Knöpfe. Findest du etwas nicht, schick ein Bildschirmfoto.

**Erst in Firebase**

1. `console.firebase.google.com` öffnen und dein Projekt „heimtraining“ antippen.
2. Links auf „Authentication“ (steht unter „Sicherheit“ oder „Entwickeln“), oben auf „Anmeldemethode“.
3. Auf „Neuen Anbieter hinzufügen“, dann auf „Google“.
4. Den Schalter „Aktivieren“ einschalten. Bei „Öffentlicher Name des Projekts“ `Heimtraining` eintragen.
5. Bei „Support-E-Mail“ eine Adresse auswählen. Nutzer können sie bei der Anmeldung sehen. Hast du die neue App-Adresse aus Schritt 3 als Google-Konto, nimm die.
6. Auf „Speichern“ tippen.
7. In der Liste noch einmal auf „Google“ tippen und „Web-SDK-Konfiguration“ aufklappen. Dort steht die **Web-Client-ID**. Sie endet auf `.apps.googleusercontent.com`.
8. Nur diese Web-Client-ID kopieren und im Chat schicken. Sie ist nicht geheim. Das „Web-Client-Secret“ darunter **ist** geheim, das schickst du niemandem, auch nicht Claude.

**Dann in der Google Cloud Console**

1. `console.cloud.google.com/auth/clients` öffnen, mit demselben Google-Konto. Oben muss das Projekt „heimtraining“ stehen, sonst dort auswählen.
2. In der Liste den Eintrag mit dem Typ „Webanwendung“ antippen. Er heißt meistens „Web client (auto created by Google Service)“.
3. Nach unten zu „Autorisierte Weiterleitungs-URIs“. Was schon drinsteht, bleibt.
4. Viermal auf „URI hinzufügen“ und je eine Zeile einfügen, genau so, mit großem H und dem Strich am Ende:

```
https://jarvis-sketch-ui.github.io/Heimtraining/
```
```
https://jarvis-sketch-ui.github.io/Heimtraining/test/
```
```
https://jarvis-sketch-ui.github.io/Heimtraining/admin/
```
```
https://jarvis-sketch-ui.github.io/Heimtraining/test/admin/
```

5. Auf „Speichern“ tippen. Es kann 5 Minuten bis ein paar Stunden dauern, bis es gilt.
6. Links auf „Zielgruppe“. Steht dort „Wird getestet“, auf „App veröffentlichen“ tippen. Steht dort „In Produktion“, ist alles gut.

Danach trägt Claude die Kennung ein, prüft alles und fragt dich vor dem Hochladen.

**Dein eigenes Konto verbinden**

1. App öffnen und wie immer mit E-Mail und Passwort anmelden.
2. Auf das Zahnrad tippen, dann „Alle Einstellungen“. Bei „Konto“ steht jetzt „Google“, dort auf „Verbinden“ und dein Google-Konto auswählen.
3. Jetzt geht „Weiter mit Google“ auch in der Master-App. Das Passwort geht weiter. Es ist egal, wenn dein Google-Konto eine andere E-Mail hat.

Tippst du in der App zuerst auf „Weiter mit Google“ und sie fragt „Neues Konto?“, nimm „Ich habe schon ein Konto“. Deine Daten bleiben, wo sie sind.

**Google sagt „redirect_uri_mismatch“?** Dann fehlt eine der vier Adressen, ein Zeichen ist anders oder Google braucht noch etwas Zeit.

**Für die Android-App, erst nach Schritt 9**

1. In der Play Console (`play.google.com/console`) die App öffnen und oben nach „App-Signatur“ suchen. Dort unter „Zertifikat für App-Signaturschlüssel“ den **SHA-1-Fingerabdruck** kopieren.
2. In Firebase oben links auf das Zahnrad, „Projekteinstellungen“, nach unten zu „Meine Apps“, „App hinzufügen“, Android.
3. Paketname: `io.github.jarvissketchui.heimtraining`. Den SHA-1 einfügen und auf „App registrieren“. Die Datei, die Firebase dann anbietet, brauchst du nicht.

Zum Testen vor dem Play Store gibt es einen zweiten Paketnamen und Fingerabdruck. Den schickt dir Claude mit der Test-App.

## Teil 2: Google Play Store

### 5. Namen entscheiden

Claude hat Vorschläge geprüft. Schau selbst noch nach, ob dein Favorit frei ist: im Play Store, auf `register.dpma.de` und auf `tmdn.org/tmview`. Der Name im Store lässt sich später ändern, die technische Kennung der App **nie mehr**. Darum muss er vor Schritt 9 feststehen.

### 6. Auf einem echten Android-Handy testen

Die App lief noch nie auf einem echten Handy. Das ist der wichtigste Test.

1. Android-Handy ausleihen, ab Android 8.
2. Die Datei, die auf `.apk` endet, aus dem Chat auf das Handy schicken und antippen.
3. Android fragt, ob du Apps aus dieser Quelle erlaubst: ja. Warnt Google Play Protect: „Trotzdem installieren“.
4. Ausprobieren und abhaken:
   - [ ] Anmelden, deine Daten sind da
   - [ ] Ein Training starten, Sätze eintragen, Pause abwarten
   - [ ] Einen Lauf aufzeichnen, **Bildschirm aus**, 10 Minuten gehen, Strecke prüfen
   - [ ] Erinnerung einschalten und warten, bis sie kommt. Beim Antippen muss die App aufgehen
   - [ ] Health Connect verbinden: Coach, Körper
   - [ ] Widget auf den Startbildschirm legen
   - [ ] Mit einem Test-Konto: Konto löschen
5. Was nicht klappt, als Bildschirmfoto in den Chat.

### 7. Entwicklerkonto bei Google

Unter `play.google.com/console/signup`. Du brauchst:

- ein Alter ab **18**. Bist du jünger, eröffnet ein Erwachsener das Konto auf seinen Namen
- **25 US-Dollar** mit Kreditkarte oder Debitkarte, einmalig
- einen Ausweis und ein Android-Handy (das geliehene reicht)

Dein richtiger Name steht im Store, das lässt sich bei einem privaten Konto nicht ändern. Google prüft die Angaben, das kann einige Tage dauern. Was du genau auswählst, steht in [PLAYSTORE.md](PLAYSTORE.md), Punkt 2.

### 8. Schlüssel für die App

Jede Android-App wird mit einer Schlüssel-Datei unterschrieben. Claude erzeugt sie erst, wenn du Ja sagst. Du bekommst die Datei und ein Passwort. Speichere beides an zwei sicheren Orten und gib es niemandem.

### 9. App bei Google eintragen

Alle Antworten zum Kopieren stehen in [PLAYSTORE.md](PLAYSTORE.md), in der gleichen Reihenfolge wie bei Google. Texte und Bilder für den Store sind fertig. Selbst machen musst du:

- ein kurzes Video vom Laufen mit dem geliehenen Handy (Anleitung in Punkt 4)
- ein Test-Konto für die Prüfer. Das Passwort kommt nur zu Google, nie in dieses Projekt

### 10. 12 Tester, 14 Tage lang

Google verlangt das bei neuen privaten Konten. Frag 15 bis 20 Leute mit Android-Handy, denn es müssen immer mindestens 12 dabei bleiben. Eine fertige Nachricht zum Verschicken steht in PLAYSTORE.md, Punkt 7. Danach fragt Google nach deinen Erfahrungen, auch dafür gibt es Vorlagen.

## Teil 3: Viel später

### 11. Bezahlen einschalten

Am Anfang ist alles kostenlos. Zum Geldverdienen brauchst du ein Gewerbe (unter 18 über deine Eltern) und ein paar Einstellungen bei Google und Cloudflare, etwa zwei Stunden. Der Dienst selbst kostet nichts, Google behält von jedem Abo zurzeit 15 %. Die sieben Schritte stehen in [`server/kauf/README.md`](../server/kauf/README.md). Der Schalter ist danach in der Admin-App unter „Preise“.

## Noch offen und wichtig

- Die Rechtstexte hat noch niemand geprüft, der sich mit Recht auskennt.
- Entscheide, ob die App ab 13 oder erst ab 16 sein soll. Ab 16 ist einfacher, weil dann niemand das Okay der Eltern braucht. Sag es Claude vor Schritt 9.
