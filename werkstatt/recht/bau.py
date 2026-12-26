"""Macht aus texte.py die öffentlichen Seiten in recht/. Wird von bauen.py aufgerufen."""
import sys,os,re,hashlib,base64; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); from texte import *
Z=os.path.join(H,"..","..","recht","")
CSS=''':root{color-scheme:light dark;--g:#f5f6fa;--t:#15161c;--n:#565a68;--l:#d9dce6;--a:#0a5fd0;--k:#fff}@media(prefers-color-scheme:dark){:root{--g:#0b0d15;--t:#f1f2f6;--n:#a7abb9;--l:#2a2e3d;--a:#6db4ff;--k:#151824}}
*{box-sizing:border-box}html{-webkit-text-size-adjust:100%}body{margin:0;background:var(--g);color:var(--t);font:17px/1.6 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}main,header,footer{max-width:720px;margin:0 auto;padding:0 20px}header{padding-top:28px;padding-top:calc(28px + env(safe-area-inset-top,0px))}header a{color:var(--n);text-decoration:none;font-weight:600}h1{font-size:clamp(20px,7vw,38px);line-height:1.15;margin:18px 0 8px;letter-spacing:-.02em;overflow-wrap:break-word}h2{font-size:22px;line-height:1.3;margin:36px 0 8px}h3{font-size:18px;margin:24px 0 4px}p{margin:0 0 12px}ul,ol{margin:0 0 12px;padding-left:22px}li{margin:4px 0}a{color:var(--a)}a:focus-visible{outline:3px solid var(--a);outline-offset:3px;border-radius:4px}.kurz{background:var(--k);border:1px solid var(--l);border-radius:20px;padding:4px 20px 8px;margin:20px 0}.kurz h2{margin-top:16px}.wer,.form{border-left:4px solid var(--a);padding:2px 0 2px 16px;margin:8px 0 14px}.wer p,.form p{margin:4px 0}.tab{overflow-x:auto;margin:0 0 12px}table{border-collapse:collapse;width:100%;min-width:480px;font-size:15px}th,td{text-align:left;vertical-align:top;padding:8px 12px 8px 0;border-bottom:1px solid var(--l)}th{color:var(--n);font-weight:600}footer{margin-top:48px;padding-top:20px;padding-bottom:48px;border-top:1px solid var(--l);display:flex;flex-wrap:wrap;gap:8px 20px;font-size:15px}'''
# Die Angaben zur Person trägt der Betreiber in der Admin-App ein. Sie kommen beim Öffnen aus der Datenbank.
JS='''(()=>{const L=document.querySelectorAll('[data-wer]');if(!L.length)return;fetch('https://firestore.googleapis.com/v1/projects/heimtraining-d3218/databases/(default)/documents/config/app?mask.fieldPaths=imp').then(r=>{if(!r.ok&&r.status!==404)throw 0;return r.ok?r.json():null}).then(j=>{const f=j&&j.fields&&j.fields.imp&&j.fields.imp.mapValue&&j.fields.imp.mapValue.fields||{},w=k=>f[k]&&f[k].stringValue||'';if(!w('name')||!w('street')||!w('city')||!w('mail'))return;for(const e of L){const z=[w('name'),w('street'),w('city')];if(w('mail'))z.push('E-Mail: '+w('mail'));if(w('phone'))z.push('Telefon: '+w('phone'));if(e.dataset.wer){if(w('vat'))z.push('Umsatzsteuer: '+w('vat'));if(w('resp'))z.push('Verantwortlich für den Inhalt nach § 18 Abs. 2 MStV: '+w('resp'))}e.textContent='';for(const t of z){const p=document.createElement('p');p.textContent=t;e.append(p)}}}).catch(()=>{for(const e of L)e.innerHTML='<p>Name und Anschrift konnten gerade nicht geladen werden. Bitte lade die Seite neu.</p>'})})()'''
H="'sha256-"+base64.b64encode(hashlib.sha256(JS.encode()).digest()).decode()+"'"
def seite(k,t,b):
    fuss=''.join(f'<a href="{x}.html"{" aria-current=page" if x==k else ""}>{n.replace("Nutzungsbedingungen (AGB)","AGB").replace("erklärung","")}</a>' for x,n,_ in SEITEN)
    return f'''<!doctype html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; script-src {H}; connect-src https://firestore.googleapis.com; img-src 'self'; base-uri 'none'; form-action 'none'">
<meta name="referrer" content="no-referrer">
<title>{t} · Heimtraining</title>
<style>{CSS}</style>
</head>
<body>
<header><a href="../">Heimtraining</a><h1>{t}</h1></header>
<main>{b}</main>
<footer>{fuss}</footer>
<script>{JS}</script>
</body>
</html>
'''
for k,t,b in SEITEN:
    assert '—' not in b and '–' not in b,k; open(Z+k+'.html','w',encoding='utf-8').write(seite(k,t,b))
print([ (k,len(re.sub('<[^>]+>','',b).split())) for k,_,b in SEITEN])
