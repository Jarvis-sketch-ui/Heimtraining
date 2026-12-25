import json, time
from datetime import date, timedelta, datetime
today=date.today()
def build(best0,best1,sets_y,rep_y,sleep=8.0,goal=50,easy=False):
    es=[];n=0
    # 8 weeks, 3 sessions per week, best rises linearly, 3 sets at 80%
    for w in range(8,0,-1):
        for k,dd in enumerate((1,3,5)):
            d=today-timedelta(days=w*7-dd)
            if d>=today-timedelta(days=1): continue
            b=best0+(best1-best0)*((8-w)/8)
            for si in range(3):
                n+=1; v=int(round(b*(1.0 if si==0 else .8)))
                es.append({"id":f"e{n}","d":d.isoformat(),"x":"pu","v":v,"t":int(datetime.combine(d,datetime.min.time()).timestamp()*1000)+18*3600*1000,"p":"a0","f":2})
    y=today-timedelta(days=1)
    for si in range(sets_y):
        n+=1; es.append({"id":f"y{n}","d":y.isoformat(),"x":"pu","v":rep_y,"t":int(time.time()*1000)-20*3600*1000+si*60000,"p":"a0","f":2})
    months={}
    for e in es: months.setdefault(e["d"][:7],{"u":1,"e":[],"del":[]})["e"].append(e)
    chk={ (today-timedelta(days=i)).isoformat(): {"e":3,"s":3,"m":2,"h":sleep} for i in range(0,7)}
    plan={str(i):[{"id":"a0","x":"pu","sets":3,"target":12}] for i in range(7)}
    return json.dumps({"cfg":{"plan":plan,"chk":chk,"set":{"theme":"dark"},"prof":{"age":25,"h":176,"sex":"m"},"ex":[{"id":"pu","name":"Liegestütze","type":"reps","goal":goal},{"id":"su","name":"Sit-ups","type":"reps","goal":0},{"id":"pl","name":"Plank","type":"time","goal":0}],"u":1},"m":months})
from pfad import sync_playwright
errs=[]
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={"width":390,"height":844},device_scale_factor=2)
    pg.on("pageerror",lambda e:errs.append(str(e)))
    for name,seed in [("schwach",build(15,28,5,20)),("stark",build(100,130,5,20)),("schwach-wenigschlaf",build(15,28,5,20,sleep=5.5))]:
        pg.goto("http://localhost:8767/art.html")
        pg.evaluate("s=>{localStorage.setItem('heimtraining-v1',s);localStorage.setItem('heimtraining-seen','999')}",seed); pg.reload(); pg.wait_for_timeout(1200)
        pg.locator(".tabbar [data-t=coach]").click(); pg.wait_for_timeout(500)
        pg.locator("[data-a=pTog][data-k=rdy]").click(); pg.wait_for_timeout(300)
        r=pg.evaluate("(()=>{})()")
        print("==",name)
        print(" bereitschaft:",pg.locator("#view .rec").first.inner_text().replace("\n"," | ")[:420])
        pg.screenshot(path=f"v16_{name}.png")
        pg.locator("[data-a=ctab][data-k=koerper]").click(); pg.wait_for_timeout(400)
        pg.locator("[data-a=mMode][data-v=rec]").click(); pg.wait_for_timeout(300)
        pg.locator("[data-a=mus][data-m]").first.click() if pg.locator("[data-a=mus][data-m]").count() else None
        pg.evaluate("document.querySelector('[data-a=pTog][data-k=musAll]')&&document.querySelector('[data-a=pTog][data-k=musAll]').click()"); pg.wait_for_timeout(300)
        pg.locator("button[data-a=mus][data-m=brust]").first.click(); pg.wait_for_timeout(300)
        print(" brust:",pg.locator("#view .card p.muted").first.inner_text()[:420])
        pg.locator(".tabbar [data-t=stats]").click(); pg.wait_for_timeout(500)
        txt=pg.evaluate("[...document.querySelectorAll('#view p.muted')].map(e=>e.textContent).filter(t=>/Tempo|Prognose|Ziel/.test(t))")
        print(" prognose:",txt[:2])
        pg.locator(".tabbar [data-t=coach]").click(); pg.wait_for_timeout(400); pg.locator("[data-a=ctab][data-k=heute]").click(); pg.wait_for_timeout(300)
        print(" insights:",pg.evaluate("[...document.querySelectorAll('#view .ins')].map(e=>e.innerText.replace(/\\n/g,' | '))"))
    print("errors",errs)
