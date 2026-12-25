#!/bin/bash
# Prüft die Datenbank-Regeln gegen den Firestore-Emulator:  bash werkstatt/regeln/test.sh
# Der Emulator wird direkt gestartet, weil firebase-tools sonst ein neueres Java verlangt.
cd "$(dirname "${BASH_SOURCE[0]}")" || exit 1
[ -d node_modules ] || npm install --no-audit --no-fund || exit 1
sed "s/ADMIN-MAIL-HIER/admin@beispiel.de/" firestore.rules.vorlage > firestore.rules
jar() { ls -t ~/.cache/firebase/emulators/cloud-firestore-emulator-*.jar 2>/dev/null | head -1; }
[ -n "$(jar)" ] || npx firebase setup:emulators:firestore
java -jar "$(jar)" --host 127.0.0.1 --port 8085 --rules firestore.rules > em.log 2>&1 & E=$!; trap 'kill $E 2>/dev/null' EXIT
for i in $(seq 1 60); do curl -s -o /dev/null http://127.0.0.1:8085/ && break; sleep 0.5; done
if [ "$1" = "an" ]; then echo "Emulator läuft auf 8085, beenden mit Strg+C"; node saat.mjs; wait $E; exit; fi
# Abgelehnte Zugriffe schreibt Firebase als Warnung, die sind gewollt und landen in der Protokolldatei
node t.mjs 2> protokoll.log; node t2.mjs 2>> protokoll.log
