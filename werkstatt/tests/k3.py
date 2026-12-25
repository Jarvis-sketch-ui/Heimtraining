import sys; sys.path.insert(0,'.')
from pfad import sync_playwright
import datetime
from PIL import Image
with sync_playwright() as p:
    def neu(x,w,h):
        b=p.chromium.launch(args=['--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream',f'--use-file-for-fake-video-capture=../foto-ki/daten/cam/{x}.mjpeg'])
        c=b.new_context(viewport={"width":w,"height":h},device_scale_factor=2,permissions=['camera']); c.route("**/www.gstatic.com/**",lambda r:r.abort()); c.add_init_script(path="./fbmock.js"); pg=c.new_page(); E=[]; pg.on("pageerror",lambda e:E.append(str(e)))
        pg.goto("http://localhost:8765/test/index.html"); pg.evaluate("()=>{localStorage.clear();localStorage.setItem('__fbstore','{}');localStorage.setItem('__fbuser',JSON.stringify({uid:'u1',email:'a@b.de',age:9}));localStorage.setItem('__fbadmin','1');localStorage.setItem('ht-onb','1');localStorage.setItem('heimtraining-seen','999')}"); pg.reload(); pg.wait_for_timeout(2500); return b,pg,E
    klick=lambda pg,s: pg.evaluate("s=>{let b=document.querySelector(s);b.click()}",s)
    frei="()=>{const b=document.createElement('button');b.dataset.a='logFree';document.body.append(b);b.click();b.remove()}"
    for x in (908,909):
        b,pg,E=neu(x,390,844); pg.evaluate(frei); pg.wait_for_timeout(400); klick(pg,'#sheet [data-a=kamLog]')
        for i in range(120):
            pg.wait_for_timeout(400)
            if pg.evaluate("+document.querySelector('#kam .kzahl b').textContent")>=3: break
        print(x,pg.evaluate("[document.querySelector('#kam').style.cssText,document.querySelector('#kam .kzahl b').textContent]"),i,E); pg.screenshot(path=f'd{x}.png'); b.close()
W=Image.new('RGB',(800,844)); W.paste(Image.open('d908.png').convert('RGB').resize((390,844)),(0,0)); W.paste(Image.open('d909.png').convert('RGB').resize((390,844)),(400,0)); W.save('dreh.jpg')
