"""Inspect the proxy privately. Keep these study images outside the Git project."""
from pathlib import Path
import bpy
bpy.ops.wm.open_mainfile(filepath=str(Path('src/broly_armor.blend').resolve()))
s=bpy.context.scene
s.cycles.samples=5;s.render.resolution_percentage=50
for c in bpy.data.collections:
    if c.name.startswith('00_'):
        c.hide_render=False
        for o in c.objects:
            o.data.polygons.foreach_set('material_index',[5]*len(o.data.polygons))
for name in ('front','back','left'):
    s.camera=bpy.data.objects[name]
    s.render.filepath=str(Path('.work/study-'+name+'.png').resolve())
    bpy.ops.render.render(write_still=True)
