#!/usr/bin/env python3
# Baut den Kurzbefehl „Heimtraining Uhr“. Er enthält keine persönlichen Daten, die Adresse wird beim Hinzufügen abgefragt.
import plistlib, uuid, sys
OBJ = '\ufffc'
U = lambda: str(uuid.uuid4()).upper()

def text(*teile):
    """Text mit Variablen: Zeichenkette oder (UUID, Name, [Zusätze])"""
    s, a = '', {}
    for t in teile:
        if isinstance(t, str): s += t
        else:
            v = {'Type': 'ActionOutput', 'OutputUUID': t[0], 'OutputName': t[1]}
            if len(t) > 2 and t[2]: v['Aggrandizements'] = t[2]
            a['{%d, 1}' % (len(s.encode('utf-16-le')) // 2)] = v; s += OBJ
    w = {'string': s}
    if a: w['attachmentsByRange'] = a
    return {'Value': w, 'WFSerializationType': 'WFTextTokenString'}

teil = lambda name: {'Type': 'WFPropertyVariableAggrandizement', 'PropertyName': name}
iso = {'Type': 'WFDateFormatVariableAggrandizement', 'WFDateFormatStyle': 'ISO 8601', 'WFISO8601IncludeTime': True}
akt = lambda ident, **p: {'WFWorkflowActionIdentifier': 'is.workflow.actions.' + ident, 'WFWorkflowActionParameters': p}
wort = lambda items: {'Value': {'WFDictionaryFieldValueItems': items}, 'WFSerializationType': 'WFDictionaryFieldValue'}
feld = lambda k, v: {'WFItemType': 0, 'WFKey': text(k), 'WFValue': v}
unter = lambda k, items: {'WFItemType': 1, 'WFKey': text(k), 'WFValue': {'Value': wort(items), 'WFSerializationType': 'WFDictionaryFieldValue'}}

def suche(typ, tage, gruppe=None):
    u = U()
    f = {'Value': {'WFActionParameterFilterPrefix': 1, 'WFContentPredicateBoundedDate': False, 'WFActionParameterFilterTemplates': [
        {'Bounded': True, 'Operator': 4, 'Property': 'Type', 'Removable': False, 'Values': {'Enumeration': {'Value': typ, 'WFSerializationType': 'WFStringSubstitutableState'}}},
        {'Bounded': True, 'Operator': 1001, 'Property': 'Start Date', 'Removable': False, 'Values': {'Number': str(tage), 'Unit': 16}}]},
        'WFSerializationType': 'WFContentPredicateTableTemplate'}
    p = {'UUID': u, 'WFContentItemFilter': f, 'WFContentItemSortProperty': 'Start Date', 'WFContentItemSortOrder': 'Oldest First'}
    if gruppe: p['WFHKSampleFilteringGroupBy'] = gruppe
    return u, akt('filter.health.quantity', **p)

def senden(adresse, inhalt):
    return akt('downloadurl', UUID=U(), WFURL=adresse, Advanced=True, ShowHeaders=False, WFHTTPMethod='PATCH', WFHTTPBodyType='JSON',
               WFJSONValues=wort([unter('fields', [unter('t', [feld('stringValue', inhalt)])])]))

def huelle(aktionen, fragen=()):
    return {'WFQuickActionSurfaces': [], 'WFWorkflowActions': aktionen, 'WFWorkflowClientVersion': '2605.0.5', 'WFWorkflowHasOutputFallback': False, 'WFWorkflowHasShortcutInputVariables': False,
            'WFWorkflowIcon': {'WFWorkflowIconGlyphNumber': 59841, 'WFWorkflowIconStartColor': 4251333119}, 'WFWorkflowImportQuestions': list(fragen), 'WFWorkflowInputContentItemClasses': ['WFStringContentItem'],
            'WFWorkflowMinimumClientVersion': 900, 'WFWorkflowMinimumClientVersionString': '900', 'WFWorkflowOutputContentItemClasses': [], 'WFWorkflowTypes': []}

NAME = 'Health Samples'
def uhr():
    a = U(); akts = [akt('gettext', UUID=a, WFTextActionText='')]
    T = []
    for kopf, typ, tage, grp in (('schlaf', 'Sleep', 7, None), ('hrv', 'Heart Rate Variability', 7, None), ('puls', 'Resting Heart Rate', 7, None), ('atem', 'Respiratory Rate', 3, None),
                                 ('schritte', 'Steps', 7, 'Day'), ('energie', 'Active Calories', 7, 'Day'), ('minuten', 'Exercise Minutes', 7, 'Day')):
        u, x = suche(typ, tage, grp); akts.append(x)
        T += [('\n' if T else '') + '#' + kopf + '\n', (u, NAME, [teil('Value')]), '\n|\n', (u, NAME, [teil('Start Date'), iso])]
        if kopf == 'schlaf': T += ['\n|\n', (u, NAME, [teil('End Date'), iso])]
    t = U(); akts.append(akt('gettext', UUID=t, WFTextActionText=text(*T)))
    akts.append(senden(text((a, 'Text')), text((t, 'Text'))))
    return huelle(akts, [{'ActionIndex': 0, 'Category': 'Parameter', 'DefaultValue': '', 'ParameterKey': 'WFTextActionText',
                          'Text': 'Füge hier die Adresse aus der Heimtraining-App ein. Du findest sie im Coach unter Apple Watch verbinden.'}])

def probe():
    """gleicher Aufbau ohne Health, schickt an einen Rechner im Test"""
    a, d, t = U(), U(), U()
    return huelle([akt('gettext', UUID=a, WFTextActionText='http://127.0.0.1:8899/v1/watch/abc?updateMask.fieldPaths=t&key=KEY'), akt('date', UUID=d, WFDateActionMode='Current Date'),
                   akt('gettext', UUID=t, WFTextActionText=text('#schlaf\nKern\nTief\n|\n', (d, 'Date', [iso]), '\n|\nÄ "Zitat" 58,2')), senden(text((a, 'Text')), text((t, 'Text')))])

def fest():
    return huelle([senden('https://example.org/', text('#schlaf\nKern\n|\n2026-12-24T01:00:00+01:00\n|\nÄ "Zitat" 58,2'))])

if __name__ == '__main__':
    for n, w in (('uhr', uhr()), ('probe', probe()), ('fest', fest())):
        with open(sys.argv[1] + '/' + n + '.shortcut', 'wb') as f: plistlib.dump(w, f, fmt=plistlib.FMT_BINARY)
        with open(sys.argv[1] + '/' + n + '.xml', 'wb') as f: plistlib.dump(w, f)
