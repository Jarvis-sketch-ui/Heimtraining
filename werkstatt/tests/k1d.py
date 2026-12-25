import sys,json,subprocess,glob,os
from pfad import sync_playwright
sys.path.insert(0,'.')
NAME={'push':('pu',),'squa':('kb',),'situp':('su',),'pull':('zp',),'jump':('zh',)}
def lauf(p,x,land=False,bild=None):
    f=os.path.basename(glob.glob(f'../foto-ki/daten/rv/*__{x}__*')[0]); ex=[v[0] for k,v in NAME.items() if k in f][0]; soll=f.split('__')[2].split('.')[0]
    d=min(40,float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f'../foto-ki/daten/rv/{f}'],capture_output=True,text=True).stdout))
    b=p.chromium.launch(args=['--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream',f'--use-file-for-fake-video-capture=../foto-ki/daten/cam/{x}.mjpeg'])
    c=b.new_context(viewport={"width":844,"height":390} if land else {"width":390,"height":844},device_scale_factor=2,permissions=['camera']); c.route("**/www.gstatic.com/**",lambda r:r.abort()); c.add_init_script(path="./fbmock.js")
    pg=c.new_page(); errs=[]; pg.on("pageerror",lambda e:errs.append(str(e)))
    pg.goto("http://localhost:8765/test/index.html"); pg.evaluate("()=>{localStorage.clear();localStorage.setItem('__fbstore','{}');localStorage.setItem('__fbuser',JSON.stringify({uid:'u1',email:'a@b.de',age:9}));localStorage.setItem('__fbadmin','1');localStorage.setItem('ht-onb','1');localStorage.setItem('heimtraining-seen','999')}"); pg.reload(); pg.wait_for_timeout(2500)
    k=[k for k in pg.evaluate("Object.keys(localStorage)") if 'heimtraining' in k]
    pg.evaluate("()=>{const b=document.createElement('button');b.dataset.a='logFree';document.body.append(b);b.click();b.remove()}"); pg.wait_for_timeout(500)
    if ex in('zp','zh'): return pg,b,errs,ex
    pg.evaluate(f"document.querySelector('#sheet [data-a=shEx][data-x={ex}]').click()"); pg.wait_for_timeout(300)
    if bild=='sheet': pg.screenshot(path='./k_sheet.png')
    pg.evaluate("document.querySelector('#sheet [data-a=kamLog]').click()"); T=[]
    los=0
    for i in range(1200):
        z=pg.evaluate("(()=>{const b=document.querySelector('#kam .kzahl b'),h=document.querySelector('#kam .khin');return [document.querySelector('#kam .fg')&&document.querySelector('#kam .fg').style.strokeDashoffset,b&&b.textContent,h&&h.textContent,performance.now()/1000]})()"); T.append(z)
        if not los and z[2]=='Los!': los=z[3]
        if bild and los and z[3]>los+6: pg.screenshot(path=f'./{bild}.png'); bild=None
        if los and z[3]>los+d-.05: break
        pg.wait_for_timeout(120)
    hin=[]; [hin.append(t[1]) for t in T if t[1] and (not hin or hin[-1]!=t[1])]
    print(x,f[:12],'soll',soll,'dauer',round(d,1),'gezählt',T[-1][1],[(round(t[3]-los,1),t[1],round(100-float(t[0] or 100)),t[2]) for t in T if los and t[3]>los][:150:2],errs)
    return pg,b,errs,ex
if __name__=='__main__':
    with sync_playwright() as p:
        for i,x in enumerate(sys.argv[1:]):
            pg,b,errs,ex=lauf(p,x,bild=['sheet','k_1','k_2','k_3','k_4'][min(i,4)])
            if i==1:
                pg.locator('#kam [data-a=kamFertig]').click(); pg.wait_for_timeout(700); pg.screenshot(path='./k_ende.png'); pg.locator('#kam [data-a=kamNimm]').click(); pg.wait_for_timeout(700); print('Sheet:',pg.locator('#sh-v').input_value(),pg.locator('#sheet .muted').first.inner_text(),pg.locator('#kam').count())
            b.close()
