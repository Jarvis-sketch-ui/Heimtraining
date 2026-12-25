exec(open('t40.py').read())
docs={'config/app':{"trial":7,"test":True}}
with sync_playwright() as p:
    b=p.chromium.launch(); ctx=b.new_context(viewport={"width":375,"height":812})
    ctx.route("**/www.gstatic.com/**", lambda r: r.abort()); ctx.add_init_script(path="./fbmock.js")
    pg=ctx.new_page(); errs=[]; pg.on("pageerror",lambda e:errs.append(str(e)))
    pg.goto("http://localhost:8765/index.html")
    pg.evaluate("d=>{localStorage.clear();localStorage.setItem('__fbstore',JSON.stringify(d));localStorage.setItem('__fbuser',JSON.stringify({uid:'u7',email:'f@b.de'}));localStorage.setItem('heimtraining-seen','999');localStorage.setItem('ht-onb','1')}",docs)
    pg.reload(); pg.wait_for_timeout(1500)
    crawl(pg,"free")
    go(pg,"food"); print("free food:", pg.evaluate("document.querySelector('#view').innerText").replace("\n"," | ")[:400])
    go(pg,"coach"); print("free coach locks:", pg.locator("#view .lockc").count())
    go(pg,"abo"); pg.locator("[data-a=aboBuy][data-k=pro]").click(); pg.wait_for_timeout(300); print("pay pro:", pg.locator("#sheet").inner_text().replace("\n"," | ")[:200])
    print("errors", errs)
