import numpy as np,json,subprocess,sys,mess
from bereich import *
def zonen(K,W):
    b=K.argmax(1); v=K.max(1); Z=[]
    for c in np.unique(b):
        z=(b==c)&(v>=.25)
        if c==W.M or not z.any(): continue
        m=K[z].mean(0); y,x=np.divmod(np.nonzero(z)[0],G); o=np.argsort(-m)[:4]
        Z.append(dict(n=W.U[c],c=int(z.sum()),m=round(float(m[c]),3),x=round(float(K[:,c].max()),3),cx=round(float(x.mean()+.5)/G,3),cy=round(float(y.mean()+.5)/G,3),zw=[W.U[q] for q in o if q!=c and m[q]>.05]))
    return Z
def glob(p,W): return [[W.U[i],round(float(p[i]),4)] for i in np.argsort(-p)[:8]]
def regel(L):
    json.dump(L,open('/tmp/i.json','w')); subprocess.run(['node','regel_pruef.js','/tmp/i.json','/tmp/o.json'],check=True); return json.load(open('/tmp/o.json'))
if __name__=='__main__':
    D=mess.lade(); E=np.load('fs_E.npy'); T=np.load('fs_T.npy').astype(np.float32)
    for v in ('','2'):
        W=Wort(v); 
        for w,st in ((4,1),(3,1)):
            f=f'fs_K{v}_{w}.npy'
            try: K=np.load(f).astype(np.float32)
            except Exception: R=fenster(w,st); K=np.stack([karte(W.pr(kopf(T[i],R)),R) for i in range(len(D))]); np.save(f,K.astype(np.float16))
            O=regel([[glob(W.pr(E[i,0]),W),zonen(K[i],W)] for i in range(len(D))])
            for nm,pr in (('sicher',[o['res'] or [''] for o in O]),('mit „auch dabei“',[(o['res']+o['auch']) or [''] for o in O])):
                a,_=mess.werte(pr,D); b,F=mess.werte(pr,D,True); print(f'Wortschatz {v or 1} Fenster {w} {nm:18s} ≥2: gefunden {b["gefunden"]} richtig {b["richtig"]} komplett {b["alles"]} je Bild {b["je_bild"]} | alle {a["gefunden"]}/{a["richtig"]}',flush=True)
