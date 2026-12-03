import json,zipfile
import pytest
from blender_lern_app.courses.package import inspect_package,import_course,validate
def sample():
 return {"format":"blcourse","format_version":1,"id":"test-course","title":"Test","version":"1.0","description":"Test","author":"Test","lessons":[{"id":"lesson-01","file":"lessons/01.json"}]}
def test_validate():
 assert validate(sample())["id"]=="test-course"
def test_reject_traversal():
 d=sample(); d["lessons"][0]["file"]="lessons/../../bad.json"
 with pytest.raises(ValueError): validate(d)
def test_import(tmp_path):
 p=tmp_path/"test.blcourse"
 with zipfile.ZipFile(p,"w") as z:
  z.writestr("course.json",json.dumps(sample())); z.writestr("lessons/01.json",json.dumps({"id":"lesson-01"}))
 assert inspect_package(p)["title"]=="Test"
 import_course(p,tmp_path/"courses")
 assert (tmp_path/"courses/test-course/lessons/01.json").exists()
