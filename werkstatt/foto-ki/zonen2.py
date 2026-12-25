import numpy as np
def zonen(K,W,R=14):
    b=K.argmax(1); v=K.max(1); T=np.where((v>=.25)&(b!=W.M),b,-1).reshape(R,R); Z=[]; P=np.pad(T,1,constant_values=-2)
    for c in np.unique(T):
        if c<0: continue
        y,x=np.nonzero(T==c); m=K[(T==c).ravel()].mean(0); n={}; ges=0
        for dy,dx in ((0,-1),(0,1),(-1,0),(1,0)):
            q=P[y+1+dy,x+1+dx]; q=q[q!=c]; ges+=len(q)
            for u,k in zip(*np.unique(q[q>=0],return_counts=True)): n[W.U[u]]=n.get(W.U[u],0)+int(k)
        i=int(len(x)*.06); X=np.sort(x); Y=np.sort(y); j=len(x)-1-i; o=np.argsort(-m)[:4]
        Z.append(dict(n=W.U[c],c=len(x)/(R/14)**2,m=float(m[c]),cx=float(x.mean()+.5)/R,cy=float(y.mean()+.5)/R,na={k:round(v/ges,2) for k,v in n.items()},b=[X[i]/R,Y[i]/R,(X[j]+1)/R,(Y[j]+1)/R],zw=[W.U[q] for q in o if q!=c and m[q]>.05]))
    return Z
