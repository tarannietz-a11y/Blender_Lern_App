from __future__ import annotations
import json
from pathlib import Path
from PySide6.QtCore import Qt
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
        self.verify_button = QPushButton(" .blend-Datei überprüfen … ")
        self.verify_button.clicked.connect(self.verify_file)
        side_layout.addWidget(QLabel("Lernfortschritt")); side_layout.addWidget(self.progress)
        side_layout.addWidget(self.status); side_layout.addStretch(); side_layout.addWidget(self.verify_button)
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
        self.progress.setValue(completed); self.progress.setFormat(f"{completed}/{len(self.lessons)} Lektionen abgeschlossen")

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
        details = "\n".join(("✓ " if x["passed"] else "✗ ") + x["label"] for x in result["checks"])
        QMessageBox.information(self, "Prüfergebnis", f"{result['passed_count']} von {result['total']} Kriterien erfüllt.\n\n{details}")
        self.refresh_progress()
        self.show_lesson(self.lesson_list.currentRow())
