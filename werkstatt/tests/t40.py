import json
from pfad import sync_playwright
TABS=["today","plan","food","coach","stats","recs","friends","supp","more","abo"]
def go(pg,t): pg.evaluate(f"(()=>{{const b=document.createElement('button');b.dataset.a='tab';b.dataset.t='{t}';document.body.appendChild(b);b.click();b.remove();}})()"); pg.wait_for_timeout(350)
OVF="""(()=>{const W=innerWidth,out=[];document.querySelectorAll('#view *').forEach(e=>{const r=e.getBoundingClientRect();if(r.width&&(r.right>W+1||r.left<-1)&&getComputedStyle(e).position!=='fixed'){out.push((e.className&&e.className.baseVal===undefined?e.className:e.tagName)+':'+Math.round(r.left)+'-'+Math.round(r.right)+' '+(e.textContent||'').trim().slice(0,30))}});return out.slice(0,6)})()"""
TRUNC="""(()=>{const o=[];document.querySelectorAll('#view .eyebrow, #view h1, #view h2, #view h3, #view b, #view .label').forEach(e=>{if(e.scrollWidth>e.clientWidth+2 && getComputedStyle(e).overflow!=='visible')o.push(e.tagName+' '+e.textContent.trim().slice(0,40))});return o.slice(0,8)})()"""
def crawl(pg,label):
    for t in TABS:
        go(pg,t)
        if t=="coach":
            for k in ["heute","koerper","training","fragen"]:
                pg.locator(f"[data-a=ctab][data-k={k}]").click(); pg.wait_for_timeout(250)
                o=pg.evaluate(OVF); tr=pg.evaluate(TRUNC)
                if o or tr: print(label,t,k,"OVF",o,"TR",tr)
            continue
        o=pg.evaluate(OVF); tr=pg.evaluate(TRUNC)
        if o or tr: print(label,t,"OVF",o,"TR",tr)
    # sheets
    go(pg,"food")
    for a in ["fAdd","nutGoal"]:
        pg.locator(f"#view [data-a={a}]").first.click(); pg.wait_for_timeout(300)
        if a=="fAdd":
            for b in ["photoOpen","fOwn"]:
                pg.locator(f"#sheet [data-a={b}]").click(); pg.wait_for_timeout(300); pg.locator("#sheet [data-a=close]").click(); pg.wait_for_timeout(300)
                pg.locator(f"#view [data-a=fAdd]").first.click(); pg.wait_for_timeout(300)
        pg.locator("#sheet [data-a=close]").click(); pg.wait_for_timeout(300)
    go(pg,"more")
    for k in ["priv","imp","agb","wid","med","lic"]:
        pg.locator(f"#view [data-a=info][data-k={k}]").click(); pg.wait_for_timeout(250); pg.locator("#sheet [data-a=close]").click(); pg.wait_for_timeout(250)
