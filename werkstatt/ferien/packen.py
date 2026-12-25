# Zweiter Schritt nach ferien.py: packt die Tage klein. Ausgabe = die beiden Zeilen FERIEN und FEIER für index.html
import json,csv,datetime as D,re
B=D.date(2026,12,1); n=lambda s:(D.date.fromisoformat(s)-B).days
def b36(x):
    s=''; 
    while True:
        x,r=divmod(x,36); s='0123456789abcdefghijklmnopqrstuvwxyz'[r]+s
        if not x: return s
O=json.load(open('roh.json')); FER={}
for l,R in O.items():
    I=sorted({(max(0,n(a)),n(b)) for a,b,nm,sub,sc,ty,tg,gr in R if not gr or 'BBS' not in gr}); M=[]
    for a,b in I:
        if M and a<=M[-1][1]+1: M[-1][1]=max(M[-1][1],b)
        else: M.append([a,b])
    FER[l]=' '.join(b36(a)+('-'+b36(b) if b>a else '') for a,b in M)
P={}
for r in csv.DictReader(open('holidays.public.csv',encoding='utf-8-sig'),delimiter=';'):
    if r['StartDate']<'2026-12-01' or r['RegionalScope']=='Local': continue
    P.setdefault(r['Subdivisions'],[]).append(b36(n(r['StartDate'])))
print(len(json.dumps(FER)),P.keys(),max(b for l in O for a,b,*_ in O[l]))
print('const FERIEN = '+json.dumps(FER,separators=(',',':'))+';'); print('const FEIER = '+json.dumps({k:' '.join(v) for k,v in P.items()},separators=(',',':'))+';')
