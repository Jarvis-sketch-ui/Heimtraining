import sys, math, d3
from logo import seite, spiegel, sync_playwright
d3.HALB[7:9]=[[(660,674),(606,716),(566,776)],[(546,808),(534,836),(528,872)]]; d3.HALB[9]=[(522,912),(519,960),(516,1010)]
def form(roll,pitch,flex,dreh,tail=60,breit=690,mx=512,my=512):
    "ganze Form und beide Hälften, eingepasst und mittig"
    R=[(x-512,y-560) for x,y in d3.punkte()]; Lk=[(-x,y) for x,y in R]; ro,pi,ps=map(math.radians,(roll,pitch,dreh))
    def zu(P):
        o=[]
        for x,y in P:
            z=flex*(abs(x)/424)**1.8
            if y>230: x+=tail*((y-230)/228)**2
            a=x*math.cos(ro)+z*math.sin(ro); q=-x*math.sin(ro)+z*math.cos(ro); b=y*math.cos(pi)-q*math.sin(pi); o.append((a*math.cos(ps)-b*math.sin(ps),a*math.sin(ps)+b*math.cos(ps)))
        return o
    m=zu([(0,y) for y in range(454,-231,-6)]); r,l=zu(R),zu(Lk); A=r+l; x0,x1=min(p[0] for p in A),max(p[0] for p in A); y0,y1=min(p[1] for p in A),max(p[1] for p in A); s=breit/max(x1-x0,y1-y0); f=lambda P:[(mx+(x-(x0+x1)/2)*s,my+(y-(y0+y1)/2)*s) for x,y in P]
    r,l,m=f(r),f(l),f(m); pf=lambda P:'M'+'L'.join(f'{x:.1f} {y:.1f}' for x,y in P)+'Z'
    return pf(r+l[::-1]),pf(r+m),pf(l+m)
g1=form(20,40,260,30,70,700,520,520); g2=form(35,30,220,45,70,640,500,520); g8=form(0,45,240,0,46,760,512,530); g3=form(25,25,-160,40,70,660,512,520)
P2='M511 470C640 470 776 420 896 300C906 292 916 298 914 312C894 496 776 624 624 680C584 696 560 726 550 780C540 836 528 890 518 930L511 930Z'
L=[('1',f'<path d="{g1[0]}"/><path d="{g1[1]}" fill="#bfe6f2"/>','#03202f','#0f8fb3','#ffffff'),
   ('2',f'<circle cx="560" cy="452" r="292" fill="#ff7546"/><path d="{g1[0]}"/>','#0a1733','#1d3a73','#ffffff'),
   ('3','<circle cx="512" cy="330" r="80"/>'+spiegel(P2),'#a5290d','#ff7a45','#ffffff'),
   ('4',f'<path d="{g8[0]}"/>','#101014','#3a3a44','#ffffff')]
if __name__=='__main__':
    dsf=int(sys.argv[2]) if len(sys.argv)>2 else 1
    with sync_playwright() as p:
        b=p.chromium.launch(); g=b.new_page(viewport={'width':1330,'height':450},device_scale_factor=dsf); g.set_content(seite(L)); g.screenshot(path=sys.argv[1]); b.close()
