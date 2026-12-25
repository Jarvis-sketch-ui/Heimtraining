from pfad import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={"width":390,"height":844}); errs=[]; pg.on("pageerror",lambda e:errs.append(str(e)))
    pg.goto("http://localhost:8767/art.html"); pg.evaluate("localStorage.clear();localStorage.setItem('ht-onb','1');localStorage.setItem('heimtraining-seen','999')"); pg.reload(); pg.wait_for_timeout(1200)
    pg.locator(".tabbar [data-t=food]").click(); pg.wait_for_timeout(400)
    pg.locator("#view [data-a=suppNew]").click(); pg.locator("[data-a=suppPick][data-k=kreatin]").click(); pg.wait_for_timeout(200)
    pg.fill("[data-f=since]","2026-10-21"); pg.locator("[data-a=suppSave]").click(); pg.wait_for_timeout(400)
    print(pg.evaluate("(document.querySelector('#toast')||{}).textContent"))
    pg.locator("#view [data-a=tab][data-t=supp]").click(); pg.wait_for_timeout(400)
    print(pg.evaluate("document.querySelector('#view').innerText").replace("\n"," | ")[:300]); print(errs)
