# Ferien und Feiertage

`FERIEN` und `FEIER` in `index.html` kommen aus den offenen Daten von OpenHolidays (Lizenz ODbL, Hinweis steht in der App beim Schlafplan). Sie reichen bis Sommer 2030.

Neu bauen: die Dateien `holidays.public.csv` und je Bundesland `s_xx.csv` aus dem GitHub-Projekt `openpotato/openholidaysapi.data` (Ordner `src/de`) hierher laden, dann `python3 ferien.py` starten und die Ausgabe in `index.html` ersetzen.

Österreich und die Schweiz: `python3 nachbarn.py` holt die Daten selbst und gibt `FERIEN` (Österreich, bis Januar 2029) und `FEIERN` (Feiertage) aus. Schweizer Schulferien sind in den Daten nur für wenige Kantone vollständig, deshalb trägt man sie in der App mit „Ferien bis“ ein. Das gilt auch für jedes andere Land.

In der App: Schulferien sieht nur, wer unter 18 ist. Feiertage kommen aus der Zeitzone des Handys. Erwachsene können „Urlaub bis“ eintragen.
