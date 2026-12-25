from pfad import sync_playwright
import time
with sync_playwright() as p:
    b=p.chromium.launch(args=["--use-angle=swiftshader","--enable-unsafe-swiftshader"]); pg=b.new_page(viewport={"width":390,"height":844},device_scale_factor=2); errs=[]
    pg.on("pageerror",lambda e:errs.append(str(e))); pg.on("console",lambda m:errs.append(m.text) if m.type in('error','warning') else None)
    pg.goto("http://localhost:8767/prev.html"); pg.evaluate("localStorage.clear();localStorage.setItem('ht-onb','1');localStorage.setItem('heimtraining-seen','999')"); pg.reload(); t=time.time()
    for i in range(20):
        pg.wait_for_timeout(500)
        if pg.evaluate("!!localStorage.getItem('heimtraining-v1')"): print('bereit nach',round(time.time()-t,1)); break
    print(pg.evaluate("""async()=>{const o=[];let l=performance.now();for(let i=0;i<40;i++){await new Promise(r=>requestAnimationFrame(r));const n=performance.now();o.push(Math.round(n-l));l=n}return o}"""))
    pg.wait_for_timeout(4000); print(pg.evaluate("""async()=>{const o=[];let l=performance.now();for(let i=0;i<30;i++){await new Promise(r=>requestAnimationFrame(r));const n=performance.now();o.push(Math.round(n-l));l=n}return o}""")); print(len(errs),set(e[:90] for e in errs))
