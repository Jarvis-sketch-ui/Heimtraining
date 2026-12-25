#!/bin/bash
# Einmal am Anfang einer Sitzung:  bash werkstatt/einrichten.sh          (Tests der Website)
#                                  bash werkstatt/einrichten.sh android  (dazu Android-SDK und App-Pakete)
R="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"; cd "$R" || exit 1
python3 -c "import playwright, PIL" 2>/dev/null || pip install --quiet playwright pillow --break-system-packages || pip install --quiet playwright pillow
python3 -c "import cryptography" 2>/dev/null || pip install --quiet cryptography --break-system-packages || true
command -v google-chrome chromium >/dev/null || python3 -m playwright install chromium || echo "Kein Browser gefunden. Ohne ihn laufen die Tests nicht."
python3 werkstatt/bauen.py && python3 werkstatt/tests/int.py && bash werkstatt/tests/srv.sh && echo "Website bereit: http://127.0.0.1:8765/test/"
[ "$1" = "android" ] || exit 0
(cd android-app && npm ci --no-audit --no-fund) || exit 1
python3 android-app/bauen.py test sync
export ANDROID_HOME="${ANDROID_HOME:-$HOME/android-sdk}"
if [ ! -d "$ANDROID_HOME/platforms/android-37.0" ] && [ ! -d "$ANDROID_HOME/platforms/android-37" ]; then
  echo "Lade das Android-SDK nach $ANDROID_HOME (braucht Zugriff auf dl.google.com) ..."; mkdir -p "$ANDROID_HOME/cmdline-tools"
  curl -fsSL -o /tmp/clt.zip https://dl.google.com/android/repository/commandlinetools-linux-13114758_latest.zip && unzip -q -o /tmp/clt.zip -d "$ANDROID_HOME/cmdline-tools" && rm -rf "$ANDROID_HOME/cmdline-tools/latest" && mv "$ANDROID_HOME/cmdline-tools/cmdline-tools" "$ANDROID_HOME/cmdline-tools/latest" || { echo "dl.google.com ist gesperrt. In der Cloud-Umgebung unter Netzwerkzugriff freigeben."; exit 1; }
  S="$ANDROID_HOME/cmdline-tools/latest/bin/sdkmanager"; yes | "$S" --licenses >/dev/null 2>&1; "$S" "platform-tools" "build-tools;37.0.0" || true; "$S" "platforms;android-37.0" || "$S" "platforms;android-37"
fi
echo "sdk.dir=$ANDROID_HOME" > android-app/android/local.properties
echo "Android bereit. Bauen:  ANDROID_HOME=$ANDROID_HOME python3 android-app/bauen.py test apk"
