import sys; from ausw7 import *
W,K=mach('2',4,1); W,K4=mach('2',4,1,True); g=[glob(W.pr(E[i,0]),W) for i in range(len(D))]
for n,(wg,w4) in {'11':(1,1),'12':(1,2)}.items(): json.dump([[g[i],zonen28(gross(K[i],K4[i],wg,w4),W)] for i in range(len(D))],open(f'ein{n}.json','w'),ensure_ascii=False)
