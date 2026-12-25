import sys,os,json,time; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[os.path.join(H,'..'),os.path.join(H,'..','sim')]; import pfad,basis
from basis import *
A='http://127.0.0.1:8769/'
MB=open('../../android-app/node_modules/@capacitor/android/capacitor/src/main/assets/native-bridge.js',encoding='utf-8').read()
MO=open('nativ/mock.js',encoding='utf-8').read()
class Handy(Nutzer):
    def __init__(s,p,name,start,**k):
        basis.URL=A; super().__init__(p,name,start,**k); s.ctx.add_init_script("if(top===self){"+MO+"\n"+MB+"}"); s.ctx.route("**/fb/*.js",lambda r:r.abort())
    def nat(s): return s.ev("()=>{const {H,halt,sende,...o}=__nat;return o}")
