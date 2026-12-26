"""Zeichnet die vier App-Symbole. Die Rochen sind räumliche Formen: Flügel biegen, neigen, dann flach zeichnen.

    python3 werkstatt/symbol/symbole.py            schreibt alle Bilder (icons/, icon-*.png, apple-touch-icon.png) und die Ebenen in werkstatt/symbol/ebenen/
    python3 werkstatt/symbol/symbole.py bogen X    nur ein Übersichtsbild nach X, zum Anschauen

Hauptsymbol ist „manta“. Auswahl in der App: Einstellungen, App-Symbol."""
import math,os,sys
W=os.path.dirname(os.path.abspath(__file__))+'/'; Q=os.path.dirname(os.path.dirname(W[:-1]))+'/'
# rechte Hälfte des Rochens von oben gesehen: Maul, Kopflappen, Vorderkante, Spitze, Hinterkante, Schwanz (Kurven: zwei Griffe und das Ende)
HALB=[(512,332),[(538,332),(558,328),(567,306)],[(574,284),(566,258),(584,238)],[(600,221),(622,230),(627,254)],[(633,290),(630,322),(652,345)],[(752,366),(868,444),(944,590)],[(947,597),(943,602),(935,599)],[(858,578),(782,598),(718,638)],[(660,674),(606,716),(566,776)],[(546,808),(534,836),(528,872)],[(522,912),(519,960),(516,1010)],[(515,1016),(513,1018),(512,1018)]]
def punkte(n=30):
    P=[HALB[0]]
    for c1,c2,e in HALB[1:]:
        a=P[-1]
        for k in range(1,n+1): t=k/n; u=1-t; P.append(tuple(u**3*a[i]+3*u*u*t*c1[i]+3*u*t*t*c2[i]+t**3*e[i] for i in (0,1)))
    return P
def manta(rollen,nicken,biegen,drehen,schwanz=60,breite=690,mx=512,my=512,n=30):
    "ganze Form, rechte und linke Hälfte als Pfade, eingepasst und mittig"
    ro,ni,dr=map(math.radians,(rollen,nicken,drehen))
    def zu(P):
        o=[]
        for x,y in P:
            z=biegen*(abs(x)/432)**1.8
            if y>230: x+=schwanz*((y-230)/228)**2
            a=x*math.cos(ro)+z*math.sin(ro); q=-x*math.sin(ro)+z*math.cos(ro); b=y*math.cos(ni)-q*math.sin(ni); o.append((a*math.cos(dr)-b*math.sin(dr),a*math.sin(dr)+b*math.cos(dr)))
        return o
    R=[(x-512,y-560) for x,y in punkte(n)]; r,l,m=zu(R),zu([(-x,y) for x,y in R]),zu([(0,y) for y in range(454,-231,-6)])
    A=r+l; x0,x1=min(p[0] for p in A),max(p[0] for p in A); y0,y1=min(p[1] for p in A),max(p[1] for p in A); s=breite/max(x1-x0,y1-y0)
    r,l,m=([(mx+(x-(x0+x1)/2)*s,my+(y-(y0+y1)/2)*s) for x,y in P] for P in (r,l,m)); pf=lambda P:'M'+'L'.join(f'{x:.1f} {y:.1f}' for x,y in P)+'Z'
    return pf(r+l[::-1]),pf(r+m),pf(l+m)
gl=manta(20,40,260,30,70,700,520,520); vorn=manta(0,45,240,0,46,770,512,540)
MENSCH='M511 470C640 470 776 420 896 300C906 292 916 298 914 312C894 496 776 624 624 680C584 696 560 726 550 780C540 836 528 890 518 930L511 930Z'
# Schlüssel, Name, Grund oben, Grund unten, Ebenen (von hinten nach vorn): Name, Farbe, Zeichnung
SYMBOLE=[('manta','Manta','#3a3a44','#101014',[('manta','#ffffff',f'<path d="{vorn[0]}"/>')]),
 ('meer','Meer','#0f8fb3','#03202f',[('manta-hinten','#bfe6f2',f'<path d="{gl[0]}"/>'),('manta-vorn','#ffffff',f'<path d="{gl[2]}"/>')]),
 ('sonne','Sonne','#1d3a73','#0a1733',[('sonne','#ff7546','<circle cx="560" cy="452" r="292"/>'),('manta','#ffffff',f'<path d="{gl[0]}"/>')]),
 ('mensch','Mensch','#ff7a45','#a5290d',[('mensch','#ffffff',f'<circle cx="512" cy="330" r="80"/><path d="{MENSCH}"/><path d="{MENSCH}" transform="matrix(-1 0 0 1 1024 0)"/>')])]
def svg(k,px=1024,rund=0,klein=1):
    _,_,o,u,E=next(s for s in SYMBOLE if s[0]==k); z=''.join(f'<g fill="{f}">{d}</g>' for _,f,d in E)
    if klein!=1: z=f'<g transform="translate({512*(1-klein):.0f} {512*(1-klein):.0f}) scale({klein})">{z}</g>'
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{px}" height="{px}" viewBox="0 0 1024 1024"><defs><linearGradient id="g-{k}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{o}"/><stop offset="1" stop-color="{u}"/></linearGradient></defs><rect width="1024" height="1024" rx="{rund}" fill="url(#g-{k})"/>{z}</svg>'
def male(auf):
    "auf: Liste (Datei, svg-Text, Pixel)"
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b=p.chromium.launch(); g=b.new_page(device_scale_factor=1)
        for d,s,px in auf: g.set_viewport_size({'width':px,'height':px}); g.set_content(f'<body style="margin:0">{s}</body>'); g.screenshot(path=d,omit_background=True)
        b.close()
if __name__=='__main__':
    if 'bogen' in sys.argv:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            b=p.chromium.launch(); g=b.new_page(viewport={'width':1330,'height':470}); g.set_content('<body style="margin:0;background:#dfe3e8;font:600 18px sans-serif"><div style="display:flex;gap:26px;padding:26px">'+''.join(f'<div style="text-align:center">{svg(k,300,232)}<div style="margin:10px 0">{n}</div>{svg(k,60,232)} {svg(k,29,232)}</div>' for k,n,*_ in SYMBOLE)+'</div></body>'); g.screenshot(path=sys.argv[-1]); b.close()
        sys.exit()
    os.makedirs(W+'ebenen',exist_ok=True); auf=[]
    for k,n,o,u,E in SYMBOLE:
        for px in (180,192,512): auf.append((f'{Q}icons/icon-{k}-{px}.png',svg(k,px),px))
        auf.append((f'{W}ebenen/{k}-1024.png',svg(k,1024),1024))
        for e,f,d in E: open(f'{W}ebenen/{k}-{e}.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" width="1024" height="1024" viewBox="0 0 1024 1024"><g fill="{f}">{d}</g></svg>')
    H=SYMBOLE[0][0]; auf+=[(Q+'apple-touch-icon.png',svg(H,180),180),(Q+'icon-192.png',svg(H,192),192),(Q+'icon-512.png',svg(H,512),512)]; male(auf); print(len(auf),'Bilder')
