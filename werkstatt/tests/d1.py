from pfad import sync_playwright
from PIL import Image
with sync_playwright() as p:
    b=p.chromium.launch(args=["--use-angle=swiftshader","--enable-unsafe-swiftshader"]); L=[]
    for m in ('dark','light'):
        pg=b.new_page(viewport={"width":390,"height":844},device_scale_factor=2); E=[]; pg.on("pageerror",lambda x:E.append(str(x)[:200])); pg.on("console",lambda q:E.append(q.text[:200]) if q.type=='error' or 'Glas' in q.text else None)
        pg.goto("http://localhost:8767/prev.html"); pg.evaluate("localStorage.clear();localStorage.setItem('ht-onb','1');localStorage.setItem('heimtraining-seen','999')"); pg.reload(); pg.wait_for_timeout(4500); pg.evaluate(f"(()=>{{const s=JSON.parse(localStorage.getItem('heimtraining-v1'));s.cfg.set.theme='{m}';localStorage.setItem('heimtraining-v1',JSON.stringify(s))}})()"); pg.reload(); pg.wait_for_timeout(3500)
        def shot(n): pg.wait_for_timeout(1800); f=f'd_{m}_{n}.png'; pg.screenshot(path=f); L.append(f)
        k=lambda s: pg.evaluate("s=>document.querySelector(s).click()",s)
        pg.evaluate("(()=>{const b=document.createElement('button');b.dataset.a='tab';b.dataset.t='more';document.body.appendChild(b);b.click();b.remove()})()"); pg.wait_for_timeout(1200); pg.evaluate("document.querySelector('.dimr').scrollIntoView({block:'center'})"); shot('reg')
        bx=pg.locator('#dim').bounding_box(); pg.mouse.move(bx['x']+21,bx['y']+18); pg.mouse.down(); pg.mouse.move(bx['x']+bx['width']*.62,bx['y']+18,steps=6); pg.mouse.up(); shot('reg2'); print(pg.evaluate("[document.querySelector('#dimv').textContent,JSON.parse(localStorage.getItem('heimtraining-v1')).cfg.set.dim]"))
        k("#nav [data-t=plan]"); pg.wait_for_timeout(700); k(".pseg [data-t=cal]"); shot('cal'); pg.evaluate("document.querySelector('#scr').scrollTo(0,640)"); shot('cal2'); k("[data-a=calSk][data-s=zug]"); pg.wait_for_timeout(700); k(".cstufen [data-k=klimm]"); shot('ex')
        k("#sheetwrap"); pg.wait_for_timeout(600); k("[data-a=calStart]"); pg.wait_for_timeout(2500); shot('wahl'); k("#nav [data-t=today]"); shot('heute'); print(E[:4])
W=Image.new('RGB',(7*400,1720),(60,20,24)); [W.paste(Image.open(f).convert('RGB').resize((390,844)),((i%7)*400,(i//7)*860)) for i,f in enumerate(L)]; W.save('d.jpg',quality=90)
