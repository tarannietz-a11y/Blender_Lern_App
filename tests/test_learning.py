from blender_lern_app.learning.tools import next_review,achievements
def test_review_failure_resets():
 r=next_review(4,20,2.5,1); assert r["repetitions"]==0 and r["interval_days"]==1
def test_first_achievement():
 assert "Erster Schritt" in achievements({"a":{"completed":True,"attempts":1}})
