import json
from pfad import sync_playwright
errs=[]
with sync_playwright() as p:
    b=p.chromium.launch()
    # 1 onboarding + share
    pg=b.new_page(viewport={"width":390,"height":844},device_scale_factor=2); pg.on("pageerror",lambda e:errs.append(str(e)))
    pg.goto("http://localhost:8767/art.html"); pg.evaluate("localStorage.clear()"); pg.reload(); pg.wait_for_timeout(1500)
    # Einführung: eine Seite. Ohne Website (art.html) gibt es kein Konto, also nur einen Knopf
    n=pg.locator("#onb [data-a=onbEnd]").count(); print("onb visible:", pg.locator("#onb").count(), "Knöpfe:", n)
    if pg.locator("#onb .onbcard").count()!=1 or n!=1: print("FEHLER Einführung", pg.locator("#onb").all_inner_texts())
    pg.wait_for_timeout(900); pg.screenshot(path="onb0.png")
    pg.locator("#onb [data-a=onbEnd]").click(); pg.wait_for_timeout(600); print("onb gone:", pg.locator("#onb").count())
    if pg.locator("#onb").count(): print("FEHLER Einführung geht nicht zu")
    pg.reload(); pg.wait_for_timeout(1200); print("onb after reload:", pg.locator("#onb").count())
    if pg.locator("#onb").count(): print("FEHLER Einführung kommt noch einmal")
    pg2=b.new_page(viewport={"width":390,"height":844}); pg2.on("pageerror",lambda e:errs.append(str(e)))
    pg2.goto("http://localhost:8767/prev.html"); pg2.evaluate("localStorage.clear();localStorage.setItem('ht-onb','1');localStorage.setItem('heimtraining-seen','999')"); pg2.reload(); pg2.wait_for_timeout(3200)
    pg2.locator(".tabbar [data-t=stats]").click(); pg2.wait_for_timeout(400); pg2.locator(".pseg [data-t=recs]").click(); pg2.wait_for_timeout(600)
    with pg2.expect_download() as dl: pg2.locator("[data-a=shareRec]").first.click()
    dl.value.save_as("share_rec.png"); print("share:", dl.value.suggested_filename)
    with pg2.expect_download() as dl: pg2.locator("[data-a=shareWeek]").click()
    dl.value.save_as("share_week.png")
    if errs: print("FEHLER", errs)
    print("ok" if not errs else "", errs)
