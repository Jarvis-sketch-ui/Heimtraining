from basis import *
D0=json.load(open('demo.json')); st={'test_users/u1/docs/cfg':D0['cfg']}
with sync_playwright() as p:
    n=Nutzer(p,'e','2026-12-25',store=st); n.heute('2026-12-25','12:00'); n.ev("()=>localStorage.setItem('heimtraining-seen','32')"); n.tab('food'); n.k('[data-a=fAdd]',500)
    for q in ['Kartoffeln mit Quark','Brot mit Käse','200 g Nudeln mit Tomatensoße','Müsli mit Milch','Reis und Hähnchen','Raclette mit Beilagen','Pizza','2 Brötchen mit Butter, 1 Ei','Spaghetti mit Hackfleischsoße','xyzabc mit qwert','Schokolade und Milch']:
        n.pg.fill('#fq',q); n.pg.wait_for_timeout(420); print(q,'=>',n.text('#fq-list')[:170].replace('\n','|'))
    print(n.F,n.ev('()=>window.__fehler')); n.zu()
