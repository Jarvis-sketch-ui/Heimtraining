#!/bin/bash
# Sucht Fehler im Programmcode (unbekannte Namen, doppelte Schlüssel ...):  bash werkstatt/pruefen/test.sh
cd "$(dirname "${BASH_SOURCE[0]}")" || exit 1; [ -d node_modules ] || npm install --no-audit --no-fund || exit 1
python3 - <<'P'
import re
s=open('../../index.html',encoding='utf-8').read(); t=re.findall(r'<script>(.*?)</script>',s,re.S); open('haupt.js','w',encoding='utf-8').write(t[-1]); open('admin.js','w',encoding='utf-8').write(re.findall(r'<script>(.*?)</script>',open('../../admin/index.html',encoding='utf-8').read(),re.S)[-1])
P
npx eslint haupt.js admin.js; f=$?; rm -f haupt.js admin.js; node doppelt.mjs || f=1; exit $f
