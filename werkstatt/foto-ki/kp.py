import cv2,numpy as np,onnxruntime as ort,sys,glob,os,json,time
M=sys.argv[1]; teil=int(sys.argv[2]); SZ={'lightning':192,'li8':192,'thunder':256}[M]
o=ort.SessionOptions(); o.intra_op_num_threads=1; s=ort.InferenceSession(f'mn/{M}.onnx',o); inp=s.get_inputs()[0]
if teil==0: print(inp.name,inp.shape,inp.type,[(x.name,x.shape) for x in s.get_outputs()])
V=sorted(f for f in glob.glob('rv/*') if any(k in f for k in ['push','squa','situp','pull','jump']))[teil::2]; os.makedirs('kp_'+M,exist_ok=True)
def lauf(im,box):
    x,y,w=box; H,W=im.shape[:2]; k=SZ/w; A=np.float32([[k,0,-x*k],[0,k,-y*k]]); c=cv2.warpAffine(im,A,(SZ,SZ),flags=cv2.INTER_AREA if k<1 else cv2.INTER_LINEAR)
    t=c[None].astype({'tensor(int32)':np.int32,'tensor(float)':np.float32,'tensor(uint8)':np.uint8}[inp.type]); r=s.run(None,{inp.name:t})[0].reshape(17,3)
    return np.stack([x+r[:,1]*w,y+r[:,0]*w,r[:,2]],1)
for f in V:
    out='kp_'+M+'/'+os.path.basename(f)+'.json'
    if os.path.exists(out): continue
    c=cv2.VideoCapture(f); fps=c.get(5) or 25; st=max(1,round(fps/12)); K=[];i=0;box=None
    while True:
        if not c.grab(): break
        if i%st==0:
            ok,im=c.retrieve()
            if not ok: break
            im=im[:,:,::-1]; H,W=im.shape[:2]; v=max(H,W); voll=((W-v)/2,(H-v)/2,v); 
            p=lauf(im,box or voll); g=p[p[:,2]>.25]
            if len(g)>=7:
                x0,y0=g[:,:2].min(0);x1,y1=g[:,:2].max(0);w=max(x1-x0,y1-y0)*1.45+.04*v; w=min(max(w,v*.25),v*1.1); cx,cy=(x0+x1)/2,(y0+y1)/2
                nb=np.array([cx-w/2,cy-w/2,w]); box=tuple(nb) if box is None else tuple(.6*nb+.4*np.array(box))
            else: box=None
            K.append([round(i/fps,3)]+[round(float(a),3) for q in p for a in (q[0]/H,q[1]/H,q[2])])
        i+=1
    json.dump(K,open(out,'w'))
print('fertig',teil)
