#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
command -v uv >/dev/null || { echo "uv fehlt."; exit 1; }
command -v linuxdeploy >/dev/null || { echo "linuxdeploy fehlt. Siehe https://github.com/linuxdeploy/linuxdeploy/releases"; exit 1; }
uv sync --extra build
rm -rf build dist AppDir
uv run pyinstaller --noconfirm --clean --onefile --windowed --name blender-lern-app \
  --add-data "content:content" \
  --add-data "blender_lern_app/verification/blender_inspect.py:blender_lern_app/verification" \
  run.py
mkdir -p AppDir/usr/bin AppDir/usr/share/applications AppDir/usr/share/icons/hicolor/scalable/apps
cp dist/blender-lern-app AppDir/usr/bin/blender-lern-app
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
cp packaging/blender-lern-app.svg AppDir/usr/share/icons/hicolor/scalable/apps/blender-lern-app.svg
linuxdeploy --appdir AppDir --executable AppDir/usr/bin/blender-lern-app \
  --desktop-file AppDir/usr/share/applications/blender-lern-app.desktop \
  --icon-file AppDir/usr/share/icons/hicolor/scalable/apps/blender-lern-app.svg \
  --output appimage
