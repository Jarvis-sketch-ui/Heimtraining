exec(open('t30.py').read().split("with sync_playwright() as p:")[0])
o=json.loads(seed)
t=today.isoformat()
o["cfg"]["food"]={t:[{"id":"a","t":0,"m":0,"n":"Haferflocken","g":80,"k":370,"p":13.5,"c":59,"f":7,"s":"lib"},{"id":"b","t":0,"m":1,"n":"Hähnchenbrust","g":150,"k":110,"p":23,"c":0,"f":1.5,"s":"lib"},{"id":"c","t":0,"m":1,"n":"Reis gekocht","g":200,"k":130,"p":2.7,"c":28,"f":0.3,"s":"lib"}]}
o["cfg"]["water"]={t:1250}
o["cfg"]["ex"][0]["goal"]=40
o["cfg"]["supp"]=[{"id":"s1","k":"whey","name":"ESN Designer Whey","dose":30,"u":"g","freq":"daily","times":1,"p":0.77,"kc":3.8,"on":1}]
o["cfg"]["suppLog"]={(today-timedelta(days=i)).isoformat():{"s1":1} for i in (1,2,4,5)}
seed2=json.dumps(o)
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={"width":390,"height":844},device_scale_factor=2)
    errs=[]; pg.on("pageerror",lambda e:errs.append(str(e)))
    pg.goto("http://localhost:8767/art.html"); pg.evaluate("s=>{localStorage.setItem('heimtraining-v1',s);localStorage.setItem('heimtraining-seen','999')}",seed2); pg.reload(); pg.wait_for_timeout(1200)
    for tab in ["today","food","coach","stats"]:
        pg.locator(f".tabbar [data-t={tab}]").click(); pg.wait_for_timeout(2600)
        if tab=="food": pg.locator("#view .card", has_text="Haferflocken").first.scroll_into_view_if_needed(); pg.wait_for_timeout(300)
        if tab=="coach": pg.evaluate("document.querySelector('#view .dgauge').scrollIntoView({block:'center'})"); pg.wait_for_timeout(300)
        pg.screenshot(path=f"vis_{tab}.png")
    pg.locator(".pseg [data-t=recs]").click(); pg.wait_for_timeout(2400); pg.evaluate("window.scrollTo(0,0)"); pg.screenshot(path="vis_recs.png")
    pg.evaluate("(()=>{const b=document.createElement('button');b.dataset.a='tab';b.dataset.t='more';document.body.appendChild(b);b.click();b.remove();})()"); pg.wait_for_timeout(1500); pg.screenshot(path="vis_more.png")
    print(errs)
