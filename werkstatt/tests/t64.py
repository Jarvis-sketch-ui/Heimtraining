import json
from pfad import sync_playwright
rich={"u":1000,"plan":{"0":[{"id":"a","x":"pu","sets":3,"target":20}],"1":[],"2":[],"3":[],"4":[],"5":[],"6":[]},"prof":{"age":25,"h":176,"sex":"m"},"weight":[{"d":"2026-12-01","kg":68}],"chk":{"2026-12-20":{"e":3,"h":8}},"ex":[{"id":"pu","name":"Liegestütze","type":"reps","goal":0}]}
month={"u":5,"e":[{"id":"e1","d":"2026-12-21","x":"pu","v":20,"t":0}],"del":[]}
with sync_playwright() as p:
    b=p.chromium.launch(); ctx=b.new_context(viewport={"width":390,"height":844})
    ctx.route("**/fb/firebase-*", lambda r: r.abort()); ctx.add_init_script(path="./fbmock.js"); ctx.add_init_script(path="./auf.js")
    pg=ctx.new_page(); errs=[]; pg.on("pageerror",lambda e:errs.append(str(e)))
    pg.goto("http://localhost:8765/index.html")
    pg.evaluate("st=>{localStorage.clear();localStorage.setItem('__fbstore',JSON.stringify(st));localStorage.setItem('__fbuser',JSON.stringify({uid:'u1',email:'a@b.de'}));localStorage.setItem('ht-onb','1');localStorage.setItem('heimtraining-seen','99')}",{'users/u1/docs/cfg':rich,'users/u1/docs/m-2026-12':month})
    pg.reload(); pg.wait_for_timeout(4000)
    [pg.locator("#sheet [data-a=close]").first.click() for _ in range(1) if pg.locator("#sheet [data-a=close]").count()]; pg.wait_for_timeout(600)
    pg.evaluate("(()=>{const b=document.createElement('button');b.dataset.a='tab';b.dataset.t='more';document.body.appendChild(b);b.click();b.remove();})()"); pg.wait_for_timeout(500); pg.evaluate("__auf()"); pg.wait_for_timeout(300); pg.locator("[data-a=wipeAsk]").click(); pg.wait_for_timeout(300); pg.locator("#sheet [data-a=wipeDo]").click(); pg.wait_for_timeout(3000)
    pg.reload(); pg.wait_for_timeout(4000)
    st=json.loads(pg.evaluate("localStorage.getItem('__fbstore')")); c=st['users/u1/docs/cfg']; m=st['users/u1/docs/m-2026-12']
    print("after wipe remote: plan", len(c['plan']['0']), "h", c.get('prof',{}).get('h'), "entries", len(m['e']), "| local sets today:", pg.evaluate("document.querySelector('#view').innerText.slice(0,80)").replace('\n',' '))
    print(errs)
