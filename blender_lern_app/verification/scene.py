from __future__ import annotations
import json,subprocess
from pathlib import Path
class VerificationError(RuntimeError): pass
def inspect_blend(path:Path,blender_binary="blender"):
    path=path.expanduser().resolve()
    if not path.is_file() or path.suffix.lower()!=".blend": raise VerificationError("Bitte eine vorhandene .blend-Datei auswählen.")
    script=Path(__file__).with_name("blender_inspect.py").resolve()
    try: p=subprocess.run([blender_binary,"--background","--factory-startup","--disable-autoexec",str(path),"--python",str(script)],capture_output=True,text=True,timeout=120)
    except FileNotFoundError as e: raise VerificationError("Blender nicht gefunden. Prüfe den Programmpfad in den Einstellungen.") from e
    except subprocess.TimeoutExpired as e: raise VerificationError("Blender-Prüfung hat das Zeitlimit überschritten.") from e
    marker="BLENDER_LERN_APP_RESULT="; raw=next((x[len(marker):] for x in p.stdout.splitlines() if x.startswith(marker)),None)
    if p.returncode or raw is None: raise VerificationError((p.stderr or p.stdout)[-1800:])
    try: return json.loads(raw)
    except ValueError as e: raise VerificationError("Ungültiges Prüfergebnis von Blender.") from e
def evaluate_checks(scene,checks):
    objs={o.get("name"):o for o in scene.get("objects",[])}; mats={m for o in objs.values() for m in o.get("materials",[])}; results=[]
    for c in checks:
        kind=c.get("type"); obj=objs.get(c.get("name")); ok=False
        if kind=="object_exists": ok=obj is not None
        elif kind=="object_count_at_least": ok=len(objs)>=int(c["count"])
        elif kind=="object_type": ok=bool(obj and obj.get("type")==c["value"])
        elif kind in ("object_location","object_scale") and obj:
            key="location" if kind=="object_location" else "scale"; axis="xyz".index(c.get("axis","x").lower()); ok=abs(float(obj[key][axis])-float(c["value"]))<=float(c.get("tolerance",.05))
        elif kind=="modifier_exists" and obj: ok=c["modifier"] in obj.get("modifiers",[])
        elif kind=="material_exists": ok=c["material"] in mats
        elif kind=="object_has_material" and obj: ok=c["material"] in obj.get("materials",[])
        elif kind=="camera_exists": ok=any(o.get("type")=="CAMERA" for o in objs.values())
        elif kind=="light_exists": ok=any(o.get("type")=="LIGHT" for o in objs.values())
        elif kind=="render_engine": ok=scene.get("render_engine")==c["value"]
        results.append({"label":c.get("label",kind),"passed":bool(ok)})
    weights=[max(0,float(c.get("weight",1))) for c in checks]; total=sum(weights); score=round(100*sum(w for w,r in zip(weights,results) if r["passed"])/total,1) if total else 0
    count=sum(x["passed"] for x in results)
    return {"passed":bool(results) and count==len(results),"passed_count":count,"total":len(results),"score":score,"checks":results}
