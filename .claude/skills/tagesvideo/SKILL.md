---
name: tagesvideo
description: Baut das fertige Hochkant-Video für heute (TikTok, Instagram Reels, YouTube Shorts) mit Titelbild, Texten und Hashtags zum Kopieren. Benutzen bei „mach das Video für heute“, „Tagesvideo“, „Video für TikTok“, „neues Reel“, „neuer Short“, „was kommt als nächstes Video“ oder „neue Video-Themen“.
---

# Tagesvideo

Der Nutzer bekommt jeden Tag ein fertiges Video und lädt es selbst mit Buffer hoch.
**Nie selbst hochladen**, auch nicht mit Buffer oder einem anderen Dienst. Keine bezahlten Dienste, keine fremde Musik, keine echten Personen.

## So geht es

1. **Thema wählen.** `python3 werkstatt/video/heute.py --liste` zeigt, was dran war und was kommt. Wünscht der Nutzer etwas Bestimmtes, nimm das passende Thema. Sonst kommt von selbst das nächste.
2. **Bauen**, etwa 2 bis 5 Minuten, am besten im Hintergrund:
   ```
   python3 werkstatt/video/heute.py            # nächstes Thema
   python3 werkstatt/video/heute.py kniebeuge  # bestimmtes Thema
   ```
   Ergebnis: `werkstatt/aus/video/<Datum>-<Thema>/` mit `video.mp4`, `titelbild.png` und `texte.md`. Das Programm misst Maße, Dauer, Bildrate und Lautstärke nach und trägt das Thema erst dann in `werkstatt/video/gemacht.json` ein.
3. **Selbst ansehen**, immer, bevor der Nutzer es sieht. Mindestens 8 Bilder aus dem fertigen Video:
   ```
   ffmpeg -v error -y -i video.mp4 -vf "fps=1/2,scale=360:-1,tile=5x3" -frames:v 1 <Ordner für Zwischendateien>/bogen.jpg
   ```
   Mit dem Read-Werkzeug öffnen. Abgeschnittener Text, leeres Handy, falsche App-Seite oder unlesbare Schrift: im Thema beheben und neu bauen (`--nochmal <Thema>`).
4. **Zeigen.** Video, Titelbild und `texte.md` im Chat schicken (SendUserFile), dazu ein Satz, worum es geht. Den Text für TikTok gleich mit in die Antwort schreiben, dann kann er ihn am iPhone kopieren.
5. **Hochladen macht der Nutzer.** Erinnere ihn beim ersten Mal an die Kennzeichnung als Eigenwerbung (steht in `docs/VIDEOS.md` und in `texte.md`).
6. `gemacht.json` sichern, sonst kommt dasselbe Thema morgen noch einmal. Videos gehören nicht in git.

Gefällt ihm ein Video nicht: ändern, mit `--nochmal <Thema>` neu bauen. Soll ein Thema wieder frei werden, den Eintrag aus `gemacht.json` löschen.

## Neue Themen

Alles steht in `werkstatt/video/themen.json`, die Reihenfolge dort ist die Reihenfolge der Tage. Sind weniger als 7 Themen offen, sag es dem Nutzer und schlag neue vor. Waren alle dran, fängt es mit dem ältesten wieder an.

Felder: `id` (kurz, ohne Umlaute), `format` (`app`, `uebung`, `tipp`, `verlauf`; bitte abwechseln), `farbe` (`blau`, `gruen`, `violett`, `orange`, `rot`), `name`, `szenen`, `text` (für die Beschreibung, am Ende eine Frage), `youtube` (Titel unter 100 Zeichen), `tags`, `quellen`. Dazu `abo` (`Plus` oder `Pro`), wenn die gezeigte Funktion ein Abo braucht. Welche das sind, steht in `index.html` bei `const FEAT`.

Szenen: Die erste hat `"art":"einstieg"` und einen Satz, der in 2 Sekunden neugierig macht. 3 bis 6 Szenen, zusammen 12 bis 30 Sekunden. Den Schluss mit Name und Adresse hängt das Programm an. `*Wort*` wird farbig. Sätze höchstens etwa 60 Zeichen.

| Was man sieht | Feld in der Szene |
|---|---|
| App | `"app":{"vor":[…],"tun":[…],"lupe":{"wahl":"…"}}`, leer `{}` heißt: es geht einfach weiter |
| Figur | `"figur":"knie"` (Kennungen aus `const CX` in `index.html`), gleiche `kette` heißt: Karte bleibt stehen, `halten` zeigt eine Uhr |
| Ring mit Zahl | `"zeigt":"ring","zahl":"79","danach":" %","einheit":"…","anteil":0.79` |
| Balken | `"zeigt":"balken","balken":[{"name":"…","wert":3,"text":"…"}]` |
| Liste | `"zeigt":"liste","punkte":["…"]` |
| Woche | `"zeigt":"woche","tage":[1,0,1,0,1,0,0]` |
| Kurve | `"reihe":"Liegestütze","beispiel":true` (30 Tage aus den Beispieldaten) oder `"zeigt":"kurve","werte":[[1,9],[3,11]],"einheit":"Sekunden","beispiel":true` |

Schritte in der App: `["seite","today|plan|cal|coach|food|stats|recs"]`, `["tipp","css|Text"]`, `["rolle","css|Text",Sekunden,Abstand oben]`, `["schreibe","css","Text"]`, `["warte",Sekunden]`, `["ruf",{"a":"…"}]`. `vor` läuft unsichtbar vorher, `tun` sieht man.

Schnell ansehen, ohne das ganze Video zu bauen: `python3 werkstatt/video/heute.py <Thema> --bilder`. Danach `python3 werkstatt/video/test.py`. Nach Änderungen an `index.html` auch alle Themen durchklicken: `--teil 1/3`, `2/3` und `3/3`, im Hintergrund, höchstens zwei gleichzeitig.

## Regeln für den Inhalt

- Fachliche Aussagen nur mit Quelle, die du selbst geöffnet hast: `quellen` mit `name`, `url`, `aussage` und `gelesen` (Datum). Kleine Studien klein nennen, nichts übertreiben.
- Keine Heilversprechen, keine Vorher-Nachher-Körper, nichts über Abnehmen um jeden Preis, nichts, was Hungern oder Training trotz Schmerzen gut findet.
- Nur Funktionen zeigen, die es wirklich gibt. Zahlen in der App sind Beispieldaten und werden so genannt.
- Name, Adresse, Store-Hinweis und feste Hashtags stehen nur in `werkstatt/video/einstellungen.json`. Ändert sich der Name, dort ändern. In `themen.json` nie den Namen der App schreiben.

## Wenn etwas nicht geht

- „In der App nicht gefunden“: Ein Knopf heißt jetzt anders. In `index.html` nachsehen und den Schritt im Thema anpassen.
- „Beispieldaten passen nicht mehr ganz“: Liste `TAUSCH` in `werkstatt/video/aufnahme.py` prüfen.
- Bauteile: `heute.py` (Ablauf), `aufnahme.py` und `uhr.js` (App Bild für Bild), `buehne.html` (Aussehen), `ton.py` (Musik).
