from pathlib import Path
import os

def app_data_dir() -> Path:
    base = os.environ.get("XDG_DATA_HOME")
    return Path(base) / "blender-lern-app" if base else Path.home() / ".local" / "share" / "blender-lern-app"
