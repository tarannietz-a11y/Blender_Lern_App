# Blender Lern App

Eine offlinefähige Lern-App für Blender-Grundkenntnisse unter Linux. Das Projekt kombiniert Lektionen, lokale Fortschrittsspeicherung und Aufgaben-Verifikation.

## Aktueller Stand (v0.1)

- PySide6-Desktop-Oberfläche
- Lektionen als erweiterbare JSON-Dateien
- Lokale Fortschrittsspeicherung mit SQLite
- Verifikation einer Aufgabe anhand einer .blend-Datei
- Blender-Addon für freiwillige lokale Szenenänderungs-Protokollierung
- Hintergrundprüfung mit `--disable-autoexec`

## Start

Voraussetzungen: Python 3.11+, uv und PySide6 (wird von uv installiert).

```bash
uv sync
uv run blender-lern-app
```

Tests: `uv run --with pytest pytest`

## Add-on installieren

In Blender: **Edit → Preferences → Add-ons → Install from Disk**. Wähle eine ZIP des Ordners `blender_addon`, aktiviere das Add-on und öffne im 3D-Viewport mit **N** die Sidebar und den Tab **Lernen**. Die Protokollierung muss manuell gestartet werden. Starte in der App zusätzlich **Live-Prüfung starten**. Die App liest danach neue Szenen-Snapshots aus dem lokalen Protokoll und vergleicht sie mit den Kriterien der aktuellen Lektion. Die Live-Prüfung endet automatisch, sobald alle Kriterien erfüllt sind.

Standard-Logdatei: `~/.local/share/blender-lern-app/live-events.jsonl`. Es werden keine Bildschirmvideos aufgenommen.

## AppImage bauen

Build-Werkzeuge: `uv`, `linuxdeploy` und eine passende linuxdeploy-AppImage-Version. Danach:

```bash
chmod +x packaging/build_appimage.sh
./packaging/build_appimage.sh
```

Der Build muss auf einer kompatiblen Linux-Umgebung ausgeführt und getestet werden. Ein erfolgreiches Erzeugen einer AppImage-Datei ist noch nicht durch CI bestätigt.

## Verifikationsgrenzen

Eine .blend-Datei enthält normalerweise den aktuellen Szenenzustand, nicht die vollständige Bedienhistorie. Die Datei-Prüfung bewertet Endzustände (Objekte, Positionen, Materialien usw.). Das Add-on protokolliert ausgewählte Szenenänderungen, kann aber nicht jede Blender-Aktion lückenlos erfassen. Deshalb bewertet die App konkrete überprüfbare Ergebnisse statt eine vollständige Tastatur-/Maus-Historie vorzutäuschen.

## Datenschutz und Sicherheit

Alle Daten bleiben lokal. Die App startet Blender für die Dateiprüfung mit `--disable-autoexec`, um automatische Ausführung eingebetteter Skripte zu verhindern. Unbekannte .blend-Dateien sind dennoch nicht völlig risikofrei; verwende eine aktuelle Blender-Version und vertrauenswürdige Dateien. Es gibt keine versteckte Aufnahme.
