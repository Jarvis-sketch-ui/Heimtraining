from pfad import sync_playwright
from PIL import Image
with sync_playwright() as p:
    b=p.chromium.launch(args=["--use-angle=swiftshader","--enable-unsafe-swiftshader"]); L=[]; E=[]
    for m in ('dark','light'):
        pg=b.new_page(viewport={"width":390,"height":844},device_scale_factor=2,color_scheme=m); pg.on("pageerror",lambda x:E.append(str(x)))
        pg.goto("http://localhost:8767/int.html"); pg.evaluate("localStorage.clear();localStorage.setItem('ht-onb','1');localStorage.setItem('heimtraining-seen','999')"); pg.reload(); pg.wait_for_timeout(2500); pg.evaluate("__t.demoFill()"); pg.wait_for_timeout(2500)
        pg.evaluate("document.querySelector('[data-a=woStart]').click()"); pg.wait_for_timeout(1500)
        for _ in range(3):
            if 'resting' in pg.evaluate("document.querySelector('#wo').className"): break
            pg.evaluate("(document.querySelector('#wo .btn.primary')||document.querySelector('#wo .wo-bot button')).click()"); pg.wait_for_timeout(1500); print(pg.evaluate("document.querySelector('#wo').className+' | '+document.querySelector('#wo').innerText.slice(0,120)").replace('\n',' '))
        f=f'ab_{m}0.png'; pg.screenshot(path=f); L.append(f); pg.evaluate("__t.showUnlock(0,0,1)"); pg.wait_for_timeout(3000); f=f'ab_{m}1.png'; pg.screenshot(path=f); L.append(f)
        pg.locator('#unlock button').click(); pg.wait_for_timeout(700); print(m,pg.evaluate("[document.querySelector('#unlock').className,document.querySelector('#wo').className]"))
    print(E)
W=Image.new('RGB',(1600,860)); [W.paste(Image.open(f).convert('RGB').resize((390,844)),(i*400,0)) for i,f in enumerate(L)]; W.save('ab.jpg')
