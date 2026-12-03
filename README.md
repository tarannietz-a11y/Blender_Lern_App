# Blender Lern App

Offline-first Desktop-Lernplattform für Blender unter Linux. Zielgruppe: Anfänger bis Fortgeschrittene. Oberfläche mit hellem und dunklem Theme.

## Funktionen im aktuellen Entwicklungsstand
- PySide6-App mit Übersicht, Kursbereich, Wissensdatenbank, Projekten und Einstellungen
- lokale SQLite-Fortschrittsspeicherung, Prüfversuche und einfache Erfolge
- importierbare Kurspakete im eigenen **.blcourse**-Format (ZIP + JSON-Manifest)
- Kurs 07: Motion Tracking und CGI in realen Videoaufnahmen (Grundlagen und erste Praxisaufgabe)
- .blend-Prüfung mit mehreren regelbasierten Prüftypen und gewichteter Punktezahl
- Blender-Addon als ZIP exportierbar; Live-Protokollierung bleibt bewusst opt-in
- optionale KI-Schnittstelle vorbereitet, standardmäßig deaktiviert
- AppImage-Buildskript mit PyInstaller und linuxdeploy

## Start
Python 3.11+, uv:
```bash
uv sync
uv run blender-lern-app
```
Tests: `uv run --with pytest pytest -q`

## .blcourse erstellen
Siehe [docs/COURSE_FORMAT.md](docs/COURSE_FORMAT.md). Ein Paket ist ein ZIP-Archiv mit `course.json`, `lessons/*.json` und optionalen Assets. Import prüft Pfade, IDs, Referenzen, Dateianzahl und entpackte Gesamtgröße. Inhalte werden nicht als Code ausgeführt.

## Blender-Addon
In Einstellungen auf **Blender-Addon als ZIP exportieren** klicken. In Blender über Edit → Preferences → Add-ons → Install from Disk installieren. Die Live-Protokollierung wird manuell gestartet; es gibt keine Videoaufnahme.

## AppImage
```bash
chmod +x packaging/build_appimage.sh
./packaging/build_appimage.sh
```
Benötigt uv und linuxdeploy. Das AppImage enthält die Lern-App, Inhalte und Add-on-Quelldateien. **Blender selbst wird nicht mitgeliefert**; für .blend-Prüfungen muss eine kompatible Blender-Version installiert sein. Der Build ist noch nicht auf allen Zielsystemen getestet.

## Grenzen / Status
Dies ist ein umfangreicher Entwicklungsstand, aber noch keine fertige Version 1.0. Der KI-Assistent ist nur als Schnittstelle vorbereitet; Quiz-Engine, Video-/Bild-Lernmedienverwaltung, vollständige Motion-Tracking-Prüfung, Projektordnerverwaltung, Live-IPC und automatische Updates benötigen weitere Implementierung. Eine .blend-Datei zeigt den Szenen-Endzustand, nicht lückenlos die Bedienhistorie. Live-Snapshots erfassen ebenfalls nicht jede Aktion.

Alle Lern- und Fortschrittsdaten bleiben lokal. Blender wird für Datei-Prüfungen mit `--disable-autoexec` gestartet. Unbekannte Dateien bleiben trotzdem nicht risikofrei.


## Entwicklungsnotiz
Die aktuelle Architektur wurde um den Kurskatalog, den lokalen Kursimport, das .blcourse-Format, zusätzliche Prüfregeln und den AppImage-Packaging-Pfad erweitert. Siehe `docs/COURSE_FORMAT.md` und `docs/ARCHITECTURE.md`.


## Lernengine (neu)
- Quizcenter mit Multiple-Choice-Fragen, unmittelbarer Auswertung und lokal gespeicherter Ergebnishistorie
- Shortcut-Trainer mit Selbsteinschätzung und zeitlich gestaffelter Wiederholung
- Lektionseditor für eigene Lerninhalte, Abschnitte, Aufgaben und Prüfkriterien
- Benutzerlektionen werden im lokalen Datenverzeichnis abgelegt und haben Vorrang vor gleichnamigen eingebauten Lektionen
- Erste Quizsammlung und Tastenkürzel-Datenbank sind offline enthalten

Quizfragen verwenden JSON mit id, title und questions. Jede Frage enthält eine ID, einen Fragetext, 2–4 Antwortoptionen, den nullbasierten Antwortindex und optional eine Erklärung.
