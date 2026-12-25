import onnxruntime as ort,numpy as np,json
from tokenizers import Tokenizer
T=Tokenizer.from_file('s2/tokenizer.json'); s=ort.InferenceSession('s2/text_model_q4.onnx'); print([(i.name,i.shape) for i in s.get_inputs()],[o.name for o in s.get_outputs()])
V=[l.split('|') for l in open('vok2.txt').read().strip().split('\n')]; TP=['a photo of {}.','{} on a plate, food photo.','a close-up photo of {}, a meal.']
def enc(t):
    ids=[x for x in T.encode(t.lower()).ids if x][:64]; ids=ids if ids[-1]==1 else ids[:63]+[1]; return ids+[0]*(64-len(ids))
P=[];K=[]
for i,(n,p) in enumerate(V):
    for q in p.split(';'):
        q=q.strip(); L=[q if n=='-' else None]+([] if n=='-' else [t.format(q) for t in TP])
        P+= [x for x in L if x]; K+=[(i,q)]*len([x for x in L if x])
E=[]
for i in range(0,len(P),16):
    o=s.run(['pooler_output'] if 'pooler_output' in [x.name for x in s.get_outputs()] else None,{'input_ids':np.array([enc(t) for t in P[i:i+16]],np.int64)})[0]; E.append(o)
E=np.concatenate(E); E/=np.linalg.norm(E,axis=1,keepdims=True)
ph=sorted(set(K)); M=np.stack([E[[j for j,k in enumerate(K) if k==p]].mean(0) for p in ph]); M/=np.linalg.norm(M,axis=1,keepdims=True)
np.save('txt2.npy',M); json.dump([[V[i][0],q] for i,q in ph],open('txt2.json','w'),ensure_ascii=False); print(M.shape)
