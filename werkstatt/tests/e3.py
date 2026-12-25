from pfad import sync_playwright
import json
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={"width":390,"height":844},device_scale_factor=2); errs=[]; pg.on("pageerror",lambda e:errs.append(str(e))); U=[]
    def f(r):
        U.append(r.request.url[:110]); pr=[{"code":"40084","product_name":"Skyr Natur","brands":"Milbona","nutriments":{"energy-kcal_100g":63,"proteins_100g":11,"carbohydrates_100g":4,"fat_100g":0.2},"serving_quantity":"","quantity":"450 g","product_quantity":450},{"code":"5000","product_name":"Riegel X","brands":"Marke","nutriments":{"energy-kcal_100g":400,"proteins_100g":8,"carbohydrates_100g":60,"fat_100g":14},"serving_quantity":30,"serving_size":"30 g","quantity":"180 g","product_quantity":180}]
        r.fulfill(status=200,headers={"access-control-allow-origin":"*"},content_type="application/json",body=json.dumps({"products":pr}))
    pg.route("**/world.openfoodfacts.org/**",f)
    pg.goto("http://localhost:8767/art.html"); pg.evaluate("localStorage.clear();localStorage.setItem('ht-onb','1');localStorage.setItem('heimtraining-seen','999')"); pg.reload(); pg.wait_for_timeout(2000)
    pg.locator("#nav [data-t=food]").click(); pg.wait_for_timeout(900); pg.locator("[data-a=fAdd]").first.click(); pg.wait_for_timeout(500)
    pg.fill('#fq','müsli'); pg.locator('[data-a=fOnline]').click(); pg.wait_for_timeout(900); print(pg.locator('#fq-list').inner_text().replace('\n',' ')[-230:])
    pg.fill('#fq','milbona xy'); pg.wait_for_timeout(1700); print('auto:',pg.locator('#fq-list').inner_text().replace('\n',' | ')); pg.screenshot(path='e_on.png')
    pg.locator('.pgrid button').first.click(); pg.wait_for_timeout(400); print(pg.locator('.fzul').inner_text()); pg.fill('#fq','skyr'); pg.wait_for_timeout(300); print(pg.locator('#fq-list').inner_text().replace('\n',' | ')[:300]); print(U,errs)
