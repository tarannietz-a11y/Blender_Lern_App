from __future__ import annotations
import json, zipfile
from pathlib import Path, PurePosixPath
FORMAT="blcourse"; VERSION=1; MAX_TOTAL=200*1024*1024; MAX_FILES=1000
def validate(course):
    if not isinstance(course,dict) or course.get("format")!=FORMAT or course.get("format_version")!=VERSION: raise ValueError("Unbekanntes oder nicht unterstütztes .blcourse-Format.")
    for key in ("id","title","version","description","author"):
        if not isinstance(course.get(key),str) or not course[key].strip(): raise ValueError(f"Fehlendes Feld: {key}")
    if not course["id"].replace("-","").replace("_","").replace(".","").isalnum(): raise ValueError("Ungültige Kurs-ID.")
    lessons=course.get("lessons")
    if not isinstance(lessons,list) or not lessons: raise ValueError("Kurs enthält keine Lektionen.")
    ids=set()
    for item in lessons:
        if not isinstance(item,dict) or not isinstance(item.get("id"),str) or item["id"] in ids: raise ValueError("Ungültige oder doppelte Lektions-ID.")
        ids.add(item["id"]); name=item.get("file",""); p=PurePosixPath(name)
        if not name.startswith("lessons/") or p.is_absolute() or ".." in p.parts or "\\" in name: raise ValueError("Ungültiger Lektionspfad.")
    return course
def inspect_package(path:Path):
    if path.suffix.lower()!=".blcourse" or not path.is_file(): raise ValueError("Bitte eine .blcourse-Datei auswählen.")
    with zipfile.ZipFile(path) as z:
        infos=z.infolist(); names=[i.filename for i in infos]
        if len(infos)>MAX_FILES or sum(i.file_size for i in infos)>MAX_TOTAL: raise ValueError("Kurspaket überschreitet Sicherheitslimits.")
        if len(names)!=len(set(names)) or any(PurePosixPath(n).is_absolute() or ".." in PurePosixPath(n).parts or "\\" in n for n in names): raise ValueError("Unsicherer Dateipfad im Kurspaket.")
        if "course.json" not in names: raise ValueError("course.json fehlt.")
        course=validate(json.loads(z.read("course.json").decode("utf-8")))
        for item in course["lessons"]:
            if item["file"] not in names: raise ValueError(f"Lektion fehlt: {item['file']}")
            data=json.loads(z.read(item["file"]).decode("utf-8"))
            if data.get("id")!=item["id"]: raise ValueError("Lektions-ID stimmt nicht.")
        return course
def import_course(package:Path,destination:Path):
    course=inspect_package(package); destination.mkdir(parents=True,exist_ok=True); target=destination/course["id"]
    if target.exists(): raise FileExistsError("Dieser Kurs ist bereits importiert.")
    with zipfile.ZipFile(package) as z: z.extractall(target)
    return course
def export_course(source:Path,output:Path):
    source=source.resolve(); manifest=json.loads((source/"course.json").read_text(encoding="utf-8")); validate(manifest)
    output.parent.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(output,"w",zipfile.ZIP_DEFLATED) as z:
        z.write(source/"course.json","course.json")
        for item in manifest["lessons"]:
            rel=PurePosixPath(item["file"]); f=source.joinpath(*rel.parts).resolve()
            if source not in f.parents or not f.is_file(): raise ValueError("Ungültiger Lektion-Dateipfad.")
            z.write(f,rel.as_posix())
        assets=source/"assets"
        if assets.exists():
            for f in assets.rglob("*"):
                if f.is_file() and source in f.resolve().parents: z.write(f,f.relative_to(source).as_posix())
    return output
