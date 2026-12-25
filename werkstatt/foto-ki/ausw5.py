import numpy as np,json,sys,mess
from bereich import *
from ausw4 import zonen,glob,regel
D=mess.lade(); E=np.load('fs_E.npy'); T=np.load('fs_T.npy').astype(np.float32); T4=np.load('fs_T4.npy',mmap_mode='r')
def mach(v,w,st,vier=False):
    f=f'fs_K{v}_{w}{"q" if vier else ""}.npy'; W=Wort(v)
    try: return W,np.load(f).astype(np.float32)
    except Exception: pass
    R=fenster(w,st); K=[]
    for i in range(len(D)):
        if not vier: K.append(karte(W.pr(kopf(T[i],R)),R))
        else: K.append(np.stack([karte(W.pr(kopf(T4[i,q].astype(np.float32),R)),R) for q in range(4)]))
    K=np.stack(K); np.save(f,K.astype(np.float16)); return W,K
if __name__=='__main__':
    for v,w,q in [('',4,0),('2',4,0),('2',4,1)]: mach(v,w,1,bool(q)); print(v,w,q,flush=True)
