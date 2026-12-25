# v29: Coach und Uhr in der Vorschau, alle Reiter, Fehler sammeln
from pfad import sync_playwright
from PIL import Image
import sys,time
modi=sys.argv[1].split(',') if len(sys.argv)>1 else ['dark']
with sync_playwright() as p:
    b=p.chromium.launch(args=["--use-angle=swiftshader","--enable-unsafe-swiftshader"])
    for m in modi:
        pg=b.new_page(viewport={"width":390,"height":844},device_scale_factor=1); E=[]; pg.on("pageerror",lambda x:E.append(str(x)[:300])); pg.on("console",lambda q:E.append(q.text[:300]) if q.type=='error' else None)
        pg.goto("http://localhost:8767/prev.html"); pg.evaluate("localStorage.clear();localStorage.setItem('ht-onb','1');localStorage.setItem('heimtraining-seen','999')"); pg.reload(); pg.wait_for_timeout(5000)
        pg.evaluate(f"(()=>{{const s=JSON.parse(localStorage.getItem('heimtraining-v1'));s.cfg.set.theme='{m}';localStorage.setItem('heimtraining-v1',JSON.stringify(s))}})()"); pg.reload(); pg.wait_for_timeout(4000)
        k=lambda s: pg.evaluate("s=>{const e=document.querySelector(s);if(!e)throw new Error('fehlt '+s);e.click()}",s)
        def lang(n):
            # ganze Seite: Rollbereich ausklappen
            pg.wait_for_timeout(700); h=pg.evaluate("(()=>{const s=document.querySelector('#scr');return s.scrollHeight})()"); teile=[]; y=0
            while True:
                pg.evaluate(f"document.querySelector('#scr').scrollTo(0,{y})"); pg.wait_for_timeout(500); f=f'/tmp/w_{n}_{y}.png'; pg.screenshot(path=f); teile.append((y,f)); 
                if y+844>=h: break
                y=min(y+700,h-844)
            W=Image.new('RGB',(390,h)); [W.paste(Image.open(f).convert('RGB'),(0,yy)) for yy,f in teile]; W.save(f'w_{m}_{n}.png'); print(m,n,'Höhe',h)
        t0=time.time(); k("#nav [data-t=coach]"); pg.wait_for_timeout(900); print('Coach geöffnet',round(time.time()-t0,2)); lang('heute')
        for c in ("koerper","analyse","training","fragen"): pg.evaluate("document.querySelector(\"#scr\").scrollTo(0,0)"); k(f"[data-a=ctab][data-k={c}]"); lang(c)
        k("[data-a=ctab][data-k=koerper]"); pg.wait_for_timeout(500); k("[data-a=uhrAuf]"); lang('uhr')
        print(m,'Fehler',E[:6]); pg.close()
    b.close()
