import json,subprocess,re,mess,numpy as np
from ausw7 import *
W,K=mach('2',4,1); json.dump([[glob(W.pr(E[i,0]),W),zonen(K[i],W)] for i in range(len(D))],open('ein1.json','w'),ensure_ascii=False)
