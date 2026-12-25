import numpy as np,json,mess
T=np.load('fs_T.npy').astype(np.float32);E=np.load('fs_E.npy');t=np.load('txt.npy');J=json.load(open('txt.json'));N=[j[0] for j in J];U=list(dict.fromkeys(N));ix=np.array([U.index(n) for n in N]);t/=np.linalg.norm(t,axis=1,keepdims=True)
def pr(e,f=112):
    e=e/np.linalg.norm(e,axis=-1,keepdims=True); s=e@t.T*f; s-=s.max(-1,keepdims=True); p=np.exp(s); p/=p.sum(-1,keepdims=True); o=np.zeros(p.shape[:-1]+(len(U),),np.float32); np.add.at(np.moveaxis(o,-1,0),ix,np.moveaxis(p,-1,0)); return o
D=mess.lade(); print(len(D),len(U),'Namen; mit >=2 großen Teilen:',sum(len(d[2])>=2 for d in D))
P=pr(E); M=U.index('-')
def zeig(name,pred):
    a,_=mess.werte(pred,D); b,_=mess.werte(pred,D,True); print(f'{name:46s} alle {a}'); print(' '*46,'≥2 ',b)
if __name__=='__main__':
    top=lambda p,k,s:[U[i] for i in np.argsort(-p)[:k] if i!=M and p[i]>s]
    zeig('nur ganzes Bild, bestes',[top(P[i,0],1,0) for i in range(len(D))])
    zeig('ganzes Bild, bis 3 > .12',[top(P[i,0],3,.12) for i in range(len(D))])
    def heute(i,s=.45):
        r=top(P[i,0],1,0); 
        for k in range(2,6): r+=[x for x in top(P[i,k],2,s) if x not in r]
        return r
    zeig('heute: ganz + 4 Viertel > .45',[heute(i) for i in range(len(D))])
    for s in (.3,.4,.5,.6):
        def f(i): 
            A={}
            for k in range(15):
                for x in top(P[i,k],2,s): A[x]=max(A.get(x,0),P[i,k,U.index(x)])
            r=sorted(A,key=lambda x:-A[x])[:8]; return r or top(P[i,0],1,0)
        zeig(f'alle 15 Ausschnitte > {s}',[f(i) for i in range(len(D))])
