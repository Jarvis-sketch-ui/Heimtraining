# v29: Rechenkern des Coachs mit gezielten Fällen prüfen
from pfad import sync_playwright
JS='''()=>{ const T=window.__t, t=T.today(), ad=T.addDays, out=[]; const ok=(n,b,x)=>out.push((b?'ok   ':'FEHLER ')+n+(x!==undefined?'  '+JSON.stringify(x):''));
let z=7; const rnd=()=>(z=(Math.imul(z,1664525)+1013904223)>>>0)/4294967296, g=()=>{let s=0;for(let i=0;i<6;i++)s+=rnd();return (s-3)/.707};
function neu(o){ o=o||{}; const S={cfg:T.normCfg({u:1,prof:{age:o.age||16,h:176,sex:'m'},weight:[{d:ad(t,-3),kg:68}],plan:{0:[{id:'a',x:'pu',sets:3,target:o.tg||15}],2:[{id:'b',x:'pu',sets:3,target:o.tg||15},{id:'k2',x:'kb',sets:3,target:20}],4:[{id:'c',x:'pu',sets:3,target:o.tg||15}],[T.wd(t)]:[{id:'a',x:'pu',sets:3,target:o.tg||15},{id:'k',x:'kb',sets:4,target:20}]}}),m:{},hk:T.normHk()};
 S.cfg.u=Date.now(); T.S=S; const days=o.days||70; for(let i=days;i>=1;i--){ const d=ad(t,-i), W=T.wd(d); const sl=8.2+g()*.7; if(o.uhr!==0){ const r={sl:Math.round(sl*100)/100,sb:-30+Math.round(g()*(o.streu||20)),sw:420,wa:15,hv:Math.round(60*Math.exp(g()*.1)*10)/10,rp:55+g()*1.5,at:14.5+g()*.3,te:35.6+g()*.12,st:8000,tm:40}; S.hk.d[d]=r; }
  if([0,2,4].includes(W)&&!(o.aus&&o.aus(i))){ const m=d.slice(0,7); S.m[m]=S.m[m]||{u:1,e:[],del:[]}; const tr=(o.start||15)+(o.gain||0)*(days-i)/7, f=1+(o.wirk||0)*(sl-8.2)+g()*(o.rausch===undefined?.03:o.rausch); for(let k=0;k<3;k++) S.m[m].e.push({id:T.newId(),d,x:'pu',v:Math.max(1,Math.round(tr*f*(1-.08*k)*10)/10),t:T.parse(d).getTime()+17*36e5+k*12e4,p:W===0?'a':W===2?'b':'c',f:2}); } }
 S.hk.u=Date.now(); T.S=S; return S; }
// 1 normaler Tag
let S=neu({gain:.3}); S.hk.d[t]={sl:8.5,sb:-30,sw:420,wa:12,hv:61,rp:55,at:14.5,te:35.6}; T.neu(); let r=T.readiness(); ok('normaler Tag: gut',r.score>=70,{s:r.score,n:r.parts.length}); ok('Vitalwerte im Bereich',['hv','rp','at','te'].every(k=>Math.abs(T.vital(k).z)<1.3),['hv','rp','at','te'].map(k=>+T.vital(k).z.toFixed(2))); ok('keine Warnung',!T.warnzeichen());
const s0=r.score;
// 2 schlechte Werte
S.hk.d[t]={sl:5.5,sb:60,sw:420,wa:50,hv:35,rp:66,at:16.4,te:36.4}; S.hk.u++; T.neu(); r=T.readiness(); ok('schlechte Nacht: deutlich niedriger',r.score<s0-20&&r.score<=52,r.score); ok('Warnung mit mehreren Zeichen',(T.warnzeichen()||[]).length>=3,(T.warnzeichen()||[]).map(o=>o.k)); ok('Hinweis Körpersignale ganz oben',T.insights()[0].tag==='Körpersignale',T.insights()[0].title); ok('Steigern gestoppt',/Körperwerte/.test(T.holdReason({name:'x'})));
const tz=T.tagesZiel(r); ok('weniger Sätze empfohlen',tz&&tz.s<tz.sets,tz);
// 3 eigenes Gefühl gegen Uhr
S.hk.d[t]={sl:8.5,sb:-30,sw:420,wa:12,hv:61,rp:55,at:14.5,te:35.6}; S.cfg.chk[t]={e:1,m:5,st:5}; S.cfg.u++; S.hk.u++; T.neu(); r=T.readiness(); ok('schlechtes Gefühl zählt trotz guter Uhr',r.score<50,r.score); S.cfg.chk[t]={}; 
// 4 Hand vor Uhr
S.cfg.chk[t]={h:6,s:1}; S.cfg.u++; T.neu(); ok('Eintrag von Hand geht vor',T.sleepOf(t)===6); delete S.cfg.chk[t]; S.cfg.u++; T.neu(); ok('sonst Uhr',T.sleepOf(t)===8.5,T.sleepOf(t));
// 5 krank, Schmerzen
S.cfg.chk[t]={k:1}; S.cfg.u++; T.neu(); ok('krank',T.readiness().score<=20); S.cfg.chk[t]={p:'h'}; S.cfg.u++; T.neu(); r=T.readiness(); ok('Schmerzen begrenzen',r.score<=62&&r.weak.k==='Schmerzen',r.score); ok('Hinweis Schmerzen',T.insights()[0].tag==='Schmerzen',T.insights()[0].text); delete S.cfg.chk[t];
// 6 Fortschritt und Stillstand
S=neu({gain:.5,rausch:.02}); let u=T.uebungsCheck('pu'); ok('Fortschritt erkannt',u.st==='auf',+u.rel.toFixed(2)); S=neu({gain:0,rausch:.02,tg:7}); u=T.uebungsCheck('pu'); ok('Stillstand erkannt',u.st==='steht',+u.rel.toFixed(2)); ok('Grund genannt',u.U.length>0,u.U.map(q=>q[1])); S=neu({gain:-.35,start:20,rausch:.02}); u=T.uebungsCheck('pu'); ok('Rückgang erkannt',u.st==='ab',+u.rel.toFixed(2)); S=neu({gain:0,rausch:.02,aus:i=>i%2===0}); u=T.uebungsCheck('pu'); ok('Ausfälle als Grund',u.U.some(q=>/Ausfälle|selten/.test(q[1])),u.U.map(q=>q[1]));
// 7 Was wirkt: echter Einfluss gefunden, Zufall nicht
let tr=0,fa=0,N=0; for(let i=0;i<14;i++){ S=neu({days:120,gain:.2,wirk:.07,rausch:.03}); const w=T.wirkung(); if(w.L.some(e=>e.n==='Schlaf'&&/ab|mehr/.test(e.gut)))tr++; } for(let i=0;i<40;i++){ S=neu({days:120,gain:.2,wirk:0,rausch:.05}); const w=T.wirkung(); N++; if(w.L.length)fa++; } ok('Einfluss von Schlaf gefunden',tr>=11,tr+' von 14'); ok('kaum Fehlalarm ohne Einfluss',fa<=10,fa+' von '+N);
// 8 Schlafplan
S=neu({}); let sp=T.schlafPlan(); ok('Schlafplan',sp&&sp.bett<0&&sp.soll>=8,sp);
// 9 Sport von der Uhr zählt, eigenes Training nicht doppelt
S=neu({gain:.2}); const y=ad(t,-1), L0=T.loadsAll().L.filter(i=>i.d===y).reduce((a,i)=>a+i.l,0), re0=T.recovery().vorn; S.hk.w['1']={d:y,t:T.parse(y).getTime()+18*36e5,k:'Soccer',m:90,hr:155}; S.hk.u++; T.neu(); const L1=T.loadsAll().L.filter(i=>i.d===y).reduce((a,i)=>a+i.l,0); ok('Fußball zählt',L1>L0+6,[+L0.toFixed(1),+L1.toFixed(1)]); ok('Beine müder',T.recovery().vorn<re0,[re0,T.recovery().vorn]);
const td=Object.values(S.m).flatMap(m=>m.e).map(e=>e.d).sort().pop(), ts=T.parse(td).getTime()+17*36e5; S.hk.w={}; S.hk.w['2']={d:td,t:ts-3e5,k:'FunctionalStrengthTraining',m:20,hr:120}; S.hk.u++; T.neu(); ok('eigenes Krafttraining nicht doppelt',T.uhrSport(ad(t,-20)).length===0); S.cfg.runs=[{id:'r',d:y,km:5,s:1700,t:0,g:0}]; S.hk.w={3:{d:y,t:T.parse(y).getTime()+7*36e5,k:'Running',m:28,km:5.1,hr:160}}; S.hk.u++; S.cfg.u++; T.neu(); ok('Lauf nicht doppelt',T.uhrSport(ad(t,-20)).length===0);
// 10 zwei Geräte
const a=T.normHk({u:5,d:{[y]:{sl:8},[t]:{sl:7}}}), b=T.normHk({u:9,d:{[t]:{sl:7.5,hv:50}}}), m=T.hkMerge(a,b); ok('Zusammenführen',m.d[y].sl===8&&m.d[t].sl===7.5&&m.d[t].hv===50); const lo=T.normHk({u:20,w0:20}); ok('gelöscht bleibt gelöscht',Object.keys(T.hkMerge(a,lo).d).length===0&&Object.keys(T.hkMerge(lo,a).d).length===0); const ne=T.normHk({u:30,d:{[t]:{sl:9}}}); ok('danach neu verbunden',T.hkMerge(lo,ne).d[t].sl===9);
// 11 leere App, wenige Daten
T.S={cfg:T.normCfg({}),m:{},hk:T.normHk()}; let f=''; try{ T.readiness(); T.insights(); T.wirkung(); T.formKurve(); T.uebungsChecks(); T.schlafPlan(); T.balance(); for(const q of T.COF) T.coAntwort(q[0]); T.aiContext(); for(const c of ['heute','koerper','analyse','training','fragen']){T.ui.tab='coach';T.ui.ct=c;T.render()} T.ui.tab='uhr'; T.render(); }catch(e){f=e.stack.slice(0,300)} ok('leere App ohne Fehler',!f,f||undefined);
S=neu({days:4,uhr:0}); f=''; try{ T.readiness(); T.insights(); for(const q of T.COF){const x=T.coAntwort(q[0]); if(/undefined|NaN/.test(x)) f+=q[0]+': '+x} }catch(e){f=e.stack.slice(0,300)} ok('4 Tage ohne Uhr',!f,f||undefined);
S=neu({gain:.3}); S.hk.d[t]={sl:7,sb:10,sw:420,wa:20,hv:55,rp:57,at:14.6,te:35.7}; T.neu(); out.push('--- Antworten'); for(const q of T.COF) out.push(q[1]+' → '+T.coAntwort(q[0])); out.push('--- Hinweise'); for(const i of T.insights()) out.push(i.s+' '+i.tag+': '+i.title+' | '+i.text); f=''; for(const c of ['heute','koerper','analyse','training','fragen']){T.ui.tab='coach';T.ui.ct=c;T.render(); if(/undefined|NaN/.test(document.querySelector('#view').textContent)) f+=c+' '} ok('kein NaN in der Ansicht',!f,f||undefined); out.push('--- KI'); out.push(T.aiContext().split('\\n').slice(-14).join('\\n'));
return out; }'''
with sync_playwright() as p:
    b=p.chromium.launch(args=["--use-angle=swiftshader","--enable-unsafe-swiftshader"]); pg=b.new_page(viewport={"width":390,"height":844}); E=[]; pg.on("pageerror",lambda x:E.append(str(x)[:300]))
    pg.goto("http://localhost:8767/int.html"); pg.evaluate("localStorage.clear();localStorage.setItem('ht-onb','1');localStorage.setItem('heimtraining-seen','999')"); pg.reload(); pg.wait_for_timeout(2500)
    for l in pg.evaluate(JS): print(l)
    print('Fehler',E[:4]); b.close()
