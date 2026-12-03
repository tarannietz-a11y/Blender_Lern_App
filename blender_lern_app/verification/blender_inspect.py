# Executed by Blender in background mode. Never execute scripts embedded in uploaded files.
import bpy
import json

objects = []
for obj in bpy.context.scene.objects:
    objects.append({
        "name": obj.name,
        "type": obj.type,
        "location": [round(float(v), 5) for v in obj.location],
        "rotation": [round(float(v), 5) for v in obj.rotation_euler],
        "scale": [round(float(v), 5) for v in obj.scale],
        "dimensions": [round(float(v), 5) for v in obj.dimensions],
        "materials": [slot.material.name for slot in obj.material_slots if slot.material],
    })
print("BLENDER_LERN_APP_RESULT=" + json.dumps({"objects": objects}, ensure_ascii=False))
