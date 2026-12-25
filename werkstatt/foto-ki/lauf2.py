import numpy as np,onnxruntime as ort,time,mess
from PIL import Image
o=ort.SessionOptions(); o.intra_op_num_threads=2; s=ort.InferenceSession('s2/vision_model_q4.onnx',o); D=mess.lade()
def pre(im): return ((np.asarray(im.resize((224,224),Image.BICUBIC,reducing_gap=2.0),np.float32)/255-.5)/.5).transpose(2,0,1)
B=[(x,y,x+.58,y+.58) for y in (0,.42) for x in (0,.42)]; T=[]; t=time.time()
for k,(i,f,g,a,L) in enumerate(D):
    im=Image.open(f).convert('RGB'); W,H=im.size; X=np.stack([pre(im.crop((int(b[0]*W),int(b[1]*H),int(b[2]*W),int(b[3]*H)))) for b in B]); T.append(s.run(['last_hidden_state'],{'pixel_values':X})[0].astype(np.float16))
    if k==20: print((time.time()-t)/21,'s je Bild',flush=True)
np.save('fs_T4.npy',np.stack(T)); print('fertig',time.time()-t)
