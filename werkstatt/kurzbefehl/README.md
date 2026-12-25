# Kurzbefehl „Heimtraining Uhr“

Schickt Schlaf, HRV, Ruhepuls, Atmung, Schritte und Trainingsminuten der letzten Nacht aus Apple Health an die Heimtraining-App.

- `uhr.shortcut`: fertige Datei, noch nicht signiert. Sie enthält keine persönlichen Daten. Die Adresse wird beim Hinzufügen abgefragt.
- `bau.py`: baut die Datei (`python3 bau.py .`).

Signieren geht nur auf einem Mac mit angemeldeter iCloud:

    shortcuts sign --mode anyone --input uhr.shortcut --output "Heimtraining Uhr.shortcut"
