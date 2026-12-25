# Wechsel der echten Seite von v27 auf v29: bleibt jeder Eintrag erhalten?
from pfad import sync_playwright
import json,re
R='../../index.html'; V27=open('alt27.html',encoding='utf-8').read(); V29=open(R,encoding='utf-8').read(); U='http://localhost:8765/'
a=re.sub(r'<script src="https://www\.gstatic\.com/firebasejs/[^"]*"></script>\s*','',V27).replace('window.HT_SITE = true;',''); open('mig/p27.html','w',encoding='utf-8').write(a.replace('<script>','<script>window.HT_DEMO = true;</script>\n<script>',1))
def tief(a,b,pfad='',o=None):
    o=[] if o is None else o
    if isinstance(a,dict) and isinstance(b,dict):
        for k in a: tief(a[k],b[k],pfad+'/'+k,o) if k in b else o.append(('weg',pfad+'/'+k,str(a[k])[:80]))
        for k in b:
            if k not in a: o.append(('neu',pfad+'/'+k,str(b[k])[:80]))
    elif isinstance(a,list) and isinstance(b,list):
        if len(a)!=len(b): o.append(('laenge',pfad,f'{len(a)} -> {len(b)}'))
        for i,(x,y) in enumerate(zip(a,b)): tief(x,y,f'{pfad}[{i}]',o)
    elif a!=b: o.append(('anders',pfad,f'{str(a)[:50]} -> {str(b)[:50]}'))
    return o
with sync_playwright() as p:
    b=p.chromium.launch(); 
    # 1. gefüllter Stand aus v27
    c=b.new_context(viewport={"width":390,"height":844},service_workers='block'); q=c.new_page(); q.goto('http://localhost:8767/mig/p27.html'); q.evaluate("localStorage.clear();localStorage.setItem('ht-onb','1');localStorage.setItem('heimtraining-seen','999')"); q.reload(); q.wait_for_timeout(3500); D=json.loads(q.evaluate("localStorage.getItem('heimtraining-v1')")); c.close()
    print('Ausgangsstand v27:',sum(len(m['e']) for m in D['m'].values()),'Einträge in',len(D['m']),'Monaten, Essen-Tage',len(D['cfg'].get('food',{})),', Tageschecks',len(D['cfg'].get('chk',{})),', Läufe',len(D['cfg'].get('runs',[])),', Gewicht',len(D['cfg'].get('weight',[])))
    for art in ('ohne Konto',):
        c=b.new_context(viewport={"width":390,"height":844},service_workers='block'); c.route("**/www.gstatic.com/**", lambda r: r.abort()); c.add_init_script(path="./fbmock.js"); stand={'h':V27}
        c.route(U,lambda r: r.fulfill(status=200,content_type='text/html; charset=utf-8',body=stand['h'])); pg=c.new_page(); E=[]; pg.on("pageerror",lambda x:E.append(str(x)[:300])); pg.goto(U)
        if art=='Konto':
            st={'users/u1/docs/cfg':D['cfg']}; st.update({'users/u1/docs/m-'+k:{'u':m['u'],'e':m['e'],'del':m['del']} for k,m in D['m'].items()})
            pg.evaluate("([s])=>{localStorage.clear();localStorage.setItem('ht-onb','1');localStorage.setItem('heimtraining-seen','999');localStorage.setItem('__fbuser',JSON.stringify({uid:'u1',email:'a@b.de'}));localStorage.setItem('__fbadmin','1');localStorage.setItem('__fbstore',JSON.stringify(s))}",[st])
        else: pg.evaluate("([s])=>{localStorage.clear();localStorage.setItem('ht-onb','1');localStorage.setItem('heimtraining-seen','999');localStorage.setItem('ht-local','1');localStorage.setItem('heimtraining-v1',JSON.stringify(s))}",[D])
        lies=lambda: pg.evaluate("(()=>{const k=Object.keys(localStorage).filter(k=>/^heimtraining-v1/.test(k)&&localStorage.getItem(k)[0]==='{').sort();return Object.fromEntries(k.map(x=>[x,JSON.parse(localStorage.getItem(x))]))})()"); cl=lambda: pg.evaluate("JSON.parse(localStorage.getItem('__fbstore')||'{}')")
        pg.reload(); pg.wait_for_timeout(3500); A,Ac=lies(),cl(); va=pg.evaluate("document.querySelector('#view').innerText.length")
        stand['h']=V29; pg.reload(); pg.wait_for_timeout(4500); B,Bc=lies(),cl(); print(f'== {art}: Speicher',list(A),'->',list(B),'Text',va,'->',pg.evaluate("document.querySelector('#view').innerText.length"))
        for k in [x for x in A if not x.endswith(':pre')]:
            o=tief(A[k],B[k]); w=[x for x in o if x[0]!='neu']; print('  Gerät: Einträge',sum(len(m['e']) for m in A[k]['m'].values()),'->',sum(len(m['e']) for m in B[k]['m'].values()),'| verloren oder geändert:',w[:12],'| neu:',sorted({x[1] for x in o if x[0]=='neu'})[:14])
        if art=='Konto':
            o=[(d,x) for d in Ac if d.startswith('users/u1') for x in tief(Ac[d],Bc.get(d,{})) if x[0]!='neu']; print('  Cloud: Dokumente',len([d for d in Ac if d.startswith('users/u1')]),'->',len([d for d in Bc if d.startswith('users/u1')]),'| verloren oder geändert:',o[:10])
        # alle Reiter öffnen und einen Satz eintragen
        for t in ('today','plan','food','coach','stats'): pg.evaluate(f"document.querySelector('#nav [data-t={t}]').click()"); pg.wait_for_timeout(500)
        for r in ('koerper','analyse','training','fragen'): pg.evaluate("document.querySelector('#nav [data-t=coach]').click()"); pg.evaluate(f"document.querySelector('[data-a=ctab][data-k={r}]').click()"); pg.wait_for_timeout(400)
        pg.wait_for_timeout(1500); C=lies(); k=list(A)[0]; w=[x for x in tief(A[k],C[k]) if x[0]!='neu']; print('  nach allen Reitern verloren oder geändert:',w[:8]); 
        # zurück auf v27 (falls ein Gerät noch die alte Fassung offen hat)
        stand['h']=V27; pg.reload(); pg.wait_for_timeout(3000); F=lies(); print('  altes Gerät danach: Einträge',sum(len(m['e']) for m in F[k]['m'].values()),'| verloren:',[x for x in tief(A[k],F[k]) if x[0]=='weg'][:6]); print('  Fehler:',E[:4]); c.close()
    b.close()
