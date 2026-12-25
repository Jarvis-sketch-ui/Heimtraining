from pfad import sync_playwright
from PIL import Image
with sync_playwright() as p:
    b=p.chromium.launch(args=["--use-angle=swiftshader","--enable-unsafe-swiftshader"]); L=[]; E=[]
    for m in ('dark','light'):
        pg=b.new_page(viewport={"width":390,"height":844},device_scale_factor=2); pg.on("pageerror",lambda x:E.append(str(x))); pg.on("console",lambda q:E.append(q.text[:300]) if q.type=='error' or 'Glas' in q.text or 'ERROR' in q.text else None)
        pg.goto("http://localhost:8767/prev.html"); pg.evaluate("localStorage.clear();localStorage.setItem('ht-onb','1');localStorage.setItem('heimtraining-seen','999')"); pg.reload(); pg.wait_for_timeout(3500)
        pg.evaluate(f"(()=>{{const s=JSON.parse(localStorage.getItem('heimtraining-v1'));s.cfg.set.theme='{m}';localStorage.setItem('heimtraining-v1',JSON.stringify(s))}})()"); pg.reload(); pg.wait_for_timeout(3000)
        for t in ('today','today2','plan','food','coach','stats'):
            if t=='today2': pg.evaluate("document.querySelector('#scr').scrollTop=520")
            elif t!='today': pg.locator(f"#nav [data-t={t}]").click()
            pg.wait_for_timeout(2500); f=f'ru_{m}_{t}.png'; pg.screenshot(path=f); L.append(f)
    print(E[:5])
W=Image.new('RGB',(6*400,1720),(60,20,24)); [W.paste(Image.open(f).convert('RGB').resize((390,844)),((i%6)*400,(i//6)*860)) for i,f in enumerate(L)]; W.save('ru.jpg',quality=88)
