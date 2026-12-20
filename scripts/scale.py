from pathlib import Path
import bpy, trimesh, numpy as np
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.unit_settings.system='METRIC'
bpy.context.scene.unit_settings.scale_length=.001
bpy.ops.mesh.primitive_cube_add(size=20,location=(10,10,10))
p=Path('exports/stl/coupons/CP-20.stl').resolve()
bpy.ops.wm.stl_export(filepath=str(p),use_scene_unit=False)
m=trimesh.load(p)
assert np.allclose(m.extents,20) and np.isclose(m.volume,8000)
print(m.bounds,m.volume)
