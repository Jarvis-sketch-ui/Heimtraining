#!/bin/bash
# Prüft die Datenbank-Regeln gegen den Firestore-Emulator:  bash werkstatt/regeln/test.sh
# Der Emulator wird direkt gestartet. Seit Version 1.23 braucht er Java 25, fehlt es, wird es hier einmal eingerichtet.
cd "$(dirname "${BASH_SOURCE[0]}")" || exit 1
[ -d node_modules ] || npm install --no-audit --no-fund || exit 1
sed "s/ADMIN-MAIL-HIER/admin@beispiel.de/" firestore.rules.vorlage > firestore.rules
jar() { ls -t ~/.cache/firebase/emulators/cloud-firestore-emulator-*.jar 2>/dev/null | head -1; }
[ -n "$(jar)" ] || npx firebase setup:emulators:firestore
java25() { ls -d /usr/lib/jvm/java-2[5-9]-*/bin/java 2>/dev/null | sort | tail -1; }
[ -n "$(java25)" ] || [ "$(id -u)" != 0 ] || { alt="$(readlink -f "$(command -v java)")"; apt-get update -qq; apt-get install -y -qq openjdk-25-jre-headless > /dev/null; [ -n "$alt" ] && update-alternatives --set java "$alt" > /dev/null 2>&1; } # Standard-Java bleibt, wie es war
JAVA="$(java25)"; "${JAVA:-java}" -jar "$(jar)" --host 127.0.0.1 --port 8085 --rules firestore.rules > em.log 2>&1 & E=$!; trap 'kill $E 2>/dev/null' EXIT
for i in $(seq 1 60); do curl -s -o /dev/null http://127.0.0.1:8085/ && da=1 && break; kill -0 $E 2>/dev/null || break; sleep 0.5; done
[ -n "$da" ] || { echo "FEHLER: Der Emulator startet nicht, es wurde NICHTS geprüft:"; tail -4 em.log | cut -c1-300; exit 1; }
if [ "$1" = "an" ]; then echo "Emulator läuft auf 8085, beenden mit Strg+C"; node saat.mjs; wait $E; exit; fi
# Abgelehnte Zugriffe schreibt Firebase als Warnung, die sind gewollt und landen in der Protokolldatei
f=0; set -o pipefail; node t.mjs 2> protokoll.log | tee ergebnis.log || f=1; node t2.mjs 2>> protokoll.log | tee -a ergebnis.log || f=1; grep -q '^FEHLER' ergebnis.log && f=1
[ $f = 0 ] && echo "Regeln: alles in Ordnung" || { echo "FEHLER bei den Regeln, siehe oben und werkstatt/regeln/protokoll.log"; exit 1; }
