from pfad import sync_playwright
from PIL import Image
import io
JS="""()=>{const o=[];const w=document.createTreeWalker(document.querySelector('#view'),4);const cv=document.createElement('canvas').getContext('2d',{willReadFrequently:true});while(w.nextNode()){const n=w.currentNode;if(!n.data.trim())continue;const e=n.parentElement,s=getComputedStyle(e);if(s.visibility==='hidden'||e.closest('defs')||!e.checkVisibility({opacityProperty:true}))continue;const g=document.createRange();g.selectNodeContents(n);const r=g.getBoundingClientRect();if(!r.width||r.top<70||r.bottom>740||r.left<0||r.right>390)continue;let a=1;for(let q=e;q;q=q.parentElement)a*=+getComputedStyle(q).opacity;cv.clearRect(0,0,1,1);cv.fillStyle=(e.closest('svg')&&e.namespaceURI.includes('svg'))?s.fill:s.color;cv.fillRect(0,0,1,1);const d=cv.getImageData(0,0,1,1).data;o.push({t:n.data.trim().slice(0,26),r:[r.x,r.y,r.right,r.bottom],c:[d[0],d[1],d[2]],a:a*d[3]/255,f:parseFloat(s.fontSize),b:+s.fontWeight,k:e.className.baseVal??e.className})}return o}"""
L=lambda c:sum(k*((v/255/12.92) if v/255<=.03928 else ((v/255+.055)/1.055)**2.4) for k,v in zip((.2126,.7152,.0722),c))
with sync_playwright() as p:
    b=p.chromium.launch(args=["--use-angle=swiftshader","--enable-unsafe-swiftshader"])
    for mode in ["dark","light"]:
        pg=b.new_page(viewport={"width":390,"height":844}); pg.goto("http://localhost:8767/prev.html"); pg.evaluate("localStorage.clear();localStorage.setItem('ht-onb','1');localStorage.setItem('heimtraining-seen','999')"); pg.reload(); pg.wait_for_timeout(3000)
        pg.evaluate(f"(()=>{{const s=JSON.parse(localStorage.getItem('heimtraining-v1'));s.cfg.set.theme='{mode}';localStorage.setItem('heimtraining-v1',JSON.stringify(s))}})()"); pg.reload(); pg.wait_for_timeout(4000)
        print("Start",pg.evaluate("document.querySelector(\"#start\")?.outerHTML.slice(0,80)")); pg.wait_for_function("()=>{const e=document.querySelector('#start');return !e||e.hidden||getComputedStyle(e).display==='none'||getComputedStyle(e).visibility==='hidden'}",timeout=30000); n=0; bad={}
        for tab in ('heute','koerper','analyse','fragen','uhr'):
            pg.evaluate("t=>{const c=s=>{const e=document.querySelector(s);e&&e.click()};c('#nav [data-t=coach]');if(t==='uhr'){c('[data-a=ctab][data-k=koerper]');c('[data-a=uhrAuf]');c('[data-k=uein]')}else{c('[data-a=ctab][data-k='+t+']');for(const k of ['rgmus','rgherz','hwr','vhv','wirM','coq','stg'])c('[data-k='+k+']');if(t==='fragen')c('[data-a=coFrage]');const u=document.querySelector('.stg [data-a=pTog]:not([data-k=stg])');u&&u.click()}}",tab); pg.wait_for_timeout(2600)
            for y in range(0,3000,600):
                pg.evaluate(f"document.querySelector('#scr').scrollTop={y}"); pg.wait_for_timeout(250)
                if pg.evaluate("document.querySelector('#scr').scrollTop")<y-590: break
                T=pg.evaluate(JS); pg.add_style_tag(content="#view *{color:transparent!important}#view svg text,#view svg tspan{fill:transparent!important}").evaluate("e=>e.id='weg'"); pg.wait_for_timeout(60)
                im=Image.open(io.BytesIO(pg.screenshot(animations="allow"))).convert("RGB"); pg.evaluate("document.querySelectorAll('#weg').forEach(e=>e.remove())")
                for t in T:
                    x=[int(v) for v in t["r"]]; reg=im.crop((x[0],x[1],max(x[2],x[0]+1),max(x[3],x[1]+1))).resize((1,1),Image.BOX).getpixel((0,0))
                    fg=[t["c"][i]*t["a"]+reg[i]*(1-t["a"]) for i in range(3)]; l=sorted([L(fg),L(reg)]); k=(l[1]+.05)/(l[0]+.05); n+=1
                    need=3 if t["f"]>=24 or (t["f"]>=18.6 and t["b"]>=700) else 4.5
                    if k<need: bad.setdefault((tab,t["k"] if isinstance(t["k"],str) else "",str(t["c"])),(round(k,1),t["t"],t["f"]))
        print(mode,n,"Texte, unter Soll:",len(bad)); 
        for k,v in sorted(bad.items(),key=lambda q:q[1][0]): print("  ",k,v)
        pg.close()
