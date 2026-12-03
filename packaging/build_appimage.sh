#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
command -v uv >/dev/null || { echo "uv fehlt."; exit 1; }
command -v linuxdeploy >/dev/null || { echo "linuxdeploy fehlt (offizielles linuxdeploy AppImage benötigt)."; exit 1; }
uv sync --extra build
rm -rf build dist AppDir
uv run pyinstaller --noconfirm --clean --onedir --name blender-lern-app --add-data "content:content" --add-data "blender_lern_app/verification/blender_inspect.py:blender_lern_app/verification" --add-data "blender_addon:blender_addon" run.py
mkdir -p AppDir/usr/bin AppDir/usr/share/applications AppDir/usr/share/icons/hicolor/scalable/apps
cp -a dist/blender-lern-app/. AppDir/usr/bin/
cp packaging/blender-lern-app.svg AppDir/usr/share/icons/hicolor/scalable/apps/blender-lern-app.svg
cat > AppDir/usr/share/applications/blender-lern-app.desktop <<'DESKTOP'
[Desktop Entry]
Type=Application
Name=Blender Lern App
Comment=Blender Schritt für Schritt lernen
Exec=blender-lern-app
Icon=blender-lern-app
Categories=Education;Graphics;
Terminal=false
DESKTOP
linuxdeploy --appdir AppDir --executable AppDir/usr/bin/blender-lern-app --desktop-file AppDir/usr/share/applications/blender-lern-app.desktop --icon-file AppDir/usr/share/icons/hicolor/scalable/apps/blender-lern-app.svg --output appimage
echo "AppImage erstellt. Blender selbst bleibt eine separat installierte Anwendung."
