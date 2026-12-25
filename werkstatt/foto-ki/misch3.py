import json,subprocess,mess
D=mess.lade(); subprocess.run(['node','misch.js','ein1.json','ein11.json'],check=True); O=json.load(open('/tmp/o.json')); a,_=mess.werte([o['res'] or [''] for o in O],D,True); b,_=mess.werte([(o['res']+o['auch']) or [''] for o in O],D,True); print('Teller sicher',a,'\nmit auch',b)
ix={d[0]:k for k,d in enumerate(D)}
for i in (1718,1513,1409,660,540,2,9,6,107,113,125): print(i,O[ix[i]]['res'],'| auch',O[ix[i]]['auch'])
