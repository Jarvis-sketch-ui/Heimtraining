import json,urllib.request,concurrent.futures as cf,os,time
UA={'User-Agent':'Mozilla/5.0'}
def get(u,n=4,t=60):
    for i in range(n):
        try: return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=t).read()
        except Exception as e: err=e; time.sleep(1.5*(i+1))
    raise err
R=[]
def j(off): return json.loads(get(f'https://datasets-server.huggingface.co/rows?dataset=EduardoPacheco%2FFoodSeg103&config=default&split=validation&offset={off}&length=20'))
offs=list(range(0,2135,107))
with cf.ThreadPoolExecutor(3) as ex:
    for d in ex.map(j,offs):
        for r in d['rows']: R.append((r['row_idx'],r['row']['image']['src'],r['row']['label']['src'],r['row']['classes_on_image']))
def g(x):
    try:
        for k,u in (('jpg',x[1]),('png',x[2])):
            p=f'fs/{x[0]:05d}.{k}'
            if not os.path.exists(p): open(p,'wb').write(get(u))
        return 1
    except Exception as e: return 0
with cf.ThreadPoolExecutor(8) as ex: print(len(R),sum(ex.map(g,R)))
json.dump([[r[0],r[3]] for r in R],open('fs/klassen.json','w'))
