"""Nimmt den Start Bild für Bild auf und prüft ihn.

    python3 werkstatt/start/film.py [Ordner] [weg]     weg: wann die App fertig ist, in ms (Vorgabe 1400)

Schreibt film.png (Kontaktbogen, jedes Bild 390 x 844), flug.png (nur der letzte Schlag, dichter) und einzelne Bilder. Die Zeit steht dabei still:
Jede Bewegung wird über document.getAnimations() genau auf ihre Millisekunde gestellt. Ob es auf dem Telefon flüssig läuft, sieht man hier nicht."""
import io,os,sys
from PIL import Image,ImageDraw,ImageChops
from playwright.sync_api import sync_playwright
W=os.path.dirname(os.path.abspath(__file__))+'/'; Z=(sys.argv[1] if len(sys.argv)>1 else '/tmp/claude-0/s/541766261758/scratchpad/start-neu').rstrip('/')+'/'; WEG=float(sys.argv[2]) if len(sys.argv)>2 else 1400
os.makedirs(Z,exist_ok=True); B,H,D=390,844,880
STELL='t=>{for(const a of document.getAnimations()){a.pause();a.currentTime=t}}'
def seite(b,frage='?nie',**k):
    s=b.new_page(viewport={'width':B,'height':H},**k); s.clock.install(time=0); s.goto('file://'+W+'probe.html'+frage); s.clock.pause_at(60000); s.evaluate(STELL,0); return s
def bild(s): return Image.open(io.BytesIO(s.screenshot())).convert('RGB')
def bogen(L,n,datei,f=.5):
    w,h=int(B*f),int(H*f); o=Image.new('RGB',(n*(w+6)+6,-(-len(L)//n)*(h+24)+6),'#3a3a40'); d=ImageDraw.Draw(o)
    for i,(t,x) in enumerate(L): X,Y=6+i%n*(w+6),6+i//n*(h+24); o.paste(x.resize((w,h),Image.LANCZOS),(X,Y)); d.text((X+4,Y+h+5),t,fill='#fff')
    o.save(Z+datei)
if __name__=='__main__':
    with sync_playwright() as p:
        b=p.chromium.launch(); s=seite(b); L=[]
        for t in (0,100,300,600,900,1200,1600,2000,2400,2800,3200,3600):
            s.evaluate(STELL,t); L.append((f'{t} ms',bild(s)))
        L[0][1].save(Z+'erstes.png')
        s.evaluate(STELL,WEG); vor=bild(s); s.evaluate('START.weg()'); s.clock.run_for(200); s.evaluate(STELL,0); nach=bild(s)
        print('Sprung beim Übergang, größter Unterschied je Farbe:',max(e[1] for e in ImageChops.difference(vor,nach).getextrema()))
        F=[]
        for i in range(21):
            t=min(D-.01,D*i/20); s.evaluate(STELL,t); F.append((f'weg + {t:.0f} ms',bild(s)))
        bogen(L+F[::2]+[F[-1]],8,'film.png'); bogen(F,7,'flug.png',.62)
        for i,(t,x) in enumerate(F): x.save(Z+f'f{i:02d}.png')
        b.close()
