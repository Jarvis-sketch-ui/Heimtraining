import numpy as np,onnxruntime as ort,time,mess
from PIL import Image
o=ort.SessionOptions(); o.intra_op_num_threads=2; s=ort.InferenceSession('s2/vision_model_q4.onnx',o); D=mess.lade()
def pre(im): return ((np.asarray(im.resize((224,224),Image.BICUBIC,reducing_gap=2.0),np.float32)/255-.5)/.5).transpose(2,0,1)
B=[(0,0,1,1),(.17,.17,.83,.83)]+[(x,y,x+.58,y+.58) for y in (0,.42) for x in (0,.42)]+[(x,y,x+.42,y+.42) for y in (0,.29,.58) for x in (0,.29,.58)]
T=[];E=[];t=time.time()
for k,(i,f,g,a,L) in enumerate(D):
    im=Image.open(f).convert('RGB'); W,H=im.size; X=np.stack([pre(im.crop((int(b[0]*W),int(b[1]*H),int(b[2]*W),int(b[3]*H)))) for b in B])
    e=[]; 
    for j in range(0,len(B),5):
        r=s.run(['last_hidden_state','pooler_output'],{'pixel_values':X[j:j+5]}); e.append(r[1]); 
        if j==0: T.append(r[0][0].astype(np.float16))
    E.append(np.concatenate(e))
    if k==20: print((time.time()-t)/21,'s je Bild mit',len(B),flush=True)
np.save('fs_T.npy',np.stack(T)); np.save('fs_E.npy',np.stack(E)); np.save('fs_B.npy',np.array(B)); print(time.time()-t)
