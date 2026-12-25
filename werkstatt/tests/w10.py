from pfad import sync_playwright
from PIL import Image
U="http://localhost:8765/test/"
with sync_playwright() as p:
    b=p.chromium.launch(args=["--use-angle=swiftshader","--enable-unsafe-swiftshader"]); L=[]
    for m in ('dark','light'):
        ctx=b.new_context(viewport={"width":390,"height":844},device_scale_factor=2,color_scheme=m); ctx.route("**/www.gstatic.com/**", lambda r: r.abort()); ctx.add_init_script(path="./fbmock.js"); pg=ctx.new_page(); E=[]; pg.on("pageerror",lambda x:E.append(str(x)[:300]))
        pg.goto(U); pg.evaluate("localStorage.clear();localStorage.setItem('ht-onb','1');localStorage.setItem('heimtraining-seen','999');localStorage.setItem('__fbuser',JSON.stringify({uid:'u1',email:'a@b.de'}));localStorage.setItem('__fbadmin','1')"); pg.reload(); pg.wait_for_timeout(3500); k=lambda s: pg.evaluate("s=>document.querySelector(s).click()",s)
        k("#nav [data-t=coach]"); pg.wait_for_timeout(400); k("[data-a=ctab][data-k=koerper]"); pg.wait_for_timeout(300); k("[data-a=uhrAuf]"); pg.wait_for_timeout(400); k("[data-a=uhrOk]"); pg.wait_for_timeout(400); k("[data-a=uhrTok]"); pg.wait_for_timeout(900); k("[data-k=us2]"); pg.wait_for_timeout(300)
        y=pg.evaluate("(()=>{const e=[...document.querySelectorAll('#view h2')].find(x=>/Jeden Tag/.test(x.textContent));const s=document.querySelector('#scr');s.scrollTop+=e.getBoundingClientRect().top-70;return s.scrollHeight})()")
        for i in range(3): pg.wait_for_timeout(900); f=f'g_{m}_{i}.png'; pg.screenshot(path=f); L.append(f); pg.evaluate("document.querySelector('#scr').scrollTop+=690")
        print(m,y,E[:3],pg.evaluate("[...document.querySelectorAll('#view *')].filter(e=>e.scrollWidth>e.clientWidth+2&&getComputedStyle(e).overflowX==='visible'&&e.clientWidth>0&&!e.closest('svg')).length")); ctx.close()
    W=Image.new('RGB',(6*400,860),(60,20,24)); [W.paste(Image.open(f).convert('RGB').resize((390,844)),(i*400,0)) for i,f in enumerate(L)]; W.save('g.jpg',quality=88); b.close()
