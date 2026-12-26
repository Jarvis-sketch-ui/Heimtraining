from pfad import sync_playwright
import json,io
from PIL import Image
with sync_playwright() as p:
    b=p.chromium.launch(args=["--use-angle=swiftshader","--enable-unsafe-swiftshader"])
    c=b.new_context(viewport={"width":390,"height":844},device_scale_factor=2,has_touch=True,is_mobile=True); pg=c.new_page(); errs=[]
    pg.on("pageerror",lambda e:errs.append(str(e)))
    pg.goto("http://localhost:8767/prev.html"); pg.evaluate("localStorage.clear();localStorage.setItem('ht-onb','1');localStorage.setItem('heimtraining-seen','999')"); pg.reload(); pg.wait_for_timeout(3500)
    pg.evaluate("(()=>{const s=JSON.parse(localStorage.getItem('heimtraining-v1'));s.cfg.set.theme='dark';localStorage.setItem('heimtraining-v1',JSON.stringify(s))})()"); pg.reload(); pg.wait_for_timeout(5000)
    cdp=c.new_cdp_session(pg)
    def T(t,x=None,y=None): cdp.send("Input.dispatchTouchEvent",{"type":"touch"+t,"touchPoints":[] if x is None else [{"x":x,"y":y}]})
    def drag(x0,y0,x1,y1,n=8,hold=0,shot=None,after=700):
        T("Start",x0,y0); pg.wait_for_timeout(hold or 20)
        for i in range(1,n+1): T("Move",x0+(x1-x0)*i/n,y0+(y1-y0)*i/n); pg.wait_for_timeout(30)
        pg.wait_for_timeout(250)
        if shot: pg.screenshot(path=shot)
        T("End"); pg.wait_for_timeout(after)
    bx=lambda s: pg.evaluate("s=>{const r=document.querySelector(s).getBoundingClientRect();return [r.x,r.y,r.width,r.height].map(Math.round)}",s)
    sc=lambda: pg.evaluate("document.querySelector('#scr').scrollTop")
    zm=lambda: pg.evaluate("document.body.className+'|'+document.querySelector('#zoom').className")
    # card sideways / hold+down / scroll
    drag(200,230,320,235,shot="m0.png"); print("card sideways, zoom open?",zm(),"scroll",sc(), "style left:",pg.evaluate("document.querySelector('#view .card').getAttribute('style')"))
    drag(200,230,260,330,hold=300,shot="m1.png"); print("card hold+down scroll",sc(),zm())
    drag(200,600,200,300); print("scroll by finger",sc()); pg.evaluate("document.querySelector('#scr').scrollTop=0"); pg.wait_for_timeout(400)
    print("gear",bx('#gear')); drag(355,34,60,500,shot="m2.png"); print("gear moved",bx('#gear'),"menu open?",pg.evaluate("document.querySelector('#qm').classList.contains('offen')"),pg.evaluate("localStorage.getItem('ht-platz')"))
    r=bx('#gear'); pg.touchscreen.tap(r[0]+24,r[1]+24); pg.wait_for_timeout(1200); print("menu after tap",pg.evaluate("document.querySelector('#qm').classList.contains('offen')")); pg.screenshot(path="m3.png")
    q=pg.evaluate("[...document.querySelectorAll('#qm-gl label')].map(l=>{const r=l.getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]})"); drag(*q[1],*q[2]); print("glas:",pg.evaluate("localStorage.getItem('ht-glas')")); drag(*q[2],*q[1]); print("glas:",pg.evaluate("localStorage.getItem('ht-glas')"))
    pg.locator("#qm [data-glas-zu]").first.tap(); pg.wait_for_timeout(900)
    drag(60,795,350,740,shot="m4.png",after=2500); print("tab by drag:",pg.evaluate("document.querySelector('#view h1').textContent"),bx('#nav'))
    s=pg.evaluate("[...document.querySelector('#view div.seg').querySelectorAll('button')].map(l=>{const r=l.getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]})"); drag(*s[0],s[1][0]+30,s[1][1],shot="m5.png",after=1200)
    print("seg by drag:",pg.evaluate("document.querySelector('#view h1').textContent+' '+document.querySelector('#view div.seg [aria-pressed=true]').textContent+' lens left:'+document.querySelectorAll('.linse').length"))
    pg.touchscreen.tap(*s[0]); pg.wait_for_timeout(1200); print("seg by tap:",pg.evaluate("document.querySelector('#view div.seg [aria-pressed=true]').textContent"))
    pg.reload(); pg.wait_for_timeout(5500); print("gear after reload",bx('#gear')); pg.touchscreen.tap(200,230); pg.wait_for_timeout(1200); print("tap card opens:",zm()); pg.evaluate("document.querySelector('#zoom [data-a]')?.click()"); pg.wait_for_timeout(900)
    # sheet drag down
    pg.evaluate("document.querySelector('[data-a=pTog][data-k=mehr][aria-expanded=false]')?.click()"); pg.wait_for_timeout(500); pg.evaluate("document.querySelector('#view [data-a=logFree]')?.click()"); pg.wait_for_timeout(1200); r=bx('#sheet'); print("sheet",r); drag(195,r[1]+14,195,r[1]+220,after=900); print("sheet hidden:",pg.evaluate("document.querySelector('#sheetwrap').hidden"))
    pg.evaluate("document.querySelector('#view [data-a=logFree]')?.click()"); pg.wait_for_timeout(1200); print("reopened at",bx('#sheet'))
    print(errs)
