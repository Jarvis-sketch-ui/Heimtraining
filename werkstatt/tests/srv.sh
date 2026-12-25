#!/bin/bash
# Startet die drei kleinen Server für die Tests: 8765 = ganze Website, 8767 = dieser Ordner, 8769 = Web-Teil der Android-App
# Mit HT_PLUS=100 davor laufen sie auf 8865, 8867 und 8869, so stören sich mehrere Arbeitskopien nicht.
T="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"; R="$(cd "$T/../.." && pwd)"; P="${HT_PLUS:-0}"; A=$((8765+P)); B=$((8767+P)); C=$((8769+P))
an() { curl -s -o /dev/null "http://127.0.0.1:$1/" || (cd "$2" && nohup python3 -m http.server "$1" --bind 127.0.0.1 >/dev/null 2>&1 &); }
if [ "$1" = "aus" ]; then for n in $A $B $C; do pkill -f "http.server $n --bind 127.0.0.1"; done; exit 0; fi
an $A "$R"; an $B "$T"; [ -d "$R/android-app/www" ] && { cat "$R/v.txt" > "$R/android-app/www/v.txt"; an $C "$R/android-app/www"; }
sleep 1
