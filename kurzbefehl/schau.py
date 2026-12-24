# Sucht in den Beschreibungen von Apples Kurzbefehle-App die Einträge der Aktionen, die der Kurzbefehl benutzt.
import os, plistlib, json, subprocess, sys, re
aus = sys.argv[1]; WUR = ['/System/Library/PrivateFrameworks/WorkflowKit.framework', '/System/Library/PrivateFrameworks/ContentKit.framework', '/System/Library/PrivateFrameworks/ActionKit.framework', '/System/Library/PrivateFrameworks/WorkflowUI.framework', '/System/Library/PrivateFrameworks/WorkflowEditor.framework', '/System/Applications/Shortcuts.app']
dat = [os.path.join(d, f) for w in WUR for d, _, fs in os.walk(w) for f in fs]
open(aus + '/dateien.txt', 'w').write('\n'.join(x for x in dat if not re.search(r'/(?!de|en|Base)[A-Za-z_-]+\.lproj/', x)))
SUCH = ['filter.health.quantity', 'downloadurl', 'actions.gettext', 'properties.health.quantity', 'health.quantity.log']
def lade(p):
    try: return plistlib.load(open(p, 'rb'))
    except Exception:
        try: return plistlib.loads(subprocess.run(['plutil', '-convert', 'xml1', '-o', '-', p], capture_output=True, timeout=20).stdout)
        except Exception: return None
def geh(o, pfad=()):
    yield pfad, o
    if isinstance(o, dict):
        for k, v in o.items(): yield from geh(v, pfad + (str(k),))
    elif isinstance(o, list):
        for i, v in enumerate(o): yield from geh(v, pfad + (str(i),))
with open(aus + '/aktionen.txt', 'w') as A, open(aus + '/deutsch.txt', 'w') as D:
    for p in dat:
        try: roh = open(p, 'rb').read()
        except Exception: continue
        if any(s.encode() in roh for s in SUCH):
            A.write(f'### {p} ({len(roh)})\n'); o = lade(p)
            if o is None: continue
            n = 0
            for pf, v in geh(o):
                if pf and any(pf[-1].endswith(s) for s in SUCH) and isinstance(v, dict) and n < 12: A.write('/'.join(pf) + '\n' + json.dumps(v, indent=1, ensure_ascii=False, default=str)[:9000] + '\n'); n += 1
        if p.endswith(('.loctable', '.strings')) and re.search(rb'Health|Start Date|Get Contents of', roh):
            o = lade(p)
            if not isinstance(o, dict): continue
            de = o.get('de') if isinstance(o.get('de'), dict) else o if '/de.lproj/' in p else None; en = o.get('en') if isinstance(o.get('en'), dict) else {}
            if not de: continue
            D.write(f'### {p}\n')
            for k, v in de.items():
                if isinstance(v, str) and re.search(r'Health|Start Date|End Date|Get Contents of|Heart|Sleep|Steps\b|Exercise Min|Active Cal|Active Energy|Respirat|Wrist|Group By|is in the last|Oldest First|Method$|Request Body|Import Question|Add Shortcut|When.*(Charger|Alarm)|Run Immediately', k + ' ' + str(en.get(k, ''))) and len(k) < 160: D.write(f'{k} = {v}\n')
