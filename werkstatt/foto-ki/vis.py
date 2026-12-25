import onnxruntime as ort,numpy as np,glob,os,sys,time
from PIL import Image
m=sys.argv[1]; s=ort.InferenceSession(f's2/{m}.onnx'); out=[o.name for o in s.get_outputs()]
F=sorted(glob.glob('img/*.jpg')); 
def pre(im): return ((np.asarray(im.convert('RGB').resize((224,224),Image.BILINEAR),np.float32)/255-.5)/.5).transpose(2,0,1)
E=[];t=time.time()
for i in range(0,len(F),8):
    E.append(s.run(['pooler_output'],{'pixel_values':np.stack([pre(Image.open(f)) for f in F[i:i+8]])})[0])
E=np.concatenate(E);E/=np.linalg.norm(E,axis=1,keepdims=True); np.save(f'{m}.npy',E); print(m,(time.time()-t)/len(F),'s/Bild')
