# Essen per Foto und Wiederholungen zählen

Beides ist fertig und liegt in `ki/` (läuft auf dem Gerät, nichts wird hochgeladen). Diese Skripte braucht man nur, wenn das Modell geändert wird. Es sind Arbeitsskripte vom Bauen, ohne Trainingsbilder und Zwischendateien.

- Essen: SigLIP 2 (Apache 2.0) als `ki/modell-0` bis `modell-3`, dazu `kopf-1.onnx` für mehrere Lebensmittel auf einem Teller. Namen in `ki/liste2.json`, Vektoren in `ki/worte2.bin`. Gebaut mit `emb2.py`, `kopfonnx.py`, `baue.py`.
- Körperpunkte: MoveNet (Apache 2.0) als `ki/koerper.onnx`.
- Testbilder kamen aus Food-101 (`hol.py`), sie dürfen nicht ins öffentliche Repo.
