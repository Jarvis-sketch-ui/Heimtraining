from pfad import sync_playwright
from PIL import Image
with sync_playwright() as p:
    b=p.chromium.launch(args=["--use-angle=swiftshader","--enable-unsafe-swiftshader"]); L=[]
    for m,look in (('dark','ringe'),('light','bahn')):
        pg=b.new_page(viewport={"width":390,"height":844},device_scale_factor=2); E=[]; pg.on("pageerror",lambda x:E.append(str(x)[:200])); pg.on("console",lambda q:E.append(q.text[:200]) if q.type in('error','warning') else None)
        pg.goto("http://localhost:8767/prev.html"); pg.evaluate("localStorage.clear();localStorage.setItem('ht-onb','1');localStorage.setItem('heimtraining-seen','999')"); pg.reload(); pg.wait_for_timeout(4500); pg.evaluate(f"(()=>{{const s=JSON.parse(localStorage.getItem('heimtraining-v1'));s.cfg.set.theme='{m}';s.cfg.set.look='{look}';localStorage.setItem('heimtraining-v1',JSON.stringify(s))}})()"); pg.reload(); pg.wait_for_timeout(4000)
        for i,y in enumerate((0,60,400,900,1500)):
            pg.evaluate(f"document.querySelector('#scr').scrollTop={y}"); pg.wait_for_timeout(1300); f=f'f_{m}{i}.png'; pg.screenshot(path=f); L.append(f)
        pg.evaluate("document.querySelector('[data-a=calQ],[data-a=guide]')&&document.querySelector('[data-a=guide]').click()"); pg.wait_for_timeout(1500); f=f'f_{m}s.png'; pg.screenshot(path=f); L.append(f); print(E[:4], pg.evaluate("[document.documentElement.className,document.querySelector('#grund').width,document.querySelector('#grund').height]"))
W=Image.new('RGB',(6*400,1720),(60,20,24)); [W.paste(Image.open(f).convert('RGB').resize((390,844)),((i%6)*400,(i//6)*860)) for i,f in enumerate(L)]; W.save('fest.jpg',quality=90)
