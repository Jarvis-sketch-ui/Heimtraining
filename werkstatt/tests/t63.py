import json, time
from pfad import sync_playwright
rich={"u":1000,"plan":{"0":[{"id":"a","x":"pu","sets":3,"target":20}],"1":[],"2":[],"3":[],"4":[],"5":[],"6":[]},"prof":{"age":25,"h":176,"sex":"m"},"weight":[{"d":"2026-12-01","kg":68}],"chk":{"2026-12-20":{"e":3,"h":8}},"ex":[{"id":"pu","name":"Liegestütze","type":"reps","goal":0}],"set":{"theme":"dark"}}
month={"u":5,"e":[{"id":"e1","d":"2026-12-21","x":"pu","v":20,"t":0}],"del":[]}
def run(label, store, local=None):
    with sync_playwright() as p:
        b=p.chromium.launch(); ctx=b.new_context(viewport={"width":390,"height":844})
        ctx.route("**/www.gstatic.com/**", lambda r: r.abort()); ctx.add_init_script(path="./fbmock.js")
        pg=ctx.new_page(); errs=[]; pg.on("pageerror",lambda e:errs.append(str(e)))
        pg.goto("http://localhost:8765/index.html")
        pg.evaluate("([st,loc])=>{localStorage.clear();localStorage.setItem('__fbstore',JSON.stringify(st));localStorage.setItem('__fbuser',JSON.stringify({uid:'u1',email:'a@b.de'}));localStorage.setItem('ht-onb','1');localStorage.setItem('heimtraining-seen','99');if(loc){localStorage.setItem('heimtraining-v1:u1',JSON.stringify(loc));localStorage.setItem('heimtraining-v1:owner','u1')}}",[store,local])
        pg.reload(); pg.wait_for_timeout(4000); pg.evaluate("(()=>{const b=document.createElement('button');b.dataset.a='water';b.dataset.v='250';document.body.appendChild(b);b.click();b.remove();})()"); pg.wait_for_timeout(2500)
        st=json.loads(pg.evaluate("localStorage.getItem('__fbstore')"))
        c=st.get('users/u1/docs/cfg',{})
        print(label, "remote plan:", len(c.get('plan',{}).get('0',[])), "h:", c.get('prof',{}).get('h'), "weight:", len(c.get('weight',[])), "| errs", errs)
        b.close()
# A: fresh device, remote has the real data
run("A fresh device", {'users/u1/docs/cfg':rich,'users/u1/docs/m-2026-12':month})
# B: remote was wiped (empty but newer), this device still has the real data
wiped={"u":9999999999999,"b2":1,"seenB":["sets:0"],"plan":{str(i):[] for i in range(7)},"ex":[{"id":"pu","name":"Liegestütze","type":"reps","goal":0}]}
run("B recover", {'users/u1/docs/cfg':wiped,'users/u1/docs/m-2026-12':month}, {"cfg":rich,"m":{"2026-12":month}})
