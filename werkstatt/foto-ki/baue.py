# Dateien für die Website: Namen, Wortvektoren (int8) und der Zusatz fürs Zusammenfassen von Bereichen
import numpy as np,json,shutil,os
Z='../../ki/'; a=json.load(open(Z+'liste.json')); t=np.load('txt2.npy'); J=json.load(open('txt2.json')); t/=np.linalg.norm(t,axis=1,keepdims=True)
q=np.clip(np.round(t/np.abs(t).max(1,keepdims=True)*127),-127,127).astype(np.int8); c=(q/np.linalg.norm(q.astype(np.float32),axis=1,keepdims=True)*t).sum(1); print('kleinster Kosinus nach int8',c.min(),q.shape)
q.tofile(Z+'worte2.bin'); shutil.copy('kopf_q4.onnx',Z+'kopf-1.onnx'); print({k:v for k,v in a.items() if k!='namen'})
json.dump(dict(namen=[j[0] for j in J],breite=768,teile=a['teile'],gross=a['gross'],kopf=os.path.getsize('kopf_q4.onnx'),fenster=4,ganz=1),open(Z+'liste2.json','w'),ensure_ascii=False); os.system('ls -la '+Z)
