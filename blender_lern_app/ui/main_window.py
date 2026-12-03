from __future__ import annotations
import json
import os
from pathlib import Path
from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import (QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, QListWidget,
    QLabel, QTextBrowser, QPushButton, QFileDialog, QMessageBox, QProgressBar, QSplitter)
from ..lessons.loader import load_lessons
from ..verification.scene import inspect_blend, evaluate_checks, VerificationError

class MainWindow(QMainWindow):
    def __init__(self, store, lessons_dir: Path):
        super().__init__()
        self.store = store
        self.lessons = load_lessons(lessons_dir)
        self.current = None
        self.live_log = Path(os.environ.get("BLENDER_LERN_APP_LOG", Path.home() / ".local/share/blender-lern-app/live-events.jsonl"))
        self.live_offset = 0
        self.live_timer = QTimer(self)
        self.live_timer.setInterval(600)
        self.live_timer.timeout.connect(self.poll_live_log)
        self.setWindowTitle("Blender Lern App")
        self.resize(1100, 720)
        root = QWidget(); layout = QHBoxLayout(root)
        splitter = QSplitter(Qt.Orientation.Horizontal)
        self.lesson_list = QListWidget()
        self.lesson_view = QTextBrowser()
        self.lesson_view.setOpenExternalLinks(True)
        side = QWidget(); side_layout = QVBoxLayout(side)
        self.progress = QProgressBar(); self.progress.setRange(0, max(1, len(self.lessons)))
        self.status = QLabel("Wähle links eine Lektion aus.")
        self.status.setWordWrap(True)
        self.verify_button = QPushButton(".blend-Datei überprüfen …")
        self.verify_button.clicked.connect(self.verify_file)
        self.live_button = QPushButton("Live-Prüfung starten")
        self.live_button.clicked.connect(self.toggle_live_monitor)
        side_layout.addWidget(QLabel("Lernfortschritt")); side_layout.addWidget(self.progress)
        side_layout.addWidget(self.status)
        side_layout.addWidget(self.live_button)
        side_layout.addStretch(); side_layout.addWidget(self.verify_button)
        splitter.addWidget(self.lesson_list); splitter.addWidget(self.lesson_view); splitter.addWidget(side)
        splitter.setSizes([220, 650, 230]); layout.addWidget(splitter); self.setCentralWidget(root)
        for lesson in self.lessons:
            state = self.store.get(lesson["id"])
            self.lesson_list.addItem(("✓ " if state["completed"] else "○ ") + lesson["title"])
        self.lesson_list.currentRowChanged.connect(self.show_lesson)
        self.refresh_progress()
        if self.lessons: self.lesson_list.setCurrentRow(0)

    def refresh_progress(self):
        completed = sum(self.store.get(x["id"])["completed"] for x in self.lessons)
        self.progress.setValue(completed)
        self.progress.setFormat(f"{completed}/{len(self.lessons)} Lektionen abgeschlossen")

    def show_lesson(self, index: int):
        if not 0 <= index < len(self.lessons): return
        self.current = self.lessons[index]
        parts = [f"<h1>{self.current['title']}</h1>", f"<p>{self.current.get('intro','')}</p>"]
        for section in self.current["sections"]:
            parts.append(f"<h2>{section['heading']}</h2><p>{section['body']}</p>")
        parts.append(f"<h2>Deine Aufgabe</h2><p>{self.current['task']['instruction']}</p>")
        parts.append("<p><b>Prüfkriterien:</b></p><ul>" + "".join(f"<li>{c['label']}</li>" for c in self.current["checks"]) + "</ul>")
        self.lesson_view.setHtml("".join(parts))
        state = self.store.get(self.current["id"])
        self.status.setText(f"Versuche: {state['attempts']} · " + ("Abgeschlossen" if state["completed"] else "Noch offen"))

    def verify_file(self):
        if not self.current:
            QMessageBox.information(self, "Keine Lektion", "Bitte zuerst eine Lektion auswählen."); return
        filename, _ = QFileDialog.getOpenFileName(self, "Blender-Projekt auswählen", str(Path.home()), "Blender-Dateien (*.blend)")
        if not filename: return
        try:
            scene = inspect_blend(Path(filename), self.current.get("blender_binary", "blender"))
            result = evaluate_checks(scene, self.current["checks"])
            self.store.record(self.current["id"], result)
        except (VerificationError, ValueError, OSError) as exc:
            QMessageBox.warning(self, "Prüfung fehlgeschlagen", str(exc)); return
        details = "\\n".join(("✓ " if x["passed"] else "✗ ") + x["label"] for x in result["checks"])
        QMessageBox.information(self, "Prüfergebnis", f"{result['passed_count']} von {result['total']} Kriterien erfüllt.\\n\\n{details}")
        self.refresh_progress()
        self.show_lesson(self.lesson_list.currentRow())

    def toggle_live_monitor(self):
        if not self.current:
            QMessageBox.information(self, "Keine Lektion", "Bitte zuerst eine Lektion auswählen."); return
        if self.live_timer.isActive():
            self.live_timer.stop()
            self.live_button.setText("Live-Prüfung starten")
            self.status.setText("Live-Prüfung beendet.")
            return
        self.live_log.parent.mkdir(parents=True, exist_ok=True)
        self.live_offset = self.live_log.stat().st_size if self.live_log.exists() else 0
        self.live_timer.start()
        self.live_button.setText("Live-Prüfung stoppen")
        self.status.setText("Warte auf Blender-Ereignisse. Aktiviere im Blender-Addon die Protokollierung.")

    def poll_live_log(self):
        if not self.live_log.exists() or not self.current:
            return
        try:
            with self.live_log.open("r", encoding="utf-8") as handle:
                handle.seek(self.live_offset)
                lines = handle.readlines()
                self.live_offset = handle.tell()
            for line in lines:
                try:
                    event = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if event.get("kind") != "scene_changed":
                    continue
                scene = {"objects": event.get("objects", [])}
                result = evaluate_checks(scene, self.current["checks"])
                self.status.setText(f"Live-Prüfung: {result['passed_count']}/{result['total']} Kriterien erfüllt.")
                if result["passed"]:
                    self.store.record(self.current["id"], result)
                    self.live_timer.stop()
                    self.live_button.setText("Live-Prüfung starten")
                    self.status.setText("Aufgabe live bestanden! Fortschritt wurde gespeichert.")
                    self.refresh_progress()
                    self.show_lesson(self.lesson_list.currentRow())
                    break
        except OSError as exc:
            self.status.setText(f"Live-Protokoll nicht lesbar: {exc}")
