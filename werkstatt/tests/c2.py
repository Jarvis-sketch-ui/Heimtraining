from pfad import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(args=["--use-angle=swiftshader","--enable-unsafe-swiftshader"]); pg=b.new_page(viewport={"width":390,"height":844},device_scale_factor=2)
    pg.goto("http://localhost:8767/prev.html"); pg.evaluate("localStorage.clear();localStorage.setItem('ht-onb','1');localStorage.setItem('heimtraining-seen','999')"); pg.reload(); pg.wait_for_timeout(4500)
    k=lambda s: pg.evaluate("s=>document.querySelector(s).click()",s)
    k("#nav [data-t=plan]"); pg.wait_for_timeout(900); k(".pseg [data-t=cal]"); pg.wait_for_timeout(900); k("[data-a=calStart]"); pg.wait_for_timeout(1500)
    print(pg.evaluate("(()=>{const e=document.querySelector('.cskill'),c=getComputedStyle(e),b=getComputedStyle(e,'::before');return [e.className,c.boxShadow,c.background.slice(0,120),c.position,b.content,b.display,b.position,document.querySelector('.cgrid').className, [...document.querySelectorAll('#view .glass')].length, document.documentElement.className, document.querySelector('#aurora').style.cssText, document.querySelector('#page').offsetHeight]})()")); pg.screenshot(path='c2.png'); pg.wait_for_timeout(1500); pg.evaluate("document.querySelector('#scr').scrollTo(0,300)"); pg.wait_for_timeout(1500); pg.screenshot(path='c3.png')
