# v29: ganze Teller im Browser mit dem echten Modell
from pfad import sync_playwright
from PIL import Image
import time,sys
FS=lambda i:f'../foto-ki/daten/fs/{i:05d}.jpg'
with sync_playwright() as p:
    b=p.chromium.launch(); ctx=b.new_context(viewport={"width":390,"height":844},device_scale_factor=1); ctx.route("**/www.gstatic.com/**", lambda r:r.abort()); ctx.add_init_script(path="./fbmock.js")
    pg=ctx.new_page(); errs=[]; pg.on("pageerror",lambda e:errs.append(str(e))); pg.on("console",lambda m:errs.append(m.text[:200]) if m.type=='error' and 'gstatic' not in m.text and 'ERR_FAILED' not in m.text else None)
    pg.goto("http://localhost:8765/test/index.html"); pg.evaluate("()=>{localStorage.clear();localStorage.setItem('__fbstore','{}');localStorage.setItem('__fbuser',JSON.stringify({uid:'u1',email:'a@b.de',age:9}));localStorage.setItem('__fbadmin','1');localStorage.setItem('ht-onb','1');localStorage.setItem('heimtraining-seen','999')}"); pg.reload(); pg.wait_for_timeout(3000)
    pg.evaluate("document.querySelector('#nav [data-t=food]').click()"); pg.wait_for_timeout(700); pg.evaluate("document.querySelector('#view [data-a=fAdd]').click()"); pg.wait_for_timeout(600); pg.evaluate("document.querySelector('#sheet [data-a=photoOpen]').click()"); pg.wait_for_timeout(400)
    def foto(f,name):
        with pg.expect_file_chooser() as fc: pg.evaluate("document.querySelector('#sheet [data-a=phPick]').click()")
        t=time.time(); fc.value.set_files(f); pg.wait_for_selector('#ph-st',timeout=20000); pg.wait_for_selector('#sheet [data-a=phSuch], #sheet .warnbox',timeout=100000); t1=time.time()-t; pg.wait_for_function("!/kleinen Sachen/.test(document.querySelector('#sheet').innerText)",timeout=100000); t2=time.time()-t; pg.wait_for_timeout(300); pg.screenshot(path=name+'.png')
        print(name,f'{t1:.1f}s, {t2:.1f}s',pg.evaluate("[...document.querySelectorAll('#sheet .phit>.row>b, #sheet .phk b')].map(x=>x.innerText.trim()).join(', ')"),'| dazu?',pg.evaluate("[...document.querySelectorAll('#ph-auch button')].map(x=>x.innerText).join(' ')"),flush=True)
    for i in [int(x) for x in sys.argv[1].split(',')]: foto(FS(i) if i<1e5 else '/tmp/leer.jpg','t_%d'%i)
    print(errs[:5]); b.close()
