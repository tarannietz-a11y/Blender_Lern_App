from __future__ import annotations
from datetime import date, timedelta
from typing import Any

def validate_quiz(data: Any) -> dict:
    if not isinstance(data, dict) or not isinstance(data.get("id"), str) or not data["id"].strip():
        raise ValueError("Quiz benötigt eine ID.")
    if not isinstance(data.get("title"), str) or not isinstance(data.get("questions"), list) or not data["questions"]:
        raise ValueError("Quiz benötigt einen Titel und mindestens eine Frage.")
    seen=set()
    for q in data["questions"]:
        if not isinstance(q, dict) or not isinstance(q.get("id"), str) or q["id"] in seen:
            raise ValueError("Fragen benötigen eindeutige IDs.")
        seen.add(q["id"])
        options=q.get("options")
        if not isinstance(q.get("prompt"), str) or not isinstance(options, list) or not 2 <= len(options) <= 4:
            raise ValueError("Jede Frage benötigt einen Text und mindestens zwei Antworten.")
        if not isinstance(q.get("answer"), int) or not 0 <= q["answer"] < len(options):
            raise ValueError("Ungültiger Antwortindex.")
        if not all(isinstance(x,str) for x in options):
            raise ValueError("Antwortoptionen müssen Texte sein.")
    return data

def grade_quiz(quiz: dict, answers: dict[str,int]) -> dict:
    validate_quiz(quiz)
    details=[]
    for q in quiz["questions"]:
        selected=answers.get(q["id"])
        ok=selected == q["answer"]
        details.append({"question_id":q["id"],"prompt":q["prompt"],"selected":selected,"correct":q["answer"],"passed":ok,"explanation":q.get("explanation","")})
    correct=sum(x["passed"] for x in details)
    total=len(details)
    return {"quiz_id":quiz["id"],"score":round(correct/total*100,1),"correct":correct,"total":total,"passed":correct==total,"details":details}

def review_schedule(repetitions: int, interval_days: int, ease: float, quality: int, today: date|None=None) -> dict:
    if not 0 <= quality <= 5: raise ValueError("Qualität muss zwischen 0 und 5 liegen.")
    if repetitions < 0 or interval_days < 0: raise ValueError("Wiederholungswerte dürfen nicht negativ sein.")
    if quality < 3:
        repetitions, interval_days = 0, 1
    else:
        interval_days = 1 if repetitions == 0 else 6 if repetitions == 1 else max(1, round(interval_days*ease))
        repetitions += 1
    ease=max(1.3, ease + 0.1 - (5-quality)*(0.08+(5-quality)*0.02))
    due=(today or date.today())+timedelta(days=interval_days)
    return {"repetitions":repetitions,"interval_days":interval_days,"ease":round(ease,3),"due_at":due.isoformat()}
