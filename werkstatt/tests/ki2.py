from pfad import sync_playwright
from PIL import Image
import json
T=json.load(open('../ki-dienst/tok.json')); U="http://localhost:8765/test/"; ok=lambda n,x,i='':print(('ok   ' if x else 'FEHLER ')+n,str(i)[:260])
D=json.load(open('demo.json')) 
with sync_playwright() as p:
    b=p.chromium.launch(args=["--use-angle=swiftshader","--enable-unsafe-swiftshader","--proxy-server=direct://"]); L=[]
    for m in ('dark','light'):
        ctx=b.new_context(bypass_csp=True,viewport={"width":390,"height":844},device_scale_factor=2,color_scheme=m,service_workers='block'); ctx.route("**/www.gstatic.com/**", lambda r: r.abort()); ctx.add_init_script(path="fbmock.js"); pg=ctx.new_page(); E=[]; pg.on("pageerror",lambda x:E.append(str(x)[:300]))
        st={'test_users/u1/docs/cfg':D['cfg']}; st.update({'test_users/u1/docs/m-'+k:{'u':v['u'],'e':v['e'],'del':v['del']} for k,v in D['m'].items()})
        if D.get('hk'): st['test_users/u1/docs/hk']=D['hk']
        pg.goto(U); pg.evaluate("([s,t])=>{localStorage.clear();localStorage.setItem('ht-onb','1');localStorage.setItem('heimtraining-seen','999');localStorage.setItem('__fbuser',JSON.stringify({uid:'u1',email:'a@b.de'}));localStorage.setItem('__fbadmin','1');localStorage.setItem('__fbtok',t);localStorage.setItem('__fbstore',JSON.stringify(s))}",[st,T['admin']]); pg.reload(); pg.wait_for_timeout(3500)
        k=lambda s: pg.evaluate("s=>{const e=document.querySelector(s);if(!e)throw new Error('fehlt '+s);e.click()}",s); shot=lambda n:(pg.wait_for_timeout(700),pg.screenshot(path=f'kc_{m}_{n}.png'),L.append(f'kc_{m}_{n}.png'))
        k("#nav [data-t=coach]"); pg.wait_for_timeout(500); k("[data-a=ctab][data-k=fragen]"); shot('admin')
        pg.fill('#ki-url','https://boese.example.com'); k('[data-a=kiUrl]'); pg.wait_for_timeout(300); ok('falsche Adresse abgelehnt','workers.dev' in pg.locator('.uerr').inner_text())
        pg.fill('#ki-url','http://127.0.0.1:8791/'); k('[data-a=kiUrl]'); pg.wait_for_timeout(1500); ok('verbunden',pg.locator('[data-a=kiOk]').count()==1 and json.loads(pg.evaluate("localStorage.getItem('__fbstore')"))['test_config/app']['ki']=='http://127.0.0.1:8791'); shot('okay')
        ok('Werte nicht vorab angekreuzt',not pg.evaluate("document.querySelector('#ki-w').checked")); pg.evaluate("document.querySelector('#ki-w').click()"); k('[data-a=kiOk]'); shot('leer'); pg.locator('#ki-t').click(); pg.keyboard.type('Soll ich heute trainieren?'); pg.evaluate("window.dispatchEvent(new Event('x'))"); pg.keyboard.press('Enter'); pg.wait_for_timeout(200); ok('Frage steht da',pg.locator('.kim.ich').count()==1); pg.wait_for_timeout(1800); t=pg.locator('.kim.co').last.inner_text(); ok('Antwort ohne Sternchen','**' not in t and '• Zwei Sätze' in t,t)
        w=json.loads(ctx.request.get('http://127.0.0.1:8791/letzte').text())['o']['messages']; ok('Werte mitgeschickt','Bereitschaft heute' in w[0]['content'],len(w[0]['content'])); 
        pg.fill('#ki-t','Und wie viel Pause zwischen den Sätzen, wenn ich Liegestütze und Klimmzüge am selben Tag mache?'); k('[data-a=kiSend]'); pg.wait_for_timeout(1800); shot('chat'); w=json.loads(ctx.request.get('http://127.0.0.1:8791/letzte').text())['o']['messages']; ok('Verlauf dabei',len(w)==4)
        pg.fill('#ki-t','KONTINGENT'); k('[data-a=kiSend]'); pg.wait_for_timeout(900); ok('Kontingent-Hinweis','Kontingent verbraucht' in pg.locator('.kim.fehl').inner_text() and pg.input_value('#ki-t')=='KONTINGENT'); shot('fehler')
        k('[data-k=kie]'); pg.wait_for_timeout(300); pg.evaluate("document.querySelector('#ki-w2').click()"); pg.fill('#ki-t','Ich ritze mich'); k('[data-a=kiSend]'); pg.wait_for_timeout(1000); ok('Hilfe-Antwort','116 111' in pg.locator('.kim.co').last.inner_text()); shot('mehr')
        pg.fill('#ki-t','ohne Werte'); k('[data-a=kiSend]'); pg.wait_for_timeout(1500); pg.wait_for_function("!document.querySelector('#ki-live')",timeout=20000); w=json.loads(ctx.request.get('http://127.0.0.1:8791/letzte').text())['o']['messages']; ok('ohne Werte','keine Werte freigegeben' in w[0]['content'])
        n=pg.locator('.kim').count(); pg.reload(); pg.wait_for_timeout(3000); k("#nav [data-t=coach]"); pg.wait_for_timeout(400); k("[data-a=ctab][data-k=fragen]"); pg.wait_for_timeout(500); ok('Chat nach Neuladen da',pg.locator('.kim').count()>=8,(n,pg.locator('.kim').count())); cfg=json.loads(pg.evaluate("localStorage.getItem('__fbstore')"))['test_users/u1/docs/cfg']; ok('Chat nicht in der Cloud','KONTINGENT' not in json.dumps(cfg) and cfg['ki']['w']==0,cfg['ki'])
        k('[data-k=kie]'); pg.wait_for_timeout(300); k('[data-a=kiAus]'); pg.wait_for_timeout(500); ok('ausgeschaltet',pg.locator('[data-a=kiOk]').count()==1); print(m,E); ctx.close()
    W=Image.new('RGB',(6*400,1720),(60,20,24)); [W.paste(Image.open(f).convert('RGB').resize((390,844)),((i%6)*400,(i//6)*860)) for i,f in enumerate(L)]; W.save('kc.jpg',quality=88); b.close()
