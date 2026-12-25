from pfad import sync_playwright
def go(pg,t): pg.evaluate(f"(()=>{{const b=document.createElement('button');b.dataset.a='tab';b.dataset.t='{t}';document.body.appendChild(b);b.click();b.remove();}})()")
with sync_playwright() as p:
    b=p.chromium.launch(args=["--use-angle=swiftshader","--enable-unsafe-swiftshader"])
    pg=b.new_page(viewport={"width":390,"height":844},device_scale_factor=2); errs=[]
    pg.on("pageerror",lambda e:errs.append(str(e))); pg.on("console",lambda m: errs.append("CON "+m.text) if m.type in("error","warning") and "ReadPixels" not in m.text else None)
    pg.goto("http://localhost:8767/prev.html"); pg.evaluate("localStorage.clear();localStorage.setItem('ht-onb','1');localStorage.setItem('heimtraining-seen','999')"); pg.reload(); pg.wait_for_timeout(3500)
    pg.evaluate("(()=>{const s=JSON.parse(localStorage.getItem('heimtraining-v1'));s.cfg.set.theme='dark';localStorage.setItem('heimtraining-v1',JSON.stringify(s))})()"); pg.reload(); pg.wait_for_timeout(5500)
    pg.screenshot(path="h0.png")
    pg.locator("#nav [data-t=plan]").click(); pg.wait_for_timeout(4000); pg.screenshot(path="h1.png")
    pg.locator("#nav [data-t=coach]").click(); pg.wait_for_timeout(4000); pg.evaluate("document.querySelector('#scr').scrollTop=260"); pg.wait_for_timeout(1500); pg.screenshot(path="h2.png")
    # lens drag
    r=pg.locator("#nav").bounding_box(); pg.mouse.move(r["x"]+r["width"]*.7,r["y"]+33); pg.mouse.down(); pg.mouse.move(r["x"]+r["width"]*.8,r["y"]+33,steps=6); pg.wait_for_timeout(700); pg.screenshot(path="h3.png"); pg.mouse.move(r["x"]+r["width"]*.9,r["y"]+33,steps=4); pg.mouse.up(); pg.wait_for_timeout(4000); pg.screenshot(path="h4.png")
    # sheet
    pg.locator("#nav [data-t=food]").click(); pg.wait_for_timeout(1500); pg.locator("#view [data-a=fAdd]").first.click(); pg.wait_for_timeout(1500); pg.screenshot(path="h5.png"); pg.locator("#sheet [data-a=close]").click(); pg.wait_for_timeout(2500)
    go(pg,"today"); pg.wait_for_timeout(1500)
    pg.locator("#view .card.tap").first.click(); pg.wait_for_timeout(1500); pg.screenshot(path="h6.png")
    pg.keyboard.press("Escape"); 
    print(errs)
