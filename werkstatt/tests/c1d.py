from pfad import sync_playwright
from PIL import Image
import sys
with sync_playwright() as p:
    b=p.chromium.launch(args=["--use-angle=swiftshader","--enable-unsafe-swiftshader"]); pg=b.new_page(viewport={"width":390,"height":844},device_scale_factor=2); E=[]; pg.on("pageerror",lambda x:E.append(str(x)[:300])); pg.on("console",lambda m:E.append(m.text[:300]) if m.type=='error' or 'Glas' in m.text else None)
    pg.goto("http://localhost:8767/prev.html"); pg.evaluate("localStorage.clear();localStorage.setItem('ht-onb','1');localStorage.setItem('heimtraining-seen','999')"); pg.reload(); pg.wait_for_timeout(4500); L=[]; pg.evaluate("(()=>{const s=JSON.parse(localStorage.getItem('heimtraining-v1'));s.cfg.set.theme='dark';localStorage.setItem('heimtraining-v1',JSON.stringify(s))})()"); pg.reload(); pg.wait_for_timeout(3000)
    def shot(n,h=844):
        pg.wait_for_timeout(1100); pg.screenshot(path=f'cd_{n}.png'); L.append(f'cd_{n}.png')
    k=lambda s: pg.evaluate("s=>{const b=document.querySelector(s);if(!b)throw new Error('fehlt '+s);b.click()}",s)
    shot('heute'); print(E); pg.evaluate("document.querySelector('#scr').scrollTo(0,1150)"); shot('heute2')
    k("#nav [data-t=plan]"); shot('plan'); k(".pseg [data-t=cal]"); shot('cal'); 
    for y,n in ((700,'cal2'),(1400,'cal3')): pg.evaluate(f"document.querySelector('#scr').scrollTo(0,{y})"); shot(n)
    k("[data-a=calSk][data-s=hs]"); shot('sk'); k(".cstufen [data-k=zeh]"); shot('ex'); pg.evaluate("document.querySelector('#sheet').scrollTo(0,900)"); shot('ex2'); pg.evaluate("document.querySelector('#sheetwrap').click()"); pg.wait_for_timeout(500)
    k("[data-a=calQ]"); shot('q'); pg.evaluate("document.querySelector('#sheetwrap').click()"); pg.wait_for_timeout(500)
    if pg.locator("[data-a=calUpAsk]").count(): k("[data-a=calUpAsk]"); shot('up'); pg.evaluate("document.querySelector('#sheetwrap').click()"); pg.wait_for_timeout(500)
    k("[data-a=calStart]"); pg.wait_for_timeout(2500); shot('s0'); k("[data-a=csGoal][data-s=mu]"); k("[data-a=csNext]"); shot('s1'); k("[data-a=csNext]"); shot('s2'); k("[data-a=csJa]"); shot('s3')
    for _ in range(3): k("[data-a=csNein]"); pg.wait_for_timeout(200)
    shot('s4'); k("[data-a=csNext]"); shot('neu')
    k("#nav [data-t=today]"); pg.wait_for_timeout(900); k("[data-a=woStart]"); shot('wo')
    print(E[:6]); n=7; W=Image.new('RGB',(n*400,((len(L)+n-1)//n)*860),(60,20,24)); [W.paste(Image.open(f).convert('RGB').resize((390,844)),((i%n)*400,(i//n)*860)) for i,f in enumerate(L)]; W.save('cald.jpg',quality=88); print(L)
