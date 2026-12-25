exec(open('t26.py').read().split("from pfad")[0])
from pfad import sync_playwright
errs=[]
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={"width":390,"height":844})
    pg.on("pageerror",lambda e:errs.append(str(e)))
    for name,seed in [("schwach",build(15,28,5,20)),("stark",build(100,130,5,20))]:
        pg.goto("http://localhost:8767/art.html")
        pg.evaluate("s=>{localStorage.setItem('heimtraining-v1',s);localStorage.setItem('heimtraining-seen','999')}",seed); pg.reload(); pg.wait_for_timeout(1000)
        print("==",name)
        for tab in ["stats","coach"]:
            pg.locator(f".tabbar [data-t={tab}]").click(); pg.wait_for_timeout(400)
            if tab=="coach":
                pg.locator("[data-a=ctab][data-k=koerper]").click(); pg.wait_for_timeout(300)
            t=pg.evaluate("document.querySelector('#view').innerText")
            import re
            for m in re.findall(r"[^\n]*(?:Tempo|Aktuell kein|Prognose ab)[^\n]*",t): print(" F:",m)
            if tab=="coach":
                pg.locator("[data-a=mMode][data-v=rec]").click(); pg.wait_for_timeout(300)
                bt=pg.locator("[data-m=brust]").first
                print(" btn",bt.count())
                if bt.count(): bt.click(); pg.wait_for_timeout(300)
                for m in re.findall(r"[^\n]*Zuletzt[^\n]*",pg.evaluate("document.querySelector('#view').innerText")): print(" R:",m)
    print(errs)
