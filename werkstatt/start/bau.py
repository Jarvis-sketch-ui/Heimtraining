"""Baut den Start der App: der Manta schwimmt, bis die App da ist, dann schlägt er einmal kräftig und öffnet sie mit einer Welle.

    python3 werkstatt/start/bau.py        nach jeder Änderung am Logo (symbol/symbole.py), hier oder an kopf.css

Schreibt start.html (die Teile des Mantas), start.css (kopf.css plus Bewegung) und probe.html. start.js ist von Hand geschrieben.

Flügel: jeder Flügel besteht aus 8 senkrechten Streifen, jeder hängt am vorigen. Ein Streifen wird an seiner linken Kante nur geschert
und etwas gestaucht. Dabei bleibt die Kante selbst stehen, deshalb passen die Streifen in jedem Augenblick lückenlos aneinander.
Der Schlag läuft als Welle von innen nach außen, die Spitze kommt zuletzt. Der Schwanz macht dasselbe nach unten."""
import math,os,re,sys; sys.dont_write_bytecode=True
W=os.path.dirname(os.path.abspath(__file__))+'/'; sys.path.insert(0,W+'../symbol'); from symbole import vorn
# Startbild der iPhone-App: Bild 150 x 98 Punkte genau in der Mitte, der Manta füllt es in der Höhe (ios-app/symbole.py, LaunchScreen.storyboard)
P=[tuple(map(float,x)) for x in re.findall(r'(-?[\d.]+) (-?[\d.]+)',vorn[0])]
x0,x1,y0,y1=min(p[0] for p in P),max(p[0] for p in P),min(p[1] for p in P),max(p[1] for p in P); B=150; H=round(B*(y1-y0)/(x1-x0))
K=2*min(B/(x1-x0),H/(y1-y0)) # doppelt so groß gebaut und halb so groß gezeigt, dann bleibt er scharf, wenn er näher kommt
P=[((x-(x0+x1)/2)*K,(y-(y0+y1)/2)*K) for x,y in P]
def duenn(P,e=.05):
    "Punkte weglassen, die man nicht sieht"
    if len(P)<3: return P
    (ax,ay),(bx,by)=P[0],P[-1]; l=((bx-ax)**2+(by-ay)**2)**.5 or 1e-9
    d,i=max((abs((bx-ax)*(ay-y)-(ax-x)*(by-ay))/l if l>1e-6 else ((x-ax)**2+(y-ay)**2)**.5,i) for i,(x,y) in enumerate(P[1:-1],1))
    return [P[0],P[-1]] if d<=e else duenn(P[:i+1],e)[:-1]+duenn(P[i:],e)
def schnitt(P,a,k,s):
    "alles jenseits der Linie weg: a 0 = x, 1 = y; s 1 = größer als k bleibt"
    o=[]
    for p,q in zip(P,P[1:]+P[:1]):
        i,j=(p[a]-k)*s>=0,(q[a]-k)*s>=0
        if i: o.append(p)
        if i!=j: t=(k-p[a])/(q[a]-p[a]); o.append((p[0]+t*(q[0]-p[0]),p[1]+t*(q[1]-p[1])))
    return o
m=len(P)//2; P=duenn(P[:m])+duenn(P[m:])
def bild(Q,ox=0,oy=0):
    "ein Stück als kleines svg, Lage relativ zu seinem Gelenk"
    a,b=math.floor(min(x for x,_ in Q)),math.ceil(max(x for x,_ in Q)); c,d=math.floor(min(y for _,y in Q)),math.ceil(max(y for _,y in Q))
    z='M'+'L'.join(f'{x-a:.2f} {y-c:.2f}' for x,y in Q)+'Z'; z=re.sub(r'\.?0+(?=[ LZ])','',z)
    return f'<svg style="left:{a-ox}px;top:{c-oy}px" width="{b-a}" height="{d-c}"><path d="{z}"/></svg>'
NAHT=2 # so weit liegt jedes Stück unter dem nächsten
FL=[24,40,56,72,88,104,120,134]; SW=[40,58,76] # Gelenke der Flügel (Abstand zur Mitte) und des Schwanzes (nach unten)
def fluegel():
    h=''; R=[p for p in P]
    for n,x in reversed(list(enumerate(FL))):
        e=FL[n+1]+NAHT if n+1<len(FL) else 999
        h=f'<i class="g f{n}" style="left:{x-(FL[n-1] if n else 0)}px">{bild(schnitt(schnitt(R,0,x,1),0,e,-1),x)}{h}</i>'
    return h
def schwanz(M):
    h=''
    for n,y in reversed(list(enumerate(SW))):
        e=SW[n+1]+NAHT if n+1<len(SW) else 999
        h=f'<i class="g s{n}" style="top:{y-(SW[n-1] if n else 0)}px">{bild(schnitt(schnitt(M,1,y,1),1,e,-1),0,y)}{h}</i>'
    return h
M=schnitt(schnitt(P,0,-FL[0]-NAHT,1),0,FL[0]+NAHT,-1)
F=fluegel()
html=f'''<div id="start" aria-hidden="true">
<b class="nacht"></b><b class="blende"><b></b><b></b><b></b><b></b><b></b></b>
<b class="licht"><b></b><b></b></b><b class="ring"><b></b><b></b></b>
<b class="flug"><b class="treibt"><b class="hebt"><b class="links">{F}</b><b class="rechts">{F}</b>{schwanz(M)}{bild(schnitt(M,1,SW[0]+NAHT,-1))}</b></b></b>
</div>
'''
# ---------- Bewegung ---------- alle Werte an den Umkehrpunkten, dazwischen weich. Alles beginnt und endet in Ruhe, so passt der Anfang genau auf das Startbild
RUND=3.6; E='cubic-bezier(.37,0,.63,1)'
AB=[8,6,5,4.5,4,3.5,3,2.5]; AUF=[-3.4,-3.2,-3.1,-3.1,-3.2,-3.3,-3.4,-3.4] # Grad je Gelenk: Schlag nach unten, Heben
def z(v): return f'{v:.3f}'.rstrip('0').rstrip('.') or '0'
def reihe(name,stops): return f'@keyframes {name}{{'+''.join(f'{z(t*100)}%{{transform:{w}}}' for t,w in stops)+'}'
css=[]; g=lambda a,s:f'scaleX({z(s)}) skewY({z(a)}deg)'
for n in range(len(FL)):
    v=.17*(n/(len(FL)-1))**.9; S=[(0,g(0,1))]+([(v,g(0,1))] if v else [])+[(.2+v,g(AUF[n],.992)),(.5+v,g(AB[n],.982)),(.83+v,g(0,1))]+([(1,g(0,1))] if .83+v<.999 else [])
    css.append(reihe(f'start-f{n}',S))
for n in range(len(SW)):
    v=.06+.05*n; q=lambda a,s=1:f'scaleY({z(s)}) skewX({z(a)}deg)'
    css.append(reihe(f'start-s{n}',[(0,q(0)),(.24+v,q([2,4,6][n],1)),(.56+v,q([-2,-5,-7][n],.985)),(1,q(0))]))
css.append(''.join(f'#start .f{n}{{animation-name:start-f{n}}}' for n in range(len(FL)))+''.join(f'#start .s{n}{{animation-name:start-s{n}}}' for n in range(len(SW))))
kopf=open(W+'kopf.css',encoding='utf-8').read().replace('RUND',f'{RUND}s').replace('WEICH',E)
open(W+'start.html','w',encoding='utf-8').write(html); open(W+'start.css','w',encoding='utf-8').write(kopf.rstrip()+'\n'+'\n'.join(css)+'\n')
pr=open(W+'probe-vorlage.html',encoding='utf-8').read(); js=open(W+'start.js',encoding='utf-8').read()
for a,b in (('/*START-CSS*/',kopf.rstrip()+'\n'+'\n'.join(css)),('<!--START-HTML-->',html),('/*START-JS*/',js)): assert pr.count(a)==1; pr=pr.replace(a,b)
open(W+'probe.html','w',encoding='utf-8').write(pr)
print('start.html',len(html),'start.css',len(kopf)+sum(map(len,css)),'start.js',len(js),'Zeichen,',len(P),'Punkte')
