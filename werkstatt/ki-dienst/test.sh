#!/bin/bash
# Prüft den KI-Dienst lokal, ohne Cloudflare-Konto:  bash werkstatt/ki-dienst/test.sh
# Braucht den Firestore-Emulator aus werkstatt/regeln (wird mitgestartet) und Python mit cryptography.
cd "$(dirname "${BASH_SOURCE[0]}")" || exit 1; [ -d node_modules ] || npm install --no-audit --no-fund || exit 1; rm -rf .wrangler; python3 tok.py || exit 1; node krise.mjs || exit 1
rm -f saat.log; bash ../regeln/test.sh an > saat.log 2>&1 & (cd jwk && python3 -m http.server 8790 --bind 127.0.0.1 > /dev/null 2>&1) & npx wrangler dev --port 8791 --ip 127.0.0.1 --local > dev.log 2>&1 &
trap 'kill $(jobs -p) 2>/dev/null; pkill -f "http.server 8790 --bind"; pkill -f "wrangler dev --port 8791"' EXIT # der Emulator beendet sich mit regeln/test.sh
for i in $(seq 1 80); do curl -s -o /dev/null http://127.0.0.1:8791/ && grep -q '^Saat' saat.log && da=1 && break; sleep 0.5; done # erst wenn die Beispiel-Abos eingetragen sind
[ -n "$da" ] || { echo "FEHLER: Dienst oder Datenbank startet nicht, es wurde NICHTS geprüft"; tail -3 saat.log dev.log | cut -c1-300; exit 1; }
if [ "$1" = "an" ]; then echo "KI-Dienst läuft auf 8791, beenden mit Strg+C"; wait; exit; fi
python3 t.py; echo "61 Sekunden warten, weil der Dienst höchstens 5 Fragen pro Minute erlaubt"; sleep 61; python3 t2.py
