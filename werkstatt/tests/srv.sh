#!/bin/bash
# Startet die drei kleinen Server für die Tests: 8765 = ganze Website, 8767 = dieser Ordner, 8769 = Web-Teil der Android-App
T="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"; R="$(cd "$T/../.." && pwd)"
an() { curl -s -o /dev/null "http://127.0.0.1:$1/" || (cd "$2" && nohup python3 -m http.server "$1" --bind 127.0.0.1 >/dev/null 2>&1 &); }
if [ "$1" = "aus" ]; then pkill -f "http.server 876[579] --bind 127.0.0.1"; exit 0; fi
an 8765 "$R"; an 8767 "$T"; [ -d "$R/android-app/www" ] && { echo 32 > "$R/android-app/www/v.txt"; an 8769 "$R/android-app/www"; }
sleep 1
