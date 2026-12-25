import json
from pfad import sync_playwright
errs=[]
with sync_playwright() as p:
    b=p.chromium.launch()
    # 1 onboarding + share
    pg=b.new_page(viewport={"width":390,"height":844},device_scale_factor=2); pg.on("pageerror",lambda e:errs.append(str(e)))
    pg.goto("http://localhost:8767/art.html"); pg.evaluate("localStorage.clear()"); pg.reload(); pg.wait_for_timeout(1500)
    print("onb visible:", pg.locator("#onb").count())
    for i in range(4):
        pg.wait_for_timeout(900); pg.screenshot(path=f"onb{i}.png")
        if i<3: pg.locator("#onb [data-a=onbNext]").click()
    pg.locator("#onb [data-a=onbEnd]").last.click(); pg.wait_for_timeout(600); print("onb gone:", pg.locator("#onb").count())
    pg.reload(); pg.wait_for_timeout(1200); print("onb after reload:", pg.locator("#onb").count())
    pg2=b.new_page(viewport={"width":390,"height":844}); pg2.on("pageerror",lambda e:errs.append(str(e)))
    pg2.goto("http://localhost:8767/prev.html"); pg2.evaluate("localStorage.clear();localStorage.setItem('ht-onb','1');localStorage.setItem('heimtraining-seen','999')"); pg2.reload(); pg2.wait_for_timeout(3200)
    pg2.locator(".tabbar [data-t=stats]").click(); pg2.wait_for_timeout(400); pg2.locator(".pseg [data-t=recs]").click(); pg2.wait_for_timeout(600)
    with pg2.expect_download() as dl: pg2.locator("[data-a=shareRec]").first.click()
    dl.value.save_as("share_rec.png"); print("share:", dl.value.suggested_filename)
    with pg2.expect_download() as dl: pg2.locator("[data-a=shareWeek]").click()
    dl.value.save_as("share_week.png")
    print(errs)
