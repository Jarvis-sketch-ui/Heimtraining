from pfad import sync_playwright
import os
if not os.path.exists('prevt.html'): print('übersprungen: Diese Messung braucht prevt.html, eine von Hand vermessene Fassung von prev.html'); raise SystemExit(0)
with sync_playwright() as p:
    b=p.chromium.launch(args=["--use-angle=swiftshader","--enable-unsafe-swiftshader"])
    pg=b.new_page(viewport={"width":390,"height":844},device_scale_factor=3)
    pg.goto("http://localhost:8767/prevt.html"); pg.evaluate("localStorage.clear();localStorage.setItem('ht-onb','1');localStorage.setItem('heimtraining-seen','999')"); pg.reload(); pg.wait_for_timeout(6000)
    for t in ["coach","stats","today","food"]:
        pg.evaluate("window.LAY=[]"); pg.locator(f"#nav [data-t={t}]").click(); pg.wait_for_timeout(5000); print(t,"layout ms:",pg.evaluate("LAY"))
    pg.evaluate("window.LAY=[]"); pg.locator("#view [data-a=water]").first.click(); pg.wait_for_timeout(2500); print("water:",pg.evaluate("LAY"))
