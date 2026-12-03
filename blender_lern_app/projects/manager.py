from __future__ import annotations
import json,re
from datetime import datetime,timezone
from pathlib import Path

def safe_slug(name:str)->str:
    slug=re.sub(r"[^a-zA-Z0-9._-]+","-",name.strip()).strip(".-_").lower()
    if not slug: raise ValueError("Der Projektname enthält keinen verwendbaren Dateinamen.")
    return slug[:64]

def project_manifest(folder:Path)->dict:
    path=folder/".blender-lern-app"/"project.json"
    try:
        data=json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data,dict) else {}
    except (OSError,ValueError):
        return {}

def create_project_folder(parent:Path,title:str)->Path:
    if not title.strip(): raise ValueError("Bitte einen Projektnamen eingeben.")
    parent=parent.expanduser().resolve()
    parent.mkdir(parents=True,exist_ok=True)
    folder=parent/safe_slug(title)
    if folder.exists(): raise FileExistsError(f"Der Ordner existiert bereits: {folder}")
    folder.mkdir()
    for name in ("blend","assets","textures","references","renders","exports","versions"):
        (folder/name).mkdir()
    meta=folder/".blender-lern-app"
    meta.mkdir()
    data={"format":"blender-lern-app-project","format_version":1,"id":safe_slug(title),"title":title,"created_at":datetime.now(timezone.utc).isoformat()}
    (meta/"project.json").write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding="utf-8")
    return folder
