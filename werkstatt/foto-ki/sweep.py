import json,mess,subprocess,sys
D=mess.lade()
for n in ('11','12'):
    subprocess.run(['node','sweep.js',f'ein{n}.json'],check=True)
    for nm,O in json.load(open('/tmp/sweep.json')):
        a,_=mess.werte([o[0] or [''] for o in O],D,True); b,_=mess.werte([(o[0]+o[1]) or [''] for o in O],D,True); print(n,nm.ljust(16),'sicher',a['gefunden'],'/',a['richtig'],'komplett',a['alles'],'je Bild',a['je_bild'],'| mit auch',b['gefunden'],'/',b['richtig'],b['je_bild'])
