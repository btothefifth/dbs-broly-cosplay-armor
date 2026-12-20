import bpy, numpy as np, json, sys,pickle,os
from pathlib import Path
from mathutils import Vector, Matrix
import trimesh as tm
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.unit_settings.system='METRIC'
scene.unit_settings.scale_length=.001
scene.unit_settings.length_unit='MILLIMETERS'
parts,masters,guides=pickle.load(open('.work/model.pkl','rb'))
def collection(name,hide=True):
    c=bpy.data.collections.new(name)
    scene.collection.children.link(c)
    c.hide_render=c.hide_viewport=hide
    return c
proxy=collection('00_FIT_PROXY  •  estimates only')
master=collection('10_MASTER_FORM  •  continuous quarters')
assembly=collection('20_ASSEMBLED_ARMOR',False)
production=collection('30_SPLIT_PRINT_PARTS')
rig=collection('40_HARDWARE_GUIDES  •  slot centers')
layout=collection('50_PRINT_LAYOUTS  •  isolate one ID')
studio=collection('60_RENDER_CAMERAS',False)
mats=[]
for name,c,rough,metal in [('01   Carbon violet',(.026,.028,.052),.38,.16),('02   Spring green',(.055,.425,.040),.39,.08),('03   Porcelain',(.84,.87,.90),.29,.1),('04   Inner splice',(.12,.126,.16),.5,0),('05   Fit study',(.013,.066,.012),.55,0),('06   Webbing paths',(.75,.27,.04),.7,0)]:
    a=bpy.data.materials.new(name)
    a.diffuse_color=(*c,1)
    a.use_nodes=True
    node=a.node_tree.nodes.get('Principled BSDF')
    node.inputs['Base Color'].default_value=(*c,1)
    node.inputs['Roughness'].default_value=rough
    node.inputs['Metallic'].default_value=metal
    mats.append(a)
def mesh(name,m,c,idx):
    me=bpy.data.meshes.new(name)
    me.from_pydata(m.vertices.tolist(),[],m.faces.tolist())
    me.update()
    for mat in mats:me.materials.append(mat)
    if np.isscalar(idx):idx=np.full(len(m.faces),idx)
    me.polygons.foreach_set('material_index',np.asarray(idx,dtype=np.int32))
    me.polygons.foreach_set('use_smooth',np.ones(len(m.faces),bool))
    me.set_sharp_from_angle(angle=.62)
    ob=bpy.data.objects.new(name,me)
    c.objects.link(ob)
    return ob
def duplicate(src,name,c):
    o=src.copy()
    o.name=name;c.objects.link(o)
    return o
rows=json.load(open('exports/part_manifest.json'))
for row in rows:
    k=row['id']
    m,idx=parts[k]
    obj=mesh(k,m,production,idx)
    obj['filename']=row['filename']
    obj['joins']=', '.join(row['join_ids'])
    if not k.startswith('CP'):
        duplicate(obj,'Worn • '+k,assembly)
    lay=duplicate(obj,'Plate • '+k,layout)
    lay.matrix_world=Matrix(row["assembly_to_bed"])
    lay.location.x+=(256-row['bounds_mm'][0])/2
    lay.location.y+=(256-row['bounds_mm'][1])/2
for k,m in masters.items():
    idx=m.metadata['mat'] if k not in parts else parts[k][1]
    ob=mesh('Form • '+k,m,master,idx)
    ob['edit']='Continuous surface. Regenerate matching production parts with form.json and build.py.'
for k,xyz in guides.items():
    obj=bpy.data.objects.new(k,None)
    obj.location=xyz;obj.empty_display_size=7;obj.empty_display_type='SPHERE';obj.show_name=True
    rig.objects.link(obj)
for side in 'LR':
    for a,d in [('FR-'+side+'-'+str(i),'BK-'+side+'-'+str(i)) for i in range(3)]+[(key+'-'+side+'-3','SH-'+side+'-'+str(i)) for i,key in enumerate(['FR','BK'])]:
        mesh(a+' to '+d,tm.creation.cylinder(radius=2,segment=[guides[a],guides[d]]),rig,5)
if Path('.work/proxy.pkl').exists():
    for name,m in pickle.load(open('.work/proxy.pkl','rb')).items():
        mesh(name,m,proxy,3)
scene.render.engine='CYCLES'
scene.cycles.samples=16
scene.cycles.max_bounces=4
scene.cycles.use_denoising=True
scene.render.resolution_x=1680
scene.render.resolution_y=1080
scene.view_settings.view_transform='AgX'
scene.view_settings.look='AgX - Medium High Contrast'
world=bpy.data.worlds.new('Pearl studio')
scene.world=world
world.use_nodes=True
nt=world.node_tree
bg=nt.nodes.get('Background')
lightpath=nt.nodes.new('ShaderNodeLightPath')
mix=nt.nodes.new('ShaderNodeMixRGB')
mix.inputs[1].default_value=(.22,.25,.34,1)
mix.inputs[2].default_value=(.56,.63,.75,1)
nt.links.new(lightpath.outputs['Is Camera Ray'],mix.inputs[0])
nt.links.new(mix.outputs[0],bg.inputs[0])
focus=Vector((0,0,236))
def aim(o,pos):
    o.location=pos
    o.rotation_euler=(focus-o.location).to_track_quat('-Z','Y').to_euler()
    studio.objects.link(o)
for i,(xyz,w,h,p,col) in enumerate([((-530,-620,865),610,300,8.3,(1,.93,.84)),((670,-420,475),260,710,4,(.76,.86,1)),((150,410,930),700,180,10,(.93,1,1)),((-590,650,380),320,700,6,(.79,.88,1)),((370,680,420),300,600,4,(1,.91,.82))]):
    lamp=bpy.data.lights.new('Softbox '+str(i),'AREA')
    lamp.shape='RECTANGLE';lamp.size=w;lamp.size_y=h;lamp.energy=p*800000;lamp.color=col
    aim(bpy.data.objects.new(lamp.name,lamp),xyz)
cams={}
for name,loc in dict(front=(0,-1800,236),back=(0,1800,236),left=(1800,0,236),right=(-1800,0,236),front_three_quarter=(1130,-1530,610),rear_three_quarter=(-1130,1530,610)).items():
    cam=bpy.data.cameras.new(name)
    cam.type='ORTHO';cam.ortho_scale=900;cam.clip_end=10000
    cams[name]=bpy.data.objects.new(name,cam)
    aim(cams[name],loc)
scene.camera=cams['front_three_quarter']
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            sp=area.spaces.active
            sp.clip_end=15000;sp.clip_start=.5
            sp.overlay.show_overlays=False
            sp.shading.color_type='MATERIAL'
            sp.region_3d.view_distance=995
            sp.region_3d.view_location=focus
            sp.region_3d.view_rotation=scene.camera.rotation_euler.to_quaternion()
            sp.region_3d.view_perspective='ORTHO'
bpy.context.preferences.filepaths.save_version=0
if 'draft' not in sys.argv:
    bpy.ops.wm.save_as_mainfile(filepath=str(Path('src/broly_armor.blend').resolve()),compress=True)
else:
    scene.render.resolution_percentage=50
    scene.cycles.samples=4
for name,cam in cams.items():
    scene.camera=cam
    scene.render.filepath=str(Path(('renders' if 'draft' not in sys.argv else '.work')+'/'+name+'.png').resolve())
    bpy.ops.render.render(write_still=True)
