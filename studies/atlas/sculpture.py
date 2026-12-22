"""Run in a fresh Blender background session with factory startup."""
import bpy, math
from pathlib import Path
from mathutils import Vector

scene = bpy.context.scene
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()
scene.render.engine='CYCLES'
scene.cycles.samples=10
scene.cycles.use_denoising=False
scene.render.resolution_x=960
scene.render.resolution_y=540
scene.render.resolution_percentage=100
scene.render.fps=24
scene.frame_start,scene.frame_end=1,96
scene.render.image_settings.file_format='PNG'
scene.render.filepath=str(Path.cwd()/'atlas-output'/'sculpture'/'frame-')
scene.world.color=(0.045,0.055,0.09)

def look(obj):
    obj.rotation_euler=(-obj.location).to_track_quat('-Z','Y').to_euler()

bpy.ops.object.camera_add(location=(4,-8,3))
scene.camera=bpy.context.object
look(scene.camera)
scene.camera.data.lens=55
for pos,power,size,tint in [((-4,-3,6),900,5,(1,.84,.64)),((1,4,3),1200,3,(.6,.8,1)),((4,-4,1),250,2,(1,.4,.25))]:
    bpy.ops.object.light_add(type='AREA',location=pos)
    lamp=bpy.context.object
    lamp.data.energy=power
    lamp.data.size=size
    lamp.data.color=tint
    look(lamp)
for i in range(6):
    bpy.ops.mesh.primitive_torus_add(major_segments=96,minor_segments=32,major_radius=1.38-.225*i,minor_radius=.096)
    obj=bpy.context.object
    bpy.ops.object.shade_smooth()
    mat=bpy.data.materials.new('porcelain'+str(i))
    mat.use_nodes=True
    shader=mat.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Base Color'].default_value=(.82,.18,.04,1) if i%2 else (.95,.8,.54,1)
    shader.inputs['Roughness'].default_value=.24
    shader.inputs['Metallic'].default_value=.52
    obj.data.materials.append(mat)
    for frame in range(1,98):
        phase=2*math.pi*(frame-1)/96
        obj.rotation_euler=(1+.92*math.sin(phase-i*.59),.28*math.cos(phase-i*.59),.4)
        obj.keyframe_insert('rotation_euler',frame=frame)

# Low-resolution timing pass with a separate output directory.
import sys
if '--draft' in sys.argv:
    scene.render.resolution_percentage=50
    scene.cycles.samples=3
    scene.render.filepath=str(Path.cwd()/'atlas-output'/'draft'/'frame-')
