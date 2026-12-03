from __future__ import annotations
import sys
from pathlib import Path
from PySide6.QtWidgets import QApplication
from .ui.main_window import MainWindow
from .storage.database import ProgressStore
from .core.runtime import Settings,apply_theme
def main():
    app=QApplication(sys.argv); app.setApplicationName("Blender Lern App"); app.setOrganizationName("BlenderLernApp")
    settings=Settings(); apply_theme(app,settings.get("theme"))
    base=Path(getattr(sys,"_MEIPASS",Path(__file__).resolve().parents[1]))
    window=MainWindow(ProgressStore.default(),base/"content"/"lessons",settings); window.show(); return app.exec()
if __name__=="__main__": raise SystemExit(main())
