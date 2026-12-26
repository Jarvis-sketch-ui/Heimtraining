# Manta als räumliche Form: Flügel biegen, neigen, dann flach zeichnen. Ergibt eine einzige saubere Form ohne Naht
import sys, math
from logo import icon, seite, sync_playwright
HALB=[(512,330),[(540,330),(560,328),(568,306)],[(574,282),(568,258),(586,236)],[(602,218),(624,228),(628,254)],[(633,292),(628,322),(648,344)],[(748,366),(862,440),(936,588)],[(941,600),(932,609),(918,603)],[(850,584),(782,598),(718,638)],[(656,678),(608,722),(572,772)],[(556,794),(540,806),(532,842)],[(524,884),(520,944),(516,1010)],[(515,1016),(513,1018),(512,1018)]]
def punkte(n=26):
    P=[HALB[0]]
    for c1,c2,e in HALB[1:]:
        a=P[-1]
        for k in range(1,n+1):
            t=k/n; u=1-t; P.append(tuple(u**3*a[i]+3*u*u*t*c1[i]+3*u*t*t*c2[i]+t**3*e[i] for i in (0,1)))
        P[-1]=e
    return P
def manta(roll=30,pitch=20,flex=130,dreh=40,sk=1,tail=0,dx=0,dy=0,cx=512,cy=512):
    R=[(x-512,y-560) for x,y in punkte()]; alle=R+[(-x,y) for x,y in reversed(R[1:-1])]; ro,pi,ps=map(math.radians,(roll,pitch,dreh)); out=[]
    for x,y in alle:
        if y>230: x+=tail*((y-230)/228)**2
        z=flex*(abs(x)/424)**1.8 if y<230 else 0
        x1=x*math.cos(ro)+z*math.sin(ro); z1=-x*math.sin(ro)+z*math.cos(ro); y1=y*math.cos(pi)-z1*math.sin(pi)
        X=x1*math.cos(ps)-y1*math.sin(ps); Y=x1*math.sin(ps)+y1*math.cos(ps); out.append((cx+dx+X*sk,cy+dy+Y*sk))
    return 'M'+'L'.join(f'{x:.1f} {y:.1f}' for x,y in out)+'Z'
if __name__=='__main__':
    V=[(30,20,150,40),(35,30,220,45),(25,25,-160,40),(40,20,-120,38),(-35,25,200,40),(20,40,260,30),(45,35,-200,50),(0,45,240,0)]
    L=[(str(i+1),f'<path d="{manta(*v,sk=.98,tail=60)}"/>','#04202e','#0d7f9f','#f4fbff') for i,v in enumerate(V)]
    with sync_playwright() as p:
        b=p.chromium.launch(); g=b.new_page(viewport={'width':1100,'height':640}); g.set_content(seite(L,240,40).replace('display:flex;gap:26px;padding:26px','display:grid;grid-template-columns:repeat(4,240px);gap:14px 26px;padding:20px')); g.screenshot(path=sys.argv[1]); b.close()
