# Testfassung mit Zugriff auf innere Funktionen
import os; os.chdir(os.path.dirname(os.path.abspath(__file__)))  # klappt so aus jedem Ordner
s=open('./art.html').read(); m="if (document.visibilityState === 'visible') setTimeout(chk, 600); });\n}\n})();"; assert s.count(m)==1
n='readiness vital warnzeichen tagesZiel leistung wirkung formKurve uebungsCheck uebungsChecks schlafPlan balance wachstum insights coAntwort COF showUnlock hkText hkSchonen hkRein hkMerge normHk hkKey uhrSport loadsAll acwr recovery sleepOf chkOf isDrink trinkMl wDay trDay trItem fPush fDay nutGoals nutState FOODS portionen tellerListe addDays today parse ymd wd newId persist render normCfg cfgMerge fsZu fsAuf onSnap backup restoreData A S0 deloadAdvice aiContext uhrText hkExport muscleLoad capOf estMax holdReason coachGroups analyze demoFill WIRK mischP freiTag weckZeit fViele fSearch fTeile frRein FR rein openSheet board boardRows podium APPC'.replace(' S0','').split()
n+=' GER DRIN zutL gerName gerBund gerO essVor essV kurzH gesLeer'.split() # neu33/gerichte.py
n+=' planBau planMin PBAU FOK belastet SLAST schonend testWie testCard LIB'.split() # neu33/training.py
s=s.replace(m,m[:-5]+('window.__t = { '+', '.join(n)+', get S() { return S; }, set S(x) { S = x; C = null; }, neu() { C = null; }, ui };\n})();')); open('./int.html','w').write(s)
