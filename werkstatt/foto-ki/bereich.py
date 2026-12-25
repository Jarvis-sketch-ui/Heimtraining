import numpy as np,json,mess
from kopf_pruef import kopf
G=14
class Wort:
    def __init__(s,v=''):
        s.t=np.load(f'txt{v}.npy'); s.t/=np.linalg.norm(s.t,axis=1,keepdims=True); J=json.load(open(f'txt{v}.json')); N=[j[0] for j in J]; s.U=list(dict.fromkeys(N)); s.ix=np.array([s.U.index(n) for n in N]); s.M=s.U.index('-'); s.A=np.zeros((len(N),len(s.U)),np.float32); s.A[np.arange(len(N)),s.ix]=1
    def pr(s,e,f=112):
        e=e/np.linalg.norm(e,axis=-1,keepdims=True); z=e@s.t.T*f; z-=z.max(-1,keepdims=True); p=np.exp(z); p/=p.sum(-1,keepdims=True); return p@s.A
def fenster(w,st):
    ps=list(range(0,G-w+1,st)); 
    if ps[-1]!=G-w: ps.append(G-w)
    R=[]
    for y in ps:
        for x in ps: m=np.zeros((G,G),np.float32); m[y:y+w,x:x+w]=1; R.append(m.ravel())
    return np.stack(R)
def karte(P,R): # Fensterwahrscheinlichkeiten auf die 14x14 Zellen mitteln
    g=R.copy(); return (g.T@P)/np.maximum(g.sum(0),1e-6)[:,None]
def flecken(K,W,smin=.3):
    # je Zelle der beste Name, dann zusammenhängende Flächen je Name
    b=K.argmax(1); v=K.max(1); out={}
    for c in np.unique(b):
        if c==W.M: continue
        z=(b==c)&(v>=smin); 
        if z.any(): out[c]=(z.sum(),K[z,c].mean(),K[:,c].max())
    return out
