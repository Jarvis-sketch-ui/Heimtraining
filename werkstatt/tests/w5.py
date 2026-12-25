# großer Health-Export im Browser: Dauer und Speicher
from pfad import sync_playwright
import time
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={"width":390,"height":844}); E=[]; pg.on("pageerror",lambda x:E.append(str(x)[:300]))
    pg.goto("http://localhost:8767/int.html"); pg.evaluate("localStorage.clear();localStorage.setItem('ht-onb','1');localStorage.setItem('heimtraining-seen','999')"); pg.reload(); pg.wait_for_timeout(2000)
    pg.evaluate("window.__t.S.cfg.uhr={ok:1,tok:'',an:0};window.__t.ui.tab='uhr';window.__t.render()"); pg.wait_for_timeout(500)
    with pg.expect_file_chooser() as fc: pg.locator('[data-a=uhrDatei]').click()
    t=time.time(); fc.value.set_files('/tmp/gross.zip'); pg.wait_for_timeout(1500); print('Zwischenstand',pg.locator('#uhr-n').inner_text() if pg.locator('#uhr-n').count() else '-',pg.evaluate("performance.memory.usedJSHeapSize/1e6|0"),'MB'); pg.wait_for_selector('.uok,.uerr',timeout=110000); print(round(time.time()-t,1),'s',pg.locator('.uok,.uerr').first.inner_text(),pg.evaluate("performance.memory.usedJSHeapSize/1e6|0"),'MB'); 
    with pg.expect_file_chooser() as fc: pg.locator('[data-a=uhrDatei]').click()
    open('/tmp/falsch.zip','wb').write(b'PK\x03\x04kaputt'); fc.value.set_files('/tmp/falsch.zip'); pg.wait_for_selector('.uerr',timeout=10000); print(pg.locator('.uerr').first.inner_text()); print(E); b.close()
