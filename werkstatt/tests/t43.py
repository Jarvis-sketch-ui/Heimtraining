from pfad import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={"width":390,"height":844}); errs=[]; pg.on("pageerror",lambda e:errs.append(str(e)))
    pg.goto("http://localhost:8767/prev.html"); pg.evaluate("localStorage.clear();localStorage.setItem('ht-onb','1');localStorage.setItem('heimtraining-seen','999')"); pg.reload(); pg.wait_for_timeout(3000)
    print("chk rows:", pg.evaluate("[...document.querySelectorAll('.chk .crow span:first-child')].map(e=>e.textContent)"))
    pg.locator(".tabbar [data-t=food]").click(); pg.wait_for_timeout(500)
    n=pg.locator("[data-a=fCopy]").count(); print("copy buttons:", n)
    if n: pg.locator("[data-a=fCopy]").first.click(); pg.wait_for_timeout(400); print("after:", pg.locator("[data-a=fCopy]").count())
    pg.locator("#view [data-a=fEdit]").first.click(); pg.wait_for_timeout(200); pg.locator("[data-a=fSave]").click(); pg.wait_for_timeout(200); print("toast:", pg.evaluate("(document.querySelector('.toast')||document.querySelector('#toast')||{}).textContent"))
    print("ctx:", [l for l in pg.evaluate("(()=>{try{return aiContext()}catch(e){return 'n/a'}})()") .split('\n') if 'Ernährung' in l or 'Supplements' in l] if False else '')
    print(errs)
