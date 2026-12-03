# .blcourse – Blender Lernkursformat v1

Eine .blcourse-Datei ist ein ZIP-Archiv mit UTF-8-Dateinamen und dem Manifest course.json.

```text
kurs.blcourse
├── course.json
├── lessons/01.json
└── assets/images/...
```

Manifest-Beispiel:
```json
{"format":"blcourse","format_version":1,"id":"mein-kurs","title":"Mein Kurs","version":"1.0.0","description":"Beschreibung","author":"Autor","lessons":[{"id":"lektion-01","file":"lessons/01.json"}]}
```

Lektionsdateien enthalten id, title, intro, sections, task und checks. Prüftypen werden durch die Verifikations-Engine festgelegt. Assets dürfen Bilder und Medien enthalten. Import prüft Formatversion, IDs, Referenzen, doppelte Einträge, absolute Pfade, Pfadtraversal, Dateianzahl und entpackte Gesamtgröße. Kursinhalte sind Daten, kein ausführbarer Python-Code. Add-ons werden niemals automatisch installiert.
