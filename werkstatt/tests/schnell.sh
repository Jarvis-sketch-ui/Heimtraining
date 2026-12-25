#!/bin/bash
# Schnelle Runde: bauen, Code prüfen, die wichtigsten Abläufe klicken. Etwa 5 Minuten.
T="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"; cd "$T" || exit 1; bash srv.sh; python3 ../bauen.py | tail -1; python3 int.py
f=0; for t in "../lauf/test.mjs" fer.py csp.py xss.py w1.py w2.py w6.py t24.py t28.py t60.py t64.py c5.py "sim/zust.py 390x844 d" "sim/essen2.py"; do
  a="$( { case "$t" in *.mjs) node $t;; *) timeout 280 python3 $t;; esac; } 2>&1 )"; c=$?
  if [ $c -ne 0 ] || echo "$a" | grep -qE "^FEHLER|Traceback|^  !! "; then f=1; echo "FEHLER in $t"; echo "$a" | grep -E "^FEHLER|Error|^  !! " | head -5; else echo "ok     $t"; fi
done; exit $f
