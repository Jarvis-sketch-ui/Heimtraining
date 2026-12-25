import json
from datetime import date
plan={str(i):[{"id":f"a{i}","x":"pu","sets":3,"target":12},{"id":f"b{i}","x":"su","sets":3,"target":20}] for i in range(7)}
seed=json.dumps({"cfg":{"plan":plan,"set":{"theme":"dark"},"prof":{"age":25,"h":176,"sex":"m"}},"m":{}})
from pfad import sync_playwright
errs=[]
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={"width":390,"height":844},device_scale_factor=2)
    pg.on("pageerror",lambda e:errs.append(str(e)))
    pg.goto("http://localhost:8767/art.html")
    pg.evaluate("s=>{localStorage.setItem('heimtraining-v1',s);localStorage.setItem('heimtraining-seen','999')}",seed); pg.reload(); pg.wait_for_timeout(1500)
    pg.locator(".tabbar [data-t=coach]").click(); pg.wait_for_timeout(700)
    for k in ['heute','koerper','training','fragen']:
        pg.locator(f"[data-a=ctab][data-k={k}]").click(); pg.wait_for_timeout(400)
        h=pg.evaluate("document.querySelector('#view').scrollHeight"); print(k,'height',h, [x for x in pg.locator('#view h2').all_inner_texts()])
        pg.screenshot(path=f"v15_{k}.png")
    pg.locator("[data-a=ctab][data-k=heute]").click(); pg.wait_for_timeout(300)
    n=pg.locator("[data-a=recT]").count(); print('rec rows',n)
    if n: pg.locator("[data-a=recT]").first.click(); pg.wait_for_timeout(300); print(pg.locator("[data-a=recT]").first.get_attribute('aria-expanded'))
    print('errors',errs)
