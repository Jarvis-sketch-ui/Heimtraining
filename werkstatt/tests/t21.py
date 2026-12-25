import json
seed=json.dumps({"cfg":{"set":{"theme":"dark"}},"m":{}})
from pfad import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={"width":390,"height":844})
    errs=[]; pg.on("pageerror",lambda e:errs.append(str(e)))
    loads=[]; pg.on("load",lambda: loads.append(1))
    pg.goto("http://localhost:8765/index.html")
    pg.evaluate("s=>{localStorage.setItem('heimtraining-v1',s);localStorage.setItem('heimtraining-seen','999')}",seed); pg.reload(); pg.wait_for_timeout(800)
    n0=len(loads)
    pg.route("**/index.html?t=*", lambda r: r.fulfill(status=200, body=open('./srv/index.html',encoding='utf-8').read().replace('APP_VER = 12','APP_VER = 13'), content_type="text/html"))
    pg.evaluate("window.HT_SITE=true; __UPD.check()"); pg.wait_for_timeout(2500)
    print("reloads:", len(loads)-n0, errs)
    # same version -> no reload
    pg.unroute("**/index.html?t=*"); n1=len(loads)
    pg.evaluate("window.HT_SITE=true; __UPD.busy=false; __UPD.check()"); pg.wait_for_timeout(2000)
    print("reloads same version:", len(loads)-n1)
