# Schmerz, normaler Plan läuft weiter, Beenden, Training eintragen
from pfad import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={"width":390,"height":844}); E=[]; pg.on("pageerror",lambda x:E.append(str(x)[:200])); pg.goto("http://localhost:8767/prev.html"); pg.evaluate("localStorage.clear();localStorage.setItem('ht-onb','1');localStorage.setItem('heimtraining-seen','999')"); pg.reload(); pg.wait_for_timeout(4000)
    k=lambda s:(pg.evaluate("s=>{const b=document.querySelector(s);if(!b)throw new Error('fehlt '+s);b.click()}",s),pg.wait_for_timeout(500)); cfg=lambda: pg.evaluate("JSON.parse(localStorage.getItem('heimtraining-v1')).cfg.cal")
    k("#nav [data-t=plan]"); k(".pseg [data-t=cal]"); liste=lambda: pg.evaluate("[...document.querySelectorAll('#view .list')[0].querySelectorAll('b')].map(x=>x.textContent).join(' | ')")
    print('vorher',liste()); k("[data-a=faltTog][data-k=weh]"); k("[data-a=calWeh][data-k=s]"); print('Schulter',liste()); k("[data-a=calWeh][data-k=s]")
    k("[data-a=calUpAsk]"); k("[data-a=calUpDo]"); print('Stufe',cfg()['lv'],cfg()['up'][-1]); print(liste())
    k("[data-a=calSk][data-s=hs]"); k(".cstufen [data-a=calHier][data-i='0']"); print('zurück',cfg()['lv']['hs'][-1])
    k("[data-a=rtStart]"); print('Aufwärmen',pg.locator('#wo').inner_text().replace(chr(10),' ')[:120], pg.locator('.wo-bar i').count()); k("[data-a=woClose]")
    k("[data-a=woStart]"); k("[data-a=woTimer]"); pg.wait_for_timeout(4500); k("[data-a=woEarly]"); k("[data-a=woRate][data-v='2']"); print('Pause',pg.locator('#wo-t').inner_text()); k("[data-a=woExit]") ; pg.wait_for_timeout(400)
    if pg.locator('[data-a=woClose]').count(): k("[data-a=woClose]")
    pg.reload(); pg.wait_for_timeout(2500); print('nach Neuladen',cfg()['goals'],cfg()['lv'])
    k("#nav [data-t=plan]"); k(".pseg [data-t=cal]"); k("[data-a=calOffAsk]"); k("#sheet [data-a=calOffDo]"); print('aus',cfg()['off'],pg.locator('[data-a=calStart]').first.inner_text(),E)
