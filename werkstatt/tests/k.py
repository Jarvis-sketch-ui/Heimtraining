from pfad import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(args=["--use-angle=swiftshader","--enable-unsafe-swiftshader"]); pg=b.new_page(viewport={"width":390,"height":844},device_scale_factor=2); e=[]; pg.on("pageerror",lambda x:e.append(str(x)))
    pg.goto("http://localhost:8767/prev.html"); pg.evaluate("localStorage.clear();localStorage.setItem('ht-onb','1');localStorage.setItem('heimtraining-seen','999')"); pg.reload(); pg.wait_for_timeout(4500); pg.locator("#nav [data-t=stats]").click(); pg.wait_for_timeout(2500); pg.evaluate("document.querySelector('.legend').scrollIntoView({block:'center'})"); pg.wait_for_timeout(900)
    print(pg.evaluate("[...document.querySelectorAll('.legend i')].slice(-3).map(i=>i.getBoundingClientRect().width)"),e)
