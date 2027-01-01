# Wie gut erkennt die Körpererkennung die Haltungen? python3 auswerten.py <dateien aus „echt“>
import json, math, sys
for f in sys.argv[1:]:
    for r in json.load(open(f)):
        for s in r['R']:
            o = []
            for d in (1, 2):
                D = []; C = []; g = 0
                for z in s['E']: W = s['F'][z[0]]; q = z[d]; e = [math.dist(W[i], q[i][:2]) for i in range(5, 17)]; D += e; C += [q[i][2] for i in range(5, 17)]; g += sorted(e)[9] < .06
                D.sort(); o.append(f"mitte {D[len(D)//2]:.3f} sicher {sum(C)/len(C):.2f} gut {g:2}/{len(s['E'])}")
            print(f"{r['k']:6} {'falsch ' if r['falsch'] else 'richtig'} {r['art']} {s['dreh']:4} | aufrecht {o[0]} | gedreht {o[1]}")
