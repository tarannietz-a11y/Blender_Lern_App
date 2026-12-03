from blender_lern_app.projects.manager import create_project_folder,project_manifest,safe_slug

def test_create_project_structure_and_manifest(tmp_path):
    folder=create_project_folder(tmp_path,"My First Scene")
    assert folder.name=="my-first-scene"
    assert all((folder/name).is_dir() for name in ("blend","assets","textures","references","renders","exports","versions"))
    assert project_manifest(folder)["title"]=="My First Scene"

def test_project_name_must_be_safe():
    assert safe_slug("../../ Hello World ")=="hello-world"
    import pytest
    with pytest.raises(ValueError):
        safe_slug("...")

def test_existing_folder_is_not_overwritten(tmp_path):
    existing=tmp_path/"scene"
    existing.mkdir()
    (existing/"keep.txt").write_text("keep")
    import pytest
    with pytest.raises(FileExistsError):
        create_project_folder(tmp_path,"scene")
    assert (existing/"keep.txt").read_text()=="keep"
