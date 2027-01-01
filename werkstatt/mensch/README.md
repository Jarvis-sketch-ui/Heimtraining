# Die Person, die Übungen vormacht

`figur/figur.js` zeichnet den Körper (`figur/mensch.bin`, gebaut von `koerper.py` aus den freien Daten von MakeHuman, CC0; Muskeln aus BodyParts3D, CC BY 4.0, muss in der App bei den Quellen stehen). Haut, Haare und Muskelfasern sind Bilder (`haut-m/w`, `kopf-m/w`, `fasern.webp`). Die Bewegungen stehen hier in `b/*.js`, `fuegen.py` macht daraus `figur/bewegung.js` (auch `werkstatt/bauen.py` ruft es auf).

## Arbeiten

```
python3 werkstatt/mensch/fuegen.py                       # zusammenfügen, nach jeder Änderung
python3 werkstatt/mensch/schau.py pruefen klimm lieg     # rechnet alles durch, dauert eine Sekunde, Ziel: ok
cd werkstatt/mensch && python3 schau.py klimm /pfad/x.png seite=90 n=8 [falsch] [koerper=w]   # Filmstreifen ansehen
```
`HT_TEIL=1-zug python3 …schau.py …` nimmt nur diese Datei aus `b/` (frisch gelesen, ohne `fuegen.py`), so stören sich mehrere nicht.
Einzelne Haltung aus mehreren Richtungen (`dreh` 0 = von vorn, 90 = von ihrer linken Seite, 180 = von hinten):
`import schau; schau.bogen('x.png', [(None, dict(k='kr', h_='frei', dreh=80)), (None, dict(k='kr', h_='frei', dreh=20, koerper='w'))], 2, w=400, h=380, ohneMu=1)`

Die Prüfung ersetzt das Ansehen nicht. Immer beides, für Mann und Frau.

## Muskeln

`muskeln.txt` ist die einzige Stelle, an der steht, welche Muskeln bei welcher Übung arbeiten. Daraus macht `fuegen.py` die Farben am Körper, `bauen.py` die Schilder unter der Übung (`F3MU` in index.html). So passt beides immer zusammen. Ab .8 gilt ein Muskel als Hauptmuskel.

## Körper neu bauen

`python3 werkstatt/mensch/koerper.py <MakeHuman-Daten mpfb2> <MakeHuman-Zusätze> <BodyParts3D> [Zielordner]`, dauert etwa eine Minute. Die Quelldaten liegen nicht im Repo. Danach `python3 werkstatt/mensch/startbilder.py` für die Bilder auf der ersten Folie.
Die Drehpunkte der Gelenke müssen am ganzen Körper ohne Löcher gerechnet werden (`drehpunkte`), sonst reißt die Hose in der Hocke.

## Achsen und Winkel

y oben, z nach vorn (Blickrichtung im Stehen), x zu ihrer linken Seite. Meter, Boden = 0. Maße gelten für den Mann (1,82 m), für die Frau rechnen sich Abstände am Boden selbst um, Gerätehöhen bleiben.
Winkel **von der Seite gesehen, in der Welt, nicht zum Nachbarknochen**: 0 = nach vorn, 90 = nach oben, 180 = nach hinten, 270 = nach unten.
Rumpfwinkel = Richtung von der Hüfte zum Kopf: stehend 90, Bauchlage 0 (Kopf vorn), Rückenlage mit Kopf nach hinten 180, Handstand 270.

## Haltung

| Feld | Bedeutung |
|---|---|
| `b`, `r`, `k` | Becken, Brust, Kopf (Winkel). Unterschied `b` zu `r` = Rücken rund oder hohl |
| `sn`, `bd`, `dr`, `kd` | seitlich neigen, Becken, Brust, Kopf drehen |
| `a` | `[Oberarm, nach außen, Unterarm, nach außen]`, eigene Seite mit `aL`, `aR` |
| `bein` | `[Oberschenkel, nach außen, Unterschenkel, nach außen]`, `beinL`, `beinR`. Innen = negativ |
| `s` | Schulterblatt `[hoch, vor]` in Grad, runter = negativ |
| `x`, `d` | Bein nach außen drehen, freien Unterarm drehen |
| `g` | `[kippen, drehen, seitlich]` ganzer Körper, für Seitenlage |
| `hand` (`handL/R`) | fester Griff: `st(x, a)` Stange (a = 90 hängt darunter, 0 = liegt oben auf; `{um:1}` Untergriff), `bo(x, z, {d: Finger nach außen, a: gekippt, f:'breit'})` Boden, `ba(x, y, z)` Barren oder Griffe nach vorn, `{typ:'kante',p:[x,y,z],a}`, `{typ:'pfosten',p,a}`. `e:[x,y,z]` = wohin der Ellbogen zeigt |
| `fuss` (`fussL/R`) | frei: `'p'` gestreckt, `'l'` locker, `'h'` angezogen oder ein Winkel. Fest: `steht(x, z, außen)`, `ballen(x, z, Winkel)` (0 = Fuß flach, -78 = fast senkrecht auf den Zehen). `{hub:.1}` hebt beim Umsetzen |
| `von` | übernimmt alles von einer anderen Haltung |
| `anker` | was den Ort bestimmt: `H` Hände, `F` Füße (auch `HL`, `FR`), `B` Hüfte an `ort:[x,y,z]`, `S` Schultern an `ort`. Der andere Halt wird durch Beugen der Arme oder Beine erreicht |
| `vers` | Ort verschieben |
| `passe` | einpassen, damit es stimmt: Liste `[was dreht, was gelten soll, Wert, höchstens Grad]`. Drehen: `alles rumpf oberkoerper becken arme oberarme unterarme beine schenkel`. Gelten: `arm` (1 = ganz gestreckt, nimm .997), `lot` (Schwerpunkt Meter vor der Stütze, 0 = genau darüber), `schulter`, `huefte` (Höhe in Metern), `knie` (Knie liegt am Oberarm, Wert .5 bis .9 der Oberarmlänge) |
| `knieArm` | Oberschenkel zeigt genau zur Stelle am Oberarm (mit `passe knie`) |

Wird `passe` gebraucht, ist das fast immer besser als Winkel zu raten: Liegestütz oben `['alles','arm',.997]`, alles, was frei steht oder hängt, mit `lot`.

## Übung

```js
B.klimm = {
  ger: [['stange', { y: 2.45 }]],          // kissen{x,y,z,t} stange{y,z,b} barren{y,x,l} griffe{y,x,l,z} tisch{y,z,l} kiste{y,z,b,t} stuhl{y,z,r: Lehne -1 hinten, 1 vorn} wand{z,r} pfosten{x,z} sofa{z}
  sicht: [142, 4],                          // Kamera: Drehung und Neigung, so dass man das Wichtige sieht
  matte: [x, z, halbe Breite, halbe Länge], // nur wenn jemand liegt oder stützt
  h: { hang: {…}, oben: {…} },
  ab: [['hang', 0, 1.2, 0], ['oben', 1.2, .7, 1, 'schnell']],  // Haltung, Sekunden bis dahin, Sekunden halten, Schritt 0/1/2 der Anleitung in CX, Tempo ('schnell', 'gleich')
  zeig: [[0, 'handL', 'Schulterbreit greifen']],  // Schritt, Stelle, kurzer Text (höchstens 30 Zeichen, höchstens 2 je Schritt)
  falsch: { text: 'Du schwingst.', h: { oben: { … } }, zeig: [[1, 'knieL', 'Kein Schwung']], sicht: [90, 5] },
  rund: 1, weit: 2.2, lehnt: 1, eng: .3, tempo: 7
};
```
- Stellen für `zeig`: `kopf kinn blick hals brust ruecken unten bauch huefte po` und mit L oder R `schulter ellbogen hand finger knie oberschenkel ferse fuss zehen unterarm`.
- Haltungen ohne Halten dazwischen (0 Sekunden) laufen in einem Zug durch.
- Erste und letzte Haltung gleich = läuft endlos rund. Halteübungen: sauber hineingehen, 2 bis 3 Sekunden halten, sauber zurück.
- `lehnt` = Gleichgewicht nicht prüfen (Wand, Festhalten), `eng` = Körperteile berühren sich mit Absicht, `tempo` = schnelle Übung.
- `falsch` zeigt den häufigsten Fehler aus der App. Muss auf einen Blick zu erkennen sein, aber keine unmögliche Haltung.

## Worauf es ankommt

1. Es muss aussehen wie bei jemandem, der es wirklich kann: Gewicht über der Stütze, Arme gestreckt, wenn sie gestreckt sein sollen, Ellbogen und Knie in die richtige Richtung, Füße gestreckt, Blick richtig.
2. Nichts rutscht, springt, zuckt oder steckt im Boden, im Gerät oder in einem anderen Körperteil.
3. Tempo wie echt: runter langsamer als hoch, oben und unten kurz stehen.
4. Die Bewegung passt zu den drei Schritten in `CX` (index.html), das Zeigen ist kurz und ohne Fachwort.
