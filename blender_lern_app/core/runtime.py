from __future__ import annotations
import json,os
from pathlib import Path
from PySide6.QtWidgets import QApplication
def data_dir():
    p=Path(os.environ.get("BLENDER_LERN_APP_HOME",Path(os.environ.get("XDG_DATA_HOME",Path.home()/".local/share"))/"blender-lern-app")).expanduser(); p.mkdir(parents=True,exist_ok=True); return p
def courses_dir():
    p=data_dir()/"courses"; p.mkdir(parents=True,exist_ok=True); return p
class Settings:
    defaults={"theme":"system","blender_binary":"blender","ai_enabled":False,"language":"de"}
    def __init__(self): self.path=data_dir()/"settings.json"; self.values=dict(self.defaults); self.load()
    def load(self):
        try:
            d=json.loads(self.path.read_text()); self.values.update({k:v for k,v in d.items() if k in self.defaults})
        except (OSError,ValueError): pass
    def get(self,k): return self.values.get(k,self.defaults.get(k))
    def set(self,k,v):
        if k not in self.defaults: raise KeyError(k)
        self.values[k]=v; tmp=self.path.with_suffix(".tmp"); tmp.write_text(json.dumps(self.values,indent=2)); tmp.replace(self.path)
def apply_theme(app,theme):
    dark=theme=="dark"
    app.setStyleSheet(("QWidget{background:#191c22;color:#e8ebf0} QListWidget,QTextBrowser,QLineEdit,QComboBox{background:#252a33;border:1px solid #414958;padding:6px} QPushButton{background:#347fc4;color:white;padding:8px;border-radius:5px} QTabBar::tab{padding:9px;background:#252a33} QTabBar::tab:selected{background:#347fc4}") if dark else ("" if theme=="system" else "QWidget{background:#f4f6f9;color:#202630} QListWidget,QTextBrowser,QLineEdit,QComboBox{background:white;border:1px solid #d5dbe4;padding:6px} QPushButton{background:#2879bd;color:white;padding:8px;border-radius:5px} QTabBar::tab{padding:9px;background:#e4e9f0} QTabBar::tab:selected{background:#2879bd;color:white}"))
