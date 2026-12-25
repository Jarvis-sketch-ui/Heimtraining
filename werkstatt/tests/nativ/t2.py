from basis2 import *
D0=json.load(open('demo.json')); st={'test_users/u1/docs/cfg':D0['cfg']}; st.update({'test_users/u1/docs/m-'+k:{'u':v['u'],'e':v['e'],'del':v['del']} for k,v in D0['m'].items()}); st['test_users/u1/docs/cfg']['uhr']=None
ok=0
def soll(b,t):
    global ok
    if b: ok+=1
    else: print('  !! ',t)
with sync_playwright() as p:
    u=Handy(p,'a','2026-12-24',store=st,dark=len(sys.argv)<2); u.heute('2026-12-24','16:30'); u.ev("()=>localStorage.setItem('heimtraining-seen','32')"); u.pg.wait_for_timeout(3200)
    n=u.nat(); print('Widget',n['widget']); soll(n['widget'] and n['widget']['tag']=='2026-12-24','Widget'); soll(n['mel']==[],'keine Mitteilungen ohne Erlaubnis'); soll(n['wach']==False,'wach')
    # Einstellungen
    u.pg.locator('#gear button').tap(); u.pg.wait_for_timeout(500); u.pg.locator('#qm [data-t=more]').tap(); u.pg.wait_for_timeout(600); soll(u.da('.glas-panel.offen')==0,'Schnellmenü zu'); print(u.text('#page')[:60].replace('\n','|')); t=u.text('#page'); soll('Health Connect' in t,'HC in Einstellungen'); soll('Apple' not in t,'Apple in Einstellungen'); soll('App-Symbol' not in t,'App-Symbol'); soll('1.0 (1)' in t,'Version'); soll('Alle Funktionen sind frei' in t,'frei'); a=u.shot('../nativ/more')
    u.k('[data-a=aboOpen]',500); t=u.text('#page'); soll('€' not in t and 'kostenlos' in t,'Abo-Seite ohne Preise'); soll('Apple' not in t,'Apple Abo'); b=u.shot('../nativ/abo')
    u.ev("()=>__nat.sende('App','backButton',{canGoBack:false})"); u.pg.wait_for_timeout(400); soll('Einstellungen' in u.text('#page'),'Zurück zu Einstellungen')
    # Erinnerungen
    u.k('[data-a=melAuf]',500); c=u.shot('../nativ/mel'); u.k('[data-a=melZ][data-d="1"]',150); u.k('[data-a=melOk]',900); n=u.nat(); print('Mitteilungen',len(n['mel'])); [print('  ',x['id'],x['schedule']['at'],x['title'],'|',x['body']) for x in n['mel'][:6]+n['mel'][-3:]]; soll(len(n['mel'])>5,'Mitteilungen geplant'); soll(all('undefined' not in x['body'] and 'NaN' not in x['body'] for x in n['mel']),'Texte')
    # Zurück-Taste
    u.k('[data-a=profile]',400); soll(u.da('#sheet')==1,'Blatt offen'); u.ev("()=>__nat.sende('App','backButton',{})"); u.pg.wait_for_timeout(500); soll(u.da('#sheet')==0,'Blatt zu'); u.ev("()=>__nat.sende('App','backButton',{})"); u.pg.wait_for_timeout(500); soll('Heute' in u.ev("()=>document.querySelector('#page h1').innerText").replace('\n',''),'auf Heute'); u.ev("()=>__nat.sende('App','backButton',{})"); u.pg.wait_for_timeout(200); soll(u.nat().get('mini')==1,'minimiert')
    # Health Connect
    u.tab('coach'); u.ev("""()=>{const d={},w={};for(let i=0;i<40;i++){const x=new Date(2026,11,24-i,12),k=x.getFullYear()+'-'+String(x.getMonth()+1).padStart(2,'0')+'-'+String(x.getDate()).padStart(2,'0');d[k]={sl:7.2+(i%5)*.3,sb:-60,sw:400,wa:12,re:95,ti:80,ke:270,hv:62+(i%7),rp:54+(i%3),at:14.2,sa:97,st:8000+i*50,ka:420}}w['29700000']={d:'2026-12-22',t:Date.parse('2026-12-22T17:00'),k:'Soccer',m:90,hr:148,kc:700,km:7.2};__nat.hcd={d,w,kg:[{d:'2026-12-20',kg:69.4}]}}""")
    u.ev("()=>{const b=document.createElement('button');b.dataset.a='uhrAuf';document.querySelector('#page').append(b);b.click()}"); u.pg.wait_for_timeout(600); d=u.shot('../nativ/hc1'); soll('Noch nicht verbunden' in u.text('#page'),'HC nicht verbunden'); u.k('[data-a=hcVerb]',900); t=u.text('#page'); soll('Fertig: 40 Tage und 1 Training' in t,'HC gelesen'); soll('Fußball' in t,'Sport'); u.k('[data-a=hcW]',900); e=u.shot('../nativ/hc2',full_page=False); n=u.nat(); print('geschrieben',[ (len(x['eintraege']),x['weg']) for x in n['schr']], n['schr'][0]['eintraege'][:2] if n['schr'] else None)
    u.ev("()=>__nat.sende('App','backButton',{})"); u.pg.wait_for_timeout(500); u.k('[data-a=ctab][data-k=koerper]',600); t=u.text('#page'); soll('HRV' in t,'Vitalwerte im Coach'); soll('Apple' not in t,'Apple im Coach'); f=u.shot('../nativ/coach')
    for x in u.F: print('F',x)
    print('Protokoll',[x for x in u.nat()['log'] if 'fehlt' in x or 'Fehler' in x]); print('ok',ok); print(bogen([a,b,c,d,e,f],'../nativ/b2',6)); u.zu()
