import json,mess,subprocess
D=mess.lade(); subprocess.run(['node','regel_pruef.js','ein11.json','/tmp/o.json'],check=True); O=json.load(open('/tmp/o.json'))
a,_=mess.werte([o['res'] or [''] for o in O],D,True); b,_=mess.werte([(o['res']+o['auch']) or [''] for o in O],D,True); print('sicher',a,'\nmit auch',b)
