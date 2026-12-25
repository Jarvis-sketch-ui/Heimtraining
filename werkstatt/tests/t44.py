import json
from pfad import sync_playwright
def go(pg,t): pg.evaluate(f"(()=>{{const b=document.createElement('button');b.dataset.a='tab';b.dataset.t='{t}';document.body.appendChild(b);b.click();b.remove();}})()"); pg.wait_for_timeout(2300)
with sync_playwright() as p:
    b=p.chromium.launch()
    pg=b.new_page(viewport={"width":390,"height":844})
    pg.goto("http://localhost:8767/prev.html"); pg.evaluate("localStorage.clear()"); pg.reload(); pg.wait_for_timeout(3000)
    S=json.loads(pg.evaluate("localStorage.getItem('heimtraining-v1')")); S["cfg"]["set"]["theme"]="dark"
    docs={'users/u1/docs/cfg':S["cfg"],'config/app':{"trial":7,"test":True}}
    for k,v in S["m"].items(): docs['users/u1/docs/m-'+k]=v
    ctx=b.new_context(viewport={"width":390,"height":844},device_scale_factor=2)
    ctx.route("**/www.gstatic.com/**", lambda r: r.abort()); ctx.add_init_script(path="./fbmock.js")
    pg=ctx.new_page(); errs=[]; pg.on("pageerror",lambda e:errs.append(str(e)))
    pg.goto("http://localhost:8765/index.html")
    pg.evaluate("d=>{localStorage.clear();localStorage.setItem('__fbstore',JSON.stringify(d));localStorage.setItem('__fbuser',JSON.stringify({uid:'u1',email:'a@b.de'}));localStorage.setItem('heimtraining-seen','999');localStorage.setItem('ht-onb','1')}",docs)
    pg.reload(); pg.wait_for_timeout(2500)
    shots=[]
    def shot(name, scroll=None):
        if scroll: pg.evaluate(f"(()=>{{const e=[...document.querySelectorAll('#view {scroll[0]}')].find(x=>x.textContent.includes('{scroll[1]}'));if(e)e.scrollIntoView({{block:'start'}});window.scrollBy(0,-70)}})()"); pg.wait_for_timeout(900)
        pg.screenshot(path=f"f_{name}.png"); shots.append(f"f_{name}.png")
    go(pg,"today"); shot("heute")
    go(pg,"food"); shot("essen")
    go(pg,"food"); shot("essen2",(".card","Supplements") if False else ("h2","Supplements"))
    go(pg,"coach"); shot("coach")
    pg.locator("[data-a=ctab][data-k=koerper]").click(); pg.wait_for_timeout(1200); shot("koerper")
    go(pg,"stats"); shot("stats")
    go(pg,"recs"); shot("rekorde",("h2","Allgemein"))
    go(pg,"abo"); shot("abo",(".card","Plus"))
    print(errs, shots)
