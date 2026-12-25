from pfad import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={"width":390,"height":844}); E=[]; pg.on("pageerror",lambda x:E.append(str(x)))
    pg.goto("http://localhost:8767/prev.html"); pg.evaluate("localStorage.clear();localStorage.setItem('ht-onb','1');localStorage.setItem('heimtraining-seen','999')"); pg.reload(); pg.wait_for_timeout(3500)
    n=lambda:pg.evaluate("[...document.querySelectorAll('#view .card')].length"); a=n(); pg.evaluate("document.querySelector('[data-k=mehr]').click()"); pg.wait_for_timeout(500); print('Mehr',a,'->',n(),pg.locator('[data-k=mehr]').inner_text())
    pg.evaluate("document.querySelector('.chkzu').click()"); pg.wait_for_timeout(500); print('Check offen',pg.locator('.chk .dots').count()); print(E); b.close()
