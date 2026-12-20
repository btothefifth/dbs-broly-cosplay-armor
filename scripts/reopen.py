from pathlib import Path
import json,bpy,numpy as np
bpy.ops.wm.open_mainfile(filepath=str(Path('src/broly_armor.blend').resolve()))
s=bpy.context.scene
assert abs(s.unit_settings.scale_length-.001)<1e-8 and not bpy.data.libraries
assert not [i for i in bpy.data.images if i.filepath]
assert len(bpy.data.cameras)==6
for c in bpy.data.collections:c.hide_viewport=False
bpy.context.view_layer.update()
rows=json.load(open('exports/part_manifest.json'))
for r in rows:
    o=bpy.data.objects['Plate • '+r['id']]
    assert o.data==bpy.data.objects[r['id']].data and len(o.data.polygons)>0
    verts=np.empty(3*len(o.data.vertices),np.float32)
    o.data.vertices.foreach_get('co',verts)
    t=np.asarray(o.matrix_world)
    v=verts.reshape(-1,3)@t[:3,:3].T+t[:3,3]
    assert np.allclose(v.min(0),[(256-r['bounds_mm'][i])/2 for i in [0,1]]+[0],atol=.002),(o.name,v.min(0))
    assert np.allclose(np.ptp(v,0),r['bounds_mm'],atol=.002)
data={'Blender':bpy.app.version_string,'linked_libraries':0,'file_images':0,'print_frames_checked':len(rows),'collections':{c.name:len(c.objects) for c in bpy.data.collections}}
print(data)
Path('exports/qa/blender.json').write_text(json.dumps(data,indent=2))
