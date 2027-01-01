# Mantaro: Code zum Prüfen

Mantaro ist eine Trainings-App auf Deutsch: eine Website und dieselbe Seite als iPhone-App für Apples App Store. Der Betreiber programmiert nicht selbst. Antworte ihm kurz, auf Deutsch und ohne Fachwörter.

## Auftrag

Prüfe den Code und melde nur echte Fehler. Gehe in dieser Reihenfolge vor:

1. **Daten der Nutzer**: Kann etwas verloren gehen, überschrieben werden oder beim falschen Konto landen? (`lesbar/app-01.js`, `app-08.js`, `app-10.js`)
2. **Sicherheit**: Anmeldung, Datenbank-Regeln, eingeschleuster Text, Zugriff auf fremde Daten (`code/werkstatt/regeln/`, `lesbar/app-08.js`, `code/admin/index.html`)
3. **Geld**: Kann jemand Pro ohne Bezahlen bekommen oder doppelt zahlen? (`code/server/kauf/src/index.js`)
4. **Abstürze und falsche Rechnungen**: Training, Essen, Laufen, Coach (übrige Dateien in `lesbar/`)
5. **iPhone-App**: Swift-Teile, Widgets, Apple Health (`code/ios-app/`)

Nimm dir pro Antwort höchstens ein bis zwei Dateien vor, lies sie ganz und sag danach, welche du geprüft hast und welche noch fehlen.

## So meldest du einen Fehler

- Wo: Datei und Name der Funktion
- Was passiert, mit einem konkreten Beispiel
- Wie schlimm: hoch, mittel oder klein
- Vorschlag zur Lösung
- Wie sicher du bist. Was du nur vermutest, schreib als Vermutung.

Geschmack, Formatierung und „könnte man schöner schreiben“ bitte weglassen.

## Was wo liegt

| Ordner | Inhalt |
|---|---|
| `lesbar/` | Die Haupt-App, ordentlich eingerückt und in Teile zerlegt. **Nur zum Lesen.** Die Teile ergeben zusammen ein einziges Programm, alle Namen gelten in allen Teilen. Übersicht: `lesbar/INHALT.md` |
| `code/index.html` | Dieselbe Haupt-App im Original, sehr lange Zeilen |
| `code/admin/` | Master-App für den Betreiber |
| `code/server/` | Zwei kleine Dienste: Käufe prüfen, KI-Fragen |
| `code/ios-app/` | iPhone-App, Widgets, eingebaute Teile |
| `code/figur/`, `code/ki/`, `code/karte/` | 3D-Person, Erkennung auf dem Gerät, Karte |
| `code/werkstatt/` | Bauen, Tests, Datenbank-Regeln, Rechtstexte |
| `code/docs/` | Stand, Technik, Entscheidungen. Zuerst `TECHNIK.md` lesen |

## Das ist Absicht

- Der Firebase-Schlüssel in der Seite ist öffentlich. Geschützt wird über die Datenbank-Regeln.
- `ADMIN-MAIL-HIER` in den Regeln ist ein Platzhalter.
- Bezahlen ist noch ausgeschaltet, Anmelden mit Google und Apple noch unsichtbar.
- Alles steckt in einer Datei ohne Baukasten, das soll so bleiben.
- Nicht dabei: Bilder, 3D-Daten, KI-Modelle, fremde Bibliotheken (Firebase, ONNX Runtime, MapLibre, ZXing) und die stillgelegte Android-App.
