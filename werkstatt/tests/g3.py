from pfad import sync_playwright
import datetime
wd=datetime.date.today().weekday()
with sync_playwright() as p:
    b=p.chromium.launch(args=["--use-angle=swiftshader","--enable-unsafe-swiftshader"])
    pg=b.new_page(viewport={"width":375,"height":812},device_scale_factor=2); errs=[]
    pg.on("pageerror",lambda e:errs.append(str(e)))
    pg.goto("http://localhost:8767/prev.html"); pg.evaluate("localStorage.clear();localStorage.setItem('ht-onb','1');localStorage.setItem('heimtraining-seen','999')"); pg.reload(); pg.wait_for_timeout(3500)
    pg.evaluate(f"(()=>{{const s=JSON.parse(localStorage.getItem('heimtraining-v1'));s.cfg.set.theme='dark';s.cfg.set.rest=90;s.cfg.plan[{wd}]=[{{id:'zz',x:'pu',sets:3,target:12}}];localStorage.setItem('heimtraining-v1',JSON.stringify(s))}})()"); pg.reload(); pg.wait_for_timeout(5000)
    print([x for x in pg.evaluate("[...new Set([...document.querySelectorAll('#view [data-a]')].map(b=>b.dataset.a))]")])
    pg.evaluate("document.querySelector('[data-a=pTog][data-k=mehr][aria-expanded=false]')?.click()"); pg.wait_for_timeout(500); pg.locator("#view [data-a=logFree]").first.click(); pg.wait_for_timeout(700)
    sb=pg.evaluate("[...document.querySelectorAll('#sheet [data-a]')].map(b=>b.dataset.a)"); print(sb)
    if 'logSave' in sb: pg.locator("#sheet [data-a=logSave]").first.click()
    else: pg.locator("#sheet .btn.primary").first.click()
    pg.wait_for_timeout(3500); print("rest hidden:",pg.evaluate("document.querySelector('#rest').hidden"), pg.locator("#rest").inner_text().replace("\n"," "))
    pg.screenshot(path="r0.png")
    n=pg.evaluate("""async()=>{const o=Glas.neu;let c=0;const p=HTMLCanvasElement.prototype,g=p.getContext;const f=WebGL2RenderingContext.prototype.texImage2D;WebGL2RenderingContext.prototype.texImage2D=function(...a){if(a.length===6)c++;return f.apply(this,a)};await new Promise(r=>setTimeout(r,4000));WebGL2RenderingContext.prototype.texImage2D=f;return c}"""); print("uploads in 4s idle with timer:",n)
    pg.locator("#rest [data-a=restStop]").click(); pg.wait_for_timeout(700); print("after stop hidden:",pg.evaluate("document.querySelector('#rest').hidden"))
    a=pg.evaluate("[...document.querySelectorAll('#view [data-a]')].map(b=>b.dataset.a).filter(a=>/^rtStart|woStart/.test(a))"); print(a)
    if a: pg.evaluate(f"document.querySelector('#view [data-a={a[0]}]').click()"); pg.wait_for_timeout(1500); pg.screenshot(path="r1.png")
    print(errs)
    # login screen, light
    ctx=b.new_context(viewport={"width":390,"height":844},device_scale_factor=2); ctx.route("**/fb/firebase-*", lambda r: r.abort()); ctx.add_init_script(path="fbmock.js")
    q=ctx.new_page(); q.on("pageerror",lambda e:errs.append(str(e))); q.goto("http://localhost:8765/index.html"); q.evaluate("()=>{localStorage.clear();localStorage.setItem('__fbstore','{}');localStorage.setItem('ht-onb','1')}"); q.reload(); q.wait_for_timeout(2500); q.screenshot(path="r2.png")
    # fallback without WebGL
    z=b.new_page(viewport={"width":390,"height":844},device_scale_factor=2); z.add_init_script("const g=HTMLCanvasElement.prototype.getContext;HTMLCanvasElement.prototype.getContext=function(t,...a){return t==='webgl2'?null:g.call(this,t,...a)}"); z.on("pageerror",lambda e:errs.append(str(e)))
    z.goto("http://localhost:8767/prev.html"); z.evaluate("localStorage.clear();localStorage.setItem('ht-onb','1');localStorage.setItem('heimtraining-seen','999')"); z.reload(); z.wait_for_timeout(4000); z.locator("#nav [data-t=plan]").click(); z.wait_for_timeout(1500); z.locator("#gear button").click(); z.wait_for_timeout(900); z.screenshot(path="r3.png")
    z.locator("#qm [data-t=more]").click(); z.wait_for_timeout(1200); print("more:", z.evaluate("document.querySelector('#view h1').textContent"))
    print(errs)
