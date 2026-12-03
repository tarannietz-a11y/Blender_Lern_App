# Read-only scene inspection. Embedded project scripts are disabled by the caller.
import bpy, json
objects=[]
for obj in bpy.context.scene.objects:
    objects.append({
        "name":obj.name,"type":obj.type,
        "location":[round(float(v),5) for v in obj.location],
        "rotation":[round(float(v),5) for v in obj.rotation_euler],
        "scale":[round(float(v),5) for v in obj.scale],
        "dimensions":[round(float(v),5) for v in obj.dimensions],
        "materials":[slot.material.name for slot in obj.material_slots if slot.material],
        "modifiers":[modifier.name for modifier in obj.modifiers],
    })
print("BLENDER_LERN_APP_RESULT="+json.dumps({
    "objects":objects,"render_engine":bpy.context.scene.render.engine,
    "blender_version":bpy.app.version_string
},ensure_ascii=False))
