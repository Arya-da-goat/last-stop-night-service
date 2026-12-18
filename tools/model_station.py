"""Run from the project root: blender -b -P tools/model_station.py"""
import bpy, math, os
from pathlib import Path
from mathutils import Vector
root=Path.cwd()
bpy.ops.wm.read_factory_settings(use_empty=True)
palette={'iron':'24373c','tile':'749091','cream':'dfd2ac','stripe':'efa335','red':'ae433c','glass':'18333b','seat':'875d43','lamp':'a9ffe4','black':'171d24','coat':'2f3540','ticket':'ff9766'}
materials={}
for name,h in palette.items():
    m=bpy.data.materials.new(name)
    c=[(int(h[i:i+2],16)/255)**2.2 for i in (0,2,4)]
    m.diffuse_color=(*c,1)
    m.use_nodes=True
    node=m.node_tree.nodes['Principled BSDF']
    node.inputs['Base Color'].default_value=(*c,1)
    if name in ('lamp','ticket'):
        node.inputs['Emission Color'].default_value=(*c,1)
        node.inputs['Emission Strength'].default_value=1.7
    materials[name]=m
def part(name,p,d,mat,kind='box',angle=0):
    if kind=='box': bpy.ops.mesh.primitive_cube_add(size=1,location=p)
    elif kind=='cone': bpy.ops.mesh.primitive_cone_add(vertices=10,radius1=.5,radius2=.31,depth=1,location=p)
    else: bpy.ops.mesh.primitive_uv_sphere_add(segments=12,ring_count=6,radius=.5,location=p)
    o=bpy.context.object
    o.name=name
    o.dimensions=d
    o.rotation_euler.y=angle
    o.data.materials.append(materials[mat])
def finish(name):
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.join()
    o=bpy.context.object
    bpy.context.scene.cursor.location=(0,0,0)
    bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
    o.name=name
    bpy.ops.export_scene.gltf(filepath=str(root/'art'/f'{name}.glb'),export_format='GLB',use_selection=True)
    # Keep each editable mesh in the master file, hidden during subsequent exports.
    o.hide_set(True)
part('frame',(0,0,1.35),(2.7,6,2.25),'cream')
part('undercarriage',(0,0,.36),(2.45,5.8,.44),'iron')
part('roof',(0,0,2.5),(2.85,6.07,.17),'tile')
for s in (-1,1):
    part('belt',(s*1.36,0,1),(0.04,6,.22),'red')
    for y in (-2.28,-1.16,1.16,2.28):
        part('window frame',(s*1.36,y,1.84),(.05,.96,.91),'iron')
        part('window',(s*1.395,y,1.84),(.035,.86,.79),'glass')
    for y in (-.27,.27):
        part('sliding door',(s*1.38,y,1.35),(.08,.51,2),'tile')
        part('door glass',(s*1.43,y,1.85),(.03,.37,.66),'glass')
for x in (-.85,.85):
    part('headlight',(x,-3.02,1.04),(.4,.08,.23),'lamp')
part('windscreen',(0,-3.02,1.88),(2.18,.08,.76),'glass')
finish('carriage')
for y in (-.25,-.08,.09,.26): part('seat slat',(0,y,.47),(2.35,.14,.1),'seat')
for z in (.75,.96):part('back slat',(0,.31,z),(2.35,.1,.16),'seat')
for x in (-.82,.82):
    part('foot',(x,0,.24),(.12,.53,.46),'iron')
    part('back rail',(x,.34,.64),(.1,.1,.78),'iron')
finish('bench')
part('base',(0,0,.1),(.86,.68,.2),'iron')
part('housing',(0,0,.9),(.72,.51,1.5),'tile')
part('header',(0,0,1.68),(.85,.62,.2),'stripe')
part('readout',(0,-.27,1.29),(.54,.035,.29),'lamp')
part('slot',(0,-.27,.86),(.43,.04,.09),'black')
part('lever',(.19,-.32,1.02),(.11,.16,.14),'red')
finish('validator')
for x in (-.17,.17):
    part('shoe',(x,-.12,.11),(.27,.49,.22),'black')
    part('leg',(x,0,.57),(.18,.21,1),'black')
part('long coat',(0,0,1.14),(.86,.53,1.14),'coat','cone')
for x in (-.45,.45):part('sleeve',(x,0,1.28),(.18,.23,.84),'coat','cone',-.11 if x>0 else .11)
part('face',(0,0,1.99),(.42,.37,.53),'black','sphere')
part('cap brim',(0,-.07,2.19),(.58,.56,.08),'iron','sphere')
part('cap',(0,0,2.25),(.48,.42,.17),'coat','sphere')
part('ticket punch',(-.43,-.04,.85),(.12,.13,.18),'ticket')
# The inspection lamp and cap badge identify the figure at a distance.
for x in (-.28,.28):
    part('epaulet',(x,-.015,1.66),(.25,.28,.075),'iron')
for x in (-.105,.105):
    for z in (1.12,1.29,1.46):
        part('uniform button',(x,-.215,z),(.045,.040,.045),'stripe','sphere')
part('cap badge',(0,-.204,2.25),(.099,.025,.085),'stripe','sphere')
part('collar',(0,-.02,1.76),(.47,.34,.18),'iron','cone')
part('lantern handle',(.43,-.02,.8),(.05,.045,.18),'iron')
part('lantern crown',(.43,-.02,.70),(.23,.21,.08),'iron','cone')
part('amber lens',(.43,-.02,.57),(.17,.16,.22),'ticket','sphere')
part('lantern foot',(.43,-.02,.45),(.22,.20,.06),'iron')
for x in (.34,.52):
    part('lantern guard',(x,-.02,.57),(.022,.035,.22),'iron')
finish('inspector')
for i,o in enumerate(bpy.context.scene.objects):
    o.hide_set(False)
    o.location.x+=i*4
bpy.ops.wm.save_as_mainfile(filepath=str(root/'tools'/'StationModels.blend'),compress=True)
