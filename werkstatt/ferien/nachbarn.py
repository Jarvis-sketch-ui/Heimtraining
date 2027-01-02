"""Ferien für Österreich und Feiertage für Österreich und die Schweiz: python3 werkstatt/ferien/nachbarn.py
Holt die Daten bei openholidaysapi.org (ODbL) und gibt die Zeilen für FERIEN und FEIERN in index.html aus.
Schweizer Schulferien sind dort nur für wenige Kantone vollständig, darum trägt man sie in der App selbst ein (Frei bis)."""
import json, urllib.request, datetime as D
B = D.date(2026, 12, 1); BIS = D.date(2030, 9, 1); n = lambda s: (D.date.fromisoformat(s) - B).days; u = lambda l: [x['code'] for x in l.get('subdivisions', [])]
def b36(x):
    s = ''
    while True:
        x, r = divmod(x, 36); s = '0123456789abcdefghijklmnopqrstuvwxyz'[r] + s
        if not x: return s
def hol(art, land):
    L = []; a = D.date(2026, 12, 1)
    while a < BIS: z = min(a + D.timedelta(days=700), BIS); L += json.load(urllib.request.urlopen(f'https://openholidaysapi.org/{art}?countryIsoCode={land}&languageIsoCode=DE&validFrom={a}&validTo={z}', timeout=40)); a = z + D.timedelta(days=1)
    return [x for x in {x['id']: x for x in L}.values() if x.get('temporalScope') == 'FullDay']
def pack(I):
    M = []
    for a, b in sorted((max(0, a), b) for a, b in I if b >= 0):
        if M and a <= M[-1][1] + 1: M[-1][1] = max(M[-1][1], b)
        else: M.append([a, b])
    return ' '.join(b36(a) + ('-' + b36(b) if b > a else '') for a, b in M)
sch = hol('SchoolHolidays', 'AT'); LD = {'AT-BL': 'Burgenland', 'AT-KÄ': 'Kärnten', 'AT-NÖ': 'Niederösterreich', 'AT-OÖ': 'Oberösterreich', 'AT-SB': 'Salzburg', 'AT-SM': 'Steiermark', 'AT-TI': 'Tirol', 'AT-VA': 'Vorarlberg', 'AT-WI': 'Wien'}
print('FERIEN:', json.dumps({k: pack([(n(x['startDate']), n(x['endDate'])) for x in sch if x['nationwide'] or k in u(x)]) for k in LD}, ensure_ascii=False, separators=(',', ':')))
# Schweiz: nur was im ganzen Land oder in mindestens 20 Kantonen frei ist
OHNE = ('Neujahrstag', 'Auffahrt', 'Weihnachten')
F = {'AT': hol('PublicHolidays', 'AT'), 'CH': [x for x in hol('PublicHolidays', 'CH') if x['type'] == 'Public' and x['regionalScope'] != 'Local' and (x['nationwide'] or x['name'][0]['text'] in OHNE or len([c for c in u(x) if len(c) == 5]) >= 20) and not x['name'][0]['text'].startswith('Eidgen')]}
for l in F: print('  ', l, sorted({x['name'][0]['text'] for x in F[l]}))
print('FEIERN:', json.dumps({l: pack([(n(x['startDate']), n(x['endDate'])) for x in F[l]]) for l in F}, separators=(',', ':'))); print('bis', max(x['endDate'] for x in sch), {l: max(x['startDate'] for x in F[l]) for l in F})
