# Nur noch Hilfe für t31, t34 und t35: Testdaten. Der alte Klicktest (Essen, Barcode, Supplements, Sicherung in Version 17) ist weg, das prüfen heute t31, sim/essen2.py, neu33/essen.py und neu33/daten.py
exec(open('t26.py').read().split("from pfad")[0])
import json
from pfad import sync_playwright
o=json.loads(build(15,28,5,20)); o["cfg"]["weight"]=[{"d":today.isoformat(),"kg":68}]
seed=json.dumps(o)
errs=[]
OFF={"status":1,"product":{"code":"4008400401621","product_name":"Testmüsli","brands":"Testmarke","nutriments":{"energy-kcal_100g":380,"proteins_100g":10,"carbohydrates_100g":60,"fat_100g":8},"serving_quantity":50,"serving_size":"50 g"}}
# with sync_playwright() as p: bis hier lesen die anderen Tests
