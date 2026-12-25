# nur den Kopf (Attention-Pooling) des Bildmodells holen, per Teilabruf
import json,struct,urllib.request,numpy as np
U='https://huggingface.co/google/siglip2-base-patch16-224/resolve/main/model.safetensors'; UA={'User-Agent':'Mozilla/5.0'}
def rng(a,b): return urllib.request.urlopen(urllib.request.Request(U,headers=dict(UA,Range=f'bytes={a}-{b}')),timeout=120).read()
n=struct.unpack('<Q',rng(0,7))[0]; H=json.loads(rng(8,8+n-1)); base=8+n
K=[k for k in H if k.startswith('vision_model.head')or 'post_layernorm' in k]; O={}
for k in K:
    a,b=H[k]['data_offsets']; x=np.frombuffer(rng(base+a,base+b-1),dtype={'F32':np.float32,'F16':np.float16}[H[k]['dtype']]).reshape(H[k]['shape']); O[k]=x.astype(np.float32); print(k,x.shape,H[k]['dtype'])
np.savez('kopf.npz',**O)
