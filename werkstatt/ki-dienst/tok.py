import json,time,base64,sys,os; os.makedirs('jwk',exist_ok=True)
from cryptography.hazmat.primitives.asymmetric import rsa,padding
from cryptography.hazmat.primitives import hashes
B=lambda b: base64.urlsafe_b64encode(b).rstrip(b'=').decode(); I=lambda n: B(n.to_bytes((n.bit_length()+7)//8,'big'))
k=rsa.generate_private_key(65537,2048); f=rsa.generate_private_key(65537,2048); n=k.public_key().public_numbers()
json.dump({'keys':[{'kty':'RSA','alg':'RS256','use':'sig','kid':'k1','n':I(n.n),'e':I(n.e)}]},open('jwk/jwk.json','w')); P='heimtraining-d3218'; t=int(time.time())
def tok(key=k,**x):
    p=dict(aud=P,iss='https://securetoken.google.com/'+P,sub='u1',iat=t,exp=t+36000,email_verified=True); p.update(x); m=B(json.dumps({'alg':'RS256','kid':'k1'}).encode())+'.'+B(json.dumps(p).encode()); return m+'.'+B(key.sign(m.encode(),padding.PKCS1v15(),hashes.SHA256()))
json.dump({'gut':tok(),'zwei':tok(sub='u2'),'fremd':tok(aud='anderes'),'alt':tok(exp=t-5),'falsch':tok(f),'mail':tok(email_verified=False),'drei':tok(sub='u3'),'vier':tok(sub='u4'),'abgelaufen':tok(sub='u5'),'admin':tok(sub='ad',email='admin@beispiel.de')},open('tok.json','w'))
