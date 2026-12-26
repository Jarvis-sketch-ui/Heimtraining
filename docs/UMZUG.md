# Code aus dem öffentlichen GitHub holen

Plan vom 26. Dezember 2026. **Noch nichts davon ist gemacht.** Jeder Schritt braucht vorher ein Ja des Nutzers.

## Worum es geht

Das Projekt liegt offen auf GitHub, weil die kostenlose Website dort nur mit offenen Projekten geht. Stellt man es jetzt auf privat, ist die Website sofort weg.

Ehrlich dazu: Den Code einer Website kann jeder im Browser ansehen, auch nach dem Umzug. Geheim werden die Werkzeuge, Tests, Pläne, der Verlauf und die iPhone-App. Schutz vor Kopien geben vor allem Name, Urheberrecht und die Datenbank, an die niemand herankommt.

## Weg

1. **Neues Zuhause für die Website: Cloudflare Pages**, kostenlos. Grenzen: 500 Uploads im Monat, 25 MB je Datei, 20.000 Dateien ([Quelle](https://developers.cloudflare.com/pages/platform/limits/)). Der Nutzer legt das Konto an und verbindet „Cloudflare“ in Claude.
2. **Adresse aussuchen.** mantaro.app war am 26. Dezember frei, kostet aber Geld im Jahr. Ohne eigene Adresse gibt es kostenlos eine mit `pages.dev`. Erst Preis zeigen, dann fragen.
3. **Neue Adresse eintragen:** in Firebase bei den erlaubten Adressen, in der App (`siteUrl`, Schutzregel, Rechtstexte), im App Store.
4. **Beide Adressen laufen nebeneinander.** Auf der alten steht „Wir sind umgezogen“.
5. **Daten mitnehmen.** Mit Konto genügt Anmelden auf der neuen Adresse. Ohne Konto liegen die Daten nur im Browser unter der alten Adresse. Die alte Seite muss sie deshalb als Sicherung mitgeben, sonst wären sie weg.
6. **Erst danach** das Projekt auf privat stellen. Die alte Adresse lebt in einem kleinen offenen Projekt weiter, das nur den Umzugs-Hinweis enthält. Es muss wieder `Heimtraining` heißen, damit die Adresse stimmt.

## Nicht vergessen

- Was schon öffentlich war, kann jemand kopiert haben. Das lässt sich nicht zurückholen.
- Private Projekte haben bei GitHub begrenzte kostenlose Rechenzeit. Der iPhone-Bau auf GitHubs Mac verbraucht sie schneller als andere.
