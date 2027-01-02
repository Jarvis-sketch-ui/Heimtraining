from pfad import sync_playwright
from PIL import Image
import json
U="http://localhost:8765/test/"; ok=lambda n,x,i='':print(('ok   ' if x else 'FEHLER ')+n,str(i)[:260]); D=json.load(open('demo.json'))
import copy
with sync_playwright() as p:
    b=p.chromium.launch(args=["--use-angle=swiftshader","--enable-unsafe-swiftshader","--proxy-server=direct://"]); L=[]
    for m,hk in (('dark',0),('light',1)):
        ctx=b.new_context(viewport={"width":390,"height":844},device_scale_factor=2,color_scheme=m,service_workers='block',timezone_id='Europe/Berlin'); ctx.route("**/fb/firebase-*", lambda r: r.abort()); ctx.add_init_script(path="fbmock.js"); pg=ctx.new_page(); E=[]; pg.on('pageerror',lambda e:E.append(str(e)))
        D['cfg']['prof']={**D['cfg'].get('prof',{}),'age':16}; D['cfg']['prof'].pop('geb',None); D['cfg']['set'].pop('land',None); st={'test_users/u1/docs/cfg':D['cfg']}; st.update({'test_users/u1/docs/m-'+k:{'u':v['u'],'e':v['e'],'del':v['del']} for k,v in D['m'].items()})
        if hk and D.get('hk'): st['test_users/u1/docs/hk']=D['hk']
        pg.goto(U); pg.evaluate("([s,t])=>{localStorage.clear();localStorage.setItem('ht-onb','1');localStorage.setItem('heimtraining-seen','999');localStorage.setItem('__fbuser',JSON.stringify({uid:'u1',email:'a@b.de'}));localStorage.setItem('__fbadmin','1');localStorage.setItem('__fbstore',JSON.stringify(s))}",[st,0]); pg.reload(); pg.wait_for_timeout(3000)
        k=lambda s: pg.evaluate("s=>{const e=document.querySelector(s);if(!e)throw new Error('fehlt '+s);e.click()}",s); shot=lambda n:(pg.wait_for_timeout(700),pg.screenshot(path=f'fr_{m}_{n}.png'),L.append(f'fr_{m}_{n}.png'))
        cfg=lambda: json.loads(pg.evaluate("localStorage.getItem('__fbstore')"))['test_users/u1/docs/cfg']
        k("#nav [data-t=coach]"); pg.wait_for_timeout(700)
        k('[data-a=ctab][data-k=heute]'); pg.wait_for_timeout(500)
        J="document.querySelector('.abend,.card:has(.weck)')"
        pg.evaluate(J+".scrollIntoView({block:'center'})"); print(m,repr(pg.evaluate(J+".innerText")[:300])); shot('vor')
        if pg.locator('[data-k=weck]').count(): k('[data-k=weck]'); pg.wait_for_timeout(300)
        k("[data-a=coWake][data-k=wake][data-d='15']"); pg.wait_for_timeout(300)
        if pg.locator('.weck').count()==0: k('[data-k=weck]'); pg.wait_for_timeout(300)
        k("[data-a=coWake][data-k=wakeF][data-d='15']"); pg.wait_for_timeout(300); ok('nichts voreingestellt',pg.input_value('#ht-land')==''); pg.select_option('#ht-land','HE'); pg.wait_for_timeout(1500); c=cfg()['cfg' if 'cfg' in cfg() else 'set'] if 0 else cfg(); s=json.dumps(c); ok('gespeichert','"wake": 405' in s and '"wakeF"' in s and '"land": "HE"' in s, [x for x in ('wake','wakeF','land') if '"'+x+'"' not in s])
        pg.evaluate(J+".scrollIntoView({block:'center'})"); print(repr(pg.evaluate(J+".innerText")[:420])); shot('nach')
        pg.evaluate("window.scrollTo(0,0)"); k("#nav [data-t=food]") if pg.locator("#nav [data-t=food]").count() else k("#nav [data-t=essen]"); pg.wait_for_timeout(600)
        k("[data-a=fAdd][data-v='2'],[data-a=fAdd][data-m='2'],[data-a=foodAdd]"); pg.wait_for_timeout(500); k("#sheet [data-a=fMeal][data-v='2']"); pg.wait_for_timeout(300)
        Z='350 g Kartoffeln, 140 g Raclettekäse, 40 g Thunfisch, 40 g Rindfleisch, 30 g Pilze, 30 g Speck, 40 g Mais, 40 g Paprika, 125 g Rote Grütze, 125 g Schokopudding'
        pg.fill('#fq',Z); pg.wait_for_timeout(300); print(pg.locator('[data-a=fAlle].primary').inner_text()); shot('liste'); n0=len(json.loads(pg.evaluate("localStorage.getItem('__fbstore')"))['test_users/u1/docs/cfg'].get('food',{}).get('x',[]))
        k('[data-a=fAlle].primary'); pg.wait_for_timeout(4000); T=pg.evaluate("(()=>{const d=new Date();return d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0')})()"); s=json.dumps(cfg(),ensure_ascii=False); ok('alle 10 gespeichert',all(x in s for x in ('Raclettekäse','Rote Grütze','Pudding Schoko','Bacon'))); shot('fertig')
        k('[data-a=fUndo]'); pg.wait_for_timeout(3500); print('lokal:', 'Raclettek' in pg.evaluate("JSON.stringify(localStorage)").split('__fbstore')[0], pg.evaluate("Object.keys(localStorage).filter(k=>localStorage[k].includes('Raclette')).join()")); ok('alles rückgängig','Raclettekäse' not in json.dumps(cfg(),ensure_ascii=False))
        pg.fill('#fq',Z); k('[data-a=fAlle].primary'); pg.wait_for_timeout(300); k('#sheet [data-a=close]'); shot('tag')
        ctx.close(); print(E)
    W=Image.new('RGB',(5*400,1720),(60,20,24)); [W.paste(Image.open(f).convert('RGB').resize((390,844)),((i%5)*400,(i//5)*860)) for i,f in enumerate(L)]; W.save('fr.jpg',quality=88); b.close()
