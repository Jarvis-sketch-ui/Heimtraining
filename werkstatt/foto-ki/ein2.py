from ausw7 import *; import zonen2
W,K=mach('2',4,1); W,K4=mach('2',4,1,True); g=[glob(W.pr(E[i,0]),W) for i in range(len(D))]
json.dump([[g[i],zonen2.zonen(K[i],W)] for i in range(len(D))],open('ein1.json','w'),ensure_ascii=False,default=float); json.dump([[g[i],zonen2.zonen(gross(K[i],K4[i],1,1),W,28)] for i in range(len(D))],open('ein11.json','w'),ensure_ascii=False,default=float)
