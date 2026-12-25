# stimmt mein nachgebauter Kopf mit pooler_output überein?
import numpy as np,onnxruntime as ort,glob
from PIL import Image
K={k.split('head.')[-1]:v for k,v in np.load('kopf.npz').items()}
print([k for k in K])
def gelu(x): # gelu tanh
    return 0.5*x*(1+np.tanh(np.sqrt(2/np.pi)*(x+0.044715*x**3)))
D=768;H=12;d=64
Wi=K['attention.in_proj_weight'];bi=K['attention.in_proj_bias'];Wo=K['attention.out_proj.weight'];bo=K['attention.out_proj.bias'];pr=K['probe'][0,0]
q=(pr@Wi[:D].T+bi[:D]).reshape(H,d); 
def kopf(T,M=None): # T: 196xD, M: RxN Maske (bool oder Gewicht)
    k=(T@Wi[D:2*D].T+bi[D:2*D]).reshape(-1,H,d); v=(T@Wi[2*D:].T+bi[2*D:]).reshape(-1,H,d)
    a=np.einsum('hd,nhd->hn',q,k)/np.sqrt(d) # H x N
    if M is None: M=np.ones((1,T.shape[0]),bool)
    A=a[None]+np.log(np.maximum(M.astype(np.float32),1e-9))[:,None]; A-=A.max(-1,keepdims=True); A=np.exp(A); A/=A.sum(-1,keepdims=True)
    o=np.einsum('rhn,nhd->rhd',A,v).reshape(-1,D)@Wo.T+bo
    x=o; y=(x-x.mean(-1,keepdims=True))/np.sqrt(x.var(-1,keepdims=True)+1e-6)*K['layernorm.weight']+K['layernorm.bias']
    y=gelu(y@K['mlp.fc1.weight'].T+K['mlp.fc1.bias'])@K['mlp.fc2.weight'].T+K['mlp.fc2.bias']; return x+y
if __name__=='__main__':
    s=ort.InferenceSession('s2/vision_model_q4.onnx'); f=sorted(glob.glob('img/*.jpg'))[:4]
    pre=lambda im:((np.asarray(im.convert('RGB').resize((224,224),Image.BILINEAR),np.float32)/255-.5)/.5).transpose(2,0,1)
    T,Pn=s.run(['last_hidden_state','pooler_output'],{'pixel_values':np.stack([pre(Image.open(x)) for x in f])})
    for i in range(4):
        e=kopf(T[i])[0]; print(np.dot(e,Pn[i])/np.linalg.norm(e)/np.linalg.norm(Pn[i]))
