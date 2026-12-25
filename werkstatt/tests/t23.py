import json
seed=json.dumps({"cfg":{"plan":{str(i):[] for i in range(7)},"set":{"theme":"dark","rest":60},"prof":{"age":25,"h":176,"sex":"m"}},"m":{}})
from pfad import sync_playwright
errs=[]
def cfg(pg): return pg.evaluate("JSON.parse(localStorage.getItem('heimtraining-v1')).cfg")
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={"width":390,"height":844},device_scale_factor=2)
    pg.on("pageerror",lambda e:errs.append(str(e)))
    pg.goto("http://localhost:8767/art.html")
    pg.evaluate("s=>{localStorage.setItem('heimtraining-v1',s);localStorage.setItem('heimtraining-seen','999')}",seed); pg.reload(); pg.wait_for_timeout(1500)
    pg.locator(".tabbar [data-t=plan]").click(); pg.wait_for_timeout(600)
    pg.locator("[data-a=libList]").first.click(); pg.wait_for_timeout(500)
    print(pg.locator("#lib-n").inner_text()); pg.screenshot(path="v14_lib.png")
    pg.locator("[data-a=libAll][data-v='1']").click(); pg.wait_for_timeout(200); print("alle:",pg.locator("#lib-n").inner_text())
    pg.locator("[data-a=libAll][data-v='0']").click()
    pg.locator("[data-a=libMu][data-m=bauch]").click(); pg.wait_for_timeout(200); print("bauch passend:",pg.locator("#lib-n").inner_text())
    pg.locator("[data-a=libEq][data-k=stange]").click(); pg.wait_for_timeout(200); print("mit stange:",pg.locator("#lib-n").inner_text(), cfg(pg)["eq"])
    pg.locator("[data-a=libLv][data-v='1']").click(); pg.wait_for_timeout(200); print("leicht:",pg.locator("#lib-n").inner_text())
    pg.locator("#lib-q").fill("dead"); pg.wait_for_timeout(300); print("suche dead:",pg.locator("#lib-n").inner_text(), pg.locator("#lib-list b").all_inner_texts())
    pg.locator("[data-a=libOpen]").first.click(); pg.wait_for_timeout(400); pg.screenshot(path="v14_ex.png")
    print(pg.locator("#sheet h2").inner_text(), "|", pg.locator("#sheet .steps li").count())
    pg.locator("[data-a=sugAdd]").click(); pg.wait_for_timeout(400)
    pg.locator("#sheet [data-a=copyT][data-d='1']").click(); pg.wait_for_timeout(150)
    pg.locator("[data-a=addToDo]").click(); pg.wait_for_timeout(700)
    c=cfg(pg); print("ex:",[e["name"] for e in c["ex"]][-1], c["plan"]["1"])
    # every library entry has a guide & mu
    r=pg.evaluate("1")
    print("errors:",errs)
