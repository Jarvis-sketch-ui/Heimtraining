import sys
from pfad import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(args=["--use-angle=swiftshader","--enable-unsafe-swiftshader"])
    for f in sys.argv[1:]:
        pg=b.new_page(viewport={"width":390,"height":844},device_scale_factor=2); pg.goto("http://localhost:8767/"+f); pg.evaluate("localStorage.clear();localStorage.setItem('ht-onb','1');localStorage.setItem('heimtraining-seen','999')"); pg.reload(); pg.wait_for_timeout(9000)
        print(f,pg.evaluate("""async()=>{const s=document.querySelector('#scr'),r=[];const f=()=>new Promise(k=>requestAnimationFrame(k));let t=performance.now();for(let i=0;i<40;i++){s.scrollTop+=25;await f();const n=performance.now();r.push(n-t);t=n}r.sort((a,b)=>a-b);let u=0,t0=performance.now();while(performance.now()-t0<4000){await f();u++}return {scrollMedian:Math.round(r[20]),scrollMax:Math.round(r[39]),ruheFps:Math.round(u/4)}}""")); pg.close()
