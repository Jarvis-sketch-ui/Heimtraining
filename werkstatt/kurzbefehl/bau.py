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

ergebnis = lambda u, name: {'Value': {'Type': 'ActionOutput', 'OutputUUID': u, 'OutputName': name}, 'WFSerializationType': 'WFTextTokenAttachment'}
teil = lambda name: {'Type': 'WFPropertyVariableAggrandizement', 'PropertyName': name}
iso = {'Type': 'WFDateFormatVariableAggrandizement', 'WFDateFormatStyle': 'ISO 8601', 'WFISO8601IncludeTime': True}
akt = lambda ident, **p: {'WFWorkflowActionIdentifier': 'is.workflow.actions.' + ident, 'WFWorkflowActionParameters': p}
wort = lambda items: {'Value': {'WFDictionaryFieldValueItems': items}, 'WFSerializationType': 'WFDictionaryFieldValue'}
feld = lambda k, v: {'WFItemType': 0, 'WFKey': text(k), 'WFValue': v}
unter = lambda k, items: {'WFItemType': 1, 'WFKey': text(k), 'WFValue': {'Value': wort(items), 'WFSerializationType': 'WFDictionaryFieldValue'}}

def suche(typ, tage, hoechstens, gruppe=None):
    u = U()
    f = {'Value': {'WFActionParameterFilterPrefix': 1, 'WFContentPredicateBoundedDate': False, 'WFActionParameterFilterTemplates': [
        {'Bounded': True, 'Operator': 4, 'Property': 'Type', 'Removable': False, 'Values': {'Enumeration': {'Value': typ, 'WFSerializationType': 'WFStringSubstitutableState'}}},
        {'Bounded': True, 'Operator': 1001, 'Property': 'Start Date', 'Removable': False, 'Values': {'Number': str(tage), 'Unit': 16}}]},
        'WFSerializationType': 'WFContentPredicateTableTemplate'}
    p = {'UUID': u, 'WFContentItemFilter': f, 'WFContentItemSortProperty': 'Start Date', 'WFContentItemSortOrder': 'Latest First', 'WFContentItemLimitEnabled': True, 'WFContentItemLimitNumber': hoechstens}
    if gruppe: p['WFHKSampleFilteringGroupBy'] = gruppe
    return u, akt('filter.health.quantity', **p)

def senden(adresse, inhalt, u=None):
    return akt('downloadurl', UUID=u or U(), WFURL=adresse, Advanced=True, ShowHeaders=False, WFHTTPMethod='PATCH', WFHTTPBodyType='JSON',
               WFJSONValues=wort([unter('fields', [unter('t', [feld('stringValue', inhalt)])])]))

def huelle(aktionen, fragen=()):
    return {'WFQuickActionSurfaces': [], 'WFWorkflowActions': aktionen, 'WFWorkflowClientVersion': '2605.0.5', 'WFWorkflowHasOutputFallback': False, 'WFWorkflowHasShortcutInputVariables': False,
            'WFWorkflowIcon': {'WFWorkflowIconGlyphNumber': 61440, 'WFWorkflowIconStartColor': 4282601983}, 'WFWorkflowImportQuestions': list(fragen), 'WFWorkflowInputContentItemClasses': ['WFStringContentItem'],
            'WFWorkflowMinimumClientVersion': 900, 'WFWorkflowMinimumClientVersionString': '900', 'WFWorkflowOutputContentItemClasses': [], 'WFWorkflowTypes': []}

NAME = 'Health Samples'
#        Kopfzeile, Name in Health (englisch, so heißt er in der Datei), Tage, höchstens, nach Tag zusammenfassen
# Zusammen höchstens 98: Ab 100 Health-Werten sperrt iOS das Senden, solange „Teilen großer Datenmengen erlauben“ aus ist.
WERTE = (('schlaf', 'Sleep', 2, 70, None), ('hrv', 'Heart Rate Variability', 2, 12, None), ('puls', 'Resting Heart Rate', 2, 2, None), ('atem', 'Respiratory Rate', 2, 10, None),
         ('schritte', 'Steps', 2, 2, 'Day'), ('minuten', 'Exercise Minutes', 2, 2, 'Day'))
assert sum(w[3] for w in WERTE) < 100
def uhr():
    a, t, r, k, g = U(), U(), U(), U(), U(); akts = [akt('gettext', UUID=a, WFTextActionText='')]; T = []
    for kopf, typ, tage, n, grp in WERTE:
        u, x = suche(typ, tage, n, grp); akts.append(x)
        T += [('\n' if T else '') + '#' + kopf + '\n', (u, NAME, [teil('Value')]), '\n|\n', (u, NAME, [teil('Start Date'), iso])]
        if kopf == 'schlaf': T += ['\n|\n', (u, NAME, [teil('End Date'), iso])]
    akts += [akt('gettext', UUID=t, WFTextActionText=text(*T)), senden(text((a, 'Text')), text((t, 'Text')), r),
             akt('getvalueforkey', UUID=k, WFDictionaryKey='error.message', WFInput=ergebnis(r, 'Contents of URL')),
             akt('conditional', GroupingIdentifier=g, WFControlFlowMode=0, WFCondition=100, WFInput={'Type': 'Variable', 'Variable': ergebnis(k, 'Dictionary Value')}),
             akt('notification', UUID=U(), WFNotificationActionTitle='Heimtraining: Das hat nicht geklappt', WFNotificationActionBody=text('Kopiere die Adresse in der App noch einmal und füge sie im Kurzbefehl ganz oben ein. Antwort vom Server: ', (k, 'Dictionary Value')), WFNotificationActionSound=False),
             akt('conditional', UUID=U(), GroupingIdentifier=g, WFControlFlowMode=2)]
    return huelle(akts, [{'ActionIndex': 0, 'Category': 'Parameter', 'DefaultValue': '', 'ParameterKey': 'WFTextActionText',
                          'Text': 'Füge hier die Adresse aus der Heimtraining-App ein. Sie steht im Coach unter Körper, Apple Watch verbinden.'}])

fest = lambda: huelle([senden('https://example.org/', text('#schlaf\nKern\n|\n2026-12-24T01:00:00+01:00\n|\nÄ "Zitat" 58,2'))])
if __name__ == '__main__':
    for n, w in (('uhr', uhr()), ('fest', fest())):
        with open(sys.argv[1] + '/' + n + '.shortcut', 'wb') as f: plistlib.dump(w, f, fmt=plistlib.FMT_BINARY)
