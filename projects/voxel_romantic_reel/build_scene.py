import bpy, math, os
from mathutils import Vector
OUT=os.environ.get("VOXEL_OUT",os.getcwd())
os.makedirs(os.path.join(OUT,"renders"),exist_ok=True)
bpy.ops.object.select_all(action="SELECT"); bpy.ops.object.delete(use_global=False)
def M(n,c,e=0):
 m=bpy.data.materials.new(n); m.diffuse_color=(*c,1); m.use_nodes=True
 p=m.node_tree.nodes.get("Principled BSDF"); p.inputs["Base Color"].default_value=(*c,1); p.inputs["Roughness"].default_value=.7
 if e: p.inputs["Emission Color"].default_value=(*c,1); p.inputs["Emission Strength"].default_value=e
 return m
blue=M("Haveli indigo",(.07,.12,.38)); teal=M("Teal shutters",(.04,.32,.29)); brick=M("Terracotta",(.48,.18,.09)); wood=M("Warm wood",(.25,.12,.07)); stone=M("Stone",(.72,.61,.47)); skin=M("Skin",(.63,.36,.23)); hair=M("Hair",(.025,.018,.025)); blush=M("Blush shirt",(.72,.3,.27)); navy=M("Navy",(.05,.08,.2)); green=M("Emerald saree",(.03,.32,.16)); gold=M("Gold",(.9,.52,.13),1.5); ivory=M("Ivory",(.95,.88,.72)); moon=M("Moonlight",(.7,.8,1),.8); red=M("Letter",(.72,.04,.08))
def C(n,l,s,m):
 bpy.ops.mesh.primitive_cube_add(size=1,location=l); o=bpy.context.object; o.name=n; o.dimensions=s; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); o.data.materials.append(m)
 b=o.modifiers.new("Voxel bevel","BEVEL"); b.width=.045; b.segments=1; o.modifiers.new("Weighted normals","WEIGHTED_NORMAL"); return o
def S(n,l,s,m):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=12,ring_count=8,radius=1,location=l); o=bpy.context.object; o.name=n; o.scale=s; o.data.materials.append(m); bpy.ops.object.shade_flat(); return o
def L(n,l,col,power):
 bpy.ops.object.light_add(type="POINT",location=l); o=bpy.context.object; o.name=n; o.data.energy=power; o.data.color=col; o.data.shadow_soft_size=.8
# Mohalla
C("Lane",(0,0,0),(15,18,.35),blue); C("Blue haveli",(-3.3,2.3,5),(7.2,1.2,10),blue); C("Opposite terracotta house",(3.6,3.8,4.2),(6.2,1,8.4),brick)
C("Balcony",(-3.2,-.2,3.6),(5.2,2.1,.3),wood)
for x in [-5.4,-4.3,-3.2,-2.1,-1]: C("Baluster",(x,-1.15,4.15),(.13,.15,1),stone)
C("Rail",(-3.2,-1.15,4.72),(5.4,.22,.18),wood)
C("Window recess",(3.3,3.18,5.25),(2.65,.22,3.2),blue)
for x in [2.55,4.05]:
 C("Teal shutter",(x,3.02,5.25),(.95,.18,2.8),teal)
 for z in [4.15,5,5.85,6.45]: C("Shutter slat",(x,2.89,z),(.84,.08,.09),stone)
C("Window sill",(3.3,2.85,3.62),(3.1,.5,.2),stone)
# Two original block characters
def person(n,x,y,z,f=False):
 cloth=green if f else blush
 for dx in [-.22,.22]:
  C(n+" leg",(x+dx,y,z+.6),(.28,.4,1.1),navy if not f else green); C(n+" shoe",(x+dx,y-.08,z+.1),(.34,.5,.18),wood)
 C(n+" body",(x,y,z+1.6),(.9,.48,1),cloth)
 if f: C("Gold saree edge",(x+.27,y-.27,z+1.7),(.28,.1,1.1),gold)
 for dx in [-.6,.6]: C(n+" arm",(x+dx,y,z+1.6),(.25,.38,.85),cloth)
 C(n+" face",(x,y-.02,z+2.65),(.72,.55,.76),skin); C(n+" hair",(x,y+.02,z+3.05),(.8,.6,.25),hair)
 for dx in [-.16,.16]: S(n+" eye",(x+dx,y-.31,z+2.7),(.05,.035,.07),hair)
 if f:
  S("Red bindi",(x,y-.34,z+2.91),(.04,.02,.04),red)
  for i in range(5): S("White gajra",(x-.3+i*.15,y+.02,z+3.16),(.07,.07,.07),ivory)
 else:
  C("Indigo pagdi",(x,y,z+3.2),(.84,.62,.25),blue); C("Gold pagdi band",(x,y-.02,z+3.1),(.85,.62,.07),gold)
person("Hero",-3.1,-.45,3.72); person("Heroine",3.25,2.55,3.72,True)
# Flying floral letter
p=C("Red folded letter",(-.8,.1,6.1),(.75,.1,.34),red)
for i in range(4): S("Flower petal",(-.8+(i-1.5)*.09,-.02,6.14),(.07,.035,.07),ivory)
for f,loc in [(1,(-.8,.1,6.1)),(300,(2.1,1.2,5.8)),(480,(3.1,2,5.3))]: p.location=loc; p.keyframe_insert(data_path="location",frame=f)
# Lanterns and diyas
for x in [-5.8,-2,1,5.8]:
 C("Lantern",(x,0,7.2),(.36,.32,.48),wood); S("Lantern light",(x,-.2,7.2),(.12,.08,.18),gold); L("Lantern glow",(x,-.6,7.2),(1,.45,.14),65)
for x in [-4.6,-3.2,-1.8,0,1.8,3.6,5]:
 C("Clay diya",(x,-1,.28),(.34,.24,.16),brick); S("Flame",(x,-1.05,.47),(.07,.07,.15),gold); L("Diya glow",(x,-1.3,.65),(1,.4,.1),20)
S("Voxel moon",(4.8,5.6,10.2),(1,.25,1),moon)
for x,z in [(2.5,9.5),(6.4,8.8),(.8,10.4),(-1.2,9.2)]: S("Star",(x,4.8,z),(.08,.08,.08),ivory)
# Camera, lights, vertical 30s timeline
bpy.ops.object.camera_add(location=(0,-23,8.2)); cam=bpy.context.object; target=Vector((0,1.2,5)); cam.rotation_euler=(target-cam.location).to_track_quat("-Z","Y").to_euler(); cam.data.type="ORTHO"; cam.data.ortho_scale=15.8; bpy.context.scene.camera=cam
for f,x in [(1,-.7),(450,.4),(900,0)]: cam.location.x=x; cam.keyframe_insert(data_path="location",frame=f)
bpy.ops.object.light_add(type="AREA",location=(-5,-9,13)); key=bpy.context.object; key.data.energy=1700; key.data.shape="DISK"; key.data.size=9
bpy.ops.object.light_add(type="AREA",location=(5,3,11)); rim=bpy.context.object; rim.data.energy=900; rim.data.color=(.4,.55,1); rim.data.size=7
w=bpy.data.worlds.new("Indigo night") if not bpy.data.worlds else bpy.data.worlds[0]; bpy.context.scene.world=w; w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(.018,.025,.09,1); w.node_tree.nodes["Background"].inputs[1].default_value=.35
sc=bpy.context.scene; sc.render.engine="BLENDER_EEVEE_NEXT"; sc.render.resolution_x=720; sc.render.resolution_y=1280; sc.render.resolution_percentage=100; sc.render.fps=30; sc.frame_start=1; sc.frame_end=900; sc.view_settings.view_transform="AgX"; sc.render.image_settings.file_format="PNG"; sc.render.filepath=os.path.join(OUT,"renders","hero_frame.png"); sc.frame_set(360)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,"VOXEL_ROMANTIC_REEL.blend")); bpy.ops.render.render(write_still=True)
print("Voxel romantic reel project created",OUT)
