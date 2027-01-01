#!/bin/bash
# Prüfdaten für alle Skills: bash alle.sh <ordner> [JEDES]
cd "$(dirname "$0")"; mkdir -p "$1"; export JEDES=${2:-4}
echo ls lst lse lsf stuetz fl fla fle flt bl bla ble blt pl pla ple plt lean kr krz hs hsb wand haeng hollow klimm neg fuss hoch lhoch lieg leng bogen einh einn ein pike pikeh hpn hp dips sdips knie pi pih pin pis beinh df dfn dft flr plr mu mun mus | tr ' ' '\n' | xargs -P4 -I{} sh -c "[ -s $1/{}.json ] || timeout 300 python3 punkte.py echt $1/{}.json {}"
