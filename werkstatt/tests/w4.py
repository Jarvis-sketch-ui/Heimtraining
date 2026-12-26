# v29: aufgeklappte Zustände, hell und dunkel, Antworten
from pfad import sync_playwright
from PIL import Image
import sys
m=sys.argv[1] if len(sys.argv)>1 else 'dark'
with sync_playwright() as p:
    b=p.chromium.launch(args=["--use-angle=swiftshader","--enable-unsafe-swiftshader"]); pg=b.new_page(viewport={"width":390,"height":844}); E=[]; pg.on("pageerror",lambda x:E.append(str(x)[:300]))
    pg.goto("http://localhost:8767/prev.html"); pg.evaluate("localStorage.clear();localStorage.setItem('ht-onb','1');localStorage.setItem('heimtraining-seen','999')"); pg.reload(); pg.wait_for_timeout(5000)
    pg.evaluate(f"(()=>{{const s=JSON.parse(localStorage.getItem('heimtraining-v1'));s.cfg.set.theme='{m}';localStorage.setItem('heimtraining-v1',JSON.stringify(s))}})()"); pg.reload(); pg.wait_for_timeout(4500)
    k=lambda s: pg.evaluate("s=>{const e=document.querySelector(s);if(!e)throw new Error('fehlt '+s);e.click()}",s); L=[]
    def shot(sel=None,off=0):
        if sel: pg.evaluate("([s,o])=>{const c=document.querySelector('#scr'),e=document.querySelector(s);c.scrollTo(0,c.scrollTop+e.getBoundingClientRect().top-o)}",[sel,off])
        pg.wait_for_timeout(1100); f=f'/tmp/x_{len(L)}.png'; pg.screenshot(path=f); L.append(f)
    k("#nav [data-t=coach]"); pg.wait_for_timeout(700); k("[data-k=rgmus]"); pg.wait_for_timeout(200); k("[data-k=rgherz]"); shot("[data-k=rgmus]",120); k("[data-k=hwr]"); shot("[data-k=hwr]",90); k("[data-k=stg]"); pg.wait_for_timeout(300); k(".stg [data-a=recT]"); shot("[data-k=stg]",90)
    k("[data-a=ctab][data-k=koerper]"); pg.wait_for_timeout(400); k("[data-k=vhv]"); shot("[data-k=vsl]",150); k("[data-a=ctab][data-k=analyse]"); pg.wait_for_timeout(400); k(".stg [data-a=pTog]"); shot(".stg",90); k("[data-k=wirM]"); shot("[data-k=wirM]",420)
    k("[data-a=ctab][data-k=fragen]"); pg.wait_for_timeout(400); k("[data-a=coFrage][data-k=heute]"); pg.evaluate("document.querySelector('#scr').scrollTo(0,0)"); shot(); k("[data-k=coq]"); shot("[data-k=coq]",90); k("#nav [data-t=today]"); pg.wait_for_timeout(600); pg.evaluate("document.querySelector('[data-a=chkPA]')||document.querySelector('[data-a=pTog][data-k=chk]').click()"); pg.wait_for_timeout(300); k("[data-a=chkPA]"); shot(".chk",90)
    print(E[:4]); b.close()
W=Image.new('RGB',(400*len(L),844),(40,40,40)); [W.paste(Image.open(f).convert('RGB'),(i*400,0)) for i,f in enumerate(L)]; n=len(L)//2+1; W.crop((0,0,400*n,844)).save(f'./x_{m}1.png'); W.crop((400*n,0,400*len(L),844)).save(f'./x_{m}2.png')
