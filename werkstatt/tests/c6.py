from pfad import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={"width":390,"height":844}); E=[]; pg.on("pageerror",lambda x:E.append(str(x)[:200])); pg.goto("http://localhost:8767/art.html"); pg.evaluate("localStorage.clear();localStorage.setItem('ht-onb','1');localStorage.setItem('heimtraining-seen','999')"); pg.reload(); pg.wait_for_timeout(2500)
    k=lambda s:(pg.evaluate("s=>{const b=document.querySelector(s);if(!b)throw new Error('fehlt '+s);b.click()}",s),pg.wait_for_timeout(400)); cfg=lambda: pg.evaluate("JSON.parse(localStorage.getItem('heimtraining-v1')).cfg.cal")
    k("#nav [data-t=plan]"); k(".pseg [data-t=cal]"); k("[data-a=calStart]"); k("[data-a=csGoal][data-s=kr]"); k("[data-a=csGoal][data-s=pi]"); k("[data-a=csNext]"); w=__import__('datetime').date.today().weekday(); [k(f"[data-a=csDay][data-d='{i}']") for i in ([4,3] if w in (0,2) else [4,w] if w!=4 else [0,3])]; k("[data-a=csNext]"); k("[data-a=csNein]"); k("[data-a=csJa]"); k("[data-a=csNein]"); k("[data-a=csNext]"); print(cfg())
    k("[data-a=woStart]"); 
    for _ in range(3): k("[data-a=woTimer]"); pg.wait_for_timeout(3400); k("[data-a=woEarly]"); k("[data-a=woRate][data-v='2']"); k("[data-a=woGo]") if pg.locator("[data-a=woGo]").count() else 0
    pg.wait_for_timeout(500); pg.reload(); pg.wait_for_timeout(2500); print(cfg()['lv'], pg.evaluate("Object.values(JSON.parse(localStorage.getItem('heimtraining-v1')).m).flatMap(m=>m.e.map(e=>e.p+' '+e.v))")); k("#nav [data-t=stats]"); k("#nav [data-t=coach]"); k("#nav [data-t=today]"); print(E)
