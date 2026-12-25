from basis import *
import sys
D0=json.load(open('demo.json')); W=int(sys.argv[1]) if len(sys.argv)>1 else 360; dark=(sys.argv[2] if len(sys.argv)>2 else 'd')=='d'
st={'test_users/u1/docs/cfg':D0['cfg']}; st.update({'test_users/u1/docs/m-'+k:{'u':v['u'],'e':v['e'],'del':v['del']} for k,v in D0['m'].items()}); st['test_users/u1/docs/hk']=D0.get('hk')
with sync_playwright() as p:
    n=Nutzer(p,'Alle','2026-12-24',w=W,h=2300,dark=dark,store=st,scale=1.5); n.ev("()=>localStorage.setItem('__fbadmin','1')"); n.heute('2026-12-24','17:00'); L=[]
    for t in ('today','plan','food','coach','stats'):
        n.tab(t,900); n.pruef(t); L.append(n.shot(f'x_{t}'))
    for c in ('koerper','analyse','training','fragen'): n.tab('coach'); n.k(f'[data-a=ctab][data-k={c}]',900); n.pruef('coach '+c); L.append(n.shot(f'x_c{c}'))
    n.tab('stats'); print([x for x in n.ev("()=>[...document.querySelectorAll('#page [data-a=tab],#page [data-a=pseg]')].map(e=>e.dataset.a+' '+(e.dataset.t||e.dataset.k))")][:12])
    print(n.F); print(bogen(L,f'alle_{W}_{"d" if dark else "l"}',5,W,2300,.62)); n.zu()
