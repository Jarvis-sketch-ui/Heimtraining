"""Macht aus den Ebenen in werkstatt/symbol/ebenen die App-Symbole für Xcode (Apples Format .icon) und das Zeichen für den Startbildschirm.

    python3 ios-app/symbole.py        nach jeder Änderung an werkstatt/symbol/symbole.py

Apple legt sein Glas, den Schatten und die Varianten hell, dunkel, klar und getönt selbst darüber. Deshalb liegen hier nur flache Formen."""
import json,os,re,shutil
A=os.path.dirname(os.path.abspath(__file__))+'/'; E=os.path.dirname(A[:-1])+'/werkstatt/symbol/ebenen/'; Z=A+'ios/App/App/'
# Name in Xcode: Grund oben, Grund unten, Ebenen von vorn nach hinten. AppIcon ist das Hauptsymbol
S={'AppIcon':('#3a3a44','#101014',['manta-manta']),'meer':('#0f8fb3','#03202f',['meer-manta-vorn','meer-manta-hinten']),'sonne':('#1d3a73','#0a1733',['sonne-manta','sonne-sonne']),'mensch':('#ff7a45','#a5290d',['mensch-mensch'])}
def p3(h):
    "sRGB-Farbe in Display P3, so schreibt es auch Apples Icon Composer"
    l=[(c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4) for c in (int(h[i:i+2],16)/255 for i in (1,3,5))]
    m=((.822462,.177538,0),(.033194,.966806,0),(.017083,.072397,.910520)); o=[sum(a*b for a,b in zip(r,l)) for r in m]
    return 'display-p3:'+','.join(f'{(12.92*c if c<=.0031308 else 1.055*c**(1/2.4)-.055):.5f}' for c in o)+',1.00000'
for n,(o,u,L) in S.items():
    d=Z+n+'.icon/'; shutil.rmtree(d,ignore_errors=True); os.makedirs(d+'Assets')
    for l in L: shutil.copy(E+l+'.svg',d+'Assets/'+l+'.svg')
    j={'fill':{'linear-gradient':[p3(o),p3(u)]},'groups':[{'layers':[{'image-name':l+'.svg','name':l}],'shadow':{'kind':'neutral','opacity':.5},'translucency':{'enabled':False,'value':.5}} for l in L],'supported-platforms':{'squares':['iOS']}}
    open(d+'icon.json','w').write(json.dumps(j,indent=2)+'\n')
# Startbildschirm: der Rochen in Weiß, auf seine Größe zugeschnitten, 150 Punkte breit
s=open(E+'manta-manta.svg').read(); P=[tuple(map(float,x)) for x in re.findall(r'(-?[\d.]+) (-?[\d.]+)',re.search(r' d="([^"]+)"',s).group(1))]
x0,x1,y0,y1=min(p[0] for p in P),max(p[0] for p in P),min(p[1] for p in P),max(p[1] for p in P); b=150; h=round(b*(y1-y0)/(x1-x0))
d=Z+'Assets.xcassets/Start.imageset/'; shutil.rmtree(d,ignore_errors=True); os.makedirs(d)
open(d+'start.svg','w').write(re.sub(r'<svg [^>]*>',f'<svg xmlns="http://www.w3.org/2000/svg" width="{b}" height="{h}" viewBox="{x0:.1f} {y0:.1f} {x1-x0:.1f} {y1-y0:.1f}">',s))
open(d+'Contents.json','w').write(json.dumps({'images':[{'filename':'start.svg','idiom':'universal'}],'info':{'author':'xcode','version':1},'properties':{'preserves-vector-representation':True}},indent=2)+'\n')
d=Z+'Assets.xcassets/Grund.colorset/'; os.makedirs(d,exist_ok=True)
open(d+'Contents.json','w').write(json.dumps({'colors':[{'color':{'color-space':'srgb','components':{'red':'0x05','green':'0x06','blue':'0x0B','alpha':'1.000'}},'idiom':'universal'}],'info':{'author':'xcode','version':1}},indent=2)+'\n')
print(len(S),'Symbole, Startzeichen',b,'x',h)
