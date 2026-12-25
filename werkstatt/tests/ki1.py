from pfad import sync_playwright
import glob,base64,os
F=[f for f in sorted(glob.glob('../foto-ki/daten/img/*.jpg')) if any(k in f for k in ['/sushi__','/pizza__','/french_fries','/hamburger','/waffles','/ramen'])][::4]
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(); pg.on('console',lambda m:print('CON',m.text)); pg.goto('http://localhost:8765/ki/LIZENZ.txt')
    pg.evaluate("""()=>{window.W=new Worker('/ki/arbeiter.js');window.Q={};W.onerror=e=>console.log('ERR',e.message);W.onmessage=e=>{const d=e.data;if(d.t==='laden'){if(d.p%25===0)console.log('laden',d.p)}else if(d.t==='start')console.log('start');else Q[d.id](d)}}""")
    for i,f in enumerate(F):
        u='data:image/jpeg;base64,'+base64.b64encode(open(f,'rb').read()).decode()
        r=pg.evaluate("""async([u,id])=>{const im=new Image();im.src=u;await im.decode();const c=document.createElement('canvas');c.width=c.height=224;const g=c.getContext('2d');g.imageSmoothingQuality='high';g.drawImage(im,0,0,224,224);const d=g.getImageData(0,0,224,224).data,px=new Float32Array(3*50176);for(let i=0;i<50176;i++)for(let k=0;k<3;k++)px[k*50176+i]=d[i*4+k]/127.5-1;const t=performance.now();const r=await new Promise(z=>{Q[id]=z;W.postMessage({id,px})});return [Math.round(performance.now()-t),r]}""",[u,i])
        print(os.path.basename(f),r[0],'ms',[(x[0],round(x[1],2)) for x in r[1].get('r',[])[:4]] or r[1])
