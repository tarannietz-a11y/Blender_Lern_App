from __future__ import annotations

import sys
from pathlib import Path
from PySide6.QtWidgets import QApplication
from .ui.main_window import MainWindow
from .storage.database import ProgressStore

def main() -> int:
    app = QApplication(sys.argv)
    app.setApplicationName("Blender Lern App")
    app.setOrganizationName("BlenderLernApp")
    store = ProgressStore.default()
    window = MainWindow(store, Path(__file__).resolve().parents[1] / "content" / "lessons")
    window.show()
    return app.exec()

if __name__ == "__main__":
    raise SystemExit(main())
