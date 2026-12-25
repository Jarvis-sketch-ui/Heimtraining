# Tagesvideo für TikTok, Instagram und YouTube

Stand: 25. Dezember 2026. Der Skill heißt `tagesvideo` und steht in `.claude/skills/tagesvideo/SKILL.md`. Du sagst „mach das Video für heute“, bekommst Video, Titelbild und Texte und lädst alles selbst mit Buffer hoch.

## Was herauskommt

- `python3 werkstatt/video/heute.py` baut das nächste Thema aus `werkstatt/video/themen.json` (36 Themen, vier Formate: App zeigen, Übung erklären, Tipp mit Quelle, 30 Tage).
- Ordner `werkstatt/aus/video/<Datum>-<Thema>/` (nicht in git): `video.mp4` (1080 × 1920, 30 Bilder je Sekunde), `titelbild.png`, `texte.md`.
- Alles entsteht auf diesem Rechner: App mit erfundenen Beispieldaten, eigene Figuren aus der App, Musik aus eigener Rechnung. Keine fremden Bilder, keine fremde Musik, keine echten Personen, keine Kosten.
- `werkstatt/video/gemacht.json` merkt sich, was schon dran war. Name, Adresse und Store-Hinweis stehen nur in `werkstatt/video/einstellungen.json`.
- Test: `python3 werkstatt/video/test.py` (etwa eine Minute). Jedes Thema in der App durchklicken: `--teil 1/3`, `--teil 2/3`, `--teil 3/3` (je etwa 4 Minuten, höchstens zwei gleichzeitig).

## Mindestalter

Nachgelesen am 25. Dezember 2026 auf den Seiten der Anbieter:

| Dienst | Alter | Seite |
|---|---|---|
| TikTok | ab 13 | tiktok.com/legal/page/eea/terms-of-service/en, Punkt 4.3 |
| Instagram | ab 13 | help.instagram.com/581066165581870, Punkt 4.1 |
| YouTube | ab 13, unter 18 nur mit Erlaubnis der Eltern | youtube.com/t/terms (geöffnet wurde die Fassung für die USA) |
| Google-Konto (für einen eigenen YouTube-Kanal) | in Deutschland ab 16 selbst verwaltet, darunter mit Eltern über Family Link | support.google.com/accounts/answer/1350409 |
| **Buffer** | **ab 18** | buffer.com/legal, „Terms of Service“, Punkt 2 |

**Wichtig:** Buffer verlangt 18 Jahre. Wer jünger ist, braucht einen Erwachsenen, dem das Buffer-Konto gehört, oder lädt direkt in den drei Apps hoch. Die Videos passen dort genauso.

## Eigenwerbung kennzeichnen

Die Videos werben für die eigene App. Darum steht in jedem Video und in jedem Text „Werbung für die eigene App“.

- **TikTok:** Eigenwerbung ist erlaubt, muss aber angegeben werden, sonst kann der Beitrag entfernt oder eingeschränkt werden. Vor dem Posten: Weitere Optionen, Offenlegung kommerzieller Inhalte einschalten, „Deine Marke“ wählen. Der Beitrag bekommt dann den Hinweis „Werbeinhalt“. Laut TikTok ändert das nichts daran, wie weit er verteilt wird. Geht auch nachträglich. (support.tiktok.com, „Promoting a brand, product, or service“)
- **Instagram:** Das Werkzeug für bezahlte Partnerschaften ist für Beiträge gedacht, für die man von einem anderen Unternehmen Geld oder Geschenke bekommt. Bei der eigenen App ist das nicht der Fall, also nicht nötig. Der Hinweis im Text bleibt. (help.instagram.com/1695974997209192)
- **YouTube:** Das Kästchen „bezahlte Werbung“ ist für bezahlte Produktplatzierungen, Sponsoren und Empfehlungen. Zu Werbung für ein eigenes Produkt sagt die Seite nichts Ausdrückliches. Der Hinweis in Video und Beschreibung bleibt. (support.google.com/youtube/answer/154235)
- **Buffer:** Beim Planen prüfen, ob sich die Angabe für TikTok dort einschalten lässt. Sonst nach dem Posten in TikTok nachholen. Die Hilfeseiten von Buffer ließen sich nicht öffnen (Sperre für automatische Zugriffe), das ist also nicht nachgelesen.
- **Gesetz:** Werbung muss als Werbung erkennbar sein (§ 5a Absatz 4 UWG, gesetze-im-internet.de). Der Leitfaden der Medienanstalten ließ sich nicht öffnen (Seite nicht gefunden). Das hier ist keine Rechtsberatung.

## Wo die Knöpfe der Apps liegen

Texte stehen in der sicheren Mitte: oben 220, unten 420 und rechts 140 Pixel bleiben frei von Text. Das Handy im Bild darf unten hineinragen, dort steht nichts, was man lesen muss.

## Offen

- Buffer: Der Connector in Claude ist begonnen, aber nicht abgeschlossen. Er wird für diesen Weg nicht gebraucht.
- Sobald Name oder Store feststehen: `einstellungen.json` ändern, mehr nicht.
