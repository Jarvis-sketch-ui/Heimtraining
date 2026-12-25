from pfad import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(); ctx=b.new_context(viewport={"width":390,"height":844},device_scale_factor=2)
    ctx.route("**/www.gstatic.com/**", lambda r: r.abort()); ctx.add_init_script(path="./fbmock.js")
    pg=ctx.new_page(); errs=[]; pg.on("pageerror",lambda e:errs.append(str(e)))
    pg.goto("http://localhost:8765/index.html"); pg.evaluate("()=>{localStorage.clear();localStorage.setItem('__fbstore','{}');localStorage.setItem('ht-onb','1');localStorage.setItem('ht-icon','haus')}"); pg.reload(); pg.wait_for_timeout(1500)
    print(pg.evaluate("[document.getElementById('fav').getAttribute('href'),document.getElementById('ati').getAttribute('href')]"))
    pg.screenshot(path="gate.png"); print(errs)
