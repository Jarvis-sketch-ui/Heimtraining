from pfad import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(args=["--use-angle=swiftshader","--enable-unsafe-swiftshader"])
    pg=b.new_page(viewport={"width":390,"height":844},device_scale_factor=3)
    pg.goto("http://localhost:8767/prev.html"); pg.evaluate("localStorage.clear();localStorage.setItem('ht-onb','1');localStorage.setItem('heimtraining-seen','999')"); pg.reload(); pg.wait_for_timeout(6000)
    pg.evaluate("window.LT=[];new PerformanceObserver(l=>l.getEntries().forEach(e=>LT.push(Math.round(e.duration)))).observe({entryTypes:['longtask']})")
    for t in ["coach","stats","today"]:
        pg.locator(f"#nav [data-t={t}]").click(); pg.wait_for_timeout(5000); print(t,"long tasks ms:",pg.evaluate("LT.splice(0)"), "nodes",pg.evaluate("document.querySelectorAll('#page *').length"),"h",pg.evaluate("document.querySelector('#page').offsetHeight"))
    # scrolling
    for y in range(0,3000,60): pg.evaluate(f"document.querySelector('#scr').scrollTop={y}"); pg.wait_for_timeout(16)
    pg.wait_for_timeout(1000); print("scroll:",pg.evaluate("LT.splice(0)"))
    pg.wait_for_timeout(3000); print("idle:",pg.evaluate("LT.splice(0)"))
