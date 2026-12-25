import numpy as np,onnx,onnxruntime as ort,time
from onnx import helper as h,numpy_helper as nh,TensorProto as TP
K={k.split('head.')[-1]:v.astype(np.float32) for k,v in np.load('kopf.npz').items()}; D,H,d=768,12,64
Wi=K['attention.in_proj_weight'];bi=K['attention.in_proj_bias'];q=(K['probe'][0,0]@Wi[:D].T+bi[:D]).reshape(H,1,d)
I={};N=[]
def c(n,v): I[n]=nh.from_array(np.asarray(v),n); return n
def n(op,i,o,**a): N.append(h.make_node(op,i,[o],name=o,**a)); return o
T,M='T','M'  # T: 196x768 Merkmale je Zelle, M: Rx196 Fenster (0/1)
k=n('Add',[n('MatMul',[T,c('Wk',Wi[D:2*D].T)],'k0'),c('bk',bi[D:2*D])],'k1'); v=n('Add',[n('MatMul',[T,c('Wv',Wi[2*D:].T)],'v0'),c('bv',bi[2*D:])],'v1')
sh=c('s1',np.array([-1,H,d],np.int64)); k=n('Transpose',[n('Reshape',[k,sh],'k2')],'k3',perm=[1,0,2]); v=n('Transpose',[n('Reshape',[v,sh],'v2')],'v3',perm=[1,0,2]) # Hx196xd
a=n('ReduceSum',[n('Mul',[k,c('q',q/np.sqrt(d).astype(np.float32))],'a0'),c('ax',np.array([2],np.int64))],'a1',keepdims=0) # Hx196
lm=n('Mul',[n('Sub',[M,c('eins',np.array(1,np.float32))],'m0'),c('gr',np.array(1e4,np.float32))],'m1') # 0 im Fenster, -1e4 draußen
A=n('Softmax',[n('Add',[n('Unsqueeze',[a,c('u1',np.array([1],np.int64))],'a2'),n('Unsqueeze',[lm,c('u0',np.array([0],np.int64))],'m2')],'a3')],'a4',axis=-1) # HxRx196
o=n('Reshape',[n('Transpose',[n('MatMul',[A,v],'o0')],'o1',perm=[1,0,2]),c('s2',np.array([-1,D],np.int64))],'o2')
x=n('Add',[n('MatMul',[o,c('Wo',K['attention.out_proj.weight'].T)],'x0'),c('bo',K['attention.out_proj.bias'])],'x1')
y=n('LayerNormalization',[x,c('lw',K['layernorm.weight']),c('lb',K['layernorm.bias'])],'y0',axis=-1,epsilon=1e-6)
y=n('Gelu',[n('Add',[n('MatMul',[y,c('W1',K['mlp.fc1.weight'].T)],'y1'),c('b1',K['mlp.fc1.bias'])],'y2')],'y3',approximate='tanh')
y=n('Add',[n('MatMul',[y,c('W2',K['mlp.fc2.weight'].T)],'y4'),c('b2',K['mlp.fc2.bias'])],'y5'); n('Add',[x,y],'P')
g=h.make_graph(N,'kopf',[h.make_tensor_value_info('T',TP.FLOAT,[196,D]),h.make_tensor_value_info('M',TP.FLOAT,['R',196])],[h.make_tensor_value_info('P',TP.FLOAT,['R',D])],list(I.values()))
m=h.make_model(g,opset_imports=[h.make_opsetid('',20)],ir_version=9); onnx.checker.check_model(m); onnx.save(m,'kopf_f32.onnx')
from onnxruntime.quantization import matmul_nbits_quantizer as Q
import os
mm=onnx.load('kopf_f32.onnx'); qz=Q.MatMulNBitsQuantizer(mm,block_size=32,is_symmetric=True,accuracy_level=4,bits=4); qz.process(); qz.model.save_model_to_file('kopf_q4.onnx',False)
try:
    qz=Q.MatMulNBitsQuantizer(onnx.load('kopf_f32.onnx'),block_size=32,is_symmetric=True,accuracy_level=4,bits=8); qz.process(); qz.model.save_model_to_file('kopf_q8.onnx',False)
except Exception as e: print('q8',e)
from kopf_pruef import kopf; from bereich import fenster
R=fenster(4,1); X=np.load('fs_T.npy',mmap_mode='r')
for f in ('kopf_f32.onnx','kopf_q4.onnx','kopf_q8.onnx'):
    if not os.path.exists(f): continue
    so=ort.SessionOptions(); so.intra_op_num_threads=1; s=ort.InferenceSession(f,so); cs=[];t0=time.time()
    for i in range(6):
        t=X[i].astype(np.float32); o=s.run(None,{'T':t,'M':R})[0]; e=kopf(t,R); cs.append((np.sum(o*e,1)/np.linalg.norm(o,axis=1)/np.linalg.norm(e,axis=1)).min())
    print(f,os.path.getsize(f)/1e6,'MB kleinster Kosinus',min(cs),'Zeit',(time.time()-t0)/6, {n.op_type for n in onnx.load(f).graph.node})
