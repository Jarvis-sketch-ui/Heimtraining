import sys; from ausw5 import *
def ber(nm,pr):
    a,_=mess.werte(pr,D); b,F=mess.werte(pr,D,True); print(f'{nm:52s} ≥2: gefunden {b["gefunden"]} richtig {b["richtig"]} komplett {b["alles"]} je Bild {b["je_bild"]} | alle {a["gefunden"]}/{a["richtig"]}',flush=True); return F
def heute(W,P):
    r=[W.U[i] for i in np.argsort(-P[0])[:1] if i!=W.M]
    for k in range(2,6): r+=[W.U[i] for i in np.argsort(-P[k])[:2] if i!=W.M and P[k][i]>.45 and W.U[i] not in r]
    return r or ['']
if __name__=='__main__':
    W=Wort(''); ber('heute auf der Website (alter Wortschatz)',[heute(W,W.pr(E[i])) for i in range(len(D))])
    for v in ('','2'):
        W,K=mach(v,4,1); O=regel([[glob(W.pr(E[i,0]),W),zonen(K[i],W)] for i in range(len(D))]); F=ber(f'neu, Wortschatz {v or 1}, sicher',[o['res'] or [''] for o in O]); ber(f'neu, Wortschatz {v or 1}, mit auch dabei',[(o['res']+o['auch']) or [''] for o in O])
    if len(sys.argv)>1:
        for i,falsch,fehlt,P in F[:40]: print(i,'| da:',', '.join(P),'| falsch:',', '.join(falsch),'| fehlt:',', '.join(fehlt))
