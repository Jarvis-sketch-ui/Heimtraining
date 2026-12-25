from pfad import sync_playwright
import glob
from PIL import Image
I=lambda k,n=0: sorted(glob.glob(f'../foto-ki/daten/img/{k}__*.jpg'))[n]
# Teller mit Beilage: Steak links, Pommes rechts
a=Image.open(I('steak')).convert('RGB').resize((500,500)); b_=Image.open(I('french_fries')).convert('RGB').resize((500,500)); m=Image.new('RGB',(1000,500)); m.paste(a,(0,0)); m.paste(b_,(500,0)); m.save('/tmp/mix.jpg')
Image.new('RGB',(800,600),(120,160,200)).save('/tmp/leer.jpg')
with sync_playwright() as p:
    b=p.chromium.launch(); ctx=b.new_context(viewport={"width":390,"height":844},device_scale_factor=2); ctx.route("**/www.gstatic.com/**", lambda r:r.abort()); ctx.add_init_script(path="./fbmock.js")
    pg=ctx.new_page(); errs=[]; pg.on("pageerror",lambda e:errs.append(str(e))); reqs=[]; pg.on("request",lambda r:reqs.append(r.url) if '/ki/' in r.url else None)
    pg.goto("http://localhost:8765/test/index.html"); pg.evaluate("()=>{localStorage.clear();localStorage.setItem('__fbstore','{}');localStorage.setItem('__fbuser',JSON.stringify({uid:'u1',email:'a@b.de',age:9}));localStorage.setItem('__fbadmin','1');localStorage.setItem('ht-onb','1');localStorage.setItem('heimtraining-seen','999')}"); pg.reload(); pg.wait_for_timeout(3000)
    pg.evaluate("document.querySelector('#auth')&&(document.querySelector('#auth').hidden=true)")
    pg.evaluate("()=>{const x=document.createElement('button');x.dataset.a='tab';x.dataset.t='food';document.body.append(x);x.click();x.remove()}"); pg.wait_for_timeout(800)
    pg.evaluate("document.querySelector('#view [data-a=fAdd]').click()"); pg.wait_for_timeout(700); pg.evaluate("document.querySelector('#sheet [data-a=photoOpen]').click()"); pg.wait_for_timeout(500); print(pg.locator('#sheet').inner_text()[:400].replace('\n',' | ')); pg.screenshot(path='f_0.png')
    def foto(f,name,warte=9000):
        with pg.expect_file_chooser() as fc: pg.evaluate("document.querySelector('#sheet [data-a=phPick]').click()")
        fc.value.set_files(f); pg.wait_for_timeout(250); s1=pg.locator('#ph-st').inner_text() if pg.locator('#ph-st').count() else '-'; pg.wait_for_selector('#sheet [data-a=phSuch], #sheet .warnbox',timeout=60000); pg.wait_for_timeout(warte); pg.screenshot(path=name+'.png')
        print(name,s1,'=>',pg.locator('#sheet').inner_text().replace('\n',' | ')[:520])
    foto(I('hamburger',1),'f_1'); foto('/tmp/mix.jpg','f_2'); foto(I('sushi'),'f_3'); foto('/tmp/leer.jpg','f_4',500); foto(I('pizza',2),'f_5')
    foto('/tmp/mix.jpg','f_6'); 
    if pg.locator('[data-a=phAdd]').count(): pg.locator('[data-a=phAdd]').first.click(); pg.wait_for_timeout(300); pg.screenshot(path='f_7.png')
    pg.locator('#sheet [data-a=phSave]').click(); pg.wait_for_timeout(700); print('gespeichert:',pg.evaluate("(()=>{for(const k in localStorage){try{const o=JSON.parse(localStorage[k]);if(o.cfg&&o.cfg.food)return Object.values(o.cfg.food).flat().map(x=>x.n+' '+x.g+' '+x.s)}catch(e){}}})()"))
    print('ki Anfragen',len(reqs),errs)
    q=b.new_page(viewport={"width":390,"height":844}); q.on("pageerror",lambda e:errs.append(str(e))); q.add_init_script("""window.claude={use:async n=>n==='sample'?Object.assign(async()=>({text:''}),{limits:async()=>({images:true}),json:async(p,o)=>{window.__o=[p.length,o.images[0].type,o.images[0].size];await new Promise(r=>setTimeout(r,500));if(window.__f)throw window.__f;return {items:[{n:'Schnitzel mit Pommes',g:420,ml:false,k:240,p:11,c:22,f:12},{n:'Apfelschorle',g:300,ml:true,k:24,p:0,c:6,f:0}],alt:[],note:'Die Dicke des Schnitzels ist unsicher.'}}}):null}""")
    q.goto("http://localhost:8767/art.html"); q.evaluate("localStorage.clear();localStorage.setItem('ht-onb','1');localStorage.setItem('heimtraining-seen','999')"); q.reload(); q.wait_for_timeout(2500); q.locator("#nav [data-t=food]").click(); q.wait_for_timeout(900); q.locator("[data-a=fAdd]").first.click(); q.wait_for_timeout(500); q.locator("[data-a=photoOpen]").click(); q.wait_for_timeout(400)
    with q.expect_file_chooser() as fc: q.locator("[data-a=phPick]").click()
    fc.value.set_files(I('steak')); q.wait_for_timeout(1500); print('Claude:',q.evaluate("window.__o"),q.locator('#sheet').inner_text().replace('\n',' | ')[:400]); q.screenshot(path='f_8.png')
    q.evaluate("window.__f={code:'not_granted'}")
    with q.expect_file_chooser() as fc: q.locator("[data-a=phPick]").click()
    fc.value.set_files(I('steak')); q.wait_for_timeout(1500); print('abgelehnt:',q.locator('#ph-st').inner_text()); print(errs)
L=['f_0','f_1','f_2','f_7','f_4','f_5','f_8']; import os
L=[x for x in L if os.path.exists(x+'.png')]; W=Image.new('RGB',(len(L)*330,720),(70,20,24))
for i,f in enumerate(L): W.paste(Image.open(f+'.png').convert('RGB').resize((322,697)),(i*330,0))
W.save('foto.jpg',quality=90)
