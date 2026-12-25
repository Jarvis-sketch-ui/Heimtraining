# einzelne Gerichte (Food-101): bleibt die Erkennung gleich gut, kommen falsche Extras dazu?
import numpy as np,onnxruntime as ort,time,json,glob,os
from PIL import Image
from bereich import *
from ausw4 import zonen,glob as globl
from ausw7 import gross
import zonen2
o=ort.SessionOptions(); o.intra_op_num_threads=2; s=ort.InferenceSession('s2/vision_model_q4.onnx',o); kq=ort.InferenceSession('kopf_q4.onnx',o); W=Wort('2'); R=fenster(4,1)
def pre(im): return ((np.asarray(im.resize((224,224),Image.BICUBIC,reducing_gap=2.0),np.float32)/255-.5)/.5).transpose(2,0,1)
B=[(0,0,1,1)]+[(x,y,x+.58,y+.58) for y in (0,.42) for x in (0,.42)]; F=sorted(glob.glob('img/*.jpg'))[::3]; A=[];Q=[]; t=time.time()
for f in F:
    im=Image.open(f).convert('RGB'); w,h=im.size; T,P=s.run(['last_hidden_state','pooler_output'],{'pixel_values':np.stack([pre(im.crop((int(b[0]*w),int(b[1]*h),int(b[2]*w),int(b[3]*h)))) for b in B])})
    K=[karte(W.pr(kq.run(None,{'T':T[i],'M':R})[0]),R) for i in range(5)]; g=globl(W.pr(P[0]),W); A.append([g,zonen2.zonen(K[0],W)]); Q.append([g,zonen2.zonen(gross(K[0],np.stack(K[1:]),1,1),W,28)])
json.dump(dict(f=[os.path.basename(f).split('__')[0] for f in F],a=A,q=Q),open('einzel.json','w'),ensure_ascii=False,default=float); print('fertig',len(F),time.time()-t)
