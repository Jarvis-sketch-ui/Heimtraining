#!/bin/bash
# Prüft den Kauf-Dienst lokal, ohne Google- und Cloudflare-Konto:  bash werkstatt/kauf-dienst/test.sh
# Google ist nachgebaut (t.mjs), die Datenbank ist der Firestore-Emulator. Eigene Anschlüsse 18085, 18090 und 18091, stört also keine anderen Tests.
cd "$(dirname "${BASH_SOURCE[0]}")" || exit 1; [ -d node_modules ] || npm install --no-audit --no-fund || exit 1; rm -rf .wrangler; node schluessel.mjs || exit 1
sed "s/ADMIN-MAIL-HIER/admin@beispiel.de/" ../regeln/firestore.rules.vorlage > firestore.rules
jar="$(ls -t ~/.cache/firebase/emulators/cloud-firestore-emulator-*.jar 2>/dev/null | head -1)"; java="$(ls -d /usr/lib/jvm/java-2[5-9]-*/bin/java 2>/dev/null | sort | tail -1)"
[ -n "$jar" ] && [ -n "$java" ] || { echo "FEHLER: Emulator oder Java 25 fehlt. Einmal bash werkstatt/regeln/test.sh starten, das richtet beides ein."; exit 1; }
"$java" -Xmx300m -jar "$jar" --host 127.0.0.1 --port 18085 --rules firestore.rules > em.log 2>&1 & E=$!
WRANGLER_SEND_METRICS=false WRANGLER_HIDE_BANNER=true node_modules/.bin/wrangler dev --port 18091 --ip 127.0.0.1 --local --inspector-port 18092 > dev.log 2>&1 & W=$!
trap 'kill $E $W 2>/dev/null; wait 2>/dev/null; rm -f .dev.vars schluessel.json' EXIT
for i in $(seq 1 60); do curl -s -m 2 -o /dev/null http://127.0.0.1:18091/ && curl -s -m 2 -o /dev/null http://127.0.0.1:18085/ && da=1 && break; kill -0 $E 2>/dev/null && kill -0 $W 2>/dev/null || break; sleep 0.5; done
[ -n "$da" ] || { echo "FEHLER: Der Dienst startet nicht, es wurde NICHTS geprüft:"; tail -n 5 em.log dev.log | cut -c1-300; exit 1; }
node t.mjs; f=$?; grep -nE 'opaque\.|beispiel\.de|gserviceaccount|eyJ|PRIVATE' dev.log | head -3 | grep . && { echo "FEHLER: persönliche Daten im Protokoll"; f=1; }
exit $f
