import sys; from ausw6 import *
# Viertel dazu: Karten auf ein gemeinsames 28er-Raster legen
def gross(Kg,K4,wg,w4):
    N=Kg.shape[1]; A=np.zeros((28,28,N),np.float32); C=np.zeros((28,28,1),np.float32); g=Kg.reshape(14,14,N); A+=wg*np.repeat(np.repeat(g,2,0),2,1); C+=wg
    ax=(np.arange(28)+.5)/28
    for q,(x0,y0) in enumerate([(0,0),(.42,0),(0,.42),(.42,.42)]):
        ix=[i for i,a in enumerate(ax) if x0<=a<x0+.58]; iy=[i for i,a in enumerate(ax) if y0<=a<y0+.58]; k=K4[q].reshape(14,14,N); sx=((ax[ix]-x0)/.58*14).astype(int); sy=((ax[iy]-y0)/.58*14).astype(int)
        A[np.ix_(iy,ix)]+=w4*k[np.ix_(sy,sx)]; C[np.ix_(iy,ix)]+=w4
    return (A/C).reshape(-1,N)
def zonen28(K,W):
    b=K.argmax(1); v=K.max(1); Z=[]
    for c in np.unique(b):
        z=(b==c)&(v>=.25)
        if c==W.M or not z.any(): continue
        m=K[z].mean(0); y,x=np.divmod(np.nonzero(z)[0],28); o=np.argsort(-m)[:4]; Z.append(dict(n=W.U[c],c=float(z.sum())/4,m=float(m[c]),x=float(K[:,c].max()),cx=float(x.mean()+.5)/28,cy=float(y.mean()+.5)/28,zw=[W.U[q] for q in o if q!=c and m[q]>.05]))
    return Z
if __name__=='__main__':
    W,K=mach('2',4,1); W,K4=mach('2',4,1,True); g=[glob(W.pr(E[i,0]),W) for i in range(len(D))]
    for wg,w4 in ((1,0),(1,1),(1,2),(0,1)):
        O=regel([[g[i],zonen28(gross(K[i],K4[i],wg,w4),W)] for i in range(len(D))]); ber(f'ganz x{wg} Viertel x{w4}, sicher',[o['res'] or [''] for o in O]); ber(f'ganz x{wg} Viertel x{w4}, mit auch dabei',[(o['res']+o['auch']) or [''] for o in O])
