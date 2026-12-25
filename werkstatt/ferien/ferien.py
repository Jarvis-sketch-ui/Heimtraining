import csv,json,glob,datetime as D
O={}
for f in sorted(glob.glob('s_*.csv')):
    l=f[2:4].upper(); R=[]
    for r in csv.DictReader(open(f,encoding='utf-8-sig'),delimiter=';'):
        a,b=r['StartDate'],r['EndDate'] or r['StartDate']
        if b<'2026-12-01': continue
        sub=r.get('Subdivisions') or ''
        R.append((a,b,r.get('Name','')[:40],sub,r.get('RegionalScope',''),r.get('Type',''),r.get('Tags',''),r.get('Groups','')))
    O[l]=sorted(set(R))
for l in O: print(l,len(O[l]),O[l][-1][1],[x for x in O[l] if x[4]!='Regional' or (x[3] and x[3]!=l)][:3])
json.dump(O,open('roh.json','w'))
