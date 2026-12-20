"""Render an exploded orthographic assembly key using the production meshes."""
from pathlib import Path
import bpy,math,json
from mathutils import Matrix,Vector
bpy.ops.wm.open_mainfile(filepath=str(Path('src/broly_armor.blend').resolve()))
s=bpy.context.scene
s.cycles.samples=8
s.render.resolution_x=2160
s.render.resolution_y=1500
s.camera=bpy.data.objects['front']
s.camera.data.ortho_scale=1690
s.camera.location=(0,-2200,240)
ink=bpy.data.materials.new('Legend')
ink.use_nodes=True
nodes=ink.node_tree.nodes
e=nodes.new('ShaderNodeEmission')
e.inputs[0].default_value=(.008,.017,.035,1)
ink.node_tree.links.new(e.outputs[0],nodes.get('Material Output').inputs[0])
def label(x,z,body,size=22):
    txt=bpy.data.curves.new('Legend','FONT')
    txt.body=body;txt.align_x='CENTER';txt.align_y='CENTER';txt.size=size
    txt.materials.append(ink)
    obj=bpy.data.objects.new('Key',txt)
    s.collection.objects.link(obj)
    obj.location=(x,-660,z)
    obj.rotation_euler.x=math.pi/2
def at(k,x,z,ry=0,rz=0,rx=0):
    o=bpy.data.objects['Worn • '+k]
    rot=Matrix.Rotation(math.radians(ry),4,'Y')@Matrix.Rotation(math.radians(rz),4,'Z')@Matrix.Rotation(math.radians(rx),4,'X')
    center=sum((Vector(p) for p in o.bound_box),Vector())/8
    o.matrix_world=Matrix.Translation((x,0,z))@rot@Matrix.Translation(-center)
label(-418,774,'01    /    FRONT     •     LOOKING AT CHEST',27)
label(418,774,'02    /    BACK     •     LOOKING AT SPINE',27)
for c,key in [(-418,'FR'),(418,'BK')]:
    flip=key=='BK'
    rz=180 if flip else 0
    for sign,side in [(-1,'L' if flip else 'R'),(1,'R' if flip else 'L')]:
        x=c+sign*238
        for l,z in [('U',384),('D',104)]:
            k=key+'-'+side+'-'+l
            at(k,x,z,rz=rz)
            label(x,z-132,k)
        k='J-'+key+'-'+side
        at(k,x,-174,rz=rz,rx=22)
        label(x,-244,k)
        if not flip:
            at('SH-'+side,x,640,rx=11)
            label(x,535,'SH-'+side+'    /    strap')
    for l,offset in [('D',61),('U',-61)]:
        k='J-'+key+'-'+l
        at(k,c+offset,-146,rz=rz)
        label(c+offset,-255,k,18)
    label(c,-301,'Bond inside     /     L + R across waist seam     /     U + D along center',19)
at('IN-F',-418,224)
label(-418,125,'IN-F')
at('IN-BU',418,387,rz=180)
label(418,293,'IN-BU')
at('IN-BD',418,112,rz=180)
label(418,23,'IN-BD')
label(418,667,'CAPS     /     two removable ties per shoulder',23)
label(418,622,'TOP     /     one opening bridge per shoulder',23)
label(418,577,'SIDE     /     two releasable straps per flank',23)
s.render.filepath=str(Path('renders/exploded.png').resolve())
bpy.ops.render.render(write_still=True)
