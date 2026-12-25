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
    b,pg,E=neu(907,390,844); pg.evaluate(frei); pg.wait_for_timeout(400); klick(pg,'#sheet [data-a=shEx][data-x=su]'); pg.wait_for_timeout(200); klick(pg,'#sheet [data-a=kamLog]')
    for i in range(100):
        pg.wait_for_timeout(400)
        if pg.evaluate("+document.querySelector('#kam .kzahl b').textContent")>=2: break
    print('gedreht:',pg.evaluate("[document.querySelector('#kam').style.cssText,document.querySelector('#kam .kzahl b').textContent]"),i,E); pg.screenshot(path='l0.png'); b.close()
    b,pg,E=neu(87,844,390); pg.evaluate(frei); pg.wait_for_timeout(400); klick(pg,'#sheet [data-a=kamLog]')
    for i in range(100):
        pg.wait_for_timeout(400)
        if pg.evaluate("+document.querySelector('#kam .kzahl b').textContent")>=2: break
    pg.screenshot(path='l1.png'); klick(pg,'#kam [data-a=kamFertig]'); pg.wait_for_timeout(500); pg.screenshot(path='l2.png'); klick(pg,'#kam [data-a=kamZu]'); pg.wait_for_timeout(400); print('quer',i,E,pg.locator('#kam').count(),pg.locator('#sh-v').count()); b.close()
    # Trainingsmodus
    b,pg,E=neu(75,390,844); wd=(datetime.date.today().weekday()+1)%7
    key=pg.evaluate("Object.keys(localStorage).filter(k=>{try{return JSON.parse(localStorage[k]).cfg}catch(e){return 0}})"); print(key)
    pg.evaluate(f"()=>{{for(const k of {key}){{const s=JSON.parse(localStorage[k]);for(let d=0;d<7;d++)s.cfg.plan[d]=[{{id:'z'+d,x:'pu',sets:2,target:4}},{{id:'q'+d,x:'pl',sets:1,target:30}}];s.cfg.u=Date.now()+9e5;localStorage[k]=JSON.stringify(s)}}}}"); pg.reload(); pg.wait_for_timeout(2500)
    print('Start da:',pg.locator('[data-a=woStart]').count()); klick(pg,'[data-a=woStart]'); pg.wait_for_timeout(900); pg.screenshot(path='l3.png'); klick(pg,'#wo [data-a=kamWo]')
    for i in range(150):
        pg.wait_for_timeout(300)
        if pg.evaluate("+document.querySelector('#kam .kzahl b').textContent")>=5: break
    pg.screenshot(path='l4.png'); klick(pg,'#kam [data-a=kamFertig]'); pg.wait_for_timeout(400); klick(pg,'#kam [data-a=kamNimm]'); pg.wait_for_timeout(500); print('Training Wert:',pg.locator('#wo-v').inner_text(),E); b.close()
W=Image.new('RGB',(3*400+2*600,844),(70,20,24)); x=0
for f,s in [('l0',(390,844)),('l3',(390,844)),('l4',(390,844))]: W.paste(Image.open(f+'.png').convert('RGB').resize(s),(x,0)); x+=400
W.paste(Image.open('l1.png').convert('RGB').resize((844,390)),(1210,10)); W.paste(Image.open('l2.png').convert('RGB').resize((844,390)),(1210,430)); W.save('kam2.jpg',quality=90)
