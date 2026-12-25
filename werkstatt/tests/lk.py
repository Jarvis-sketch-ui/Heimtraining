from pfad import sync_playwright
from PIL import Image
with sync_playwright() as p:
    b=p.chromium.launch(args=["--use-angle=swiftshader","--enable-unsafe-swiftshader"]); pg=b.new_page(viewport={"width":390,"height":844},device_scale_factor=2); E=[]; pg.on("pageerror",lambda x:E.append(str(x))); pg.on("console",lambda m:E.append(m.text[:300]) if m.type in('error',) or 'Glas' in m.text else None)
    pg.goto("http://localhost:8767/prev.html"); pg.evaluate("localStorage.clear();localStorage.setItem('ht-onb','1');localStorage.setItem('heimtraining-seen','999')"); pg.reload(); pg.wait_for_timeout(3500); L=[]
    for m in ('dark','light'):
        for k,t in (('ringe','today'),('bahn','plan'),('puls','today'),('ringe','coach'),('bahn','today'),('puls','food')):
            pg.evaluate(f"(()=>{{const s=JSON.parse(localStorage.getItem('heimtraining-v1'));s.cfg.set.theme='{m}';s.cfg.set.look='{k}';localStorage.setItem('heimtraining-v1',JSON.stringify(s))}})()"); pg.reload(); pg.wait_for_timeout(2500)
            if t!='today': pg.locator(f"#nav [data-t={t}]").click()
            pg.wait_for_timeout(2500); f=f'lk_{m}_{k}_{t}.png'; pg.screenshot(path=f); L.append(f)
    pg.evaluate("(()=>{const b=document.createElement('button');b.dataset.a='tab';b.dataset.t='more';document.body.appendChild(b);b.click();b.remove();})()"); pg.wait_for_timeout(1500); pg.evaluate("document.querySelector('.looks')&&document.querySelector('.looks').scrollIntoView({block:'center'})"); pg.wait_for_timeout(900); pg.screenshot(path='lk_set.png'); print(E[:5])
W=Image.new('RGB',(6*400,2*860),(60,20,24)); [W.paste(Image.open(f).convert('RGB').resize((390,844)),((i%6)*400,(i//6)*860)) for i,f in enumerate(L)]; W.save('lk.jpg',quality=90)
