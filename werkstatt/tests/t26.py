# Nur noch Hilfe für t27, t28, t30 bis t35: build() baut Testdaten. Der alte Klicktest (Bereitschaft, Muskeln, Prognose in Version 16) ist weg, das prüfen heute w1, w2, t28 und neu33/coach.py
import json, time
from datetime import date, timedelta, datetime
today=date.today()
def build(best0,best1,sets_y,rep_y,sleep=8.0,goal=50,easy=False):
    es=[];n=0
    # 8 weeks, 3 sessions per week, best rises linearly, 3 sets at 80%
    for w in range(8,0,-1):
        for k,dd in enumerate((1,3,5)):
            d=today-timedelta(days=w*7-dd)
            if d>=today-timedelta(days=1): continue
            b=best0+(best1-best0)*((8-w)/8)
            for si in range(3):
                n+=1; v=int(round(b*(1.0 if si==0 else .8)))
                es.append({"id":f"e{n}","d":d.isoformat(),"x":"pu","v":v,"t":int(datetime.combine(d,datetime.min.time()).timestamp()*1000)+18*3600*1000,"p":"a0","f":2})
    y=today-timedelta(days=1)
    for si in range(sets_y):
        n+=1; es.append({"id":f"y{n}","d":y.isoformat(),"x":"pu","v":rep_y,"t":int(time.time()*1000)-20*3600*1000+si*60000,"p":"a0","f":2})
    months={}
    for e in es: months.setdefault(e["d"][:7],{"u":1,"e":[],"del":[]})["e"].append(e)
    chk={ (today-timedelta(days=i)).isoformat(): {"e":3,"s":3,"m":2,"h":sleep} for i in range(0,7)}
    plan={str(i):[{"id":"a0","x":"pu","sets":3,"target":12}] for i in range(7)}
    return json.dumps({"cfg":{"plan":plan,"chk":chk,"set":{"theme":"dark"},"prof":{"age":25,"h":176,"sex":"m"},"ex":[{"id":"pu","name":"Liegestütze","type":"reps","goal":goal},{"id":"su","name":"Sit-ups","type":"reps","goal":0},{"id":"pl","name":"Plank","type":"time","goal":0}],"u":1},"m":months})
# from pfad: bis hier lesen die anderen Tests
