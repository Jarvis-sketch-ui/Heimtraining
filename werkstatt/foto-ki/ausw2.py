import numpy as np,time
from ausw1 import *
from kopf_pruef import kopf
G=14
def fenster(gr):
    R=[];B=[]
    for w,st in gr:
        ps=list(range(0,G-w+1,st)); 
        if ps[-1]!=G-w: ps.append(G-w)
        for y in ps:
            for x in ps: m=np.zeros((G,G),bool); m[y:y+w,x:x+w]=1; R.append(m.ravel()); B.append((x,y,w))
    return np.stack(R),B
t0=time.time(); R,B=fenster([(3,2),(4,2),(5,3),(7,3),(9,5)]); print(len(R),'Fenster')
RP=np.stack([pr(kopf(T[i],R)) for i in range(len(D))]); print('Zeit je Bild',(time.time()-t0)/len(D)); np.save('fs_RP.npy',RP.astype(np.float16)); np.save('fs_R.npy',R); np.save('fs_RB.npy',np.array(B))
top=lambda p,k,s:[U[i] for i in np.argsort(-p)[:k] if i!=M and p[i]>s]
for gr in ((3,),(4,),(5,),(7,),(4,5,7),(5,7,9),(3,4,5,7,9)):
    ii=[k for k,b in enumerate(B) if b[2] in gr]
    for s in (.5,.7,.85):
        def f(i):
            mx=RP[i][ii].max(0); r=[U[k] for k in np.argsort(-mx)[:7] if k!=M and mx[k]>s]; return r or top(P[i,0],1,0)
        zeig(f'Bereiche {gr} max > {s}',[f(i) for i in range(len(D))])
