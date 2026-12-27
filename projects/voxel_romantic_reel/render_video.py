import bpy, os, math
from mathutils import Vector

out = os.environ.get("VOXEL_OUT", os.getcwd())
blend = os.path.join(out, "VOXEL_ROMANTIC_REEL.blend")
if not os.path.isfile(blend):
    raise FileNotFoundError(blend)
bpy.ops.wm.open_mainfile(filepath=blend)
sc = bpy.context.scene
sc.frame_start = 1
sc.frame_end = 900
sc.render.engine = "BLENDER_EEVEE"
sc.render.resolution_x = 720
sc.render.resolution_y = 1280
sc.render.resolution_percentage = 100
sc.render.fps = 30
sc.render.image_settings.file_format = "PNG"
sc.render.image_settings.color_mode = "RGB"
frames_dir = os.path.join(out, "frames")
os.makedirs(frames_dir, exist_ok=True)
sc.render.filepath = os.path.join(frames_dir, "frame_")
sc.render.use_file_extension = True
sc.render.threads_mode = "FIXED"
sc.render.threads = max(1, min(4, os.cpu_count() or 2))

# Gentle character movement and expressive arm gestures across four story beats.
for obj in list(bpy.data.objects):
    name = obj.name
    if name.startswith(("Hero", "Heroine")):
        base = obj.location.copy()
        rot = obj.rotation_euler.copy()
        for frame, bob, turn in [(1,0,0),(120,.07,.025),(240,0,0),(360,.08,-.025),(480,0,0),(600,.06,.02),(720,0,0),(900,0,0)]:
            sc.frame_set(frame)
            obj.location = base + Vector((0,0,bob))
            obj.rotation_euler = (rot.x, rot.y, rot.z + turn)
            obj.keyframe_insert(data_path="location", frame=frame)
            obj.keyframe_insert(data_path="rotation_euler", frame=frame)

# Wave / reach gestures for the two block-built characters.
for obj in list(bpy.data.objects):
    if "Hero arm" in obj.name or "Heroine arm" in obj.name:
        base = obj.rotation_euler.copy()
        for frame, angle in [(1,0),(90,.12),(180,-.10),(270,.18),(360,0),(450,-.12),(540,.16),(630,0),(720,.12),(810,-.08),(900,0)]:
            sc.frame_set(frame)
            obj.rotation_euler = (base.x + angle, base.y, base.z)
            obj.keyframe_insert(data_path="rotation_euler", frame=frame)

# Camera gently pushes in and reframes during the letter's journey.
cam = sc.camera
if cam:
    base = cam.location.copy()
    for frame, dx, dz in [(1,0,0),(225,-.35,.12),(450,.25,.18),(675,.4,.05),(900,0,0)]:
        sc.frame_set(frame)
        cam.location = base + Vector((dx,0,dz))
        cam.keyframe_insert(data_path="location", frame=frame)

sc.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=blend)
print("Rendering 30-second vertical PNG sequence to", sc.render.filepath)
bpy.ops.render.render(animation=True)
print("FRAME_SEQUENCE_READY", frames_dir)
