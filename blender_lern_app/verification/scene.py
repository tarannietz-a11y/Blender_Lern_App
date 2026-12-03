from __future__ import annotations
import json
import subprocess
from pathlib import Path

class VerificationError(RuntimeError):
    pass

def inspect_blend(blend_path: Path, blender_binary: str = "blender") -> dict:
    """Inspect a .blend file in background mode. Auto-execution of embedded scripts is disabled."""
    blend_path = blend_path.expanduser().resolve()
    if not blend_path.is_file() or blend_path.suffix.lower() != ".blend":
        raise VerificationError("Bitte eine vorhandene .blend-Datei auswählen.")
    script = Path(__file__).with_name("blender_inspect.py").resolve()
    command = [blender_binary, "--background", "--factory-startup", "--disable-autoexec",
               str(blend_path), "--python", str(script)]
    try:
        completed = subprocess.run(command, capture_output=True, text=True, timeout=90, check=False)
    except FileNotFoundError as exc:
        raise VerificationError("Blender wurde nicht gefunden. Bitte den Blender-Pfad in den Einstellungen setzen.") from exc
    except subprocess.TimeoutExpired as exc:
        raise VerificationError("Die Prüfung hat das Zeitlimit überschritten.") from exc
    marker = "BLENDER_LERN_APP_RESULT="
    payload = next((line[len(marker):] for line in completed.stdout.splitlines() if line.startswith(marker)), None)
    if completed.returncode != 0 or payload is None:
        detail = (completed.stderr or completed.stdout)[-1500:]
        raise VerificationError(f"Blender konnte die Datei nicht prüfen. {detail}")
    return json.loads(payload)

def evaluate_checks(scene: dict, checks: list[dict]) -> dict:
    objects = {obj["name"]: obj for obj in scene.get("objects", [])}
    results = []
    for check in checks:
        kind = check["type"]
        passed = False
        if kind == "object_exists":
            passed = check["name"] in objects
        elif kind == "object_count_at_least":
            passed = len(scene.get("objects", [])) >= int(check["count"])
        elif kind == "object_location":
            obj = objects.get(check["name"])
            if obj:
                axis = "xyz".index(check["axis"].lower())
                passed = abs(obj["location"][axis] - float(check["value"])) <= float(check.get("tolerance", 0.05))
        results.append({"label": check["label"], "passed": passed})
    passed_count = sum(item["passed"] for item in results)
    return {"passed": bool(results) and passed_count == len(results), "passed_count": passed_count,
            "total": len(results), "checks": results}
