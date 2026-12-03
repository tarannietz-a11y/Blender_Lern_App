from datetime import date
import pytest
from blender_lern_app.learning.engine import grade_quiz,review_schedule,validate_quiz
from blender_lern_app.learning.content import validate_lesson
def quiz():
 return {"id":"q","title":"Quiz","questions":[{"id":"a","prompt":"Frage?","options":["Nein","Ja"],"answer":1}]}
def test_quiz_grade():
 r=grade_quiz(quiz(),{"a":1}); assert r["passed"] and r["score"]==100
def test_quiz_wrong_answer():
 r=grade_quiz(quiz(),{"a":0}); assert not r["passed"] and r["correct"]==0
def test_invalid_quiz_rejected():
 d=quiz(); d["questions"][0]["answer"]=4
 with pytest.raises(ValueError): validate_quiz(d)
def test_review_schedule_is_deterministic():
 r=review_schedule(0,0,2.5,5,date(2026,1,1)); assert r["due_at"]=="2026-01-02" and r["repetitions"]==1
def test_lesson_schema():
 d={"id":"x","title":"X","sections":[],"task":{"instruction":"Do"},"checks":[]}
 assert validate_lesson(d)["id"]=="x"
