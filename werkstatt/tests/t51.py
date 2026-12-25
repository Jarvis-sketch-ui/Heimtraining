import json
from pfad import sync_playwright
errs=[]
docs={'config/app':{"trial":7,"test":True},'fcodes/ABC234':{"uid":"u1"},'pub/u1':{"name":"Max","code":"ABC234","wk":"2026-12-21","pts":100}}
with sync_playwright() as p:
    b=p.chromium.launch(); ctx=b.new_context(viewport={"width":390,"height":844})
    ctx.route("**/www.gstatic.com/**", lambda r: r.abort()); ctx.add_init_script(path="./fbmock.js")
    pg=ctx.new_page(); pg.on("pageerror",lambda e:errs.append(str(e)))
    pg.goto("http://localhost:8765/index.html")
    pg.evaluate("d=>{localStorage.clear();localStorage.setItem('__fbstore',JSON.stringify(d));localStorage.setItem('__fbuser',JSON.stringify({uid:'u9',email:'neu@b.de',age:0}));localStorage.setItem('ht-onb','1');localStorage.setItem('heimtraining-seen','999')}",docs)
    pg.goto("http://localhost:8765/index.html?r=abc234"); pg.wait_for_timeout(7000)
    st=json.loads(pg.evaluate("JSON.stringify(window.__fbstore)"))
    print("new user sub:", st.get('subs/u9',{}).get('tier'), "reward for u1:", 'rewards/u1/items/u9' in st, "url:", pg.url)
    print("fr:", pg.evaluate("JSON.parse(localStorage.getItem('heimtraining-v1:u9')||'{}').cfg?.fr"))
    # referrer logs in
    pg.evaluate("()=>{localStorage.setItem('__fbstore',JSON.stringify(window.__fbstore));localStorage.setItem('__fbuser',JSON.stringify({uid:'u1',email:'max@b.de',age:100}))}")
    pg.goto("http://localhost:8765/index.html"); pg.wait_for_timeout(7000)
    st=json.loads(pg.evaluate("JSON.stringify(window.__fbstore)"))
    print("referrer sub:", st.get('subs/u1',{}).get('tier'), "reward left:", 'rewards/u1/items/u9' in st)
    print(errs)
