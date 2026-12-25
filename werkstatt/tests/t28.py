exec(open('t26.py').read().split("from pfad")[0])
import json,re
def mod(seed, st=None, n=None, k=None, runs=False):
    o=json.loads(seed); c=o["cfg"]["chk"]; t=today.isoformat()
    for d in c:
        if st: c[d]["st"]=st
        if n: c[d]["n"]=n
    if k: c[t]["k"]=1
    if runs: o["cfg"]["runs"]=[{"id":"r1","d":(today-timedelta(days=1)).isoformat(),"km":5,"s":1650}]
    o["cfg"]["weight"]=[{"d":(today-timedelta(days=50)).isoformat(),"kg":66},{"d":today.isoformat(),"kg":69}]
    return json.dumps(o)
from pfad import sync_playwright
errs=[]
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={"width":390,"height":844})
    pg.on("pageerror",lambda e:errs.append(str(e)))
    for name,seed in [("schwach",build(15,28,5,20)),("stark",build(100,130,5,20)),("stress+laufen",mod(build(15,28,5,20),st=5,n=2,runs=True)),("krank",mod(build(15,28,5,20),k=True))]:
        pg.goto("http://localhost:8767/art.html")
        pg.evaluate("s=>{localStorage.setItem('heimtraining-v1',s);localStorage.setItem('heimtraining-seen','999')}",seed); pg.reload(); pg.wait_for_timeout(1000)
        print("==",name)
        pg.locator(".tabbar [data-t=coach]").click(); pg.wait_for_timeout(400)
        [pg.evaluate("k=>{const e=document.querySelector('[data-k=rg'+k+']');e&&e.click()}",k) for k in ('mus','schlaf','gef','herz','ess')]; pg.wait_for_timeout(300)
        print(" R:",pg.locator("#view .rec").first.inner_text().replace("\n"," | ")[:1500])
        print(" I:",[x[:90] for x in pg.evaluate("[...document.querySelectorAll('#view .hw')].map(e=>e.innerText.replace(/\\n/g,' | '))")])
        if name=="stress+laufen": pg.screenshot(path="v16b_ready.png",full_page=True)
        pg.locator("[data-a=ctab][data-k=koerper]").click(); pg.wait_for_timeout(300)
        pg.locator("[data-a=mMode][data-v=rec]").click(); pg.wait_for_timeout(300)
        for mm in ["brust","vorn"]:
            pg.locator(f"[data-m={mm}]").first.click(); pg.wait_for_timeout(200)
            for m in re.findall(r"[^\n]*% erholt[^\n]*",pg.evaluate("document.querySelector('#view').innerText"))[:1]: print(" M:",m)
        pg.locator(".tabbar [data-t=stats]").click(); pg.wait_for_timeout(400)
        for m in re.findall(r"[^\n]*(?:Jetzt etwa|Prognose ab|Maxtest)[^\n]*",pg.evaluate("document.querySelector('#view').innerText")): print(" F:",m)
        pg.locator(".tabbar [data-t=today]").click() if pg.locator(".tabbar [data-t=today]").count() else None
    pg.wait_for_timeout(300); pg.screenshot(path="v16b_check.png",full_page=True)
    print("errors",errs)
