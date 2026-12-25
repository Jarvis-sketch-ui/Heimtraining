from pfad import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(args=["--use-angle=swiftshader","--enable-unsafe-swiftshader"]); pg=b.new_page(viewport={"width":390,"height":844},device_scale_factor=2); E=[]; pg.on("pageerror",lambda x:E.append(str(x)))
    pg.goto("http://localhost:8767/prev.html"); pg.evaluate("localStorage.clear();localStorage.setItem('ht-onb','1');localStorage.setItem('heimtraining-seen','999')"); pg.reload(); pg.wait_for_timeout(3500)
    pg.evaluate("document.querySelector('#nav [data-t=coach]').click()"); pg.wait_for_timeout(600); pg.evaluate("document.querySelector('[data-a=ctab][data-k=koerper]').click()"); pg.wait_for_timeout(2600)
    y=pg.evaluate("(()=>{const e=[...document.querySelectorAll('#view .seg button, #view .seg label')].find(x=>x.textContent.trim()==='7 Tage');const s=document.querySelector('#scr');s.scrollTop+=e.getBoundingClientRect().top-300;return e.outerHTML.slice(0,200)})()"); pg.wait_for_timeout(1200); print(y,E); pg.screenshot(path='seg7.png'); b.close()
