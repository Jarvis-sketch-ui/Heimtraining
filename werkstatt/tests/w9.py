# Der fertige Kurzbefehl: Text genau so, wie Apples Code ihn zusammensetzt
from pfad import sync_playwright
JS=r"""()=>{
 const T=window.__t,o=[],ok=(n,x,i)=>o.push((x?'ok   ':'FEHLER ')+n+(i!==undefined?'  '+JSON.stringify(i):'')); const d0=T.today(),g=T.addDays(d0,-1),v=T.addDays(d0,-2);
 const iso=(d,h,m)=>{const t=T.parse(d);t.setHours(h,m,0,0);const z=-t.getTimezoneOffset(),p=x=>String(Math.abs(x)).padStart(2,'0');return `${d}T${p(h)}:${p(m)}:00${z<0?'-':'+'}${p(Math.trunc(z/60))}:${p(z%60)}`};
 // letzte Nacht komplett, davor nur der Rest einer Nacht, neueste zuerst wie im Kurzbefehl
 const N=[['Kern',d0,5,30,d0,6,45],['Wach',d0,5,20,d0,5,30],['REM',d0,4,30,d0,5,20],['Kern',d0,2,0,d0,4,30],['Tief',d0,0,50,d0,2,0],['Kern',g,23,10,d0,0,50],['REM',g,5,40,g,6,30],['Kern',g,4,30,g,5,40]];
 const text=(st)=>['#schlaf',...N.map(x=>x[0]),'|',...N.map(x=>iso(x[1],x[2],x[3])),'|',...N.map(x=>iso(x[4],x[5],x[6])),'#hrv','61,3245','58,1','44,9','|',iso(d0,4,2),iso(d0,1,55),iso(g,15,0),'#puls','52','54','|',iso(d0,0,0),iso(g,0,0),'#atem','14,5','14','|',iso(d0,5,0),iso(d0,4,45),'#schritte',...st[0],'|',...st[1],'#minuten','4','46','|',iso(d0,0,0),iso(g,0,0)].join('\n');
 const gr=[['312','9.812'],[iso(d0,0,0),iso(g,0,0)]], roh=[['57','122'],[iso(d0,7,12),iso(d0,7,2)]];
 T.S.hk=T.normHk({u:1,d:{[g]:{sl:8.1,sb:-70,sw:410,wa:12,re:90,ti:70,ke:300,hv:63.2,rp:55,at:14.8,st:11000,tm:40}}}); T.neu();
 let r=T.hkText(text(gr)); ok('alles gelesen',r.teile.schlaf===8&&r.teile.hv===3&&r.teile.rp===2&&r.teile.at===2&&r.teile.st===2&&r.teile.tm===2,r.teile);
 T.hkRein(T.hkSchonen(r)); let a=T.S.hk.d[d0],b=T.S.hk.d[g];
 ok('letzte Nacht',a.sl===7.42&&a.ti===70&&a.re===50&&a.wa===10&&a.sb===-50&&a.sw===405,a); ok('HRV nur nachts, Puls, Atem',a.hv===59.7&&a.rp===52&&a.at===14.25,[a.hv,a.rp,a.at]); ok('Schritte heute',a.st===312&&a.tm===4);
 ok('volle Nacht davor bleibt',b.sl===8.1&&b.sb===-70&&b.ke===300,b); ok('HRV von gestern bleibt',b.hv===63.2); ok('größerer Schrittwert bleibt, größere Minuten kommen',b.st===11000&&b.tm===46,[b.st,b.tm]);
 // ohne Vorwissen: angeschnittene Nacht wird nicht gespeichert
 T.S.hk=T.normHk({u:1}); T.neu(); r=T.hkText(text(roh)); T.hkRein(T.hkSchonen(r)); a=T.S.hk.d[d0]; b=T.S.hk.d[g]||{}; ok('angeschnittene Nacht verworfen',a.sl===7.42&&b.sl==null,[a.sl,b]); ok('einzelne Messungen sind keine Tagesschritte',a.st==null&&r.teile.st===0,r.teile);
 // zweiter Lauf am Morgen ergänzt die Nacht
 const M=N.splice(0,2); T.S.hk=T.normHk({u:1}); T.neu(); T.hkRein(T.hkSchonen(T.hkText(text(gr)))); const h=T.S.hk.d[d0].sl; N.unshift(...M); T.hkRein(T.hkSchonen(T.hkText(text(gr)))); ok('späterer Lauf vervollständigt',h<7&&T.S.hk.d[d0].sl===7.42,[h,T.S.hk.d[d0].sl]);
 // leere Blöcke (nicht erlaubt oder nicht vorhanden)
 r=T.hkText('#schlaf\n\n|\n\n|\n\n#hrv\n\n|\n\n#puls\n52\n|\n'+iso(d0,0,0)+'\n#schritte\n\n|\n'); ok('leere Blöcke stören nicht',r.n===1&&r.d[d0].rp===52,r.teile);
 // englisches iPhone
 r=T.hkText('#schlaf\nCore\nDeep\n|\n'+iso(d0,1,0)+'\n'+iso(d0,0,0)+'\n|\n'+iso(d0,6,0)+'\n'+iso(d0,1,0)+'\n#hrv\n58.234\n|\n'+iso(d0,3,0)); ok('englische Werte',r.d[d0].sl===6&&r.d[d0].ti===60&&r.d[d0].hv===58.2,r.d[d0]);
 return o}"""
with sync_playwright() as p:
    b=p.chromium.launch(); c=b.new_context(viewport={"width":390,"height":844},timezone_id='Europe/Berlin'); pg=c.new_page(); E=[]; pg.on("pageerror",lambda x:E.append(str(x)[:300])); pg.goto("http://localhost:8767/int.html"); pg.evaluate("localStorage.clear();localStorage.setItem('ht-onb','1');localStorage.setItem('heimtraining-seen','999')"); pg.reload(); pg.wait_for_timeout(1500); print('\n'.join(pg.evaluate(JS))); print('Fehler',E); b.close()
