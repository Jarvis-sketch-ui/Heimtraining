import json
plan={str(i):[{"id":f"a{i}","x":"pu","sets":3,"target":12}] for i in range(7)}
seed=json.dumps({"cfg":{"plan":plan,"set":{"theme":"dark"},"prof":{"age":25,"h":176,"sex":"m"}},"m":{}})
from pfad import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={"width":390,"height":844})
    pg.goto("http://localhost:8767/art.html")
    pg.evaluate("s=>{localStorage.setItem('heimtraining-v1',s);localStorage.setItem('heimtraining-seen','999')}",seed); pg.reload(); pg.wait_for_timeout(1500)
    pg.locator(".tabbar [data-t=coach]").click(); pg.wait_for_timeout(500)
    pg.locator("[data-a=ctab][data-k=koerper]").click(); pg.wait_for_timeout(500)
    print(pg.evaluate("[...document.querySelectorAll('#view .wrap > *')].map(e=>[e.tagName,(e.innerText||'').slice(0,28).replace(/\\n/g,' '),Math.round(e.getBoundingClientRect().height)])"))
