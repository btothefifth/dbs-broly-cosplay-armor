from pathlib import Path
import trimesh as tm, numpy as np, json,sys
from igl.copyleft.cgal import remesh_self_intersections
from concurrent.futures import ProcessPoolExecutor
def check(p):
    m=tm.load(p)
    V,F=m.vertices,m.faces
    ix=remesh_self_intersections(V,F,detect_only=True)[2]
    small=(m.area_faces<1e-7).sum()
    if len(ix) or not m.is_volume or small:
        print(p.stem,m.is_volume,len(ix),small,m.triangles_center[ix[:3,0]].round(2),flush=True)
    return dict(id=p.stem,faces=len(F),closed=m.is_watertight,winding=m.is_winding_consistent,components=m.body_count,volume_cm3=round(m.volume/1000,3),degenerate=int(small),intersections=len(ix),extents=m.extents.round(3).tolist(),bed_min=m.bounds[0].round(5).tolist())
if __name__=='__main__':
    with ProcessPoolExecutor(6) as pool:
        rows=list(pool.map(check,sorted(Path('exports/stl').glob('*/*.stl'))))
    Path('exports/qa/mesh.json').write_text(json.dumps(rows,indent=2))
