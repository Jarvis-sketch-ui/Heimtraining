# großer Health-Export im Browser: Dauer und Speicher
from pfad import sync_playwright
import time,zipfile,datetime as D
# erfundener großer Export: etwa 150 MB, Herzfrequenz alle 4 Minuten über gut 2 Jahre
def gross():
    t=D.datetime.now()-D.timedelta(days=800); f=lambda x:x.strftime('%Y-%m-%d %H:%M:%S +0100'); K='sourceName="Apple Watch" sourceVersion="10.1" device="&lt;&lt;HKDevice: 0x28&gt;, name:Apple Watch, manufacturer:Apple Inc., model:Watch&gt;"'
    with zipfile.ZipFile('/tmp/gross.zip','w',zipfile.ZIP_DEFLATED,compresslevel=1) as z, z.open('apple_health_export/Export.xml','w',force_zip64=True) as o:
        o.write(b'<?xml version="1.0" encoding="UTF-8"?>\n<HealthData locale="de_DE">\n')
        for i in range(800):
            d=t+D.timedelta(days=i); L=[f' <Record type="HKQuantityTypeIdentifierHeartRate" {K} unit="count/min" creationDate="{f(x)}" startDate="{f(x)}" endDate="{f(x)}" value="{60+j%50}">\n  <MetadataEntry key="HKMetadataKeyHeartRateMotionContext" value="1"/>\n </Record>\n' for j in range(360) for x in [d+D.timedelta(minutes=4*j)]]
            L.append(f' <Record type="HKQuantityTypeIdentifierRestingHeartRate" {K} unit="count/min" creationDate="{f(d)}" startDate="{f(d)}" endDate="{f(d)}" value="{50+i%8}"/>\n'); o.write(''.join(L).encode())
        o.write(b'</HealthData>\n')
gross()
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={"width":390,"height":844}); E=[]; pg.on("pageerror",lambda x:E.append(str(x)[:300]))
    pg.goto("http://localhost:8767/int.html"); pg.evaluate("localStorage.clear();localStorage.setItem('ht-onb','1');localStorage.setItem('heimtraining-seen','999')"); pg.reload(); pg.wait_for_timeout(2000)
    pg.evaluate("window.__t.S.cfg.uhr={ok:1,tok:'',an:0};window.__t.ui.tab='uhr';window.__t.render()"); pg.wait_for_timeout(500)
    with pg.expect_file_chooser() as fc: pg.locator('[data-a=uhrDatei]').click()
    t=time.time(); fc.value.set_files('/tmp/gross.zip'); pg.wait_for_timeout(1500); print('Zwischenstand',pg.locator('#uhr-n').inner_text() if pg.locator('#uhr-n').count() else '-',pg.evaluate("performance.memory.usedJSHeapSize/1e6|0"),'MB'); pg.wait_for_selector('.uok,.uerr',timeout=110000); print(round(time.time()-t,1),'s',pg.locator('.uok,.uerr').first.inner_text(),pg.evaluate("performance.memory.usedJSHeapSize/1e6|0"),'MB'); 
    with pg.expect_file_chooser() as fc: pg.locator('[data-a=uhrDatei]').click()
    open('/tmp/falsch.zip','wb').write(b'PK\x03\x04kaputt'); fc.value.set_files('/tmp/falsch.zip'); pg.wait_for_selector('.uerr',timeout=10000); print(pg.locator('.uerr').first.inner_text()); print('ok   ' if not E else 'FEHLER','keine Seitenfehler',E); b.close()
