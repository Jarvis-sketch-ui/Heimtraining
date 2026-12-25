import json
from datetime import date
wd=(date.today().weekday())
plan={str(i):[{"id":f"a{i}","x":"pu","sets":4,"target":12},{"id":f"b{i}","x":"su","sets":3,"target":20},{"id":f"c{i}","x":"pl","sets":3,"target":45}] for i in range(7)}
seed=json.dumps({"cfg":{"plan":plan,"set":{"theme":"dark","rest":60},"prof":{"age":25,"h":176,"sex":"m"}},"m":{}})
from pfad import sync_playwright
errs=[]
def cfg(pg): return pg.evaluate("JSON.parse(localStorage.getItem('heimtraining-v1')).cfg")
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={"width":390,"height":844},device_scale_factor=2)
    pg.on("pageerror",lambda e:errs.append(str(e)))
    pg.goto("http://localhost:8767/art.html")
    pg.evaluate("s=>{localStorage.setItem('heimtraining-v1',s);localStorage.setItem('heimtraining-seen','999')}",seed); pg.reload(); pg.wait_for_timeout(1500)
    n0=pg.locator("#view .sets").count(); print("cards before",n0)
    pg.locator("[data-a=adjOpen]").first.click(); pg.wait_for_timeout(400)
    pg.locator("[data-a=adjM][data-v='10']").click(); pg.wait_for_timeout(200)
    print("preview:",pg.locator("#sheet p.center").inner_text())
    pg.screenshot(path="v13_adj.png")
    pg.locator("[data-a=adjSave]").click(); pg.wait_for_timeout(700)
    sets=pg.evaluate("[...document.querySelectorAll('#view .card .muted.num')].map(e=>e.textContent).filter(t=>/Sätze/.test(t))"); print("after 10 min:",sets)
    print("adj card:",pg.locator(".ins").first.inner_text().replace("\n"," | "))
    # easier + without Bauch
    pg.locator("[data-a=adjOpen]").first.click(); pg.wait_for_timeout(300)
    pg.locator("[data-a=adjM][data-v='0']").click(); pg.locator("[data-a=adjE][data-v='1']").click(); pg.locator("[data-a=adjNo][data-k=bauch]").click(); pg.wait_for_timeout(200)
    print("preview2:",pg.locator("#sheet p.center").inner_text())
    pg.locator("[data-a=adjSave]").click(); pg.wait_for_timeout(700)
    sets=pg.evaluate("[...document.querySelectorAll('#view .ex-head h3')].map(e=>e.textContent)"); print("exercises:",sets)
    pg.locator("[data-a=adjReset]").first.click(); pg.wait_for_timeout(600)
    print("reset ->",pg.locator("#view .sets").count(), cfg(pg)["adj"])
    # program
    pg.locator(".tabbar [data-t=coach]").click(); pg.wait_for_timeout(700)
    pg.locator("[data-a=ctab][data-k=training]").click(); pg.wait_for_timeout(400)
    pg.locator("[data-a=progPick][data-k=pu]").click(); pg.wait_for_timeout(400)
    days=[wd,(wd+2)%7,(wd+4)%7]
    # set days: unselect defaults, select ours
    cur=[0,2,4]
    for d in cur:
        pg.locator(f"[data-a=progDay][data-d='{d}']").click(); pg.wait_for_timeout(80)
    for d in days:
        pg.locator(f"[data-a=progDay][data-d='{d}']").click(); pg.wait_for_timeout(80)
    pg.locator("#sh-v").fill("12"); pg.locator("[data-a=progStep][data-d='1']").click(); pg.wait_for_timeout(200)
    print("goal:",pg.locator("#pg-g").inner_text(), "sheet-v", pg.locator("#sh-v").input_value())
    pg.screenshot(path="v13_pstart.png")
    pg.locator("[data-a=progGo]").click(); pg.wait_for_timeout(800)
    c=cfg(pg); print("prog:",c["prog"]); 
    pg.locator("[data-a=progPlan]").click(); pg.wait_for_timeout(400); pg.screenshot(path="v13_pplan.png")
    print(pg.locator("#sheet .list").inner_text().replace("\n"," | ")[:400])
    pg.locator("[data-a=close]").click(); pg.wait_for_timeout(300)
    pg.screenshot(path="v13_coach.png")
    pg.locator(".tabbar [data-t=today]").click(); pg.wait_for_timeout(700)
    print("today teaser:",pg.locator(".teaser").first.inner_text().replace("\n"," | "))
    print("today cards:",pg.evaluate("[...document.querySelectorAll('#view .ex-head h3')].map(e=>e.textContent)"), pg.evaluate("[...document.querySelectorAll('#view .ex-head .muted.num')].map(e=>e.textContent)"))
    # log one program set via workout queue
    q=pg.evaluate("1"); 
    # today as program day (week 2)
    pg.evaluate("""n=>{const k='heimtraining-v1',o=JSON.parse(localStorage.getItem(k));const d=new Date(o.cfg.prog.mon+'T12:00:00');d.setDate(d.getDate()-n);const f=x=>x.getFullYear()+'-'+String(x.getMonth()+1).padStart(2,'0')+'-'+String(x.getDate()).padStart(2,'0');o.cfg.prog.mon=f(d);o.cfg.prog.start=f(d);localStorage.setItem(k,JSON.stringify(o));}""",7)
    pg.reload(); pg.wait_for_timeout(1500)
    print('prog day cards:',pg.evaluate("[...document.querySelectorAll('#view .ex-head h3')].map(e=>e.textContent)"), pg.evaluate("[...document.querySelectorAll('#view .ex-head .muted.num')].map(e=>e.textContent)"))
    print('teaser:',pg.locator('.teaser').first.inner_text().replace(chr(10),' | '))
    # workout mode queue includes program item
    print('queue:',pg.evaluate("1"))
    pg.locator('[data-a=log][data-p^=pg-]').first.click(); pg.wait_for_timeout(300); print('log sheet:',pg.locator('#sheet').inner_text().replace(chr(10),' | ')[:120]); pg.locator('[data-a=close]').click(); pg.wait_for_timeout(300)
    # final test simulation
    pg.evaluate("""n=>{const k='heimtraining-v1',o=JSON.parse(localStorage.getItem(k));const d=new Date(o.cfg.prog.mon+'T12:00:00');d.setDate(d.getDate()-n);const f=x=>x.getFullYear()+'-'+String(x.getMonth()+1).padStart(2,'0')+'-'+String(x.getDate()).padStart(2,'0');o.cfg.prog.mon=f(d);o.cfg.prog.start=f(d);localStorage.setItem(k,JSON.stringify(o));}""",63)
    pg.reload(); pg.wait_for_timeout(1500)
    print("final card:",pg.locator(".ins").first.inner_text().replace("\n"," | ")[:200])
    pg.locator("[data-a=testStart]").first.click(); pg.wait_for_timeout(300)
    pg.locator("#sh-v").fill("24"); pg.locator("[data-a=testSave]").click(); pg.wait_for_timeout(800)
    c=cfg(pg); print("done:",c["prog"],c["progDone"])
    pg.screenshot(path="v13_done.png")
    print("errors:",errs)
