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
| 5 | App aufs eigene iPhone spielen und testen | 1 Std | 0 € |
| 6 | Mitglied bei Apple werden | 30 Min, dann warten | 99 US-Dollar im Jahr |
| 7 | App bei Apple eintragen | 2 Stunden | 0 € |
| 8 | Nachricht aufs Handy, wenn die App abstürzt | 20 Min | 0 € |
| 9 | Bezahlen einschalten (viel später) | | Gewerbe |

## Teil 1: Neue Version auf die Website

### 0. Sicherung als Datei machen

Version 33 ist seit dem 25. Dezember online. In Version 30 steckte ein Fehler: Mit eingetragener Körpergröße kamen Plan, Läufe, Essen und Gewicht nicht mehr in deinem Konto an. Auf deinem Handy ist alles da.

1. App öffnen, auf das Zahnrad tippen, dann „Alle Einstellungen“. Weiter unten bei „Sicherung“ auf „Als Datei sichern“ tippen.
2. Die App auf jedem deiner Geräte einmal öffnen, solange du Internet hast. Das Update kommt von selbst, danach auch deine Daten ins Konto.
3. Vorher weder die App noch die Browserdaten löschen.

### 1. Ansehen und Ja sagen

Für Version 33 erledigt. Bei jeder neuen Version zeigt Claude dir die Bilder im Chat und fragt dann genau, was wohin hochgeladen wird. Erst kommt die Testseite, dann die echte Website.

### 2. Regeln in Firebase eintragen

Die Regeln schützen die Daten aller Nutzer. Am 1. Januar kamen neue Regeln dazu: Nur bestätigte E-Mail-Adressen dürfen speichern, und Abstürze werden gemeldet. **Erst eintragen, wenn die neue Version auf der echten Website ist.** Am besten am Computer.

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

Das steht dann öffentlich in der App. Ohne Impressum lehnt Apple die App ab.

### 4. KI-Coach verbinden (kann warten)

Ohne diesen Schritt antwortet der Coach mit den eingebauten Antworten.

1. Kostenloses Konto bei `dash.cloudflare.com` anlegen.
2. Auf GitHub im Projekt den Ordner `server/ki` öffnen und den Knopf „Deploy to Cloudflare“ antippen.
3. Allem zustimmen und warten, bis eine Adresse erscheint. Sie endet auf `workers.dev`.
4. Admin-App öffnen, oben „Echte Seite“, unten „Preise“. Bei „KI-Coach“ die Adresse einfügen und speichern.

Hast du den Dienst schon eingerichtet, muss er nach dem Hochladen der neuen Version einmal erneuert werden. In der App bleibt der KI-Chat aus, bis du ihn in der Admin-App unter „Preise“ einschaltest.

### 4a. Anmelden mit Google einschalten (zurückgestellt)

**Am 25. Dezember zurückgestellt:** Google zeigt dabei allen Nutzern deine E-Mail-Adresse. Willst du es später doch, leg zuerst ein Google-Konto nur für die App an, ohne deinen Namen, und nimm es bei „Support-E-Mail“.

Solange du das nicht machst, sieht niemand etwas davon. Am besten am Computer. Am iPhone in Safari links in der Adresszeile auf das Symbol und dann auf „Desktop-Website anfordern“. Google ändert manchmal die Namen der Knöpfe. Findest du etwas nicht, schick ein Bildschirmfoto.

**Erst in Firebase**

1. `console.firebase.google.com` öffnen und dein Projekt „heimtraining“ antippen.
2. Links auf „Authentication“ (steht unter „Sicherheit“ oder „Entwickeln“), oben auf „Anmeldemethode“.
3. Auf „Neuen Anbieter hinzufügen“, dann auf „Google“.
4. Den Schalter „Aktivieren“ einschalten. Bei „Öffentlicher Name des Projekts“ `Mantaro` eintragen.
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

**Für die iPhone-App** braucht es dazu eine zweite Kennung vom Typ „iOS“ und „Mit Apple anmelden“. Beides geht erst mit Schritt 6, die Anleitung steht in [IPHONE.md](IPHONE.md) ganz unten.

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

## Teil 2: App Store

### 5. App aufs eigene iPhone spielen und testen

Die App lief noch nie auf einem echten iPhone. Das ist der wichtigste Test. Mit Kabel und MacBook geht es kostenlos, Anleitung in [IPHONE.md](IPHONE.md), Weg 1. Dann ausprobieren und abhaken:

- [ ] Anmelden, deine Daten sind da
- [ ] Ein Training starten, Sätze eintragen, Pause abwarten
- [ ] Einen Lauf aufzeichnen, **Bildschirm aus**, 10 Minuten gehen, Strecke prüfen
- [ ] Apple Health verbinden
- [ ] Erinnerung einschalten und warten, bis sie kommt
- [ ] Widget auf den Startbildschirm legen
- [ ] **Kamera-Coach mit einem echten Skill**: Stimmt, was er sagt?
- [ ] Mit einem Test-Konto: Konto löschen

Was nicht klappt, als Bildschirmfoto in den Chat.

### 6. Mitglied bei Apple werden

99 US-Dollar im Jahr. Bist du noch nicht volljährig, meldet sich ein Elternteil an. Was du genau auswählst, steht in [APPSTORE.md](APPSTORE.md), Punkt 2. Dort auch das Programm für kleine Firmen: Damit behält Apple nur 15 %, man muss sich aber extra dafür anmelden.

### 7. App bei Apple eintragen

Alle Antworten und Texte zum Kopieren stehen in [APPSTORE.md](APPSTORE.md), von oben nach unten. Das Passwort für das Prüfer-Konto kommt nur zu Apple, nie in dieses Projekt.

### 8. Nachricht aufs Handy, wenn die App abstürzt

Abstürze siehst du nach Schritt 2 in der Master-App. Für die Nachricht aufs Handy braucht es den kleinen Dienst aus [`server/kauf/README.md`](../server/kauf/README.md) bei Cloudflare. Danach die Master-App auf den Startbildschirm legen, von dort öffnen und bei den Abstürzen auf „Einschalten“ tippen.

## Teil 3: Viel später

### 9. Bezahlen einschalten

Am Anfang ist alles kostenlos. Zum Geldverdienen brauchst du ein Gewerbe (unter 18 über deine Eltern) und ein paar Einstellungen bei Apple und Cloudflare. Der Dienst selbst kostet nichts. Der Teil für Apple fehlt darin noch, den baut Claude vorher. Die sieben Schritte stehen in [`server/kauf/README.md`](../server/kauf/README.md). Der Schalter ist danach in der Admin-App unter „Preise“.

## Noch offen und wichtig

- Die Rechtstexte hat noch niemand geprüft, der sich mit Recht auskennt.
- Entscheide, ob die App ab 13 oder erst ab 16 sein soll. Ab 16 ist einfacher, weil dann niemand das Okay der Eltern braucht. Sag es Claude vor Schritt 7.
