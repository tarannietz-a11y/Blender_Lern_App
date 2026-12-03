from __future__ import annotations
import json,re
from pathlib import Path
from typing import Any

def validate_lesson(data: Any) -> dict:
    required={"id","title","sections","task","checks"}
    if not isinstance(data,dict) or not required.issubset(data):
        raise ValueError("Lektion benötigt id, title, sections, task und checks.")
    for key in ("id","title"):
        if not isinstance(data[key],str) or not data[key].strip(): raise ValueError(f"{key} darf nicht leer sein.")
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,79}",data["id"]):
        raise ValueError("Die Lektions-ID darf nur Buchstaben, Zahlen, Punkt, Unterstrich und Bindestrich enthalten.")
    if not isinstance(data["sections"],list) or not isinstance(data["checks"],list):
        raise ValueError("sections und checks müssen Listen sein.")
    task=data["task"]
    if not isinstance(task,dict) or not isinstance(task.get("instruction"),str):
        raise ValueError("Aufgabe benötigt eine instruction.")
    for section in data["sections"]:
        if not isinstance(section,dict) or not isinstance(section.get("heading"),str) or not isinstance(section.get("body"),str):
            raise ValueError("Jeder Abschnitt benötigt heading und body.")
    allowed={"object_exists","object_count_at_least","object_type","object_location","object_scale","modifier_exists","material_exists","object_has_material","camera_exists","light_exists","render_engine"}
    for check in data["checks"]:
        if not isinstance(check,dict) or check.get("type") not in allowed or not isinstance(check.get("label"),str):
            raise ValueError("Jedes Prüfkriterium benötigt einen unterstützten type und ein label.")
    return data

def load_lesson(path: Path) -> dict:
    return validate_lesson(json.loads(path.read_text(encoding="utf-8")))

def save_lesson(path: Path, data: dict) -> Path:
    validate_lesson(data)
    path.parent.mkdir(parents=True,exist_ok=True)
    temp=path.with_suffix(path.suffix+".tmp")
    temp.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    temp.replace(path)
    return path
