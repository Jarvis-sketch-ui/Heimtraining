exec(open('t40.py').read())
import sys
with sync_playwright() as p:
    b=p.chromium.launch()
    for W,mode in [(375,'dark'),(390,'light'),(430,'dark')]:
        pg=b.new_page(viewport={"width":W,"height":812}); errs=[]; pg.on("pageerror",lambda e:errs.append(str(e))); pg.on("console",lambda m: errs.append("CON "+m.text) if m.type=="error" else None)
        pg.goto("http://localhost:8767/prev.html"); pg.evaluate("localStorage.clear();localStorage.setItem('heimtraining-seen','999')"); pg.reload(); pg.wait_for_timeout(3000)
        pg.evaluate(f"(()=>{{const s=JSON.parse(localStorage.getItem('heimtraining-v1'));s.cfg.set.theme='{mode}';localStorage.setItem('heimtraining-v1',JSON.stringify(s))}})()"); pg.reload(); pg.wait_for_timeout(1500)
        crawl(pg,f"demo{W}")
        print("errors demo",W,errs[:5])
    # empty fresh user
    pg=b.new_page(viewport={"width":375,"height":812}); errs=[]; pg.on("pageerror",lambda e:errs.append(str(e)))
    pg.goto("http://localhost:8767/art.html"); pg.evaluate("localStorage.clear();localStorage.setItem('heimtraining-seen','999')"); pg.reload(); pg.wait_for_timeout(1500)
    crawl(pg,"empty"); print("errors empty",errs[:5])
