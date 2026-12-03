from __future__ import annotations
import json,uuid,zipfile,os,html
from pathlib import Path
from PySide6.QtCore import Qt,QTimer,QUrl
from PySide6.QtWidgets import *
from PySide6.QtGui import QDesktopServices
from ..core.runtime import Settings,courses_dir
from ..courses.package import import_course,export_course
from ..verification.scene import inspect_blend,evaluate_checks,VerificationError
from ..learning.tools import achievements
from ..projects.manager import create_project_folder, project_manifest
from ..learning.engine import validate_quiz, review_schedule
from ..learning.content import save_lesson
from .learning_widgets import QuizDialog, LessonEditorDialog
class MainWindow(QMainWindow):
 def __init__(self,store,lessons_dir,settings=None):
    super().__init__(); self.store=store; self.lessons_dir=lessons_dir; self.settings=settings or Settings(); self.lessons=[]; self.current=None
    self.setWindowTitle("Blender Lern App"); self.resize(1240,820); self.tabs=QTabWidget(); self.setCentralWidget(self.tabs)
    self._dashboard(); self._courses(); self._quizzes(); self._trainer(); self._editor(); self._knowledge(); self._projects(); self._settings(); self.refresh()
    self.live_log=Path(os.environ.get('BLENDER_LERN_APP_LOG',Path.home()/'.local/share/blender-lern-app/live-events.jsonl')); self.live_offset=0
    self.live_timer=QTimer(self); self.live_timer.setInterval(600); self.live_timer.timeout.connect(self.poll_live_log)
 def _dashboard(self):
    w=QWidget(); l=QVBoxLayout(w); l.addWidget(QLabel("<h1>Blender Lern App</h1><p>Deine lokale Lernzentrale für 3D, Animation und VFX.</p>"))
    self.stats=QLabel(); self.bar=QProgressBar(); self.awards=QLabel(); l.addWidget(self.stats); l.addWidget(self.bar); l.addWidget(self.awards); l.addWidget(QLabel("Tipp: Importiere eigene Kurse als .blcourse oder starte mit den Grundlagen.")); self.tabs.addTab(w,"Übersicht")
 def _courses(self):
    w=QWidget(); l=QVBoxLayout(w); row=QHBoxLayout(); b=QPushButton("Kurs importieren (.blcourse)"); b.clicked.connect(self.import_course); row.addWidget(b); e=QPushButton("Kurs exportieren"); e.clicked.connect(self.export_selected_course); row.addWidget(e); self.live_button=QPushButton("Live-Prüfung starten"); self.live_button.clicked.connect(self.toggle_live); row.addWidget(self.live_button); row.addStretch(); l.addLayout(row)
    s=QSplitter(Qt.Orientation.Horizontal); self.lesson_list=QListWidget(); self.lesson_view=QTextBrowser(); side=QWidget(); v=QVBoxLayout(side); self.lesson_status=QLabel("Lektion wählen"); self.lesson_status.setWordWrap(True); self.verify=QPushButton(".blend-Datei überprüfen"); self.verify.clicked.connect(self.verify_file); v.addWidget(self.lesson_status); v.addStretch(); v.addWidget(self.verify); s.addWidget(self.lesson_list); s.addWidget(self.lesson_view); s.addWidget(side); s.setSizes([250,700,250]); l.addWidget(s); self.lesson_list.currentRowChanged.connect(self.show_lesson); self.tabs.addTab(w,"Kurse")
 def _quizzes(self):
    w=QWidget(); l=QVBoxLayout(w); l.addWidget(QLabel("<h2>Wissens-Quizze</h2><p>Teste dein Blender-Wissen und erhalte direkt eine Auswertung.</p>"))
    self.quiz_list=QListWidget(); self.quiz_info=QLabel("Wähle ein Quiz aus."); self.quiz_info.setWordWrap(True); b=QPushButton("Quiz starten"); b.clicked.connect(self.start_quiz); l.addWidget(self.quiz_list); l.addWidget(self.quiz_info); l.addWidget(b); self.tabs.addTab(w,"Quizcenter")
 def _trainer(self):
    w=QWidget(); l=QVBoxLayout(w); l.addWidget(QLabel("<h2>Shortcut-Trainer</h2><p>Trainiere Tastenkürzel mit Wiederholungen in wachsenden Abständen.</p>"))
    self.card=QLabel("Starte eine Trainingsrunde."); self.card.setWordWrap(True); self.card.setAlignment(Qt.AlignmentFlag.AlignCenter); self.card.setMinimumHeight(130); self.card.setStyleSheet("font-size:20px;padding:20px;")
    self.card_answer=QPushButton("Antwort anzeigen"); self.card_answer.clicked.connect(self.reveal_card); self.card_next=QPushButton("Nächste Karte"); self.card_next.clicked.connect(self.next_card)
    row=QHBoxLayout(); row.addWidget(self.card_answer); row.addWidget(self.card_next); l.addWidget(self.card); l.addLayout(row); self.tabs.addTab(w,"Shortcut-Trainer"); self.training_items=[]; self.training_index=-1; self.training_revealed=False; self.next_card()
 def _editor(self):
    w=QWidget(); l=QVBoxLayout(w); l.addWidget(QLabel("<h2>Kurs- und Lektionseditor</h2><p>Erstelle eigene Lektionen oder bearbeite vorhandene Inhalte. Prüfkriterien werden als JSON eingegeben.</p>"))
    row=QHBoxLayout(); new=QPushButton("Neue Lektion"); new.clicked.connect(self.new_lesson); edit=QPushButton("Ausgewählte Lektion bearbeiten"); edit.clicked.connect(self.edit_lesson); row.addWidget(new); row.addWidget(edit); l.addLayout(row); self.editor_status=QLabel("Eigene Lektionen werden lokal gespeichert."); l.addWidget(self.editor_status); l.addStretch(); self.tabs.addTab(w,"Kurseditor")
 def _knowledge(self):
    w=QWidget(); l=QVBoxLayout(w); self.search=QLineEdit(); self.search.setPlaceholderText("Blender-Tastenkürzel suchen …"); self.results=QTextBrowser(); self.search.textChanged.connect(self.search_shortcuts); l.addWidget(self.search); l.addWidget(self.results); self.tabs.addTab(w,"Wissensdatenbank")
 def _projects(self):
    w=QWidget(); l=QVBoxLayout(w)
    l.addWidget(QLabel("<h2>Projektverwaltung</h2><p>Organisiere deine Blender-Dateien lokal in eigenen Projektordnern.</p>"))
    row=QHBoxLayout()
    for label,slot in [("Neues Projekt","add_project"),("Vorhandenen Ordner hinzufügen","attach_project"),("Ordner öffnen","open_project"),("Notizen bearbeiten","edit_project_notes"),("Eintrag entfernen","remove_project")]:
     b=QPushButton(label); b.clicked.connect(getattr(self,slot)); row.addWidget(b)
    l.addLayout(row)
    split=QSplitter(Qt.Orientation.Horizontal); self.projects=QListWidget(); self.project_info=QTextBrowser()
    self.projects.currentRowChanged.connect(self.show_project_details); split.addWidget(self.projects); split.addWidget(self.project_info); split.setSizes([360,800]); l.addWidget(split)
    self.tabs.addTab(w,"Projekte")
 def _settings(self):
    w=QWidget(); l=QVBoxLayout(w); l.addWidget(QLabel("Darstellung")); self.theme=QComboBox(); self.theme.addItems(["system","light","dark"]); self.theme.setCurrentText(self.settings.get("theme")); self.theme.currentTextChanged.connect(self.change_theme); l.addWidget(self.theme); l.addWidget(QLabel("Blender-Programmdatei")); self.blender=QLineEdit(self.settings.get("blender_binary")); b=QPushButton("Pfad speichern"); b.clicked.connect(lambda:self.settings.set("blender_binary",self.blender.text().strip())); l.addWidget(self.blender); l.addWidget(b)
    addon=QPushButton("Blender-Addon als ZIP exportieren"); addon.clicked.connect(self.export_addon); l.addWidget(addon)
    l.addWidget(QLabel("KI-Assistent ist optional und aktuell deaktiviert. Alle Kernfunktionen arbeiten offline.")); l.addStretch(); self.tabs.addTab(w,"Einstellungen")
 def change_theme(self,value):
    self.settings.set("theme",value)
    from ..core.runtime import apply_theme
    apply_theme(QApplication.instance(),value)
 def export_addon(self):
    source=Path(__file__).resolve().parents[2]/"blender_addon"
    if not (source/"__init__.py").exists():
     source=Path(getattr(__import__("sys"),"_MEIPASS",Path(__file__).resolve().parents[2]))/"blender_addon"
    filename,_=QFileDialog.getSaveFileName(self,"Blender-Addon exportieren",str(Path.home()/"blender_lern_app_addon.zip"),"ZIP-Datei (*.zip)")
    if not filename:return
    try:
     with zipfile.ZipFile(filename,"w",zipfile.ZIP_DEFLATED) as z:
      for f in source.rglob("*"):
       if f.is_file(): z.write(f,Path("blender_lern_app_addon")/f.relative_to(source))
     QMessageBox.information(self,"Addon erstellt","Installiere die ZIP-Datei in Blender unter Edit → Preferences → Add-ons → Install from Disk.")
    except OSError as e: QMessageBox.warning(self,"Export fehlgeschlagen",str(e))
 def refresh(self):
    roots=[courses_dir(),self.lessons_dir.parent/"courses",self.lessons_dir]; self.lessons=[]; seen=set()
    for root in roots:
     if root.exists():
      for f in sorted(root.rglob("*.json")):
       try:
        d=json.loads(f.read_text(encoding="utf-8"))
        if {"id","title","sections","task","checks"}<=d.keys() and d["id"] not in seen: d["_source"]=str(f.parent); self.lessons.append(d); seen.add(d["id"])
       except (OSError,ValueError,TypeError): pass
    p=self.store.all_progress(); self.lesson_list.clear()
    for x in self.lessons: self.lesson_list.addItem(("✓ " if p.get(x["id"],{}).get("completed") else "○ ")+x["title"])
    done=sum(1 for x in p.values() if x["completed"]); self.stats.setText(f"{done} Lektionen abgeschlossen · {sum(x['attempts'] for x in p.values())} Prüfversuche · {len(self.lessons)} Lektionen verfügbar"); self.bar.setRange(0,max(1,len(self.lessons))); self.bar.setValue(min(done,len(self.lessons))); self.bar.setFormat(f"{done}/{len(self.lessons)} abgeschlossen"); self.awards.setText("Erfolge: "+(", ".join(achievements(p)) or "Noch keine"))
    self.quiz_list.clear()
    for qf in sorted((Path(__file__).resolve().parents[2]/"content"/"quizzes").glob("*.json")):
     try:
      q=validate_quiz(json.loads(qf.read_text(encoding="utf-8"))); self.quiz_list.addItem(q["title"])
     except (OSError,ValueError,TypeError): pass
    self.show_quiz_history()
    self.projects.clear()
    self.project_rows=self.store.projects()
    for pid,title,path,notes in self.project_rows: self.projects.addItem(title)
    if self.project_rows: self.projects.setCurrentRow(0)
    else: self.project_info.setHtml("<p>Noch keine Projekte angelegt.</p>")
 def _quiz_files(self):
    return sorted((Path(__file__).resolve().parents[2]/"content"/"quizzes").glob("*.json"))
 def start_quiz(self):
    row=self.quiz_list.currentRow(); files=self._quiz_files()
    if row<0 or row>=len(files): QMessageBox.information(self,"Quiz","Bitte ein Quiz auswählen."); return
    try: quiz=validate_quiz(json.loads(files[row].read_text(encoding="utf-8")))
    except (OSError,ValueError) as e: QMessageBox.warning(self,"Quiz nicht lesbar",str(e)); return
    QuizDialog(quiz,self.store,self).exec()
    self.show_quiz_history()
 def show_quiz_history(self):
    history=self.store.quiz_history(8)
    if not history:
     self.quiz_info.setText("Noch keine Quizversuche gespeichert."); return
    lines=[f"{qid}: {score:g}/{total:g} Punkte · {created}" for qid,score,total,created in history]
    self.quiz_info.setText("Letzte Ergebnisse:\\n"+"\\n".join(lines))
 def next_card(self):
    f=Path(__file__).resolve().parents[2]/"content"/"shortcuts.json"
    try: self.training_items=json.loads(f.read_text(encoding="utf-8"))
    except (OSError,ValueError): self.training_items=[]
    if not self.training_items: self.card.setText("Keine Trainingskarten vorhanden."); return
    self.training_index=(self.training_index+1)%len(self.training_items); self.training_revealed=False
    item=self.training_items[self.training_index]; self.card.setText(item["name"]+"\n\nWelches Tastenkürzel verwendest du?")
    self.card_answer.setText("Antwort anzeigen")
 def reveal_card(self):
    if not self.training_items:return
    item=self.training_items[self.training_index]
    if not self.training_revealed:
     self.card.setText(item["name"]+"\n\n"+item["keys"]+"\n"+item["description"]); self.training_revealed=True; self.card_answer.setText("Bewerten")
    else:
     quality,ok=QInputDialog.getInt(self,"Wiederholung bewerten","Wie sicher war die Antwort? (0 = gar nicht, 5 = sofort)",4,0,5)
     if ok:
      old=self.store.get_review(item["keys"]); schedule=review_schedule(old["repetitions"],old["interval_days"],old["ease"],quality)
      self.store.save_review(item["keys"],schedule); self.card.setText(f"Gespeichert. Nächste Wiederholung: {schedule['due_at']}")
      self.card_answer.setText("Antwort anzeigen"); self.training_revealed=False
 def new_lesson(self):
    dialog=LessonEditorDialog(self)
    if dialog.exec()!=QDialog.DialogCode.Accepted:return
    try:
     data=dialog.lesson(); path=courses_dir()/"personal"/"lessons"/(data["id"]+".json")
     if path.exists(): raise FileExistsError("Diese Lektions-ID existiert bereits.")
     save_lesson(path,data); self.editor_status.setText(f"Gespeichert: {path}"); self.refresh()
    except (ValueError,OSError,FileExistsError,json.JSONDecodeError) as e: QMessageBox.warning(self,"Lektion nicht gespeichert",str(e))
 def edit_lesson(self):
    if not self.current: QMessageBox.information(self,"Editor","Bitte zuerst eine Lektion im Kursbereich auswählen."); return
    dialog=LessonEditorDialog(self,self.current)
    if dialog.exec()!=QDialog.DialogCode.Accepted:return
    try:
     data=dialog.lesson(); path=courses_dir()/"personal"/"lessons"/(data["id"]+".json")
     save_lesson(path,data); self.editor_status.setText(f"Kopie gespeichert: {path}"); self.refresh()
    except (ValueError,OSError,json.JSONDecodeError) as e: QMessageBox.warning(self,"Lektion nicht gespeichert",str(e))
 def show_lesson(self,i):
    if not 0<=i<len(self.lessons): return
    self.current=self.lessons[i]; x=self.current; esc=html.escape; parts=[f"<h1>{esc(x['title'])}</h1><p>{esc(x.get('intro',''))}</p>"]
    for sec in x.get("sections",[]): parts.append(f"<h2>{esc(sec['heading'])}</h2><p>{esc(sec['body'])}</p>")
    parts.append(f"<h2>Aufgabe</h2><p>{esc(x['task']['instruction'])}</p><ul>"+"".join(f"<li>{esc(c['label'])}</li>" for c in x["checks"])+"</ul>"); self.lesson_view.setHtml("".join(parts)); st=self.store.get(x["id"]); self.lesson_status.setText(f"Versuche: {st['attempts']} · "+("Abgeschlossen" if st["completed"] else "Noch offen"))
 def export_selected_course(self):
    if not self.current:
     QMessageBox.information(self,"Hinweis","Bitte zuerst eine Kurslektion auswählen."); return
    root=Path(self.current.get("_source","")).parent
    if not (root/"course.json").is_file():
     QMessageBox.information(self,"Export nicht möglich","Diese Lektion gehört zu keinem eigenständigen Kurspaket."); return
    filename,_=QFileDialog.getSaveFileName(self,"Kurs exportieren",str(Path.home()/(root.name+".blcourse")),"Blender-Lernkurs (*.blcourse)")
    if not filename:return
    try: export_course(root,Path(filename)); QMessageBox.information(self,"Export abgeschlossen","Der Kurs wurde als .blcourse exportiert.")
    except (OSError,ValueError,KeyError) as e: QMessageBox.warning(self,"Export fehlgeschlagen",str(e))
 def toggle_live(self):
    if not self.current:
     QMessageBox.information(self,"Hinweis","Bitte zuerst eine Lektion auswählen."); return
    if self.live_timer.isActive():
     self.live_timer.stop(); self.live_button.setText("Live-Prüfung starten"); self.lesson_status.setText("Live-Prüfung beendet."); return
    self.live_log.parent.mkdir(parents=True,exist_ok=True); self.live_offset=self.live_log.stat().st_size if self.live_log.exists() else 0
    self.live_timer.start(); self.live_button.setText("Live-Prüfung stoppen")
    self.lesson_status.setText("Warte auf Blender-Addon. Aktiviere dort die lokale Protokollierung.")
 def poll_live_log(self):
    if not self.current or not self.live_log.exists(): return
    try:
     with self.live_log.open("r",encoding="utf-8") as f:
      f.seek(self.live_offset); lines=f.readlines(); self.live_offset=f.tell()
     for line in lines:
      try: event=json.loads(line)
      except ValueError: continue
      if event.get("kind")!="scene_changed": continue
      result=evaluate_checks({"objects":event.get("objects",[])},self.current["checks"])
      self.lesson_status.setText(f"Live-Prüfung: {result['passed_count']}/{result['total']} Kriterien · {result['score']} %")
      if result["passed"]:
       self.store.record(self.current["id"],result); self.live_timer.stop(); self.live_button.setText("Live-Prüfung starten")
       self.refresh(); self.lesson_status.setText("Live bestanden – Fortschritt gespeichert."); break
    except OSError as e: self.lesson_status.setText(f"Live-Protokoll nicht lesbar: {e}")
 def verify_file(self):
    if not self.current: QMessageBox.information(self,"Hinweis","Bitte eine Lektion auswählen."); return
    f,_=QFileDialog.getOpenFileName(self,".blend-Datei auswählen",str(Path.home()),"Blender-Dateien (*.blend)")
    if not f:return
    try:
     result=evaluate_checks(inspect_blend(Path(f),self.settings.get("blender_binary")),self.current["checks"]); self.store.record(self.current["id"],result)
    except (VerificationError,ValueError,KeyError,OSError) as e: QMessageBox.warning(self,"Prüfung fehlgeschlagen",str(e)); return
    QMessageBox.information(self,"Prüfergebnis",f"{result['score']} % — {result['passed_count']}/{result['total']} Kriterien"); self.refresh(); self.lesson_status.setText("Bestanden!" if result["passed"] else "Noch nicht bestanden. Prüfe die fehlenden Kriterien.")
 def import_course(self):
    f,_=QFileDialog.getOpenFileName(self,"Kurs importieren",str(Path.home()),"Blender-Lernkurs (*.blcourse)")
    if not f:return
    try: c=import_course(Path(f),courses_dir())
    except (ValueError,OSError,FileExistsError,KeyError) as e: QMessageBox.warning(self,"Import fehlgeschlagen",str(e)); return
    QMessageBox.information(self,"Kurs importiert",c["title"]); self.refresh()
 def search_shortcuts(self,q):
    f=Path(__file__).resolve().parents[2]/"content"/"shortcuts.json"
    try: items=json.loads(f.read_text(encoding="utf-8"))
    except (OSError,ValueError): items=[]
    m=[x for x in items if q.casefold() in (x["keys"]+x["name"]+x["description"]).casefold()]
    self.results.setHtml("<br>".join(f"<b>{x['keys']} — {x['name']}</b><br>{x['description']}" for x in m) or "Keine Treffer.")
 def selected_project(self):
    row=self.projects.currentRow()
    return self.project_rows[row] if 0<=row<len(getattr(self,"project_rows",[])) else None
 def show_project_details(self,row):
    item=self.selected_project()
    if not item: self.project_info.clear(); return
    pid,title,path,notes=item
    p=Path(path).expanduser() if path else None
    manifest=project_manifest(p) if p and p.is_dir() else {}
    blend_count=len(list(p.rglob("*.blend"))) if p and p.is_dir() else 0
    note_html=html.escape(notes).replace(chr(10),"<br>") or "Keine Notizen."
    self.project_info.setHtml(f"<h2>{html.escape(title)}</h2><p><b>Projekt-ID:</b> {html.escape(pid)}</p><p><b>Ordner:</b> {html.escape(str(p) if p else 'Nicht verknüpft')}</p><p><b>Blender-Dateien:</b> {blend_count}</p><p><b>Erstellt:</b> {html.escape(str(manifest.get('created_at','—')))}</p><h3>Notizen</h3><p>{note_html}</p>")
 def add_project(self):
    title,ok=QInputDialog.getText(self,"Neues Projekt","Projektname:")
    if not ok or not title.strip(): return
    parent=QFileDialog.getExistingDirectory(self,"Speicherort für Projektordner wählen",str(Path.home()))
    if not parent:return
    try:
     folder=create_project_folder(Path(parent),title.strip())
     self.store.save_project(uuid.uuid4().hex[:12],title.strip(),str(folder),"")
     self.refresh()
    except (OSError,ValueError) as e: QMessageBox.warning(self,"Projekt konnte nicht angelegt werden",str(e))
 def attach_project(self):
    folder=QFileDialog.getExistingDirectory(self,"Vorhandenen Blender-Projektordner auswählen",str(Path.home()))
    if not folder:return
    path=Path(folder).expanduser().resolve()
    title,ok=QInputDialog.getText(self,"Projekt hinzufügen","Anzeigename:",text=path.name)
    if not ok or not title.strip():return
    if any(Path(x[2]).expanduser().resolve()==path for x in self.store.projects() if x[2]):
     QMessageBox.information(self,"Bereits vorhanden","Dieser Ordner ist bereits als Projekt eingetragen."); return
    self.store.save_project(uuid.uuid4().hex[:12],title.strip(),str(path),""); self.refresh()
 def open_project(self):
    item=self.selected_project()
    if not item:return
    path=Path(item[2]).expanduser() if item[2] else None
    if not path or not path.is_dir(): QMessageBox.warning(self,"Ordner nicht verfügbar","Der Projektordner wurde nicht gefunden."); return
    QDesktopServices.openUrl(QUrl.fromLocalFile(str(path.resolve())))
 def edit_project_notes(self):
    item=self.selected_project()
    if not item:return
    pid,title,path,notes=item
    value,ok=QInputDialog.getMultiLineText(self,"Projekt-Notizen",f"Notizen für {title}:",notes)
    if ok:self.store.save_project(pid,title,path,value); self.refresh()
 def remove_project(self):
    item=self.selected_project()
    if not item:return
    pid,title,path,notes=item
    answer=QMessageBox.question(self,"Projekt entfernen",f"Nur den Eintrag '{title}' aus der App entfernen? Der Ordner und alle Dateien bleiben erhalten.")
    if answer==QMessageBox.StandardButton.Yes:
     self.store.delete_project(pid); self.refresh()
