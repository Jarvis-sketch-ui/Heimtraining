from pfad import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(args=["--use-angle=swiftshader","--enable-unsafe-swiftshader"])
    c=b.new_context(viewport={"width":390,"height":844},device_scale_factor=2,has_touch=True,is_mobile=True); pg=c.new_page(); errs=[]; pg.on("pageerror",lambda e:errs.append(str(e)))
    pg.goto("http://localhost:8767/prev.html"); pg.evaluate("localStorage.clear();localStorage.setItem('ht-onb','1');localStorage.setItem('heimtraining-seen','999')"); pg.reload(); pg.wait_for_timeout(3500)
    pg.evaluate("(()=>{const s=JSON.parse(localStorage.getItem('heimtraining-v1'));s.cfg.set.theme='dark';localStorage.setItem('heimtraining-v1',JSON.stringify(s))})()"); pg.reload(); pg.wait_for_timeout(5000)
    cdp=c.new_cdp_session(pg); T=lambda t,x=None,y=None: cdp.send("Input.dispatchTouchEvent",{"type":"touch"+t,"touchPoints":[] if x is None else [{"x":x,"y":y}]})
    bx=lambda s: pg.evaluate("s=>{const r=document.querySelector(s).getBoundingClientRect();return [r.x,r.y,r.width,r.height].map(v=>+v.toFixed(1))}",s)
    for name,s,x,y,dx,dy in [("gear","#gear",352,34,-200,300),("card","#view .card",200,230,150,20),("nav","#nav",60,795,0,-200)]:
        a=bx(s); T("Start",x,y); pg.wait_for_timeout(40)
        for i in range(1,8): T("Move",x+dx*i/7,y+dy*i/7); pg.wait_for_timeout(30)
        pg.wait_for_timeout(300); m=bx(s); pg.screenshot(path=f"n_{name}.png"); T("End"); pg.wait_for_timeout(1100); print(name,a,"->",m,"->",bx(s),"menu",pg.evaluate("document.querySelector('#qm').classList.contains('offen')"))
    pg.evaluate("document.querySelector('#nav [data-t=coach]').click()"); pg.locator("#nav [data-t=coach]").tap(); pg.wait_for_timeout(3000)
    pg.evaluate("document.querySelector('#scr').scrollTop=150"); pg.wait_for_timeout(700)
    q=pg.evaluate("[...document.querySelectorAll('#view div.seg button')].slice(0,4).map(l=>{const r=l.getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]})"); print(q)
    pg.evaluate("()=>{window.F=[];let l=performance.now();const f=t=>{const e=document.querySelector('.linse');F.push([+(t-l).toFixed(0),e?Math.round(e.getBoundingClientRect().x+e.getBoundingClientRect().width/2):0]);l=t;window.FR=requestAnimationFrame(f)};requestAnimationFrame(f)}")
    T("Start",*q[0]); pg.wait_for_timeout(30); lag=[]
    for i in range(1,25): x=q[0][0]+(q[3][0]-q[0][0])*i/24; T("Move",x,q[0][1]); pg.wait_for_timeout(16); lag.append(round(x-pg.evaluate("window.F.at(-1)[1]")))
    pg.screenshot(path="n_seg.png"); T("End"); pg.wait_for_timeout(700); F=pg.evaluate("(cancelAnimationFrame(FR),F)"); print("lag px",lag); print("max frame ms",max(f[0] for f in F),"frames",len(F)); print("letzte Linse",[f[1] for f in F if f[1]][-14:])
    print("gewählt",pg.evaluate("document.querySelector('#view div.seg [aria-pressed=true]').textContent"),"scroll",pg.evaluate("document.querySelector('#scr').scrollTop"), "seg y",pg.evaluate("document.querySelector('#view div.seg').getBoundingClientRect().y"),q[0][1])
    pg.evaluate("(()=>{const b=document.createElement('button');b.dataset.a='tab';b.dataset.t='more';document.body.appendChild(b);b.click();b.remove();})()"); pg.wait_for_timeout(1500)
    pg.evaluate("document.querySelector('[data-a=accent][data-v=black]').click()"); pg.wait_for_timeout(2500); pg.evaluate("document.querySelector('.swatches').scrollIntoView({block:'center'})"); pg.wait_for_timeout(1200); pg.screenshot(path="b0.png")
    for i,t in enumerate(["today","plan","food","coach","stats"]): pg.locator(f"#nav [data-t={t}]").tap(); pg.wait_for_timeout(3000); pg.screenshot(path=f"b{i+1}.png")
    print("bg",pg.evaluate("[getComputedStyle(document.body).backgroundColor,document.documentElement.dataset.accent,document.documentElement.dataset.mode]"))
    pg.evaluate("A" if False else "0"); pg.locator("#gear button").tap(); pg.wait_for_timeout(1300); pg.screenshot(path="b6.png"); pg.evaluate("document.querySelector('#qm-th input[value=light]').click()"); pg.wait_for_timeout(1500); print("nach Hell:",pg.evaluate("[document.documentElement.dataset.accent,document.documentElement.dataset.mode]"))
    print(errs)
from PIL import Image
L=['n_gear','n_card','n_nav','n_seg','b0','b1','b2','b3','b4','b5','b6']
W=Image.new('RGB',(6*400,2*860),(70,20,24))
for i,f in enumerate(L): W.paste(Image.open(f+'.png').convert('RGB').resize((390,844)),((i%6)*400,(i//6)*860))
W.save('neu.jpg',quality=90)
