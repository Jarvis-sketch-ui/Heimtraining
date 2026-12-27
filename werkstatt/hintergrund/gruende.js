// Neun ruhige Hintergründe. Jeder ist eine Funktion vec3 name(vec2 q), q in CSS-Pixeln ab oben links.
// Sie brauchen nur H aus index.html, GRUENDE_H und die Uniforms uT, uW, uVh, uC. Alle eigenen Namen beginnen mit g,
// sie stoßen also auch neben licht, ringe, bahn, puls und ruhig nicht an.
const GRUENDE_H = `
const vec3 gLAV=vec3(.616,.553,.945),gBLAU=vec3(.435,.576,.961),gHIM=vec3(.561,.812,.941),gBERN=vec3(.910,.643,.416);
// Zufall ohne Sinus, sieht auf jeder Grafikeinheit gleich aus
float gZ(vec2 v){vec3 a=fract(v.xyx*.1031);a+=dot(a,a.yzx+33.33);return fract((a.x+a.y)*a.z);}
vec2 gZ2(vec2 v){vec3 a=fract(v.xyx*vec3(.1031,.1030,.0973));a+=dot(a,a.yzx+33.33);return fract((a.xx+a.yz)*a.zy)*2.-1.;}
// weiches Rauschen, etwa -1 bis 1, ohne Kästchen und ohne Knicke
float gR(vec2 v){vec2 i=floor(v),f=v-i,w=f*f*f*(f*(f*6.-15.)+10.),e=vec2(1,0);
 return 1.45*mix(mix(dot(gZ2(i),f),dot(gZ2(i+e),f-e),w.x),mix(dot(gZ2(i+e.yx),f-e.yx),dot(gZ2(i+1.),f-1.),w.x),w.y);}
// weicher Schein: 1 in der Mitte, läuft bis d = 1 ohne sichtbare Kante aus
float gS(float d){d=max(1.-d*d,0.);return d*d*d;}
vec3 gGrund(){return uDark>.5?vec3(5,5,6)/255.:vec3(245,245,246)/255.;}
`;
const GRUENDE = {
  // Nacht: fast schwarz, oben ein zarter Schein in Indigo, ganz leicht in der Farbe des Bereichs
  nacht: `vec3 nacht(vec2 q){vec2 u=vec2(q.x/uW,q.y/uVh);
 float t=uT*.05,h=uVh/uW;
 // drei weiche Lichter: Akzentfarbe oben links, ihre beiden Nachbarn rechts und unten. Die Karten darüber sind durchscheinend
 float a=gS(length((u-vec2(.16+.05*sin(t),.10))/vec2(.95,.44))),b=gS(length((u-vec2(1.02+.04*cos(t*.8),.46+.03*sin(t*.7)))/vec2(.80,.40))),c=gS(length((u-vec2(.05,.92+.03*cos(t*.6)))/vec2(.90,.36)));
 if(uDark>.5)return gGrund()+uC[0]*a*.27+uC[1]*b*.20+uC[2]*c*.17;
 return gGrund()-(1.-uC[0])*a*.20-(1.-uC[1])*b*.17-(1.-uC[2])*c*.15;}`,
  // Tiefsee: Lichtstrahlen fallen von oben durch dunkles Wasser
  tiefsee: `vec3 tiefsee(vec2 q){vec2 u=vec2(q.x/uW,q.y/uVh);float t=exp(-max(u.y+.05,0.)*2.7),a=(q.x-uW*.60)/(q.y+uVh*.52);
 float s=.5+.5*gR(vec2(a*8.+4.3+uT*.010,uT*.013)),f=.5+.5*gR(vec2(a*19.-uT*.014,9.+uT*.011));s=smoothstep(.26,.92,s*.70+f*.30)*(.50+.50*f);
 float l=s*exp(-max(u.y,0.)*1.9)*smoothstep(1.05,.25,abs(a)),o=gS(length((u-vec2(.58,-.16))/vec2(1.05,.56)));
 if(uDark>.5)return vec3(.012,.019,.031)+vec3(.005,.045,.082)*t+vec3(.10,.26,.38)*l*.60+vec3(.05,.13,.21)*o*.36;
 return mix(vec3(.928,.952,.970),vec3(.835,.912,.962),t)+vec3(.13,.075,.035)*l*1.15;}`,
  // Nordlicht: drei weiche Vorhänge, unten himmelblau, nach oben lavendel
  nordlicht: `vec3 nordlicht(vec2 q){vec2 u=vec2(q.x/uW,q.y/uVh);bool dk=uDark>.5;
 vec3 c=dk?mix(vec3(.018,.019,.034),vec3(.016,.022,.034),u.y):vec3(.950,.955,.975);
 for(int i=0;i<3;i++){float f=float(i),x=u.x*(1.05+.35*f)+f*2.6+.3,y=.150+.150*f+.052*sin(x*2.6+f*1.9+uT*.030)+.020*sin(x*6.3-f*2.3-uT*.022);
  float d=y-u.y,n=.5+.5*gR(vec2(x*3.1+f*4.,f*7.3+uT*.016)),s=.5+.5*gR(vec2(x*13.+d*.8,f*5.7-uT*.020)),h=smoothstep(-.045,.030,d)*exp(-max(d,0.)*(5.6-f*.9))*(.18+.82*n)*(.50+.50*s)*(1.-.25*f);
  vec3 k=mix(vec3(.24,.76,.80),mix(vec3(.36,.50,.96),vec3(.56,.44,.95),smoothstep(.07,.24,d)),smoothstep(-.02,.11,d));
  c=dk?c+k*h*.40:c-(1.-k)*h*.31;}
 return c;}`,
  // Sterne: wenige feine Sterne, einzelne funkeln sehr langsam. Hell: zarter Morgenhimmel
  sterne: `vec3 sterne(vec2 q){vec2 u=vec2(q.x/uW,q.y/uVh);bool dk=uDark>.5;float b=(u.x-.5)*.55+u.y-.40+.10*gR(u*vec2(1.3,2.0)+3.),m=exp(-b*b*13.)*(.70+.30*gR(u*vec2(2.1,3.6)+7.)),px=max(fwidth(q.x),.5);
 vec3 c=dk?mix(vec3(.018,.019,.032),vec3(.026,.031,.058),smoothstep(.1,1.1,u.y))+vec3(.026,.027,.056)*m:mix(mix(vec3(.868,.888,.968),vec3(.930,.918,.970),smoothstep(-.05,.5,u.y)),vec3(.988,.945,.915),smoothstep(.42,1.05,u.y));
 for(int i=0;i<2;i++){float z=i==0?47.:101.;vec2 v=q/z+vec2(gZ(vec2(floor(q.y/z),5.+z)),0),n=floor(v),r=gZ2(n+z);float w=gZ(n+z*2.3),s=i==0?.72+.33*w:1.25+.40*w;
  if(gZ(n+z*3.7)>(i==0?.42:.46))continue;s=max(s,px*.62);float d=length(((v-n)-.5-r*.36)*z)/s,p=exp(-d*d)*(i==0?.30+.50*w:1.);
  if(w>.62)p*=.62+.38*sin(uT*.30+w*90.);vec3 k=mix(vec3(.82,.86,1.),w>.85?gBERN:gHIM,.40);
  if(dk){c+=k*p*.60;if(i==1)c+=k*exp(-d*d*.05)*.022;}else c=mix(c,vec3(1),p*.85*smoothstep(.85,.15,u.y));}
 return c;}`,
  // Glut: warmer Schein unten wie nach Sonnenuntergang, oben fast schwarz
  glut: `vec3 glut(vec2 q){vec2 u=vec2(q.x/uW,q.y/uVh);float x=u.x-.5+.03*sin(uT*.04),y=1.10-u.y,n=.012*sin(x*3.4+uT*.03);
 float a=gS(length(vec2(x*.50,y+n))/.86),b=gS(length(vec2(x*.42-.04,y-n))/.52),c=gS(length(vec2(x*.34-.05,y))/.31);
 if(uDark>.5)return gGrund()+vec3(.055,.044,.112)*a+vec3(.142,.069,.054)*b+vec3(.155,.099,.041)*c;
 return vec3(.957,.955,.970)-vec3(.004,.034,.040)*a-vec3(-.014,.046,.105)*b-vec3(-.006,.034,.100)*c;}`,
  // Dünen: fünf weiche Hügellinien hintereinander, hinten dunstig, vorn dunkel
  duenen: `vec3 duenen(vec2 q){vec2 u=vec2(q.x/uW,q.y/uVh);bool dk=uDark>.5;float px=max(fwidth(q.y),.6),s=gS(length((u-vec2(.74,.36))/vec2(1.15,.52)));
 vec3 c=dk?vec3(.019,.019,.028)+vec3(.066,.062,.136)*s:vec3(.955,.955,.972)-vec3(.045,.058,.012)*s;
 for(int i=0;i<5;i++){float f=float(i),t=f/4.,a=u.x*(3.9-.42*f)+f*2.27+.9+uT*.0016*(1.+f),b=a+.55*sin(a*.63+f*1.3);
  float y=.405+.080*f+.0135*f*f+(.5-mod(f,2.))*.05*(u.x-.5)-(.052+.012*f)*(exp(sin(b)*1.15-1.15)-.35),d=(u.y-y)*uVh,h=exp(-max(d,0.)/(62.+50.*t))*(.72+.28*cos(b+.4));
  vec3 k=dk?mix(mix(vec3(.054,.050,.104),vec3(.018,.018,.029),t),mix(vec3(.150,.138,.268),vec3(.102,.095,.180),t),h):mix(mix(vec3(.912,.908,.962),vec3(.866,.864,.930),t),mix(vec3(.976,.973,.994),vec3(.946,.943,.980),t),h);
  c=mix(c,k,smoothstep(-px,px,d));}
 return c;}`,
  // Nebel: langsam ziehender weicher Dunst
  nebel: `vec3 nebel(vec2 q){vec2 v=vec2(q.x/uW*.95,q.y/uW*1.30);float t=uT*.008,a=gR(v*.8+vec2(t,-t*.5)),b=gR(v*.8+vec2(5.2-t*.6,1.3+t));
 vec2 w=v+vec2(a*.55,b*.30);float n=.5+.5*(gR(w*vec2(.9,1.3)+vec2(t*1.4,2.))*.72+gR(w*vec2(1.9,2.7)+vec2(-t*1.8,8.))*.24);
 n=smoothstep(.12,1.,n)*mix(.72,1.15,smoothstep(.1,.95,q.y/uVh));vec3 k=mix(gBLAU,gLAV,clamp(.5+.8*a,0.,1.));
 if(uDark>.5)return gGrund()+mix(vec3(.17,.17,.22),k*.26,.55)*n;
 return vec3(.965,.965,.978)-mix(vec3(.13,.125,.09),(1.-k)*.26,.6)*n;}`,
  // Höhenlinien: feine Linien wie auf einer Wanderkarte, jede fünfte etwas kräftiger
  linien: `vec3 linien(vec2 q){vec2 u=vec2(q.x/uW,q.y/uVh),v=q/uW*1.25+vec2(3.1,1.7);bool dk=uDark>.5;
 float t=uT*.0015,h=gR(v+t)*.68+gR(mat2(.8,.6,-.6,.8)*v*2.03-t)*.22+.10*v.y,L=h*13.+40.,px=max(fwidth(q.x),.2),w=max(length(vec2(dFdx(L),dFdy(L)))/px,.012);
 float d=abs(fract(L+.5)-.5)/w,br=max(.55,px*.62),l=1.-smoothstep(br-.45*max(px,.6),br+.75*max(px,.6),d),n=floor(L+.5),st=mod(n,5.)<.5?1.:.50;l*=st*smoothstep(.42,.16,w)*smoothstep(.005,.017,w);
 float s=gS(length((u-vec2(.30,-.05))/vec2(1.3,.75)));vec3 k=mix(gLAV,uC[0],.25);
 if(dk)return vec3(.020,.020,.028)+k*(s*.050+smoothstep(-.5,.7,h)*.022)+k*l*.140;
 return vec3(.957,.957,.972)-(1.-k)*(s*.06+smoothstep(-.5,.7,h)*.035)-(1.-k*.75)*l*.115;}`,
  // Schwarz: reines ruhiges Schwarz bzw. helles Grau, kein Schein
  schwarz: `vec3 schwarz(vec2 q){return uDark>.5?vec3(0):vec3(1);}`
};
