from pfad import sync_playwright
import json
Q=['ei','eier','2 eier','apfel','äpfel','3 bananen','200g reis','reis','nudeln','pommes','döner','brot','toast','hänchen','spagetti','joghurt','milch','cola','wasser','kaffee','pizza','brokoli','schnizel','nutella','butter','quark','nuggets','chips','haferflocken','lasagne','ein großer teller nudeln','eis','käse','nüsse','fisch','fleisch','großer döner','2 scheiben brot','1 l wasser','ein ei','poke bowl','krapfen','salat','xyzabc']
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={"width":390,"height":844},device_scale_factor=2); errs=[]; pg.on("pageerror",lambda e:errs.append(str(e)))
    pg.goto("http://localhost:8767/prev.html"); pg.evaluate("localStorage.clear();localStorage.setItem('ht-onb','1');localStorage.setItem('heimtraining-seen','999')"); pg.reload(); pg.wait_for_timeout(3500)
    pg.locator("#nav [data-t=food]").click(); pg.wait_for_timeout(1200); pg.locator("[data-a=fAdd]").first.click(); pg.wait_for_timeout(900); pg.screenshot(path="e_0.png")
    for i,q in enumerate(Q):
        pg.fill('#fq',q); pg.wait_for_timeout(60)
        r=pg.evaluate("[[...document.querySelectorAll('.frow b')].filter(b=>b.parentElement.dataset.a==='fRow').slice(0,5).map(b=>b.textContent+' ['+b.nextSibling.textContent+']'),[...document.querySelectorAll('.pgrid button')].map(b=>b.innerText.replace('\\n',' = ')+(b.className?'*':''))]")
        print(q,'->',' | '.join(r[0]),'\n     ',r[1])
        if q in('2 eier','nudeln'): pg.screenshot(path=f"e_{q.replace(' ','')}.png")
    pg.fill('#fq','banane'); pg.locator('.pgrid button').nth(2).click(); pg.wait_for_timeout(500); pg.screenshot(path="e_add.png"); print(pg.locator('.fzul').inner_text())
    n=lambda:pg.evaluate("Object.values(JSON.parse(localStorage.getItem('heimtraining-v1')).cfg.food).flat().length"); a=n(); pg.locator('[data-a=fUndo]').click(); pg.wait_for_timeout(400); print('undo',a,n())
    pg.fill('#fq','gouda'); pg.locator('[data-a=fPick]').click(); pg.wait_for_timeout(400); pg.screenshot(path="e_item.png")
    print(errs)
