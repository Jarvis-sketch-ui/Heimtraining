import json,urllib.request,concurrent.futures as cf,os
os.makedirs('img',exist_ok=True); UA={'User-Agent':'Mozilla/5.0'}
def j(off):
    for _ in range(4):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(f'https://datasets-server.huggingface.co/rows?dataset=ethz%2Ffood101&config=default&split=validation&offset={off}&length=6',headers=UA),timeout=40))
        except Exception as e: err=e
    print(off,err)
R=[]
with cf.ThreadPoolExecutor(4) as ex:
    for d in ex.map(j,range(40,25250,250)):
        if not d: continue
        N=d['features'][1]['type']['names']
        for r in d['rows']: R.append((N[r['row']['label']],r['row_idx'],r['row']['image']['src']))
def g(x):
    p=f'img/{x[0]}__{x[1]}.jpg'
    try: open(p,'wb').write(urllib.request.urlopen(urllib.request.Request(x[2],headers=UA),timeout=40).read()); return 1
    except Exception as e: return 0
with cf.ThreadPoolExecutor(8) as ex: print(len(R),sum(ex.map(g,R)))
print(len({r[0] for r in R}))
