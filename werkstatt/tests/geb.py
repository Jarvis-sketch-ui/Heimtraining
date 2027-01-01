# Geburtsdatum eintragen: wer heute genau so alt ist (1. Januar). vor = 'ein' (Einrichtung) oder 'sh' (Profil)
JS = "([v,a])=>{const L=a===''?['','','']:['01','01',String(new Date().getFullYear()-a)];['gt','gm','gj'].forEach((k,i)=>{const e=document.querySelector('#'+v+'-'+k);e.value=L[i];e.dispatchEvent(new Event('input',{bubbles:true}))})}"
def geb(pg, alter, vor='ein'): pg.evaluate(JS, [vor, '' if alter in (None, '') else int(alter)])
