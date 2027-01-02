#!/bin/bash
# Bringt Dateien vom Zweig "werkstatt" auf "main". main ist die öffentliche Website (GitHub Pages).
#
#   bash werkstatt/veroeffentlichen.sh test "Was neu ist"   nur die Testseite /test/ (und was sie braucht)
#   bash werkstatt/veroeffentlichen.sh echt "Was neu ist"   die echte Website. NUR nach ausdrücklichem Ja des Nutzers!
#
# Mit TROCKEN=1 davor passiert alles außer dem Hochladen.
set -e
ART="$1"; TEXT="$2"; R="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"; cd "$R"
[ "$ART" = test ] || [ "$ART" = echt ] || { echo "So geht es: bash werkstatt/veroeffentlichen.sh test|echt \"Was neu ist\""; exit 1; }
[ -n "$TEXT" ] || { echo "Bitte kurz dazuschreiben, was neu ist."; exit 1; }
nr() { grep -oE "$2-v[0-9]+" "$1" 2>/dev/null | head -1 | grep -oE "[0-9]+$"; }
python3 werkstatt/bauen.py > /dev/null
git fetch -q origin main
Z="$(mktemp -d)"; git worktree add -q --detach "$Z" origin/main; trap 'git worktree remove --force "$Z" >/dev/null 2>&1' EXIT
hin() { for d in "$@"; do rm -rf "$Z/$d"; mkdir -p "$(dirname "$Z/$d")"; cp -R "$d" "$Z/$d"; done; }
V="$(cat v.txt)"; ALT="$(cat "$Z/v.txt")"
if [ "$ART" = echt ] && [ "$V" -le "$ALT" ]; then echo "Online ist schon Version $ALT. Erst APP_VER in index.html erhöhen und oben in NEWS einen Eintrag schreiben."; exit 1; fi
# Jede Veröffentlichung braucht eine neue Nummer im Zwischenspeicher, sonst sehen Leute die alte Seite
if [ "$ART" = echt ]; then L="$(nr sw.js heimtraining)"; M="$(nr "$Z/sw.js" heimtraining)"; [ "$L" -gt "$M" ] || sed -i.bak "s/heimtraining-v$L/heimtraining-v$((M+1))/" sw.js; rm -f sw.js.bak; fi
N=$(( $(nr "$Z/test/sw.js" htest) + 1 )); sed "s/heimtraining-v[0-9]*/htest-v$N/" sw.js > test/sw.js
# recht/ gehört auch zur echten Website: geht darum nur mit ihr zusammen online
hin test karte ki server fb zxing figur
[ "$ART" = echt ] && hin recht index.html sw.js v.txt admin icons manifest.webmanifest apple-touch-icon.png icon-192.png icon-512.png README.md
git -C "$Z" add -A; if git -C "$Z" diff --cached --quiet; then echo "Es gibt nichts Neues."; exit 0; fi
git -C "$Z" diff --cached --stat | tail -25
if git -C "$Z" diff --cached | grep -iE "^\+.*(BEGIN [A-Z ]*PRIVATE KEY|ghp_[A-Za-z0-9]{20}|github_pat_)" >/dev/null; then echo "Stopp: Darin steckt ein geheimer Schlüssel."; exit 1; fi
[ "$ART" = test ] && T="Testseite: $TEXT" || T="Version $V: $TEXT"
git -C "$Z" commit -q -m "$T"
if [ -n "$TROCKEN" ]; then echo "Probelauf: nichts hochgeladen."; exit 0; fi
git -C "$Z" push -q origin HEAD:main; echo "Hochgeladen. GitHub braucht 1 bis 2 Minuten."
U="https://jarvis-sketch-ui.github.io/Heimtraining/$([ "$ART" = test ] && echo test/ || true)v.txt"
for i in $(seq 1 20); do sleep 10; [ "$(curl -fsS "$U?$(date +%s)" 2>/dev/null | tr -d '[:space:]')" = "$V" ] && { echo "Online: Version $V"; exit 0; }; done
echo "Noch nicht zu sehen (oder die Adresse ist von hier gesperrt). Später nachsehen: $U"
