# KI-Coach für Heimtraining

Kleiner Dienst auf Cloudflare Workers. Er beantwortet freie Fragen an den Coach.

- Nur angemeldete, bestätigte Heimtraining-Konten dürfen fragen (Firebase-Anmeldung wird geprüft).
- Grenzen: 30 Fragen pro Person und Tag, 5 pro Minute, 220 am Tag für alle zusammen. Das passt in das kostenlose Tageskontingent.
- Fragen und Antworten werden nicht gespeichert und nicht protokolliert.

[![Deploy to Cloudflare](https://deploy.workers.cloudflare.com/button)](https://deploy.workers.cloudflare.com/?url=https://github.com/Jarvis-sketch-ui/heimtraining/tree/main/server/ki)

Danach die angezeigte Adresse (`https://….workers.dev`) in der App unter Coach, Fragen eintragen. Das Feld sieht nur der Admin.
