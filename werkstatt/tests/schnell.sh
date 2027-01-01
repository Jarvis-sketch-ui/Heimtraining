#!/bin/bash
# Schnelle Runde: bauen, die wichtigsten Abläufe klicken. Drei Tests laufen nebeneinander, HT_NEBEN=1 macht es nacheinander.
T="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"; cd "$T" || exit 1; bash srv.sh; python3 ../bauen.py | tail -1; python3 int.py || exit 1
eins() {
  a="$( { case "$1" in *.mjs) node $1;; *) timeout 400 python3 $1;; esac; } 2>&1 )"; c=$?
  if [ $c -ne 0 ] || echo "$a" | grep -qE "^FEHLER|Traceback|^  !! "; then echo "FEHLER in $1"; echo "$a" | grep -E "^FEHLER|Error|^  !! " | head -5; return 1; fi
  echo "ok     $1"
}
export -f eins; shopt -s nullglob
printf '%s\n' "../lauf/test.mjs" ../coach/test.mjs fer.py csp.py xss.py w1.py w2.py w6.py t24.py t28.py t60.py t64.py c5.py "sim/zust.py 390x844 d" sim/essen2.py "neu33/liste19.py 1 2 3 4 5" "neu33/liste19.py 6 7 8 9 10" "neu33/liste19.py 11 12 13 14 15" "neu33/liste19.py 16 17 18 19" neu33/*.mjs $(ls neu33/*.py | grep -vE 'master|googleemu|gbasis|liste19') | xargs -P "${HT_NEBEN:-3}" -I{} bash -c 'eins "$1"' _ {}; f=$?
# Diese beiden brauchen die nachgebaute Datenbank auf einem festen Anschluss, also nacheinander
for t in neu33/master.py neu33/googleemu.py; do eins $t || f=1; done
[ $f = 0 ] && echo "Schnelle Runde: alles in Ordnung" || echo "Schnelle Runde: es gibt FEHLER"; exit $f
