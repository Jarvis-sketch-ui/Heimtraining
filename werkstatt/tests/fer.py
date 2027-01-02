from pfad import sync_playwright
import json
ok=lambda n,x,i='':print(('ok   ' if x else 'FEHLER ')+n,str(i)[:400])
with sync_playwright() as p:
    b=p.chromium.launch(args=["--proxy-server=direct://"]); pg=b.new_page(); E=[]; pg.on('pageerror',lambda e:E.append(str(e)))
    pg.goto("http://localhost:8767/int.html"); pg.wait_for_timeout(1500); ev=pg.evaluate
    F=lambda d,l='':ev("([d,l])=>{__t.S.cfg.set.land=l||'BW';const p=__t.S.cfg.prof=__t.S.cfg.prof||{};delete p.geb;p.age=16;return __t.freiTag(d)}",[d,l])
    for d,l,w in [('2026-12-22','',''),('2026-12-23','','Ferien'),('2026-12-24','','Ferien'),('2026-12-25','','Feiertag'),('2027-01-08','','Ferien'),('2027-01-09','','Wochenende|Ferien'),('2027-01-11','',''),('2027-01-06','','Feiertag'),('2027-02-10','',''),('2027-03-25','','Ferien'),('2027-03-26','','Feiertag'),('2027-03-31','','Ferien'),('2027-04-05','',''),('2027-05-18','','Ferien'),('2027-05-31','',''),('2027-07-28','',''),('2027-07-29','','Ferien'),('2027-09-10','','Ferien'),('2027-09-13','',''),('2027-06-28','HE','Ferien')]:
        r=F(d,l); ok(f'{d} {l or "-"} → {r or "Schultag"}',r in w.split('|'),w)
    q=["350 g Kartoffeln, 140 g Raclettekäse, 40 g Thunfisch, 40 g Rindfleisch, 30 g Pilze, 30 g Speck, 40 g Mais, 40 g Paprika, 125 g Rote Grütze, 125 g Schokopudding","ein bisschen Butter, 2 Scheiben Vollkornbrot, wenig Speck","7 kleine Kartoffeln, 140 g Raclettekäse, 40 g Thunfisch, 40 g Rindersteak, 30 g Champignons, 30 g Bacon, 40 g Mais, 40 g Paprika","125 g Rote Grütze, 125 g Pudding Schoko","2 Eier, 1 Banane","2,5 Eier","Reis mit Hähnchen","100 g Thunfisch (Dose, Wasser)","200 g Kartoffeln, blablub, 1 Apfel","Nudeln und Käse","5 Scheiben Raclettekäse, 1,5 Bananen, 300 ml Kakao","350 g gekochte Kartoffeln; 40 g Speck\n30 g Pilze, 40 g Rindfleisch","7-8 kleine Kartoffeln, etwas Thunfisch, wenig Rind, Pilze, Speck, 5 Scheiben Käse, Mais, Paprika"]
    for x in q: print(x[:60],'→',ev("q=>{const v=__t.fViele(q);return v&&v.L.map(x=>x.o.n+' '+Math.round(x.g)+x.e+' '+Math.round(x.o.k*x.g/100)).join(' | ')+' // '+v.weg.join(';')}",x))
    print(ev("['Käse','Speck','Pilze','Rindfleisch','Rind','Raclette','Grütze','rote gruetze','Schokopudding','Schokoladenpudding'].map(q=>q+': '+__t.fSearch(q).slice(0,3).map(o=>o.n).join(' / '))")); print(E); b.close()
