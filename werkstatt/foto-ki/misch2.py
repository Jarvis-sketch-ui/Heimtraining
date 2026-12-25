import json,subprocess,re,mess
D=mess.lade(); subprocess.run(['node','misch.js','ein1.json','ein11.json'],check=True); O=json.load(open('/tmp/o.json')); a,_=mess.werte([o['res'] or [''] for o in O],D,True); b,_=mess.werte([(o['res']+o['auch']) or [''] for o in O],D,True); print('Teller sicher',a,'\nmit auch',b)
exec(open('einzel.py').read().split('for k,nm in')[0]); json.dump(X['a'],open('/tmp/a.json','w')); json.dump(X['q'],open('/tmp/q.json','w')); subprocess.run(['node','misch.js','/tmp/a.json','/tmp/q.json'],check=True); O=json.load(open('/tmp/o.json')); n=top=drin=alt=mehr=0
for l,o in zip(X['f'],O):
    if l not in MAP: continue
    w=set((MAP[l]+'|'+EXT.get(l,'')).split('|')); n+=1; r=o['res']; top+=bool(r) and r[0] in w; d=any(x in w for x in r); drin+=d; alt+=d or any(x in w for x in o['auch']) or any(x in w for a in o['alt'] for x in a); mehr+=sum(x not in w for x in r)
print(f'Einzeln: erstes richtig {100*top/n:.0f} %, dabei {100*drin/n:.0f} %, mit Vorschlägen {100*alt/n:.0f} %, Extras {mehr/n:.2f}')
