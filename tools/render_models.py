"""Render the actual exported GLBs with Blender Cycles for the downloadable model sheet."""
import bpy,math
from mathutils import Vector
from pathlib import Path
out=Path.cwd()/'build'/'portraits';out.mkdir(parents=True,exist_ok=True)
for name,offset in [('carriage',(6,-7,3.2)),('inspector',(1.6,-5,1.45)),('validator',(3,-5,2.1)),('bench',(3,-5.3,2.2))]:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene
    bpy.ops.import_scene.gltf(filepath=str(Path.cwd()/'art'/(name+'.glb')))
    model=[ob for ob in s.objects if ob.type=='MESH']
    bounds=[ob.matrix_world@Vector(point) for ob in model for point in ob.bound_box]
    centre=(Vector(tuple(min(p[i] for p in bounds) for i in range(3)))+Vector(tuple(max(p[i] for p in bounds) for i in range(3))))/2
    cam=bpy.data.cameras.new('Portrait');camera=bpy.data.objects.new('Camera',cam);s.collection.objects.link(camera);s.camera=camera
    camera.location=centre+Vector(offset)*2;camera.rotation_euler=(centre-camera.location).to_track_quat('-Z','Y').to_euler();cam.type='ORTHO'
    rotation=camera.rotation_euler.to_matrix().inverted()
    v=[rotation@(p-centre) for p in bounds]
    cam.ortho_scale=1.13*max(max(p.x for p in v)-min(p.x for p in v),(max(p.y for p in v)-min(p.y for p in v))*1.45)
    def soft(pos,power,size,color):
        light=bpy.data.lights.new('Softbox','AREA');light.energy=power;light.shape='DISK';light.size=size;light.color=color
        o=bpy.data.objects.new('Softbox',light);s.collection.objects.link(o);o.location=centre+Vector(pos);o.rotation_euler=(centre-o.location).to_track_quat('-Z','Y').to_euler()
    soft((3,-5,5),670,5,(1,.88,.73));soft((-4,-2,3),500,4,(.70,.86,1));soft((0,4,5),875,3,(1,.85,.62))
    s.world=bpy.data.worlds.new('Studio');s.world.color=(.22,.24,.25)
    s.render.engine='CYCLES';s.cycles.samples=24;s.cycles.use_denoising=False
    s.render.resolution_x=580;s.render.resolution_y=400;s.render.resolution_percentage=100
    s.render.film_transparent=True;s.render.image_settings.color_mode='RGBA';s.render.filepath=str(out/(name+'.png'))
    bpy.ops.render.render(write_still=True)
