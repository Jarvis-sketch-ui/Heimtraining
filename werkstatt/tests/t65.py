from pfad import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={"width":390,"height":844},device_scale_factor=2); errs=[]; pg.on("pageerror",lambda e:errs.append(str(e)))
    pg.goto("http://localhost:8767/art.html"); pg.evaluate("localStorage.clear();localStorage.setItem('ht-onb','1');localStorage.setItem('heimtraining-seen','999')"); pg.reload(); pg.wait_for_timeout(1200)
    print("chk:", pg.evaluate("[...document.querySelectorAll('.chk .crow span:first-child')].map(e=>e.textContent)"))
    pg.locator(".tabbar [data-t=plan]").click(); pg.wait_for_timeout(500)
    btn=pg.locator("#view [data-a=pick], #view [data-a=addEx], #view [data-a=planAddEx]").first
    print("addbtn", btn.count())
    pg.locator("#view [data-a=pAdd]").first.click(); pg.wait_for_timeout(400)
    print("sheet:", pg.locator("#sheet").inner_text()[:300].replace("\n"," | ")); pg.screenshot(path="pick.png")
    pg.locator("#sheet [data-a=libList]").click(); pg.wait_for_timeout(300); pg.fill("#sheet input", "squat"); pg.wait_for_timeout(400)
    print("search squat:", pg.locator("#sheet").inner_text()[:250].replace("\n"," | "))
    print("sheet:", pg.locator("#sheet").inner_text()[:300].replace("\n"," | "))
    pg.screenshot(path="pick.png")
    print(errs)
