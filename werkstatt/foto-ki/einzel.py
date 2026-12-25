import json,subprocess,collections,re,sys
s=open('ausw.py').read(); MAP=eval(re.search(r'MAP=(\{.*?\})\n',s,re.S).group(1)); X=json.load(open('einzel.json')); 
EXT={'filet_mignon':'Rinderroulade','steak':'Rinderroulade','pork_chop':'Schweinebraten|Rindersteak|Schnitzel paniert','sashimi':'Lachs','french_toast':'Kaiserschmarrn','ravioli':'Tortellini','caprese_salad':'Tomate|Mozzarella','grilled_salmon':'Lachs'}
def lauf(k):
    json.dump(X[k],open('/tmp/i.json','w')); subprocess.run(['node','regel_pruef.js','/tmp/i.json','/tmp/o.json'],check=True); return json.load(open('/tmp/o.json'))
for k,nm in (('a','ein Durchgang'),('q','mit Vierteln')):
    O=lauf(k); n=top=drin=alt=mehr=0; ex=collections.Counter(); falsch=[]
    for l,o,(g,z) in zip(X['f'],O,X[k]):
        if l not in MAP: continue
        w=set((MAP[l]+'|'+EXT.get(l,'')).split('|')); n+=1; r=o['res']; top+=bool(r) and r[0] in w; d=any(x in w for x in r); drin+=d; alt+=d or any(x in w for x in o['auch']) or any(x in w for a in o['alt'] for x in a); zu=[x for x in r if x not in w]; mehr+=len(zu); ex.update(zu)
        if not d: falsch.append((l,r,[x[0] for x in g[:2]]))
    glob=sum(1 for l,(g,z) in zip(X['f'],X[k]) if l in MAP and [x[0] for x in g if x[0]!='-'][0] in set((MAP[l]+'|'+EXT.get(l,'')).split('|')))
    print(f'{nm}: {n} Bilder, ganzes Bild allein richtig {100*glob/n:.0f} %, neue Liste: erstes richtig {100*top/n:.0f} %, dabei {100*drin/n:.0f} %, mit Vorschlägen {100*alt/n:.0f} %, Extras je Bild {mehr/n:.2f}'); print('  häufige Extras',ex.most_common(14))
    if k=='q': [print('   ',f) for f in falsch[:25]]
