import bpy
import math
import os
from mathutils import Vector

# CINEMATIC CRASH - procedural starter scene
# Compatible target: Blender 3.6+ (Eevee). Run:
# blender -b --python projects/cinematic_crash/build_scene.py

def mat_principled(name, color, metallic=0.0, roughness=0.45, emission=None):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1)
    m.use_nodes = True
    bs = m.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value = (*color, 1)
    bs.inputs["Metallic"].default_value = metallic
    bs.inputs["Roughness"].default_value = roughness
    if emission:
        if "Emission Color" in bs.inputs:
            bs.inputs["Emission Color"].default_value = (*emission, 1)
            bs.inputs["Emission Strength"].default_value = 3.0
        else:
            bs.inputs["Emission"].default_value = (*emission, 1)
    return m

def bevel_cube(name, loc, scale, material, bevel=0.15):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object
    o.name = name
    o.dimensions = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if material: o.data.materials.append(material)
    if bevel:
        mod = o.modifiers.new("Soft manufactured edges", "BEVEL")
        mod.width = bevel
        mod.segments = 3
        o.modifiers.new("Weighted corner normals", "WEIGHTED_NORMAL")
    return o

def animate(obj, frame, loc=None, rot=None, scale=None):
    if loc is not None:
        obj.location = loc
        obj.keyframe_insert(data_path="location", frame=frame)
    if rot is not None:
        obj.rotation_euler = rot
        obj.keyframe_insert(data_path="rotation_euler", frame=frame)
    if scale is not None:
        obj.scale = scale
        obj.keyframe_insert(data_path="scale", frame=frame)

def curve_line(name, points, bevel_depth, material):
    c = bpy.data.curves.new(name, "CURVE")
    c.dimensions = "3D"
    c.bevel_depth = bevel_depth
    c.bevel_resolution = 3
    s = c.splines.new("POLY")
    s.points.add(len(points)-1)
    for p, co in zip(s.points, points):
        p.co = (*co, 1)
    o = bpy.data.objects.new(name, c)
    bpy.context.collection.objects.link(o)
    if material: o.data.materials.append(material)
    return o

def make_car(body_mat, glass_mat, tire_mat, metal_mat, light_mat):
    # Car local forward direction is +X.
    body = bevel_cube("CAR | main body", (0, 0, 0.92), (4.7, 1.9, 0.72), body_mat, 0.28)
    body.name = "CAR | main chassis"
    cabin = bevel_cube("CAR | cabin", (-0.35, 0, 1.55), (2.25, 1.55, 0.78), glass_mat, 0.25)
    hood = bevel_cube("CAR | hood", (1.38, 0, 1.35), (1.35, 1.78, 0.18), body_mat, 0.10)
    roof = bevel_cube("CAR | roof", (-0.48, 0, 1.98), (1.35, 1.35, 0.12), body_mat, 0.08)
    parts = [body, cabin, hood, roof]
    for x in (-1.55, 1.55):
        for y in (-1.0, 1.0):
            bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.48, depth=0.28,
                                                location=(x, y, 0.55), rotation=(math.pi/2, 0, 0))
            w = bpy.context.object
            w.name = "CAR | performance tire"
            w.data.materials.append(tire_mat)
            bevel = w.modifiers.new("Tire edge", "BEVEL")
            bevel.width = 0.06
            bevel.segments = 3
            w.modifiers.new("Wheel normals", "WEIGHTED_NORMAL")
            parts.append(w)
            # metallic hub
            bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.22, depth=0.30,
                                                location=(x, y*1.01, 0.55), rotation=(math.pi/2, 0, 0))
            hub = bpy.context.object
            hub.name = "CAR | alloy hub"
            hub.data.materials.append(metal_mat)
            parts.append(hub)
    for y in (-0.57, 0.57):
        lamp = bevel_cube("CAR | LED headlight", (2.36, y, 1.12), (0.08, 0.36, 0.18), light_mat, 0.04)
        parts.append(lamp)
    bumper = bevel_cube("CAR | front bumper (detachable)", (2.42, 0, 0.82), (0.22, 1.85, 0.28), metal_mat, 0.08)
    parts.append(bumper)
    return body, parts, bumper

def add_smoke(name, loc, scale, material):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, location=loc)
    o = bpy.context.object
    o.name = name
    o.scale = scale
    o.data.materials.append(material)
    for p in o.data.polygons: p.use_smooth = True
    return o

# Clean scene
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)
for datablocks in (bpy.data.materials, bpy.data.curves, bpy.data.cameras, bpy.data.lights):
    pass

# Materials
paint = mat_principled("Paint | deep racing red with micro-wear", (0.42, 0.012, 0.018), 0.78, 0.25)
glass = mat_principled("Glass | smoked blue-black", (0.012, 0.025, 0.04), 0.35, 0.12)
rubber = mat_principled("Rubber | tire", (0.008, 0.009, 0.011), 0.0, 0.88)
steel = mat_principled("Metal | brushed steel", (0.22, 0.25, 0.29), 0.85, 0.28)
headlight = mat_principled("Lights | white LED", (0.8, 0.9, 1.0), 0.1, 0.18, (0.7, 0.85, 1.0))
road_mat = mat_principled("Road | wet asphalt", (0.025, 0.032, 0.04), 0.15, 0.28)
mark_mat = mat_principled("Road | lane paint", (0.75, 0.72, 0.62), 0.0, 0.5)
debris_mat = mat_principled("Debris | dark metal", (0.09, 0.11, 0.13), 0.72, 0.32)
spark_mat = mat_principled("Sparks | hot orange", (1.0, 0.18, 0.015), 0.0, 0.25, (1.0, 0.12, 0.005))
smoke_mat = mat_principled("Smoke | charcoal", (0.11, 0.13, 0.15), 0.0, 1.0)

# Procedural asphalt bump / noise and subtle edge wear on paint
for material, strength, scale in ((road_mat, 0.22, 95.0), (paint, 0.08, 180.0)):
    nt = material.node_tree
    nodes, links = nt.nodes, nt.links
    noise = nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = scale
    noise.inputs["Detail"].default_value = 4
    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = strength
    bump.inputs["Distance"].default_value = 0.035
    links.new(noise.outputs["Fac"], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], nodes.get("Principled BSDF").inputs["Normal"])

# Ground / highway
bpy.ops.mesh.primitive_plane_add(size=2, location=(0, 0, 0))
road = bpy.context.object
road.name = "ENV | wet highway"
road.scale = (32, 7, 1)
road.data.materials.append(road_mat)
road.modifiers.new("Road thickness", "SOLIDIFY").thickness = 0.18
for y in (-2.1, 2.1):
    for x in range(-28, 30, 5):
        dash = bevel_cube("ENV | lane dash", (x, y, 0.012), (2.4, 0.075, 0.018), mark_mat, 0.01)
# Road shoulders and crash barrier
for y in (-6.6, 6.6):
    bevel_cube("ENV | concrete barrier", (0, y, 0.52), (64, 0.35, 1.0), steel, 0.12)

# Car animation
car, car_parts, bumper = make_car(paint, glass, rubber, steel, headlight)
animate(car, 1, (-20, 0, 0.0), (0, 0, 0))
animate(car, 34, (-3.0, 0, 0.0), (0, 0, 0))
animate(car, 43, (1.0, 0, 0.0), (0, 0, 0))
animate(car, 53, (3.2, 0.35, 0.0), (0, 0, -0.28))
animate(car, 72, (5.2, 0.7, 0.0), (0, 0, -0.65))
animate(car, 110, (6.0, 0.9, 0.0), (0, 0, -0.75))
for p in car_parts:
    if p != car:
        p.parent = car
# bumper breaks away after impact
bumper.parent = None
animate(bumper, 1, (-17.6, 0, 0.82), (0, 0, 0))
animate(bumper, 43, (3.4, 0, 0.82), (0, 0, 0))
animate(bumper, 52, (4.8, -1.1, 1.5), (0.7, 0.2, 1.5))
animate(bumper, 72, (6.5, -2.0, 0.3), (1.2, 0.4, 2.5))

# Skid marks as curves
for offset in (-0.72, 0.72):
    skid = curve_line("FX | tire skid decal",
        [(x, offset + 0.02*math.sin(x*0.45), 0.025) for x in range(-1, 19)],
        0.055, rubber)
    skid.data.bevel_resolution = 2

# Debris fragments with hand-keyed ballistic arcs
for i in range(18):
    x = 1.4 + (i % 6) * 0.24
    y = ((i % 5) - 2) * 0.22
    z = 1.0 + (i % 4) * 0.16
    frag = bevel_cube("FX | flying body fragment", (x, y, z),
                      (0.12 + (i%3)*0.05, 0.08, 0.07 + (i%2)*0.05), debris_mat, 0.015)
    animate(frag, 42, (x, y, z), (0, 0, 0))
    animate(frag, 53+i%5, (x+1.0+(i%4)*0.3, y+(i%3-1)*1.1, z+1.2+(i%4)*0.25),
            (i*0.3, i*0.5, i*0.7))
    animate(frag, 75+i%8, (x+3.0+(i%4)*0.5, y+(i%3-1)*1.8, 0.12),
            (i*1.1, i*0.8, i*1.4))

# Sparks: tiny emissive fragments
for i in range(36):
    x = 2.2 + (i % 9) * 0.12
    y = ((i % 7)-3) * 0.12
    z = 0.65 + (i % 4) * 0.08
    bpy.ops.mesh.primitive_uv_sphere_add(segments=8, ring_count=6, radius=0.035, location=(x,y,z))
    s = bpy.context.object
    s.name = "FX | impact spark"
    s.data.materials.append(spark_mat)
    animate(s, 42, (x,y,z), (0,0,0), (0.01,0.01,0.01))
    animate(s, 48+i%4, (x+0.4+(i%5)*0.22, y+(i%3-1)*0.5, z+0.5+(i%4)*0.2),
            (0,0,0), (1,1,1))
    animate(s, 58, (x+1.8, y*2, 0.04), (0,0,0), (0.001,0.001,0.001))

# Stylized volumetric-looking smoke puffs (fast preview-friendly); replace with Mantaflow for final sim
for i in range(9):
    puff = add_smoke("FX | smoke plume", (2.0+i*0.42, 0.3+(i%3)*0.38, 1.0+i*0.23),
                     (0.7+i*0.07, 0.65+i*0.08, 0.8+i*0.1), smoke_mat)
    animate(puff, 44, (2.0+i*0.42, 0.3+(i%3)*0.38, 1.0+i*0.23), scale=(0.05,0.05,0.05))
    animate(puff, 58, (2.0+i*0.42, 0.3+(i%3)*0.38, 1.0+i*0.23), scale=(1,1,1))
    animate(puff, 95, (3.0+i*0.45, 0.5+(i%3)*0.4, 2.5+i*0.24), scale=(1.7,1.6,1.8))

# World / HDRI-like procedural sky
world = bpy.data.worlds.new("WORLD | cinematic dusk") if not bpy.data.worlds else bpy.data.worlds[0]
bpy.context.scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes.get("Background")
bg.inputs["Color"].default_value = (0.025, 0.045, 0.075, 1)
bg.inputs["Strength"].default_value = 0.35

# Lighting
def area_light(name, loc, power, color, size, target):
    data = bpy.data.lights.new(name, "AREA")
    data.energy = power
    data.color = color
    data.shape = "DISK"
    data.size = size
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    obj.location = loc
    obj.rotation_euler = (Vector(target)-obj.location).to_track_quat("-Z", "Y").to_euler()
    return obj

area_light("LIGHT | cool moon key", (0, -7, 10), 2200, (0.32,0.55,1.0), 9, (0,0,0))
area_light("LIGHT | warm crash rim", (4, 4, 6), 3000, (1.0,0.22,0.06), 5, (3,0,1))
area_light("LIGHT | overhead softbox", (-5, 1, 8), 1800, (0.72,0.82,1.0), 7, (0,0,0))
for y in (-0.55, 0.55):
    data = bpy.data.lights.new("LIGHT | headlamp beam", "SPOT")
    data.energy = 850
    data.color = (0.65,0.8,1.0)
    data.spot_size = math.radians(35)
    data.spot_blend = 0.6
    obj = bpy.data.objects.new("LIGHT | headlamp beam", data)
    bpy.context.collection.objects.link(obj)
    obj.location = (-18, y, 1.15)
    obj.rotation_euler = (math.pi/2, 0, 0)

# Camera tracking target
target = bpy.data.objects.new("CAMERA | focus target", None)
bpy.context.collection.objects.link(target)
animate(target, 1, (-12,0,1.1))
animate(target, 42, (0,0,1.1))
animate(target, 70, (4,0,1.2))
animate(target, 110, (6,0,1.3))
cam_data = bpy.data.cameras.new("Camera | 35mm cinematic")
cam = bpy.data.objects.new("Camera | 35mm cinematic", cam_data)
bpy.context.collection.objects.link(cam)
bpy.context.scene.camera = cam
cam_data.lens = 38
cam.location = (-10, -13, 5.0)
track = cam.constraints.new(type="TRACK_TO")
track.target = target
track.track_axis = "TRACK_NEGATIVE_Z"
track.up_axis = "UP_Y"
animate(cam, 1, (-16,-14,5.2))
animate(cam, 42, (-3,-10,3.5))
animate(cam, 70, (1,-9,3.2))
animate(cam, 110, (2,-8,3.0))

# Camera shake around impact, subtle and temporary
for frame, value in ((40,0.0),(43,0.035),(45,-0.045),(48,0.025),(52,0.0)):
    cam.location.x += value
    cam.keyframe_insert(data_path="location", frame=frame)

# Scene / render settings
scene = bpy.context.scene
scene.frame_start = 1
scene.frame_end = 110
scene.render.fps = 30
scene.render.resolution_x = 1920
scene.render.resolution_y = 1080
scene.render.resolution_percentage = 50
# Blender 4.x/5.x use Eevee Next; Blender 3.6 uses the legacy Eevee engine.
scene.render.engine = "BLENDER_EEVEE_NEXT" if bpy.app.version >= (4, 2, 0) else "BLENDER_EEVEE"
# Ambient occlusion and soft shadows are configured in the Eevee render engine UI
# in modern Blender versions; legacy SceneEEVEE properties were removed in Blender 5.
scene.render.image_settings.file_format = "PNG"
scene.render.film_transparent = False
scene.render.use_file_extension = True
scene.render.filepath = "//renders/crash_"
scene.camera.data.dof.use_dof = True
scene.camera.data.dof.focus_object = target
scene.camera.data.dof.aperture_fstop = 4.0
# Motion blur API differs between Eevee generations; enable only when supported.
if hasattr(scene, "eevee") and hasattr(scene.eevee, "use_motion_blur"):
    scene.eevee.use_motion_blur = True
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Medium High Contrast"
scene.use_nodes = True
nt = scene.node_tree
nt.nodes.clear()
rl = nt.nodes.new("CompositorNodeRLayers")
glare = nt.nodes.new("CompositorNodeGlare")
glare.glare_type = "FOG_GLOW"
glare.threshold = 1.4
glare.quality = "MEDIUM"
comp = nt.nodes.new("CompositorNodeComposite")
nt.links.new(rl.outputs["Image"], glare.inputs["Image"])
nt.links.new(glare.outputs["Image"], comp.inputs["Image"])

# Smooth animation interpolation where the legacy F-Curve API is available.
for obj in scene.objects:
    animation_data = obj.animation_data
    action = animation_data.action if animation_data else None
    if action and hasattr(action, "fcurves"):
        for fc in action.fcurves:
            for key in fc.keyframe_points:
                key.interpolation = "BEZIER"

# Use explicit paths rooted at the checked-out repository. This avoids Blender's
# // path ambiguity when running in background mode without an existing .blend.
project_root = os.getcwd()
renders_dir = os.path.join(project_root, "renders")
os.makedirs(renders_dir, exist_ok=True)
blend_path = os.path.join(project_root, "CINEMATIC_CRASH.blend")
preview_path = os.path.join(renders_dir, "hero_frame.png")

scene.frame_set(48)
bpy.ops.wm.save_as_mainfile(filepath=blend_path)
if not os.path.isfile(blend_path) or os.path.getsize(blend_path) == 0:
    raise RuntimeError("Blender project file was not created: " + blend_path)

scene.render.filepath = preview_path
bpy.ops.render.render(write_still=True)
if not os.path.isfile(preview_path) or os.path.getsize(preview_path) == 0:
    raise RuntimeError("Hero-frame preview was not rendered: " + preview_path)
print("CINEMATIC_CRASH: scene saved and hero frame rendered.")
print("BLEND_FILE=" + blend_path)
print("PREVIEW_FILE=" + preview_path)
