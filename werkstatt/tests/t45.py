from pfad import sync_playwright
def go(pg,t): pg.evaluate(f"(()=>{{const b=document.createElement('button');b.dataset.a='tab';b.dataset.t='{t}';document.body.appendChild(b);b.click();b.remove();}})()"); pg.wait_for_timeout(2600)
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={"width":390,"height":844},device_scale_factor=2); errs=[]; pg.on("pageerror",lambda e:errs.append(str(e)))
    pg.goto("http://localhost:8767/prevfree.html"); pg.evaluate("localStorage.clear();localStorage.setItem('heimtraining-seen','999')"); pg.reload(); pg.wait_for_timeout(3200)
    pg.evaluate("(()=>{const s=JSON.parse(localStorage.getItem('heimtraining-v1'));s.cfg.set.theme='dark';localStorage.setItem('heimtraining-v1',JSON.stringify(s))})()"); pg.reload(); pg.wait_for_timeout(2000)
    def shot(n, sel=None, txt=None):
        if sel: pg.evaluate(f"(()=>{{const e=[...document.querySelectorAll('#view {sel}')].find(x=>x.textContent.includes('{txt}'));if(e)e.scrollIntoView({{block:'start'}});}})()"); pg.wait_for_timeout(800)
        pg.screenshot(path=f"f_{n}.png")
    go(pg,"today"); shot("1")
    go(pg,"food"); shot("2")
    go(pg,"food"); shot("3","h2","Supplements")
    go(pg,"coach"); shot("4","h2","Bereitschaft")
    pg.locator("[data-a=ctab][data-k=koerper]").click(); pg.wait_for_timeout(1500); shot("5")
    go(pg,"stats"); shot("6","h2","Wochenrückblick")
    go(pg,"recs"); shot("7","h2","Übungen")
    go(pg,"abo"); shot("8",".card","Alles aus Kostenlos")
    print(errs)
