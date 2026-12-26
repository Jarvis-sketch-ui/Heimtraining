from pfad import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={"width":375,"height":812},device_scale_factor=2)
    errs=[]; pg.on("pageerror",lambda e:errs.append(str(e)))
    pg.goto("http://localhost:8767/prev.html"); pg.evaluate("localStorage.clear();localStorage.setItem('ht-onb','1');localStorage.setItem('heimtraining-seen','999')"); pg.reload(); pg.wait_for_timeout(3500)
    print("entries:", pg.evaluate("JSON.parse(localStorage.getItem('heimtraining-v1')||'{}').m ? Object.values(JSON.parse(localStorage.getItem('heimtraining-v1')).m).reduce((a,m)=>a+m.e.length,0) : 0"))
    for tab in ["today","plan","food","coach","stats"]:
        pg.locator(f".tabbar [data-t={tab}]").click(); pg.wait_for_timeout(2300); pg.screenshot(path=f"d_{tab}.png")
    pg.locator(".pseg [data-t=friends]").click(); pg.wait_for_timeout(500)
    print(errs)
