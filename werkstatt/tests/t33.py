import json
from pfad import sync_playwright
errs=[]
with sync_playwright() as p:
    b=p.chromium.launch(); ctx=b.new_context(viewport={"width":390,"height":844})
    ctx.route("**/www.gstatic.com/**", lambda r: r.abort()); ctx.add_init_script(path="./fbmock.js")
    pg=ctx.new_page(); pg.on("pageerror",lambda e:errs.append(str(e)))
    pg.goto("http://localhost:8765/admin/index.html")
    pg.evaluate("()=>{localStorage.clear();localStorage.setItem('__fbstore',JSON.stringify({'config/app':{trial:7,test:true},'meta/u9':{last:1}}));localStorage.setItem('__fbuser',JSON.stringify({uid:'adm',email:'x@y.de'}));localStorage.setItem('__fbadmin','1');localStorage.setItem('ht-admin-env','l')}")
    pg.reload(); pg.wait_for_timeout(1200)
    print("home:", pg.inner_text("#app").replace("\n"," | ")[:300])
    pg.click("[data-a=tab][data-v=promo]"); pg.fill("#pc","SOMMER25"); pg.fill("#pv","25"); pg.fill("#pm","100"); pg.click("[data-a=pAdd]"); pg.wait_for_timeout(600)
    print("promo:", pg.inner_text("#app").replace("\n"," | ")[-250:])
    pg.click("[data-a=tab][data-v=feat]"); pg.click("[data-a=featSet][data-k=gps][data-v=free]"); pg.wait_for_timeout(300)
    pg.click("[data-a=tab][data-v=legal]"); pg.fill("[data-i=name]","Test Person"); pg.click("[data-a=impSave]"); pg.wait_for_timeout(300)
    pg.click("[data-a=tab][data-v=users]"); pg.fill("#gid","u9"); pg.select_option("#gt","pro"); pg.fill("#gm","3"); pg.click("[data-a=gift]"); pg.wait_for_timeout(600)
    print("users:", pg.inner_text("#app").replace("\n"," | ")[-250:])
    pg.screenshot(path="admin.png", full_page=True)
    print("store:", pg.evaluate("JSON.stringify({c:window.__fbstore['config/app'],p:window.__fbstore['promo/SOMMER25'],s:window.__fbstore['subs/u9']})")[:600])
    print("errors", errs)
