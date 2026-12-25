from pfad import sync_playwright
s=open('./art.html').read(); a="Object.assign(views, { cal: vCal,"; assert s.count(a)==1
s=s.replace(a,"window.__T = { S: () => S, calItems, calStand, calMin, calSichern, normCal, addDays, today, reset: () => { C = null; S.cfg.u++; }, SK, CX, calTag, normMonth, exBy, effItems, dayStatus, streaks, calX, wd, normCfg, cfgScore };\n"+a); open('./sim.html','w').write(s)
JS='''(o)=>{const T=__T,S=T.S(),t0=T.today(),L=[],err=[];S.m={};S.cfg.prof={age:14,h:168,sex:'m'};S.cfg.cal=T.normCal({from:t0,goals:o.goals,days:o.days,dur:o.dur,mode:'solo',bar:1,lv:{}});T.calSichern(o.goals);T.reset();
let kraft=o.start,ups=[];const n=o.goals.map(()=>0);
for(let i=0;i<o.tage;i++){const d=T.addDays(t0,i);if(!T.calTag(d))continue;const its=T.calItems(d);const m=d.slice(0,7);S.m[m]=S.m[m]||T.normMonth();
 if(!its.length)err.push(d+' leer');const ids=new Set(its.map(x=>x.id));if(ids.size!==its.length)err.push('doppelt');for(const it of its){if(!(it.target>=1&&it.sets>=1&&it.sets<=6)||!T.exBy(it.x)||T.exBy(it.x).name==='Gelöschte Übung')err.push(JSON.stringify(it));}
 if(i<9||i%21<3)L.push(d+' '+T.calMin(its)+'min '+its.map(x=>x.key+' '+x.sets+'x'+x.target).join(', '));
 for(const it of its)for(let k=0;k<it.sets;k++){const kann=Math.random()<o.quote;S.m[m].e.push({id:'e'+Math.random(),d,x:it.x,v:kann?it.target:Math.max(1,Math.floor(it.target*.75)),t:i*1e6+k,p:it.id,f:kann?2:3});}
 T.reset();const nx=T.addDays(d,1);for(const s of o.goals){const a=T.calStand(s,nx);if(a.ok>=2&&!a.fertig){ups.push(i+':'+s+(a.k+1));if(a.letzte)S.cfg.cal.fertig[s]=d;else (S.cfg.cal.lv[s]=S.cfg.cal.lv[s]||[]).push([nx,a.k+1]);T.reset();}}}
const r=T.normCfg(JSON.parse(JSON.stringify(S.cfg)));if(JSON.stringify(r.cal)!==JSON.stringify(S.cfg.cal))err.push('normCal ändert Daten');return {L,ups:ups.join(' '),err:err.slice(0,5)}}'''
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(); pg.on("pageerror",lambda x:print('ERR',str(x)[:200])); pg.goto("http://localhost:8767/sim.html"); pg.wait_for_timeout(1500)
    for o in (dict(goals=['hs','zug'],days=[0,2,4],dur=30,quote=.95,tage=150,start=1),dict(goals=['mu','pl','fl'],days=[1,3],dur=15,quote=.9,tage=90,start=1),dict(goals=['pi'],days=[0,3,5],dur=45,quote=.6,tage=120,start=1),dict(goals=['kr','ls','ein'],days=[0,2,4,6],dur=45,quote=1,tage=120,start=1)):
        r=pg.evaluate(JS,o); print('==',o['goals'],o['dur']); print('\n'.join(r['L'][:9])); print('Stufen:',r['ups'],'| Fehler:',r['err'])
