bl_info = {
    "name": "Blender Lern App Connector",
    "author": "Blender Lern App",
    "version": (0, 1, 0),
    "blender": (3, 6, 0),
    "location": "View3D > Sidebar > Lernen",
    "description": "Protokolliert auf Wunsch lokale Szenenänderungen für Lernaufgaben.",
    "category": "3D View",
}

import bpy
import json
import os
import time
from pathlib import Path
from bpy.app.handlers import persistent

LOG_PATH = Path(os.environ.get(
    "BLENDER_LERN_APP_LOG",
    Path.home() / ".local/share/blender-lern-app/live-events.jsonl"
))
_ENABLED = False
_LAST_SCENE_SIGNATURE = None

def _write_event(event):
    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    event["timestamp"] = time.time()
    with LOG_PATH.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(event, ensure_ascii=False) + "\\n")

@persistent
def _depsgraph_update(_scene, _depsgraph):
    global _LAST_SCENE_SIGNATURE
    if not _ENABLED:
        return
    objects = list(bpy.context.scene.objects)
    signature = tuple(sorted(
        (obj.name, obj.type,
         tuple(round(float(v), 3) for v in obj.location),
         tuple(round(float(v), 3) for v in obj.rotation_euler),
         tuple(round(float(v), 3) for v in obj.scale))
        for obj in objects
    ))
    if signature != _LAST_SCENE_SIGNATURE:
        _LAST_SCENE_SIGNATURE = signature
        _write_event({
            "kind": "scene_changed",
            "objects": [
                {"name": obj.name, "type": obj.type,
                 "location": [round(float(v), 4) for v in obj.location],
                 "rotation": [round(float(v), 4) for v in obj.rotation_euler],
                 "scale": [round(float(v), 4) for v in obj.scale]}
                for obj in objects
            ]
        })

class BLAPP_OT_toggle(bpy.types.Operator):
    bl_idname = "blapp.toggle_logging"
    bl_label = "Live-Protokollierung umschalten"

    def execute(self, context):
        global _ENABLED, _LAST_SCENE_SIGNATURE
        _ENABLED = not _ENABLED
        _LAST_SCENE_SIGNATURE = None
        _write_event({"kind": "logging_started" if _ENABLED else "logging_stopped"})
        self.report({"INFO"}, "Lern-App-Protokollierung " + ("aktiv" if _ENABLED else "gestoppt"))
        return {"FINISHED"}

class BLAPP_PT_panel(bpy.types.Panel):
    bl_label = "Blender Lern App"
    bl_idname = "BLAPP_PT_panel"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "Lernen"

    def draw(self, context):
        col = self.layout.column(align=True)
        col.label(text="Lokales Ereignisprotokoll")
        col.operator("blapp.toggle_logging", text="Protokollierung starten / stoppen")
        col.label(text="Datei: " + str(LOG_PATH))

classes = (BLAPP_OT_toggle, BLAPP_PT_panel)

def register():
    for cls in classes:
        bpy.utils.register_class(cls)
    if _depsgraph_update not in bpy.app.handlers.depsgraph_update_post:
        bpy.app.handlers.depsgraph_update_post.append(_depsgraph_update)

def unregister():
    global _ENABLED
    _ENABLED = False
    if _depsgraph_update in bpy.app.handlers.depsgraph_update_post:
        bpy.app.handlers.depsgraph_update_post.remove(_depsgraph_update)
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)

if __name__ == "__main__":
    register()
