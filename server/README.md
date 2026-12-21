# Heimtraining Server

Zwei Aufgaben, beide als Firebase Cloud Functions:

1. **Foto-Erkennung** (`photo`): Nimmt ein Foto, prüft, ob die Person Pro hat, und fragt die Claude-API nach Lebensmitteln und Nährwerten.
2. **Zahlungen** (`checkout`, `stripeHook`): Erst nötig, wenn echte Abos starten.

## Voraussetzungen
- Firebase-Projekt auf den Tarif **Blaze** umstellen (Kreditkarte nötig, kleine Nutzung ist meist kostenlos).
- Ein API-Schlüssel von console.anthropic.com (kostet pro Foto etwa 1 bis 2 Cent).
- Für echte Zahlungen: ein Stripe-Konto (muss eine volljährige Person führen).

## Einrichten
```
npm install -g firebase-tools
firebase login
cd server/functions && npm install
firebase functions:secrets:set ANTHROPIC_API_KEY
firebase deploy --only functions:photo --project heimtraining-d3218
```
Die angezeigte Adresse von `photo` in der Admin-App unter **Mehr, Foto-Erkennung** eintragen.
Die Admin-E-Mail als Umgebungsvariable `ADMIN_EMAIL` setzen (Datei `server/functions/.env`, nicht ins Repository hochladen).

## Echte Zahlungen später
1. In Stripe vier Preise anlegen (Plus/Pro, monatlich/jährlich) und ihre IDs in `.env` als `PRICE_PLUS_M`, `PRICE_PLUS_Y`, `PRICE_PRO_M`, `PRICE_PRO_Y` eintragen.
2. `firebase functions:secrets:set STRIPE_SECRET_KEY` und `STRIPE_WEBHOOK_SECRET`.
3. `firebase deploy --only functions`, Webhook in Stripe auf `stripeHook` zeigen lassen.
4. In den Firestore-Regeln das Schreiben von `subs` durch die App entfernen und in der Admin-App den Testmodus ausschalten.
