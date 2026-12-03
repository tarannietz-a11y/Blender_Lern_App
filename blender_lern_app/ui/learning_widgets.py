from __future__ import annotations
import json,html
from pathlib import Path
from PySide6.QtCore import Qt
from PySide6.QtWidgets import *
from ..learning.engine import validate_quiz,grade_quiz
from ..learning.content import validate_lesson,save_lesson

class QuizDialog(QDialog):
    def __init__(self,quiz,store,parent=None):
        super().__init__(parent); self.quiz=validate_quiz(quiz); self.store=store; self.index=0; self.answers={}
        self.setWindowTitle(self.quiz["title"]); self.resize(650,430)
        layout=QVBoxLayout(self); self.counter=QLabel(); self.question=QLabel(); self.question.setWordWrap(True); self.options=QButtonGroup(self); self.option_buttons=[]
        layout.addWidget(self.counter); layout.addWidget(self.question)
        for i in range(4):
            button=QRadioButton(); self.options.addButton(button,i); self.option_buttons.append(button); layout.addWidget(button)
        self.feedback=QLabel(); self.feedback.setWordWrap(True); layout.addWidget(self.feedback)
        row=QHBoxLayout(); self.next=QPushButton("Weiter"); self.next.clicked.connect(self.advance); row.addStretch(); row.addWidget(self.next); layout.addLayout(row)
        self.render_question()
    def render_question(self):
        q=self.quiz["questions"][self.index]; self.counter.setText(f"Frage {self.index+1} von {len(self.quiz['questions'])}")
        self.question.setText(q["prompt"]); self.options.setExclusive(False)
        for i,b in enumerate(self.option_buttons):
            b.setVisible(i<len(q["options"])); b.setText(q["options"][i] if i<len(q["options"]) else ""); b.setChecked(self.answers.get(q["id"])==i)
        self.options.setExclusive(True); self.feedback.clear(); self.next.setText("Auswerten" if self.index==len(self.quiz["questions"])-1 else "Nächste Frage")
    def advance(self):
        q=self.quiz["questions"][self.index]; selected=self.options.checkedId()
        if selected<0: self.feedback.setText("Bitte wähle eine Antwort."); return
        self.answers[q["id"]]=selected
        if self.index<len(self.quiz["questions"])-1:
            self.index+=1; self.render_question(); return
        result=grade_quiz(self.quiz,self.answers); self.store.save_quiz_result(result)
        for b in self.option_buttons: b.hide()
        self.question.setText(f"Ergebnis: {result['correct']} von {result['total']} richtig ({result['score']} %)")
        lines=[]
        for d in result["details"]:
            lines.append(("✓ " if d["passed"] else "✗ ")+d["prompt"]+(("\n"+d["explanation"]) if d["explanation"] else ""))
        self.feedback.setText("\n\n".join(lines)); self.next.setText("Schließen"); self.next.clicked.disconnect(); self.next.clicked.connect(self.accept)

class LessonEditorDialog(QDialog):
    def __init__(self,parent=None,initial=None):
        super().__init__(parent); self.setWindowTitle("Lektionseditor"); self.resize(760,680)
        data=initial or {"id":"neue-lektion","title":"Neue Lektion","intro":"","sections":[{"heading":"Lerninhalt","body":"Erkläre hier das Thema."}],"task":{"instruction":"Beschreibe die Aufgabe."},"checks":[]}
        layout=QVBoxLayout(self); form=QFormLayout(); self.lesson_id=QLineEdit(data["id"]); self.title=QLineEdit(data["title"]); self.intro=QPlainTextEdit(data.get("intro",""))
        form.addRow("ID",self.lesson_id); form.addRow("Titel",self.title); form.addRow("Einführung",self.intro); layout.addLayout(form)
        self.sections=QPlainTextEdit(json.dumps(data.get("sections",[]),ensure_ascii=False,indent=2)); self.task=QPlainTextEdit(data.get("task",{}).get("instruction","")); self.checks=QPlainTextEdit(json.dumps(data.get("checks",[]),ensure_ascii=False,indent=2))
        layout.addWidget(QLabel("Abschnitte (JSON-Liste)")); layout.addWidget(self.sections); layout.addWidget(QLabel("Aufgabenbeschreibung")); layout.addWidget(self.task); layout.addWidget(QLabel("Prüfkriterien (JSON-Liste)")); layout.addWidget(self.checks)
        row=QHBoxLayout(); row.addStretch(); save=QPushButton("Lektion übernehmen"); save.clicked.connect(self.accept); cancel=QPushButton("Abbrechen"); cancel.clicked.connect(self.reject); row.addWidget(cancel); row.addWidget(save); layout.addLayout(row)
    def lesson(self):
        data={"id":self.lesson_id.text().strip(),"title":self.title.text().strip(),"intro":self.intro.toPlainText(),"sections":json.loads(self.sections.toPlainText()),"task":{"instruction":self.task.toPlainText()},"checks":json.loads(self.checks.toPlainText())}
        return validate_lesson(data)
