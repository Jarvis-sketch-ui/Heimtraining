import sys
from pfad import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(args=["--use-angle=swiftshader","--enable-unsafe-swiftshader"])
    for mode in ["dark","light"]:
        pg=b.new_page(viewport={"width":390,"height":844},device_scale_factor=2); errs=[]
        pg.on("pageerror",lambda e:errs.append(str(e))); pg.on("console",lambda m: errs.append("CON "+m.text) if m.type in("error","warning") else None)
        pg.goto("http://localhost:8767/prev.html"); pg.evaluate("localStorage.clear();localStorage.setItem('ht-onb','1');localStorage.setItem('heimtraining-seen','999')"); pg.reload(); pg.wait_for_timeout(3500)
        pg.evaluate(f"(()=>{{const s=JSON.parse(localStorage.getItem('heimtraining-v1'));s.cfg.set.theme='{mode}';localStorage.setItem('heimtraining-v1',JSON.stringify(s))}})()"); pg.reload(); pg.wait_for_timeout(5000)
        print(mode,"gl:",pg.evaluate("!document.documentElement.classList.contains('glas-ersatz')"))
        pg.screenshot(path=f"g_{mode}_0.png")
        pg.evaluate("document.querySelector('#scr').scrollTop=430"); pg.wait_for_timeout(1500); pg.screenshot(path=f"g_{mode}_1.png")
        pg.locator("#nav [data-t=food]").click(); pg.wait_for_timeout(4500); pg.screenshot(path=f"g_{mode}_2.png")
        pg.locator("#gear button").click(); pg.wait_for_timeout(1500); pg.screenshot(path=f"g_{mode}_3.png")
        print(errs[:6]); pg.close()
