from blender_lern_app.verification.scene import evaluate_checks

def test_checks_object_and_location():
    scene = {"objects": [{"name": "LernWuerfel", "location": [2.02, 0, 0]}]}
    checks = [
        {"type": "object_exists", "name": "LernWuerfel", "label": "exists"},
        {"type": "object_location", "name": "LernWuerfel", "axis": "x", "value": 2, "tolerance": .1, "label": "x"},
    ]
    result = evaluate_checks(scene, checks)
    assert result["passed"] is True
    assert result["passed_count"] == 2

def test_missing_object_fails():
    result = evaluate_checks({"objects": []}, [{"type": "object_exists", "name": "Cube", "label": "cube"}])
    assert result["passed"] is False
