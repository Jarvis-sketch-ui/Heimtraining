import json
seed=json.dumps({"cfg":{"plan":{"0":[],"1":[],"2":[],"3":[],"4":[],"5":[],"6":[]},"set":{"theme":"dark"},"prof":{"age":25,"h":176,"sex":"m"}},"m":{}})
from pfad import sync_playwright
errs=[]
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={"width":390,"height":844},device_scale_factor=2)
    pg.on("pageerror",lambda e:errs.append(str(e)))
    pg.goto("http://localhost:8767/art.html")
    pg.evaluate("s=>{localStorage.setItem('heimtraining-v1',s);localStorage.setItem('heimtraining-seen','999')}",seed); pg.reload(); pg.wait_for_timeout(1500)
    pg.locator(".tabbar [data-t=coach]").click(); pg.wait_for_timeout(800)
    pg.locator("[data-a=planAsk]").first.click(); pg.wait_for_timeout(500)
    pg.locator("[data-a=planGen]").click(); pg.wait_for_timeout(1500)
    pg.evaluate("document.querySelector('[data-a=planAdd]').scrollIntoView({block:'center'})"); pg.wait_for_timeout(300)
    pg.screenshot(path="v11_prop.png")
    print([b.inner_text() for b in pg.locator(".rec .btn").all()])
    pg.locator("[data-a=planAdd]").click(); pg.wait_for_timeout(900)
    st=pg.evaluate("(()=>{const c=JSON.parse(localStorage.getItem('heimtraining-v1')).cfg;return {plans:c.plans.map(p=>[p.name,Object.values(p.plan).flat().length]),active:c.activePlan,cur:Object.values(c.plan).flat().length}})()")
    print(st)
    # second proposal -> replace
    pg.locator("[data-a=planAsk]").first.click(); pg.wait_for_timeout(500); pg.locator("[data-a=planGen]").click(); pg.wait_for_timeout(1500)
    print([b.inner_text() for b in pg.locator(".rec .btn").all()])
    pg.locator("[data-a=planApply]").click(); pg.wait_for_timeout(900)
    st=pg.evaluate("(()=>{const c=JSON.parse(localStorage.getItem('heimtraining-v1')).cfg;return {plans:c.plans.map(p=>[p.name,Object.values(p.plan).flat().length]),active:c.activePlan}})()")
    print(st); print(errs)
