exec(open('t26.py').read().split("from pfad")[0])
import json, time
from pfad import sync_playwright
o=json.loads(build(15,28,5,20)); o["cfg"]["weight"]=[{"d":today.isoformat(),"kg":68}]
docs={'users/u1/docs/cfg':o["cfg"]}
for k,v in o["m"].items(): docs['users/u1/docs/m-'+k]=v
mon=(today-timedelta(days=today.weekday())).isoformat()
docs['promo/TEST50']={"pct":50,"on":True,"used":0,"max":10}
docs['promo/GESCHENK']={"months":2,"tier":"pro","on":True,"used":0}
docs['fcodes/ABC234']={"uid":"u2"}
docs['pub/u2']={"name":"Max","code":"ABC234","wk":mon,"pts":420,"sets":30,"days":3,"lwk":"","lpts":900,"lvl":7,"rank":"Silber I","streak":4,"u":1}
docs['config/app']={"price":{"plus":[2.99,24.99],"pro":[5.99,49.99]},"trial":7,"test":True,"banner":"Willkommen zum Test!","imp":{"name":"Max Mustermann","street":"Musterweg 1","city":"12345 Musterstadt","mail":"kontakt@example.de"}}
errs=[]
def V(pg): return pg.evaluate("document.querySelector('#view').innerText").replace("\n"," | ")
def go(pg,t): pg.evaluate(f"(()=>{{const b=document.createElement('button');b.dataset.a='tab';b.dataset.t='{t}';document.body.appendChild(b);b.click();b.remove();}})()"); pg.wait_for_timeout(400)
with sync_playwright() as p:
    b=p.chromium.launch(); ctx=b.new_context(viewport={"width":390,"height":844})
    ctx.route("**/www.gstatic.com/**", lambda r: r.abort())
    ctx.add_init_script(path="./fbmock.js")
    pg=ctx.new_page(); pg.on("pageerror",lambda e:errs.append(str(e)))
    pg.goto("http://localhost:8765/index.html")
    pg.evaluate("d=>{localStorage.clear();localStorage.setItem('__fbstore',JSON.stringify(d));localStorage.setItem('__fbuser',JSON.stringify({uid:'u1',email:'a@b.de'}));localStorage.setItem('heimtraining-seen','999');localStorage.setItem('ht-onb','1')}",docs)
    pg.reload(); pg.wait_for_timeout(1500)
    print("today:", V(pg)[:200])
    go(pg,'coach'); print("coach free:", V(pg)[V(pg).find('Heute | Körper'):][:300])
    go(pg,'abo'); print("abo:", V(pg)[:500])
    pg.fill("#promo-in","test50"); pg.locator("[data-a=promoCheck]").click(); pg.wait_for_timeout(500)
    print("promo:", V(pg)[V(pg).find('Plus'):][:120])
    pg.locator("[data-a=aboBuy][data-k=plus]").click(); pg.wait_for_timeout(300)
    print("pay:", pg.locator("#sheet").inner_text().replace("\n"," | ")[:600])
    pg.screenshot(path="v17_pay.png")
    pg.locator("[data-a=payDo]").click(); pg.wait_for_timeout(300); print("toast? needs boxes")
    for k in ["agb","wid","par"]:
        if pg.locator(f"[data-a=payTog][data-k={k}]").count(): pg.locator(f"[data-a=payTog][data-k={k}]").click()
    pg.locator("[data-a=payDo]").click(); pg.wait_for_timeout(800)
    print("sub:", pg.evaluate("JSON.stringify(window.__fbstore['subs/u1'])"))
    print("promo used:", pg.evaluate("JSON.stringify(window.__fbstore['promo/TEST50'])"))
    go(pg,'abo'); print("abo after:", V(pg)[:300])
    go(pg,'coach'); print("coach plus has Bereitschaft:", 'Bereitschaft' in V(pg) and 'Plus ansehen' not in V(pg))
    pg.locator("[data-a=ctab][data-k=fragen]").click(); pg.wait_for_timeout(300); print("fragen:", V(pg)[-200:])
    # friends
    go(pg,'friends'); pg.fill("#fr-name","Jan15"); pg.locator("[data-a=frStart]").click(); pg.wait_for_timeout(800)
    pg.fill("#fr-code","abc234"); pg.locator("[data-a=frAdd]").click(); pg.wait_for_timeout(800)
    go(pg,'friends'); pg.wait_for_timeout(400); print("friends:", V(pg)[:500])
    pg.screenshot(path="v17_friends_site.png",full_page=True)
    print("pub me:", pg.evaluate("JSON.stringify(Object.keys(window.__fbstore).filter(k=>k.startsWith('pub/')||k.startsWith('fcodes/')))"))
    # cancel
    go(pg,'abo'); pg.locator("[data-a=aboCancel]").first.click(); pg.wait_for_timeout(300); print("cancel sheet:", pg.locator("#sheet").inner_text().replace("\n"," | ")[:300])
    pg.locator("[data-a=aboCancelDo]").click(); pg.wait_for_timeout(500); print("renew:", pg.evaluate("window.__fbstore['subs/u1'].renew"))
    go(pg,'more'); pg.locator("[data-a=info][data-k=imp]").click(); pg.wait_for_timeout(300); print("imp:", pg.locator("#sheet").inner_text().replace("\n"," | ")[:300])
    # admin
    pg.evaluate("localStorage.setItem('__fbadmin','1')"); pg.reload(); pg.wait_for_timeout(1500)
    go(pg,'more'); print("admin more:", V(pg)[:200])
    print("errors", errs)
