exec(open('t.py').read().split("ok=lambda")[0]); import subprocess,time,sys
ok=lambda n,x,i='':print(('ok   ' if x else 'FEHLER ')+n,str(i)[:170])
saat=lambda *a: subprocess.run(['node','saat.mjs',*a],cwd='../regeln',capture_output=True)
saat(); F=lambda t,**k:f({'frage':'Hallo',**k},t)
for t,e in (('gut',200),('zwei',200),('drei',403),('vier',403),('abgelaufen',403),('admin',200)): a=F(t); ok(f'{t}: {e}',a[0]==e,a[:2])
a=F('gut',test=1); ok('Testseite nur Admin',a[0]==403 and 'pro' in a[1],a); a=F('admin',test=1); ok('Testseite Admin',a[0]==200,a[0])
a=f({'frage':'ich will nicht mehr leben'},'drei'); ok('Hilfe auch ohne Pro',a[0]==200 and '116 111' in a[1])
saat('aus'); time.sleep(.3); a=F('gut'); ok('selbst eingetragenes Abo zählt ohne Testmodus nicht',a[0]==403,a); a=F('zwei'); ok('Geschenk zählt weiter',a[0]==200,a[0])
saat('plus'); a=F('vier'); ok('freigegeben ab Plus',a[0]==200,a[0]); a=F('drei'); ok('kostenlos bleibt gesperrt',a[0]==403); saat()
