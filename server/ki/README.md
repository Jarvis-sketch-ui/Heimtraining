# KI-Coach für Heimtraining

Kleiner Dienst auf Cloudflare Workers. Er beantwortet freie Fragen an den Coach.

- Nur angemeldete, bestätigte Heimtraining-Konten dürfen fragen (Firebase-Anmeldung wird geprüft).
- Grenzen: 30 Fragen pro Person und Tag, 5 pro Minute, 220 am Tag für alle zusammen. Das passt in das kostenlose Tageskontingent.
- Fragen und Antworten werden nicht gespeichert und nicht protokolliert.
- Erlaubt sind nur die Website und die Android-App (Herkunft `https://localhost`). Ist der KI-Coach in der Admin-App für Android an (`config/app.droid.ki`) und Bezahlen dort aus (`droid.kauf`), brauchen Android-Nutzer kein Pro. Sonst gilt das Abo wie auf der Website.
- Schreibt jemand in Not, kommen sofort feste Hilfe-Nummern, ohne KI, ohne Pro und ohne Zähler. Die Liste dafür steht in `src/krise.js` und wortgleich in der App (`index.html`). Prüfen mit `node werkstatt/ki-dienst/krise.mjs`.

[![Deploy to Cloudflare](https://deploy.workers.cloudflare.com/button)](https://deploy.workers.cloudflare.com/?url=https://github.com/Jarvis-sketch-ui/heimtraining/tree/main/server/ki)

Danach die angezeigte Adresse (`https://….workers.dev`) in der App unter Coach, Fragen eintragen. Das Feld sieht nur der Admin.
