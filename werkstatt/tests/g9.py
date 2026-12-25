from pfad import sync_playwright
from PIL import Image
with sync_playwright() as p:
    b=p.chromium.launch(args=["--use-angle=swiftshader","--enable-unsafe-swiftshader"]); errs=[]
    def neu(init=None):
        pg=b.new_page(viewport={"width":390,"height":844},device_scale_factor=2); pg.on("pageerror",lambda e:errs.append(str(e)))
        if init: pg.add_init_script(init)
        pg.goto("http://localhost:8767/prev.html"); pg.evaluate("localStorage.clear();localStorage.setItem('ht-onb','1');localStorage.setItem('heimtraining-seen','999')"); pg.reload(); pg.wait_for_timeout(3500)
        pg.evaluate("(()=>{const s=JSON.parse(localStorage.getItem('heimtraining-v1'));s.cfg.set.theme='dark';localStorage.setItem('heimtraining-v1',JSON.stringify(s))})()"); pg.reload(); pg.wait_for_timeout(5000); return pg
    pg=neu(); pg.locator("#nav [data-t=stats]").click(); pg.wait_for_timeout(2500); H=pg.evaluate("document.querySelector('#page').offsetHeight"); print('Höhe',H); L=[]
    for i,y in enumerate([1500,3200,H-844,900]):
        pg.evaluate(f"document.querySelector('#scr').scrollTop={y}"); pg.wait_for_timeout(1200); pg.screenshot(path=f"s{i}.png"); L.append(f"s{i}.png"); print(y,pg.evaluate("[document.querySelector('#aurora').style.top,document.querySelector('#aurora').style.height,document.querySelector('#aurora').width,document.querySelector('#aurora').height]"))
    pg.evaluate("document.querySelector('#scr').scrollTop=0"); pg.evaluate("document.querySelector('#qm-gl input[value=Matt]').click()"); pg.wait_for_timeout(1500); pg.evaluate("document.querySelector('#aurora')"); pg.screenshot(path="s4.png"); L.append("s4.png")
    z=neu("const u=WebGL2RenderingContext.prototype.uniform4f;let n=0;WebGL2RenderingContext.prototype.uniform4f=function(...a){if(++n>30)throw new Error('kaputt');return u.apply(this,a)}"); z.screenshot(path="s5.png"); L.append("s5.png"); print('Notfall:',z.evaluate("document.documentElement.className")); z.locator("#nav [data-t=food]").click(); z.wait_for_timeout(1000); print(z.evaluate("document.querySelector('#view h1').getAttribute('aria-label')"),errs)
    W=Image.new('RGB',(len(L)*400,844)); [W.paste(Image.open(f).convert('RGB').resize((390,844)),(i*400,0)) for i,f in enumerate(L)]; W.save('scroll.jpg',quality=90)
