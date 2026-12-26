"""Prüft auf dem Mac, ob der Wechsel vom Startbild des iPhones zur Seite unsichtbar ist. Aufruf: python3 startbild.py bilder/s-*.png
Der graue Punkt links unten (siehe probe.js) sagt, ob schon die Seite zu sehen ist. Verglichen wird alles unter der Uhrzeit und über dem Strich unten."""
import os,struct,subprocess,sys,tempfile
def lies(f):
    b=os.path.join(tempfile.gettempdir(),'startbild.bmp'); subprocess.run(['sips','-s','format','bmp',f,'--out',b],check=True,stdout=subprocess.DEVNULL)
    d=open(b,'rb').read(); o,=struct.unpack_from('<I',d,10); w,h=struct.unpack_from('<ii',d,18); n=struct.unpack_from('<H',d,28)[0]//8; z=(w*n+3)//4*4; H=abs(h)
    R=[d[o+i*z:o+i*z+w*n] for i in range(H)]
    return (R if h<0 else R[::-1]),w,H,n
B=[(os.path.basename(f),)+lies(f) for f in sorted(sys.argv[1:])]; S=3
erst=None; seite=0; schlimm=0
for name,R,w,H,n in B:
    x=18*n; punkt=all(abs(c-136)<12 for c in R[H-18][x:x+3]); mitte=R[H//2][(w//2)*n:(w//2)*n+3]; logo=min(mitte)>200
    if not logo: print(name,'noch kein oder kein Logo mehr'); continue
    if erst is None: erst=(name,R,punkt); print(name,'Vergleichsbild,','Seite' if punkt else 'Startbild'); continue
    g=0; zahl=0; kasten=[w,H,0,0]
    for y in range(70*S,H-40*S):
        a,b=erst[1][y],R[y]
        if a==b: continue
        for i in range(0,w*n,n):
            u=max(abs(a[i+k]-b[i+k]) for k in range(3))
            if u>2: zahl+=1; g=max(g,u); kasten=[min(kasten[0],i//n),min(kasten[1],y),max(kasten[2],i//n),max(kasten[3],y)]
    seite+=punkt; schlimm=max(schlimm,g if punkt else 0)
    print(name,'Seite' if punkt else 'Startbild','größter Unterschied',g,'von 255,',zahl,'Bildpunkte',kasten if zahl else '')
print('ERGEBNIS',seite,'Bilder der Seite, größter Unterschied',schlimm)
