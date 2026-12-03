# Blender Lern App

Eine offlinefähige Lern-App für Blender-Grundkenntnisse unter Linux. Das Projekt kombiniert interaktive Lektionen, lokale Fortschrittsspeicherung und Aufgaben-Verifikation.

## Funktionen (v0.1)

- Desktop-Oberfläche mit PySide6
- Lektionen als erweiterbare JSON-Dateien
- Lokale Fortschrittsspeicherung mit SQLite
- Verifikation einer Aufgabe anhand einer `.blend`-Datei
- Blender-Addon als Grundlage für eine freiwillig aktivierbare Live-Protokollierung
- Prüfung von .blend-Dateien in Blender im Hintergrund mit `--disable-autoexec`

## Voraussetzungen

- Linux (getestet werden muss noch)
- Python 3.11+
- Blender 3.6+ für die Dateiprüfung
- uv

## Start aus dem Repository

```bash
uv sync
uv run blender-lern-app
```

Tests:

```bash
uv run --with pytest pytest
```

## Blender-Addon installieren

1. Den Ordner `blender_addon` als ZIP packen oder als Add-on-Verzeichnis bereitstellen.
2. In Blender unter **Edit → Preferences → Add-ons → Install from Disk** die ZIP-Datei auswählen.
3. Das Add-on aktivieren.
4. Im 3D-Viewport die Sidebar mit N öffnen und den Tab **Lernen** wählen.
5. Die Protokollierung nur bei Bedarf aktivieren und danach wieder stoppen.

Das Ereignisprotokoll liegt standardmäßig unter `~/.local/share/blender-lern-app/live-events.jsonl`. Es werden keine Bildschirmvideos aufgenommen. Die Live-Protokollierung ist ausdrücklich manuell und lokal.

## Verifikationsgrenzen

Eine .blend-Datei enthält normalerweise den aktuellen Szenenzustand, nicht die vollständige Bedienhistorie. Die Datei-Prüfung kann deshalb Endzustände (Objekte, Positionen, Materialien usw.) bewerten, aber nicht beweisen, welche Tastendrücke ausgeführt wurden. Das Add-on protokolliert ausgewählte Szenenänderungen und explizit instrumentierte Operatoren; es kann nicht jede Blender-Aktion lückenlos erfassen. Die Bewertung basiert daher primär auf überprüfbaren Ergebnissen.

## Sicherheit und Datenschutz

- Dateien werden lokal verarbeitet.
- Bei der Prüfung wird Blender mit `--disable-autoexec` gestartet; eingebettete automatische Skriptausführung wird damit deaktiviert.
- Unbekannte .blend-Dateien bleiben dennoch nicht völlig risikofrei. Verwende aktuelle Blender-Versionen und nur Dateien aus vertrauenswürdigen Quellen.
- Es gibt keine versteckte Aufnahme. Videoaufzeichnung ist derzeit nicht implementiert.

## Projektstatus

Früher Entwicklungsstand. Die erste Version enthält ein kleines Lektionensystem und eine grundlegende .blend-Prüfung. Live-Synchronisierung zwischen App und Add-on, weitere Lektionen, Einstellungen, barrierearme UI-Details und AppImage-Build sind nächste Ausbaustufen.
