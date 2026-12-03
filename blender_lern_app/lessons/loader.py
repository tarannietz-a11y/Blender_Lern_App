from __future__ import annotations
import json
from pathlib import Path

def load_lessons(directory: Path) -> list[dict]:
    lessons = []
    for path in sorted(directory.glob("*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        if not {"id", "title", "sections", "task", "checks"} <= data.keys():
            raise ValueError(f"Ungültige Lektion: {path.name}")
        lessons.append(data)
    return lessons
