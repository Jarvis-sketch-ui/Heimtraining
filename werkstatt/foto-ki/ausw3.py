import numpy as np,time,sys,mess
from bereich import *
T=np.load('fs_T.npy').astype(np.float32);E=np.load('fs_E.npy');D=mess.lade()
def zeig(name,pred):
    a,_=mess.werte(pred,D); b,F=mess.werte(pred,D,True); print(f'{name:50s} alle {a["gefunden"]:5}/{a["richtig"]:5}  ≥2 gefunden {b["gefunden"]:5} richtig {b["richtig"]:5} komplett {b["alles"]:5} je Bild {b["je_bild"]}',flush=True); return F
for v in ('','2'):
    W=Wort(v); print('Wortschatz',v or 'alt',len(W.U))
    for w,st in ((3,1),(4,1),(4,2),(5,1)):
        R=fenster(w,st); K=[karte(W.pr(kopf(T[i],R)),R) for i in range(len(D))]
        if (w,st)==(4,1): np.save(f'fs_K{v}.npy',np.stack(K).astype(np.float16))
        for n0,s0 in ((3,.3),(4,.35),(6,.35),(4,.45),(6,.45),(8,.5)):
            pred=[]
            for i in range(len(D)):
                f=flecken(K[i],W,.25); r=[c for c,(n,m,x) in sorted(f.items(),key=lambda q:-q[1][0]*q[1][1]) if n>=n0 and m>=s0]; 
                if not r: q=W.pr(E[i,0]); r=[int(np.argmax(np.where(np.arange(len(q))==W.M,0,q)))]
                pred.append([W.U[c] for c in r[:8]])
            zeig(f'  Fenster {w}/{st}, Zellen≥{n0}, Mittel≥{s0}',pred)
